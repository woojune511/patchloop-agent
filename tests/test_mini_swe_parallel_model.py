"""Provider-free admission, pricing and shared-stop checks for parallel mini-SWE runs."""

import multiprocessing
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from test_mini_swe_baseline import Flow, FormatFailure, mini_protocol, model, response  # noqa: F401

from diagnostics import mini_swe_runtime as runtime

pytestmark = pytest.mark.usefixtures("mini_protocol")


def full_response(**kwargs):
    reply = response(**kwargs)
    reply.model = runtime.FULL_MODEL
    dump = reply.model_dump
    reply.model_dump = lambda **options: dump(**options) | {"model": runtime.FULL_MODEL}
    return reply


def controls():
    context = multiprocessing.get_context("spawn")
    return context.Event(), context.Lock()


def paired(tmp_path):
    stop, lock = controls()
    adapters = [model(tmp_path / name, full_response(), model=runtime.FULL_MODEL,
                      stop_event=stop, admission_lock=lock, cap_usd=Decimal("1.5"))
                for name in ("first", "second")]
    return adapters, stop


def test_explicit_full_model_uses_full_pricing_and_counted_request(tmp_path):
    adapter = model(tmp_path, full_response(), model=runtime.FULL_MODEL)
    result = adapter.query([{"role": "user", "content": "public input"}])
    counted = adapter.client.responses.input_tokens.count.call_args.kwargs
    dispatched = adapter.client.responses.create.call_args.kwargs
    assert counted["model"] == dispatched["model"] == runtime.FULL_MODEL
    assert counted["input"] == dispatched["input"]
    assert dispatched["reasoning"] == {"effort": "xhigh"}
    assert adapter.max_input_tokens == 250000
    assert adapter.ledger.spent_nanos == 3_205_000
    assert result["extra"]["cost"] == 0.003205
    assert model(tmp_path / "default").max_input_tokens == 400000


@pytest.mark.parametrize("options", [
    {"model": "gpt-5.4"},
    {"model": runtime.FULL_MODEL, "max_input_tokens": 250001},
    {"max_input_tokens": 0},
    {"stop_event": threading.Event()},
    {"admission_lock": threading.Lock()},
])
def test_invalid_model_or_shared_admission_configuration_fails_before_io(tmp_path, options):
    with pytest.raises(ValueError):
        model(tmp_path, **options)


def test_full_context_limit_is_known_and_does_not_stop_peers(tmp_path):
    (first, second), stop = paired(tmp_path)
    first.client.responses.input_tokens.count.return_value = SimpleNamespace(input_tokens=250001)
    with pytest.raises(Flow):
        first.query([])
    first.client.responses.create.assert_not_called()
    assert first.calls == 0 and not first.uncertain and not stop.is_set()
    second.query([])
    assert second.calls == 1


@pytest.mark.parametrize("failure", [
    "count", "transport", "usage", "count_mismatch", "identity", "tier", "reservation",
    "response_dump", "count_receipt", "dispatch_receipt", "settlement_receipt",
])
def test_uncertainty_latches_shared_stop_before_any_peer_admission(
    tmp_path, monkeypatch, failure,
):
    (first, second), stop = paired(tmp_path)
    reply = first.client.responses.create.return_value
    if failure == "count":
        first.client.responses.input_tokens.count.side_effect = TimeoutError()
    elif failure == "transport":
        first.client.responses.create.side_effect = TimeoutError()
    elif failure in {"usage", "count_mismatch"}:
        first.client.responses.create.return_value = full_response(
            usage=failure != "usage", count=101 if failure == "count_mismatch" else 100,
        )
    elif failure == "identity":
        reply.model = runtime.MODEL
    elif failure == "tier":
        reply.service_tier = "priority"
    elif failure == "reservation":
        reply.usage["output_tokens"] = 100000
    elif failure == "response_dump":
        reply.model_dump = Mock(side_effect=OSError("durable response unavailable"))
    else:
        event_type = {
            "count_receipt": "external_count_finished",
            "dispatch_receipt": "external_dispatch_started",
            "settlement_receipt": "external_usage_settled",
        }[failure]
        append = first.journal.append

        def fail_receipt(kind, payload=None):
            if kind == event_type:
                raise OSError("durable receipt unavailable")
            return append(kind, payload)

        monkeypatch.setattr(first.journal, "append", fail_receipt)
    with pytest.raises((runtime.OperationalStop, OSError)):
        first.query([])
    assert first.uncertain and stop.is_set()
    for adapter in (first, second):
        with pytest.raises(runtime.OperationalStop):
            adapter.query([])
    second.client.responses.input_tokens.count.assert_not_called()
    second.client.responses.create.assert_not_called()
    assert first.client.responses.input_tokens.count.call_count == 1
    assert first.client.responses.create.call_count <= 1


def test_count_in_flight_observes_peer_stop_before_generation(tmp_path):
    (first, second), stop = paired(tmp_path)

    def counted(**kwargs):
        stop.set()
        return SimpleNamespace(input_tokens=100)

    first.client.responses.input_tokens.count.side_effect = counted
    with pytest.raises(runtime.OperationalStop):
        first.query([])
    first.client.responses.create.assert_not_called()
    with pytest.raises(runtime.OperationalStop):
        second.query([])
    second.client.responses.input_tokens.count.assert_not_called()


def test_response_waits_overlap_and_each_count_precedes_own_dispatch(tmp_path):
    (first, second), stop = paired(tmp_path)
    both_dispatched = threading.Barrier(2, timeout=5)
    order = []
    order_lock = threading.Lock()

    def counted(name, **kwargs):
        with order_lock:
            order.append((name, "count"))
        return SimpleNamespace(input_tokens=100)

    def create(name, **kwargs):
        with order_lock:
            order.append((name, "create"))
        both_dispatched.wait()
        return full_response()

    for name, adapter in (("first", first), ("second", second)):
        adapter.client.responses.input_tokens.count.side_effect = (
            lambda name=name, **kwargs: counted(name, **kwargs)
        )
        adapter.client.responses.create.side_effect = (
            lambda name=name, **kwargs: create(name, **kwargs)
        )
    with ThreadPoolExecutor(max_workers=2) as workers:
        futures = [workers.submit(adapter.query, []) for adapter in (first, second)]
        for future in futures:
            assert future.result(timeout=10)["extra"]["cost"] == 0.003205
    assert not stop.is_set()
    for name, adapter in (("first", first), ("second", second)):
        assert order.index((name, "count")) < order.index((name, "create"))
        assert not adapter.uncertain and adapter.calls == 1
        assert adapter.journal.events()[-1]["event_type"] == "external_usage_settled"


def test_already_admitted_peer_settles_after_failure_without_reopening_admission(
    tmp_path,
):
    (first, second), stop = paired(tmp_path)
    started = threading.Event()
    release = threading.Event()

    def waiting_response(**kwargs):
        started.set()
        assert release.wait(5)
        return full_response()

    first.client.responses.create.side_effect = waiting_response
    second.client.responses.input_tokens.count.side_effect = TimeoutError()
    with ThreadPoolExecutor(max_workers=1) as worker:
        future = worker.submit(first.query, [])
        assert started.wait(5)
        try:
            with pytest.raises(runtime.OperationalStop):
                second.query([])
        finally:
            release.set()
        assert future.result(timeout=10)["extra"]["cost"] == 0.003205
    assert stop.is_set() and not first.uncertain
    with pytest.raises(runtime.OperationalStop):
        first.query([])
    assert first.client.responses.input_tokens.count.call_count == 1


def test_settled_format_error_does_not_latch_panel_stop(tmp_path):
    (first, second), stop = paired(tmp_path)
    first.client.responses.create.return_value = full_response(output=False)
    with pytest.raises(FormatFailure):
        first.query([])
    assert not stop.is_set() and not first.uncertain
    assert first.ledger.spent_nanos == 3_205_000
    second.query([])


def test_waiting_for_admission_observes_stop_without_lock_release(tmp_path):
    (first, _), stop = paired(tmp_path)
    lock = first.admission_lock
    attempted = threading.Event()

    def acquire(**kwargs):
        attempted.set()
        return lock.acquire(**kwargs)

    first.admission_lock = SimpleNamespace(acquire=acquire, release=lock.release)
    lock.acquire()
    try:
        with ThreadPoolExecutor(max_workers=1) as worker:
            future = worker.submit(first.query, [])
            assert attempted.wait(5)
            stop.set()
            with pytest.raises(runtime.OperationalStop):
                future.result(timeout=2)
    finally:
        lock.release()
    first.client.responses.input_tokens.count.assert_not_called()


def test_unexpected_parser_failure_stops_peers_after_usage_settles(tmp_path, monkeypatch):
    (first, second), stop = paired(tmp_path)
    protocol = sys.modules["minisweagent.models.utils.actions_toolcall_response"]
    monkeypatch.setattr(protocol, "parse_toolcall_actions_response",
                        Mock(side_effect=ValueError("unexpected parser failure")))
    with pytest.raises(ValueError, match="unexpected parser failure"):
        first.query([])
    assert stop.is_set() and first.ledger.spent_nanos == 3_205_000
    assert first.journal.events()[-1]["event_type"] == "external_usage_settled"
    with pytest.raises(runtime.OperationalStop):
        second.query([])
    second.client.responses.input_tokens.count.assert_not_called()

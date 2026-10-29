"""Provider-free spawned workers: overlap, stop admission and retain settlements."""

import faulthandler
import multiprocessing
import os
import signal
import time
from pathlib import Path

import pytest

from diagnostics import mini_swe_parallel as batch
from patchloop.dev.state import DevJournal
from patchloop.errors import ContractError


def rows(root, count=3, **extra):
    return [
        {"index": index, "state_root": str(root / str(index)), "row_cap_usd": "1.50", **extra}
        for index in range(count)
    ]


def wait_for(path):
    deadline = time.monotonic() + 10
    while not path.exists() and time.monotonic() < deadline:
        time.sleep(0.01)
    assert path.exists(), "spawned peer did not enter"


def successful(row):
    root = Path(row["state_root"])
    root.mkdir()
    (root / "entered").touch()
    if row["index"] < 4:
        for index in range(4):
            wait_for(root.parent / str(index) / "entered")
    return {
        "terminal": "CallLimit", "stop_panel": False,
        "cost_nanos": 1_500_000_000, "billing_known": True,
    }


def inflight_peer(row):
    stop, admission = batch.coordination()
    root = Path(row["state_root"])
    root.mkdir()
    (root / "entered").touch()
    if row["index"] == 0:
        wait_for(root.parent / "1/admitted")
        if row["mode"] == "exception":
            raise RuntimeError("mock worker failure")
        uncertain = row["mode"] == "uncertainty"
        if uncertain:
            batch.stop_workers()
        return {"cost_nanos": 11, "billing_known": not uncertain, "stop_panel": uncertain}
    with admission:
        assert not stop.is_set()
        (root / "admitted").touch()
    assert stop.wait(10), "peer did not stop new work"
    # A previously admitted request settles, but the next admission is blocked.
    (root / "settled").touch()
    with admission:
        assert stop.is_set()
    return {"cost_nanos": 17, "billing_known": True, "stop_panel": True,
            "new_call_prevented": True}


def test_four_workers_overlap_and_twenty_fixed_caps_close_once(tmp_path):
    journal = DevJournal(tmp_path / "batch", "run_dev_mini")
    result = batch.run_parallel_rows(
        rows(tmp_path, count=20), workers=4, total_cap="30", journal=journal,
        execute=successful,
    )
    assert result["started"] == 20 and result["not_started"] == 0
    assert not result["stopped"] and result["allocation"] == "CLOSED"
    assert result["reserved_nanos"] == 30_000_000_000
    assert [row["index"] for row in result["rows"]] == list(range(20))
    assert sum(row["cost_nanos"] for row in result["rows"]) == 30_000_000_000
    events = journal.events()
    assert sum(event["event_type"] == "row_started" for event in events) == 20
    assert events[0]["payload"]["transfer"] is False


@pytest.mark.parametrize("mode", ["uncertainty", "exception", "callback"])
def test_stop_drains_inflight_peer_without_new_row_or_call(tmp_path, mode):
    def after_row(row, result):
        if row["index"] == 0 and mode == "callback":
            raise ValueError("mock assessment failure")

    result = batch.run_parallel_rows(
        rows(tmp_path, mode=mode), workers=2, total_cap="4.50",
        journal=DevJournal(tmp_path / "batch", "run_dev_mini"),
        execute=inflight_peer, after_row=after_row,
    )
    assert result["stopped"] and result["started"] == 2 and result["not_started"] == 1
    assert not (tmp_path / "2").exists()
    first, peer = result["rows"]
    assert peer["billing_known"] and peer["cost_nanos"] == 17
    assert peer["new_call_prevented"] and (tmp_path / "1/settled").exists()
    if mode == "exception":
        assert first["cost_nanos"] is None and not first["billing_known"]
    elif mode == "callback":
        assert first["cost_nanos"] == 11 and first["assessment_error"] == "ValueError"
    else:
        assert first["cost_nanos"] == 11 and not first["billing_known"]


@pytest.mark.parametrize("problem", ["over_cap", "workers", "nested", "existing", "duplicate"])
def test_invalid_allocation_or_shared_roots_rejected_before_launch(tmp_path, problem):
    jobs = rows(tmp_path)
    workers, total_cap = 2, "4.50"
    if problem == "over_cap":
        total_cap = "4"
    elif problem == "workers":
        workers = 5
    elif problem == "nested":
        jobs[1]["state_root"] = str(tmp_path / "0/child")
    elif problem == "existing":
        (tmp_path / "0").mkdir()
    else:
        jobs[1]["index"] = jobs[0]["index"]
    with pytest.raises(ContractError):
        batch.run_parallel_rows(
            jobs, workers=workers, total_cap=total_cap, journal=None, execute=successful,
        )


def test_worker_observes_prior_stop_before_executor_setup(monkeypatch):
    ctx = multiprocessing.get_context("spawn")
    stop = ctx.Event()
    stop.set()
    monkeypatch.setattr(batch, "_STOP", stop)
    monkeypatch.setattr(batch, "_ADMISSION", ctx.Lock())

    def forbidden(_):
        raise AssertionError("stopped worker must not set up an environment")

    result = batch._execute_row(forbidden, {"index": 9})
    assert result["terminal"] == "BatchStopped"
    assert result["cost_nanos"] == 0 and result["billing_known"]


@pytest.mark.parametrize("fields", [
    {"cost_nanos": None}, {"cost_nanos": -1}, {"cost_nanos": True},
    {"cost_nanos": 1_500_000_001}, {"counting_known": False},
])
def test_invalid_or_unsettled_accounting_stops_workers(monkeypatch, fields):
    ctx = multiprocessing.get_context("spawn")
    stop = ctx.Event()
    monkeypatch.setattr(batch, "_STOP", stop)
    monkeypatch.setattr(batch, "_ADMISSION", ctx.Lock())
    result = batch._execute_row(
        lambda _: {"cost_nanos": 17, "billing_known": True, "stop_panel": False, **fields},
        {"index": 3, "row_cap_usd": "1.50"},
    )
    assert stop.is_set() and result["stop_panel"]
    assert all(result[key] == value for key, value in fields.items())


def abandon_admission_lock(row):
    _, admission = batch.coordination()
    root = Path(row["state_root"])
    root.mkdir()
    (root / "pid").write_text(str(os.getpid()))
    (root / "entered").touch()
    if row["index"] == 0:
        wait_for(root.parent / "1/entered")
        admission.acquire()
        (root / "locked").touch()
        # Force actual process death. Windows os._exit() can wait on native
        # thread/loader teardown, which does not simulate a dead lock owner.
        os.kill(os.getpid(), signal.SIGTERM)
    # Model network waits do not use Event.wait(); a killed Condition waiter can
    # itself orphan Event.set(), which would test a different synchronization API.
    time.sleep(10)
    return {"cost_nanos": 0, "billing_known": True, "stop_panel": True}


def run_crashing_batch(root, output):
    with (root / "coordinator-stacks.txt").open("w") as trace:
        faulthandler.dump_traceback_later(8, repeat=True, file=trace)
        try:
            result = batch.run_parallel_rows(
                rows(root), workers=2, total_cap="4.50",
                journal=DevJournal(root / "batch", "run_dev_mini"), execute=abandon_admission_lock,
            )
            output.put(result)
        finally:
            faulthandler.cancel_dump_traceback_later()


def test_worker_death_holding_admission_does_not_hang_parent(tmp_path):
    # Bound the regression itself: no provider work exists in these processes.
    ctx = multiprocessing.get_context("spawn")
    output = ctx.Queue()
    process = ctx.Process(target=run_crashing_batch, args=(tmp_path, output))
    process.start()
    try:
        process.join(15)
        assert not process.is_alive(), "coordinator waited for an abandoned admission lock"
        assert process.exitcode == 0
        result = output.get(timeout=2)
        assert result["stopped"] and result["started"] == 2 and result["not_started"] == 1
        assert not (tmp_path / "2").exists()
        crashed = next(row for row in result["rows"] if row["index"] == 0)
        assert crashed["error_type"] == "BrokenProcessPool"
        assert crashed["cost_nanos"] is None and not crashed["billing_known"]
        for row in result["rows"]:
            if row.get("error_type") == "BrokenProcessPool":
                assert row["cost_nanos"] is None and not row["billing_known"]
            else:
                # The healthy peer can settle before process death is observed.
                assert row["cost_nanos"] == 0 and row["billing_known"]
    finally:
        if process.is_alive():
            process.terminate()
            process.join(5)
        output.close()

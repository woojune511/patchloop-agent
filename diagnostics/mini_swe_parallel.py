"""Spawn independent mini-SWE rows with reserved caps and one admission stop.

The caller's row executor passes ``coordination()`` to its counted model. A row
cap is never transferred, and a stop drains admitted operations without retries.
Only the parent writes the batch journal or invokes ``after_row(row, result)``.
"""

from __future__ import annotations

import multiprocessing
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from decimal import Decimal
from pathlib import Path

from diagnostics.positive_verification_panel import require
from patchloop.dev.cost import usd_to_nanos

_STOP = None
_ADMISSION = None


def coordination():
    """Return the parent-created event/lock inside a spawned row worker."""
    require(_STOP is not None and _ADMISSION is not None, "worker is not initialized")
    return _STOP, _ADMISSION


def initialize_worker(stop_event, admission_lock):
    global _STOP, _ADMISSION
    _STOP, _ADMISSION = stop_event, admission_lock


def stop_workers():
    # Never wait for admission here: a dead process may have abandoned that lock.
    # CountedModel owns bounded lock acquisition and checks this event at admission.
    stop, _ = coordination()
    stop.set()


def _requires_stop(result, row):
    cost = result.get("cost_nanos")
    return (
        result.get("stop_panel", False)
        or result.get("billing_known") is not True
        or result.get("counting_known", True) is not True
        or type(cost) is not int
        or not 0 <= cost <= usd_to_nanos(Decimal(str(row["row_cap_usd"])))
    )


def _execute_row(execute, row):
    stop, _ = coordination()
    if stop.is_set():
        return {
            "index": row["index"], "terminal": "BatchStopped", "stop_panel": True,
            "cost_nanos": 0, "billing_known": True, "counting_known": True,
        }
    try:
        result = execute(row)
        require(isinstance(result, dict), "row executor must return a result mapping")
        result["index"] = row["index"]
        if _requires_stop(result, row):
            result["stop_panel"] = True
            stop_workers()
        return result
    except BaseException as exc:
        stop_workers()
        # The executor owns its ledger. An unexpected failure cannot imply zero cost.
        return {
            "index": row["index"], "terminal": "OperationalStop", "stop_panel": True,
            "error_type": type(exc).__name__, "cost_nanos": None, "billing_known": False,
            "counting_known": False,
        }


def run_parallel_rows(rows, *, workers, total_cap, journal, execute, after_row=None):
    """Run fresh rows once; ``execute`` must be a spawn-pickleable callable.

    Rows supply ``index``, ``state_root`` and ``row_cap_usd`` plus caller payload.
    Results supply integer ``cost_nanos``, ``billing_known`` and ``stop_panel``.
    ``counting_known=False`` also stops the panel. Known row limits may continue.
    """
    rows = list(rows)
    require(type(workers) is int and 1 <= workers <= 4, "workers must be between one and four")
    require(bool(rows), "at least one row required")
    require(len({row["index"] for row in rows}) == len(rows), "distinct row indices required")
    roots = [Path(row["state_root"]).resolve() for row in rows]
    require(
        len(set(roots)) == len(roots)
        and all(not a.is_relative_to(b) for a in roots for b in roots if a != b),
        "independent state roots required",
    )
    require(all(not root.exists() for root in roots), "fresh state roots required; no resume")
    caps = [usd_to_nanos(Decimal(str(row["row_cap_usd"]))) for row in rows]
    require(all(cap > 0 for cap in caps), "positive row allocations required")
    total_nanos = usd_to_nanos(Decimal(str(total_cap)))
    require(total_nanos > 0, "positive invocation cap required")
    reserved = sum(caps)
    require(reserved <= total_nanos, "sum of reserved row caps exceeds batch cap")
    ctx = multiprocessing.get_context("spawn")
    stop, admission = ctx.Event(), ctx.Lock()
    completed, pending, cursor = {}, {}, 0
    journal.append("parallel_allocation", {
        "reserved_nanos": reserved, "workers": workers, "transfer": False,
        "row_caps": [{"index": row["index"], "cap_nanos": cap}
                     for row, cap in zip(rows, caps, strict=True)],
    })
    with ProcessPoolExecutor(
        max_workers=workers, mp_context=ctx,
        initializer=initialize_worker, initargs=(stop, admission),
    ) as pool:
        try:
            while pending or cursor < len(rows):
                while cursor < len(rows) and len(pending) < workers:
                    if stop.is_set():
                        break
                    row = rows[cursor]
                    journal.append("row_started", {"index": row["index"]})
                    pending[pool.submit(_execute_row, execute, row)] = cursor
                    cursor += 1
                if not pending:
                    break
                done, _ = wait(pending, return_when=FIRST_COMPLETED)
                finished = []
                # Observe all completed failures before scheduling another row.
                for future in done:
                    index = pending.pop(future)
                    row = rows[index]
                    try:
                        result = future.result()
                    except BaseException as exc:
                        result = {
                            "index": row["index"], "terminal": "OperationalStop",
                            "error_type": type(exc).__name__, "stop_panel": True,
                            "cost_nanos": None, "billing_known": False, "counting_known": False,
                        }
                    if _requires_stop(result, row):
                        stop.set()
                    finished.append((index, result))
                for index, result in finished:
                    row = rows[index]
                    completed[index] = result
                    journal.append("row_finished", result)
                    if after_row is not None:
                        try:
                            assessment = after_row(row, result)
                            if assessment is not None:
                                result["assessment"] = assessment
                                journal.append("row_assessed", {
                                    "index": row["index"], "assessment": assessment,
                                })
                            if _requires_stop(result, row):
                                stop.set()
                        except BaseException as exc:
                            stop.set()
                            result.update(stop_panel=True, assessment_error=type(exc).__name__)
                            journal.append("row_assessment_failed", {
                                "index": row["index"], "error_type": type(exc).__name__,
                            })
        except BaseException:
            stop.set()
            # Waiting for pool shutdown preserves already admitted billing operations.
            raise
    return {
        "rows": [completed[index] for index in sorted(completed)],
        "started": cursor, "not_started": len(rows) - cursor, "stopped": stop.is_set(),
        "allocation": "CLOSED", "reserved_nanos": reserved,
    }

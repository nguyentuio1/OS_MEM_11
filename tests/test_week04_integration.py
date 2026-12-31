"""Kiểm tra luồng mô phỏng và đối chiếu các mốc trong docs/metrics-oracle.md."""

import csv
from inspect import signature
from pathlib import Path

import pytest

from src.core import simulation
from src.core.allocator import Allocator
from src.core.simulation import compare_strategies, simulate
from src.gui.step_model import build_step_view

INPUT = Path(__file__).resolve().parents[1] / "input"
requires_strategies = pytest.mark.skipif(
    "strategy" not in signature(Allocator).parameters, reason="Chờ bộ cấp phát #44"
)


def sample():
    with (INPUT / "events_basic.csv").open(encoding="utf-8-sig", newline="") as f:
        return [
            dict(step=int(r["step"]), pid=r["pid"], op=r["op"],
                 size=int(r["size"]) if r["size"] else None)
            for r in csv.DictReader(f)
        ]


def check_sample(steps, worst=False):
    assert len(steps) == 10
    assert steps[4].outcome == ("OK", 45 if worst else 10, 8)
    totals = [90, 70, 55, 75, 67, 77, 65, 35, 50, 25]
    largest = [90, 70, 55, 55] + (
        [47, 47, 35, 30, 45, 20] if worst else [55, 55, 55, 25, 25, 15]
    )
    holes = [1, 1, 1, 2, 2, 2 if worst else 3, 2, 2, 2 if worst else 3, 2]
    for i, step in enumerate(steps):
        assert step.outcome[0] == "OK"
        assert step.metrics == pytest.approx({
            "free_total": totals[i],
            "largest_free": largest[i],
            "hole_count": holes[i],
            "external_frag": 1 - largest[i] / totals[i],
            "internal_frag": 0,
            "utilization": (100 - totals[i]) / 100,
            "alloc_fail_count": 0,
        })


def test_first_fit_sample_and_snapshots():
    events = sample()
    steps = simulate(events, 100, 2)
    check_sample(steps)
    assert events == sample()
    assert [(b.start, b.size) for b in steps[3].blocks if b.pid == "FREE"] == [
        (10, 20), (45, 55)
    ]
    steps[0].event["pid"] = "X"
    steps[0].blocks[0].pid = "X"
    assert events[0]["pid"] == steps[1].blocks[0].pid == "P1"


def test_failures_and_repeated_runs():
    events = [
        dict(step=1, op="ALLOC", pid="P1", size=19),
        dict(step=2, op="ALLOC", pid="P1", size=1),
        dict(step=3, op="FREE", pid="P2", size=None),
        dict(step=4, op="ALLOC", pid="P2", size=1),
        dict(step=5, op="ALLOC", pid="P3", size=1),
        dict(step=6, op="FREE", pid="P1", size=None),
    ]
    steps = simulate(events, 20, 2)
    assert steps == simulate(events, 20, 2)
    assert steps[0].metrics["internal_frag"] == 1
    assert [s.metrics["alloc_fail_count"] for s in steps] == [0, 0, 0, 1, 2, 2]
    errors = ["ERR_DUP_PID", "ERR_UNKNOWN_PID", "FAIL_NO_SPACE", "FAIL_NO_SPACE"]
    for step, error in zip(steps[1:5], errors):
        assert step.outcome == (error, None, None)
        assert step.blocks == steps[0].blocks
        view = build_step_view(step.event, step.outcome, step.blocks, step.metrics)
        assert view["trace_row"]["result"] == error
    assert steps[-1].outcome == ("OK", 0, 20)


def test_comparison_isolates_stream_and_counters(monkeypatch):
    # Một hố duy nhất cho kết quả giống nhau ở cả ba chiến lược.
    calls = []

    def single_hole_allocator(memory_size, min_split, strategy="first_fit"):
        calls.append(strategy)
        return Allocator(memory_size, min_split)

    monkeypatch.setattr(simulation, "Allocator", single_hole_allocator)
    events = sample()[:2]
    result = compare_strategies(iter(events), 10, 2)
    assert calls == ["first_fit", "best_fit", "worst_fit"]
    assert [row["strategy"] for row in result.summaries] == calls
    assert [row["alloc_fail_count"] for row in result.summaries] == [1, 1, 1]
    first = result.traces["first_fit"][-1]
    first.metrics.clear()
    first.blocks.clear()
    assert result.summaries[0]["free_total"] == 0
    assert result.traces["best_fit"][-1].blocks[0].pid == "P1"


@pytest.mark.parametrize("events", [
    [],
    [dict(step=2, op="ALLOC", pid="P1", size=5)],
    [dict(step=1, op="FREE", pid="P1", size=0)],
    [dict(step=1, op="INVALID", pid="P1", size=None)],
])
def test_invalid_events(events):
    with pytest.raises(ValueError):
        simulate(events, 100)


@requires_strategies
def test_all_strategies():
    result = compare_strategies(iter(sample()), 100, 2)
    assert result == compare_strategies(sample(), 100, 2)
    assert len(result.summaries) == len(result.traces) == 3
    for name, row in zip(("first_fit", "best_fit", "worst_fit"), result.summaries):
        steps = result.traces[name]
        check_sample(steps, worst=name == "worst_fit")
        assert row == {"strategy": name, **steps[-1].metrics}


@requires_strategies
def test_compare_view():
    model = pytest.importorskip("src.gui.compare_model", reason="Chờ bảng so sánh #46")
    result = compare_strategies(sample(), 100, 2)
    rows = model.build_compare_view(result.summaries)
    assert len(rows) == 3
    assert [row["external_frag"] for row in rows] == ["0.4000", "0.4000", "0.2000"]
    assert [row["utilization"] for row in rows] == ["0.7500"] * 3

"""Kiểm tra luồng từ CSV qua First-Fit và thống kê đến dữ liệu hiển thị."""

import csv
from pathlib import Path

from src.core.allocator import Allocator
from src.core.metrics import summarize, validate_blocks
from src.gui.step_model import build_step_view

INPUT = Path(__file__).resolve().parents[1] / "input"


def read_rows(name):
    with (INPUT / name).open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def highlighted(view):
    return [
        (part["start"], part["size"], part["pid"])
        for part in view["memory_map"]
        if part["is_highlighted"]
    ]


def test_first_fit_sample():
    config = {r["param"]: int(r["value"]) for r in read_rows("memory_config.csv")}
    allocator = Allocator(**config)
    rows = read_rows("events_basic.csv")
    assert [int(row["step"]) for row in rows] == list(range(1, 11))
    views = {}
    for row in rows:
        step = int(row["step"])
        op, pid = row["op"], row["pid"]
        size = int(row["size"]) if row["size"] else None
        if op == "ALLOC":
            outcome = allocator.allocate(pid, size)
        else:
            assert op == "FREE" and size is None
            outcome = allocator.free(pid)

        assert outcome[0] == "OK", (step, outcome)
        blocks = allocator.snapshot()
        validate_blocks(blocks, config["memory_size"])
        metrics = summarize(blocks)
        event = dict(step=step, op=op, pid=pid, size=size)
        view = build_step_view(event, outcome, blocks, metrics)
        views[step] = view
        trace = view["trace_row"]
        assert (trace["result"], trace["block_start"], trace["block_size"]) == outcome
        assert view["banner"] is None

    # Đọc lại sau bước cuối để phát hiện dữ liệu cũ bị ghi đè.
    assert [v["metrics"]["free_total"] for v in views.values()] == [
        90, 70, 55, 75, 67, 77, 65, 35, 50, 25
    ]
    assert highlighted(views[4]) == [(10, 20, "FREE")]
    assert views[4]["trace_row"]["size_display"] == "-"
    assert views[4]["block_table"][1]["status"] == "FREE"
    assert highlighted(views[5]) == [(10, 8, "P4")]
    assert views[5]["trace_row"]["block_start"] == 10
    assert highlighted(views[10]) == [(75, 25, "P7")]
    assert [(b["start"], b["size"]) for b in views[10]["memory_map"] if b["is_free"]] == [
        (0, 10), (30, 15)
    ]
    assert views[10]["metrics"] == {
        "free_total": 25, "largest_free": 15, "hole_count": 2, "internal_frag": 0
    }


def test_free_highlights_merged_hole():
    allocator = Allocator(60, 2)
    for pid, size in [("P1", 10), ("P2", 20), ("P3", 10), ("P4", 20)]:
        assert allocator.allocate(pid, size)[0] == "OK"
    allocator.free("P1")
    allocator.free("P3")
    before = allocator.snapshot()
    outcome = allocator.free("P2")
    blocks = allocator.snapshot()
    validate_blocks(blocks, 60)
    event = dict(step=7, op="FREE", pid="P2", size=None)
    view = build_step_view(event, outcome, blocks, summarize(blocks))
    assert outcome == ("OK", 0, 40)
    assert highlighted(view) == [(0, 40, "FREE")]
    assert view["metrics"]["largest_free"] == 40
    assert [(b.pid, b.size) for b in before] == [
        ("FREE", 10), ("P2", 20), ("FREE", 10), ("P4", 20)
    ]

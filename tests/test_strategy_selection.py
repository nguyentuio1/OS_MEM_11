"""Kiểm tra cách chọn hố và các quy tắc chung của ba chiến lược."""

import csv
from pathlib import Path

import pytest

from src.core.allocator import Allocator
from src.core.blocks import Block, FREE

STRATEGIES = ("first_fit", "best_fit", "worst_fit")


def with_holes(*sizes, strategy="first_fit"):
    """Tạo các hố theo thứ tự địa chỉ, ngăn cách bằng khối 2 KB."""
    allocator = Allocator(sum(sizes) + 2 * (len(sizes) - 1), 2, strategy)
    for i, size in enumerate(sizes):
        if i:
            allocator.allocate(f"P{i}", 2)
        allocator.allocate(f"H{i}", size)
    for i in range(len(sizes)):
        allocator.free(f"H{i}")
    return allocator


@pytest.mark.parametrize("strategy", ["first", "Best_Fit", "", None])
def test_invalid_strategy(strategy):
    with pytest.raises(ValueError, match="strategy"):
        Allocator(100, strategy=strategy)


def test_default_picks_first_even_when_next_is_exact():
    allocator = Allocator(32, 2)
    allocator.allocate("A", 20)
    allocator.allocate("B", 2)
    allocator.free("A")
    assert allocator.allocate("C", 10) == ("OK", 0, 10)


@pytest.mark.parametrize("strategy, start", [
    ("first_fit", 0), ("best_fit", 22), ("worst_fit", 34),
])
def test_three_different_choices(strategy, start):
    allocator = with_holes(20, 10, 30, strategy=strategy)
    assert allocator.allocate("X", 10) == ("OK", start, 10)


@pytest.mark.parametrize("strategy", STRATEGIES)
def test_skip_small_hole_and_break_ties_by_address(strategy):
    allocator = with_holes(5, 12, 12, strategy=strategy)
    assert allocator.allocate("X", 10) == ("OK", 7, 10)
    assert allocator.snapshot()[3] == Block(17, 2, FREE, 0)


@pytest.mark.parametrize("strategy", STRATEGIES)
def test_small_remainder_and_coalescing(strategy):
    allocator = with_holes(5, 11, strategy=strategy)
    assert allocator.allocate("X", 10) == ("OK", 7, 11)
    snapshot = allocator.snapshot()
    assert allocator.free("X") == ("OK", 7, 11)
    assert allocator.free("P1") == ("OK", 0, 18)
    assert snapshot[-1] == Block(7, 11, "X", 10)
    assert allocator.snapshot() == [Block(0, 18, FREE, 0)]


@pytest.mark.parametrize("strategy", STRATEGIES)
def test_no_contiguous_space_and_error_priority(strategy):
    allocator = with_holes(8, 9, strategy=strategy)
    before = allocator.snapshot()
    assert allocator.allocate("P1", 10) == ("ERR_DUP_PID", None, None)
    assert allocator.allocate("X", 10) == ("FAIL_NO_SPACE", None, None)
    assert allocator.free("X") == ("ERR_UNKNOWN_PID", None, None)
    assert allocator.snapshot() == before


@pytest.mark.parametrize("strategy, start", [
    ("first_fit", 10), ("best_fit", 10), ("worst_fit", 45),
])
def test_p4_in_basic_events(strategy, start):
    allocator = Allocator(100, min_split=2, strategy=strategy)
    path = Path(__file__).resolve().parents[1] / "input" / "events_basic.csv"
    outcomes = []
    with path.open(encoding="utf-8-sig", newline="") as file:
        for event in csv.DictReader(file):
            pid = event["pid"]
            if event["op"] == "ALLOC":
                result = allocator.allocate(pid, int(event["size"]))
            else:
                result = allocator.free(pid)
            outcomes.append(result)
    assert [result[0] for result in outcomes] == ["OK"] * 10
    assert outcomes[4] == ("OK", start, 8)

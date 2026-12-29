"""Core-only tests for First-Fit allocation and free-hole coalescing."""

from src.core.allocator import Allocator
from src.core.metrics import summarize, validate_blocks


def memory_map(allocator):
    return [
        (block.start, block.size, block.pid, block.requested_size)
        for block in allocator.snapshot()
    ]


def test_q3_01_first_fit_basic_scenario():
    allocator = Allocator(100, min_split=2)
    operations = [
        ("ALLOC", "P1", 10),
        ("ALLOC", "P2", 20),
        ("ALLOC", "P3", 15),
        ("FREE", "P2", None),
        ("ALLOC", "P4", 8),
        ("FREE", "P1", None),
        ("ALLOC", "P5", 12),
        ("ALLOC", "P6", 30),
        ("FREE", "P3", None),
        ("ALLOC", "P7", 25),
    ]

    outcomes = []
    for operation, pid, size in operations:
        outcome = (
            allocator.allocate(pid, size)
            if operation == "ALLOC"
            else allocator.free(pid)
        )
        outcomes.append(outcome[0])
        validate_blocks(allocator.snapshot(), 100)

    assert outcomes == ["OK"] * 10
    assert memory_map(allocator) == [
        (0, 10, "FREE", 0),
        (10, 8, "P4", 8),
        (18, 12, "P5", 12),
        (30, 15, "FREE", 0),
        (45, 30, "P6", 30),
        (75, 25, "P7", 25),
    ]


def test_q3_02_remainder_equal_to_min_split_creates_hole():
    allocator = Allocator(100, min_split=2)
    assert allocator.allocate("P1", 90)[0] == "OK"

    assert allocator.allocate("P2", 8) == ("OK", 90, 8)
    assert memory_map(allocator) == [
        (0, 90, "P1", 90),
        (90, 8, "P2", 8),
        (98, 2, "FREE", 0),
    ]
    assert summarize(allocator.snapshot()) == {
        "free_total": 2,
        "largest_free": 2,
        "hole_count": 1,
        "internal_frag": 0,
    }


def test_core_04_free_coalesces_both_sides_and_returns_full_hole():
    allocator = Allocator(60, min_split=2)
    for pid, size in [("P1", 10), ("P2", 20), ("P3", 10), ("P4", 20)]:
        assert allocator.allocate(pid, size)[0] == "OK"
    assert allocator.free("P1")[0] == "OK"
    assert allocator.free("P3")[0] == "OK"

    assert allocator.free("P2") == ("OK", 0, 40)
    assert memory_map(allocator) == [
        (0, 40, "FREE", 0),
        (40, 20, "P4", 20),
    ]


def test_core_05_duplicate_pid_error_does_not_change_map():
    allocator = Allocator(100, min_split=2)
    assert allocator.allocate("P1", 10)[0] == "OK"
    before = memory_map(allocator)

    assert allocator.allocate("P1", 5) == ("ERR_DUP_PID", None, None)
    assert memory_map(allocator) == before


def test_core_06_unknown_pid_error_does_not_change_map():
    allocator = Allocator(100, min_split=2)
    assert allocator.allocate("P1", 10)[0] == "OK"
    before = memory_map(allocator)

    assert allocator.free("P404") == ("ERR_UNKNOWN_PID", None, None)
    assert memory_map(allocator) == before


def test_core_07_no_space_error_does_not_change_map():
    allocator = Allocator(100, min_split=2)
    for pid, size in [("P1", 15), ("P2", 70), ("P3", 15)]:
        assert allocator.allocate(pid, size)[0] == "OK"
    assert allocator.free("P1")[0] == "OK"
    assert allocator.free("P3")[0] == "OK"
    before = memory_map(allocator)

    assert sum(block.size for block in allocator.snapshot() if block.pid == "FREE") == 30
    assert max(block.size for block in allocator.snapshot() if block.pid == "FREE") == 15
    assert allocator.allocate("P4", 20) == ("FAIL_NO_SPACE", None, None)
    assert memory_map(allocator) == before


def test_exact_fit_uses_the_whole_hole_without_a_remainder():
    allocator = Allocator(100, min_split=2)
    assert allocator.allocate("P1", 90)[0] == "OK"

    assert allocator.allocate("P2", 10) == ("OK", 90, 10)
    assert memory_map(allocator) == [
        (0, 90, "P1", 90),
        (90, 10, "P2", 10),
    ]


def test_one_kb_remainder_is_not_split_when_min_split_is_two():
    allocator = Allocator(100, min_split=2)
    assert allocator.allocate("P1", 91)[0] == "OK"

    assert allocator.allocate("P2", 8) == ("OK", 91, 9)
    assert memory_map(allocator) == [
        (0, 91, "P1", 91),
        (91, 9, "P2", 8),
    ]


def test_pid_can_be_reused_after_free():
    allocator = Allocator(100, min_split=2)
    assert allocator.allocate("P1", 10) == ("OK", 0, 10)
    assert allocator.free("P1") == ("OK", 0, 100)

    assert allocator.allocate("P1", 20) == ("OK", 0, 20)
    assert memory_map(allocator) == [
        (0, 20, "P1", 20),
        (20, 80, "FREE", 0),
    ]

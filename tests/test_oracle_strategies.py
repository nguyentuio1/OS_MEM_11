"""Check all three strategies against independent hand-calculated memory maps."""

import csv
from pathlib import Path

import pytest

from src.core.allocator import Allocator
from src.core.metrics import count_alloc_failures, summary_metrics

INPUT = Path(__file__).resolve().parents[1] / "input" / "events_basic.csv"

ORACLES = {
    "first_fit": [
        (("OK", 0, 10), [(0, 10, "P1"), (10, 90, "FREE")]),
        (("OK", 10, 20), [(0, 10, "P1"), (10, 20, "P2"), (30, 70, "FREE")]),
        (
            ("OK", 30, 15),
            [(0, 10, "P1"), (10, 20, "P2"), (30, 15, "P3"), (45, 55, "FREE")],
        ),
        (
            ("OK", 10, 20),
            [(0, 10, "P1"), (10, 20, "FREE"), (30, 15, "P3"), (45, 55, "FREE")],
        ),
        (
            ("OK", 10, 8),
            [
                (0, 10, "P1"),
                (10, 8, "P4"),
                (18, 12, "FREE"),
                (30, 15, "P3"),
                (45, 55, "FREE"),
            ],
        ),
        (
            ("OK", 0, 10),
            [
                (0, 10, "FREE"),
                (10, 8, "P4"),
                (18, 12, "FREE"),
                (30, 15, "P3"),
                (45, 55, "FREE"),
            ],
        ),
        (
            ("OK", 18, 12),
            [
                (0, 10, "FREE"),
                (10, 8, "P4"),
                (18, 12, "P5"),
                (30, 15, "P3"),
                (45, 55, "FREE"),
            ],
        ),
        (
            ("OK", 45, 30),
            [
                (0, 10, "FREE"),
                (10, 8, "P4"),
                (18, 12, "P5"),
                (30, 15, "P3"),
                (45, 30, "P6"),
                (75, 25, "FREE"),
            ],
        ),
        (
            ("OK", 30, 15),
            [
                (0, 10, "FREE"),
                (10, 8, "P4"),
                (18, 12, "P5"),
                (30, 15, "FREE"),
                (45, 30, "P6"),
                (75, 25, "FREE"),
            ],
        ),
        (
            ("OK", 75, 25),
            [
                (0, 10, "FREE"),
                (10, 8, "P4"),
                (18, 12, "P5"),
                (30, 15, "FREE"),
                (45, 30, "P6"),
                (75, 25, "P7"),
            ],
        ),
    ],
    "best_fit": [
        (("OK", 0, 10), [(0, 10, "P1"), (10, 90, "FREE")]),
        (("OK", 10, 20), [(0, 10, "P1"), (10, 20, "P2"), (30, 70, "FREE")]),
        (
            ("OK", 30, 15),
            [(0, 10, "P1"), (10, 20, "P2"), (30, 15, "P3"), (45, 55, "FREE")],
        ),
        (
            ("OK", 10, 20),
            [(0, 10, "P1"), (10, 20, "FREE"), (30, 15, "P3"), (45, 55, "FREE")],
        ),
        (
            ("OK", 10, 8),
            [
                (0, 10, "P1"),
                (10, 8, "P4"),
                (18, 12, "FREE"),
                (30, 15, "P3"),
                (45, 55, "FREE"),
            ],
        ),
        (
            ("OK", 0, 10),
            [
                (0, 10, "FREE"),
                (10, 8, "P4"),
                (18, 12, "FREE"),
                (30, 15, "P3"),
                (45, 55, "FREE"),
            ],
        ),
        (
            ("OK", 18, 12),
            [
                (0, 10, "FREE"),
                (10, 8, "P4"),
                (18, 12, "P5"),
                (30, 15, "P3"),
                (45, 55, "FREE"),
            ],
        ),
        (
            ("OK", 45, 30),
            [
                (0, 10, "FREE"),
                (10, 8, "P4"),
                (18, 12, "P5"),
                (30, 15, "P3"),
                (45, 30, "P6"),
                (75, 25, "FREE"),
            ],
        ),
        (
            ("OK", 30, 15),
            [
                (0, 10, "FREE"),
                (10, 8, "P4"),
                (18, 12, "P5"),
                (30, 15, "FREE"),
                (45, 30, "P6"),
                (75, 25, "FREE"),
            ],
        ),
        (
            ("OK", 75, 25),
            [
                (0, 10, "FREE"),
                (10, 8, "P4"),
                (18, 12, "P5"),
                (30, 15, "FREE"),
                (45, 30, "P6"),
                (75, 25, "P7"),
            ],
        ),
    ],
    "worst_fit": [
        (("OK", 0, 10), [(0, 10, "P1"), (10, 90, "FREE")]),
        (("OK", 10, 20), [(0, 10, "P1"), (10, 20, "P2"), (30, 70, "FREE")]),
        (
            ("OK", 30, 15),
            [(0, 10, "P1"), (10, 20, "P2"), (30, 15, "P3"), (45, 55, "FREE")],
        ),
        (
            ("OK", 10, 20),
            [(0, 10, "P1"), (10, 20, "FREE"), (30, 15, "P3"), (45, 55, "FREE")],
        ),
        (
            ("OK", 45, 8),
            [
                (0, 10, "P1"),
                (10, 20, "FREE"),
                (30, 15, "P3"),
                (45, 8, "P4"),
                (53, 47, "FREE"),
            ],
        ),
        (
            ("OK", 0, 30),
            [(0, 30, "FREE"), (30, 15, "P3"), (45, 8, "P4"), (53, 47, "FREE")],
        ),
        (
            ("OK", 53, 12),
            [
                (0, 30, "FREE"),
                (30, 15, "P3"),
                (45, 8, "P4"),
                (53, 12, "P5"),
                (65, 35, "FREE"),
            ],
        ),
        (
            ("OK", 65, 30),
            [
                (0, 30, "FREE"),
                (30, 15, "P3"),
                (45, 8, "P4"),
                (53, 12, "P5"),
                (65, 30, "P6"),
                (95, 5, "FREE"),
            ],
        ),
        (
            ("OK", 0, 45),
            [
                (0, 45, "FREE"),
                (45, 8, "P4"),
                (53, 12, "P5"),
                (65, 30, "P6"),
                (95, 5, "FREE"),
            ],
        ),
        (
            ("OK", 0, 25),
            [
                (0, 25, "P7"),
                (25, 20, "FREE"),
                (45, 8, "P4"),
                (53, 12, "P5"),
                (65, 30, "P6"),
                (95, 5, "FREE"),
            ],
        ),
    ],
}


@pytest.mark.parametrize("strategy", ("first_fit", "best_fit", "worst_fit"))
def test_events_basic_matches_strategy_oracle_after_every_event(strategy):
    with INPUT.open(encoding="utf-8-sig", newline="") as file:
        events = list(csv.DictReader(file))

    expected = ORACLES[strategy]
    assert len(events) == len(expected) == 10
    assert [int(event["step"]) for event in events] == list(range(1, 11))

    allocator = Allocator(100, min_split=2, strategy=strategy)
    outcomes = []
    for event, (expected_outcome, expected_map) in zip(events, expected):
        size = int(event["size"]) if event["size"] else None
        outcome = (
            allocator.allocate(event["pid"], size)
            if event["op"] == "ALLOC"
            else allocator.free(event["pid"])
        )
        actual_map = [
            (block.start, block.size, block.pid) for block in allocator.snapshot()
        ]

        assert outcome == expected_outcome, f"{strategy}, step {event['step']}"
        assert actual_map == expected_map, f"{strategy}, step {event['step']}"
        outcomes.append(outcome[0])

    final_metrics = summary_metrics(
        allocator.snapshot(), 100, count_alloc_failures(outcomes)
    )
    expected_metrics = {
        "first_fit": (25, 15, 2, 0, 0.4, 0.75, 0),
        "best_fit": (25, 15, 2, 0, 0.4, 0.75, 0),
        "worst_fit": (25, 20, 2, 0, 1 - (20 / 25), 0.75, 0),
    }[strategy]
    assert final_metrics == dict(
        zip(
            (
                "free_total",
                "largest_free",
                "hole_count",
                "internal_frag",
                "external_frag",
                "utilization",
                "alloc_fail_count",
            ),
            expected_metrics,
        )
    )


@pytest.mark.parametrize("strategy", ("best_fit", "worst_fit"))
def test_q3_03_equal_sized_holes_choose_lowest_address(strategy):
    allocator = Allocator(80, min_split=2, strategy=strategy)
    operations = [
        ("ALLOC", "P1", 20),
        ("ALLOC", "P2", 10),
        ("ALLOC", "P3", 20),
        ("ALLOC", "P4", 10),
        ("ALLOC", "P5", 20),
        ("FREE", "P1", None),
        ("FREE", "P3", None),
        ("ALLOC", "P6", 15),
    ]

    results = []
    for operation, pid, size in operations:
        outcome = (
            allocator.allocate(pid, size)
            if operation == "ALLOC"
            else allocator.free(pid)
        )
        results.append(outcome[0])

    assert results == ["OK"] * 8
    assert outcome == ("OK", 0, 15)
    assert [
        (block.start, block.size, block.pid) for block in allocator.snapshot()
    ] == [
        (0, 15, "P6"),
        (15, 5, "FREE"),
        (20, 10, "P2"),
        (30, 20, "FREE"),
        (50, 10, "P4"),
        (60, 20, "P5"),
    ]
    assert summary_metrics(
        allocator.snapshot(), 80, count_alloc_failures(results)
    ) == {
        "free_total": 25,
        "largest_free": 20,
        "hole_count": 2,
        "internal_frag": 0,
        "external_frag": 1 - (20 / 25),
        "utilization": 0.6875,
        "alloc_fail_count": 0,
    }

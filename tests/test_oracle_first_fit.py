"""Check each basic CSV event against the independent First-Fit hand oracle."""

import csv
from pathlib import Path

from src.core.allocator import Allocator

INPUT = Path(__file__).resolve().parents[1] / "input" / "events_basic.csv"


def test_events_basic_matches_first_fit_oracle_after_every_event():
    with INPUT.open(encoding="utf-8-sig", newline="") as file:
        events = list(csv.DictReader(file))

    expected = [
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
    ]
    assert len(events) == len(expected) == 10
    assert [int(event["step"]) for event in events] == list(range(1, 11))

    allocator = Allocator(100, min_split=2)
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

        assert outcome == expected_outcome, f"step {event['step']}"
        assert actual_map == expected_map, f"step {event['step']}"

"""Kiểm thử cho module src/core/metrics.py."""

from dataclasses import dataclass

import pytest

from src.core.metrics import FREE, summarize, validate_blocks

try:
    from src.core.blocks import Block
except ImportError:

    @dataclass
    class Block:
        """Cấu trúc khối nhớ tương thích với #33 khi chạy độc lập."""

        start: int
        size: int
        pid: str
        requested_size: int


def test_empty_memory():
    blocks = [Block(0, 100, FREE, 0)]
    validate_blocks(blocks, 100)
    assert summarize(blocks) == {
        "free_total": 100,
        "largest_free": 100,
        "hole_count": 1,
        "internal_frag": 0,
    }


def test_full_memory():
    blocks = [Block(0, 100, "P1", 100)]
    validate_blocks(blocks, 100)
    assert summarize(blocks) == {
        "free_total": 0,
        "largest_free": 0,
        "hole_count": 0,
        "internal_frag": 0,
    }


def test_min_split_allocate_and_free():
    # Hố 20 KB cấp cho yêu cầu 19 KB (min_split=2) -> cấp trọn 20 KB, internal_frag = 1
    allocated = [
        Block(0, 80, "P1", 80),
        Block(80, 20, "P2", 19),
    ]
    snapshot_before = list(allocated)
    validate_blocks(allocated, 100)
    assert summarize(allocated) == {
        "free_total": 0,
        "largest_free": 0,
        "hole_count": 0,
        "internal_frag": 1,
    }
    assert allocated == snapshot_before

    # Giải phóng P2 -> trả đủ 20 KB về FREE, internal_frag về 0
    freed = [
        Block(0, 80, "P1", 80),
        Block(80, 20, FREE, 0),
    ]
    validate_blocks(freed, 100)
    assert summarize(freed) == {
        "free_total": 20,
        "largest_free": 20,
        "hole_count": 1,
        "internal_frag": 0,
    }


@pytest.mark.parametrize(
    "blocks, memory_size",
    [
        ([Block(0, 100, FREE, 0)], 0),
        ([], 100),
        ([Block(0, 0, FREE, 0), Block(0, 100, "P1", 100)], 100),
        ([Block(0, -10, "P1", 10)], 100),
        ([Block(5, 95, FREE, 0)], 100),
        ([Block(0, 40, "P1", 40), Block(50, 50, FREE, 0)], 100),
        ([Block(0, 60, "P1", 60), Block(50, 50, FREE, 0)], 100),
        ([Block(0, 90, FREE, 0)], 100),
        ([Block(0, 40, FREE, 0), Block(40, 60, FREE, 0)], 100),
        ([Block(0, 50, "P1", 50), Block(50, 50, "P1", 50)], 100),
        ([Block(0, 100, "", 100)], 100),
        ([Block(0, 100, "P1", 0)], 100),
        ([Block(0, 100, "P1", 101)], 100),
        ([Block(0, 100, FREE, 5)], 100),
    ],
)
def test_validate_blocks_invalid_maps(blocks, memory_size):
    with pytest.raises(ValueError):
        validate_blocks(blocks, memory_size)


def test_first_fit_oracle_step_4_and_step_10():
    # Bước 4 của events_basic.csv (First-Fit): FREE P2
    step_4 = [
        Block(0, 10, "P1", 10),
        Block(10, 20, FREE, 0),
        Block(30, 15, "P3", 15),
        Block(45, 55, FREE, 0),
    ]
    validate_blocks(step_4, 100)
    assert summarize(step_4) == {
        "free_total": 75,
        "largest_free": 55,
        "hole_count": 2,
        "internal_frag": 0,
    }

    # Bước 10 của events_basic.csv (First-Fit): ALLOC P7 25
    step_10 = [
        Block(0, 10, FREE, 0),
        Block(10, 8, "P4", 8),
        Block(18, 12, "P5", 12),
        Block(30, 15, FREE, 0),
        Block(45, 30, "P6", 30),
        Block(75, 25, "P7", 25),
    ]
    validate_blocks(step_10, 100)
    assert summarize(step_10) == {
        "free_total": 25,
        "largest_free": 15,
        "hole_count": 2,
        "internal_frag": 0,
    }

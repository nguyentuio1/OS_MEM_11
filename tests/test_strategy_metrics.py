"""Kiểm thử phân mảnh ngoại, tỷ lệ sử dụng, đếm thất bại và đối chiếu oracle cuối (#45)."""

import pytest

from src.core.blocks import Block, FREE
from src.core.metrics import count_alloc_failures, summarize, summary_metrics


def test_summarize_keeps_four_fields():
    blocks = [Block(0, 25, "P1", 25), Block(25, 75, FREE, 0)]
    assert summarize(blocks) == {
        "free_total": 75,
        "largest_free": 75,
        "hole_count": 1,
        "internal_frag": 0,
    }


def test_count_alloc_failures_ignores_pid_errors():
    results = [
        "OK",
        "ERR_DUP_PID",
        "FAIL_NO_SPACE",
        "ERR_UNKNOWN_PID",
        "OK",
        "FAIL_NO_SPACE",
    ]
    assert count_alloc_failures(results) == 2
    assert count_alloc_failures(["OK", "ERR_DUP_PID", "ERR_UNKNOWN_PID"]) == 0
    assert count_alloc_failures([]) == 0


def test_summary_metrics_empty_and_full_memory():
    empty_blocks = [Block(0, 100, FREE, 0)]
    assert summary_metrics(empty_blocks, 100, 0) == {
        "free_total": 100,
        "largest_free": 100,
        "hole_count": 1,
        "internal_frag": 0,
        "external_frag": 0.0,
        "utilization": 0.0,
        "alloc_fail_count": 0,
    }

    full_blocks = [Block(0, 100, "P1", 100)]
    assert summary_metrics(full_blocks, 100, 2) == {
        "free_total": 0,
        "largest_free": 0,
        "hole_count": 0,
        "internal_frag": 0,
        "external_frag": 0.0,
        "utilization": 1.0,
        "alloc_fail_count": 2,
    }


def test_summary_metrics_utilization_includes_internal_fragmentation():
    # Yêu cầu 19 KB được cấp trọn hố 20 KB -> used = 20 KB (gồm 1 KB phân mảnh nội)
    blocks = [
        Block(0, 20, "P1", 19),
        Block(20, 80, FREE, 0),
    ]
    result = summary_metrics(blocks, 100, 0)
    assert result["internal_frag"] == 1
    assert result["utilization"] == pytest.approx(0.2)
    assert result["external_frag"] == 0.0


def test_summary_metrics_preserves_unrounded_floats():
    # Bước 5 Worst-Fit trong docs/metrics-oracle.md: largest_free = 47, free_total = 67
    blocks = [
        Block(0, 10, "P1", 10),
        Block(10, 20, FREE, 0),
        Block(30, 15, "P3", 15),
        Block(45, 8, "P4", 8),
        Block(53, 47, FREE, 0),
    ]
    result = summary_metrics(blocks, 100, 0)
    assert result["external_frag"] == 1.0 - (47 / 67)
    assert result["utilization"] == 33 / 100


@pytest.mark.parametrize("bad_fail_count", [-1, True, 1.5, "1"])
def test_summary_metrics_rejects_invalid_fail_count(bad_fail_count):
    blocks = [Block(0, 100, FREE, 0)]
    with pytest.raises(ValueError):
        summary_metrics(blocks, 100, bad_fail_count)


def test_oracle_final_state_all_three_strategies():
    # Trạng thái cuối (Bước 10) của First-Fit và Best-Fit trên events_basic.csv
    ff_bf_final = [
        Block(0, 10, FREE, 0),
        Block(10, 8, "P4", 8),
        Block(18, 12, "P5", 12),
        Block(30, 15, FREE, 0),
        Block(45, 30, "P6", 30),
        Block(75, 25, "P7", 25),
    ]
    ff_bf_metrics = summary_metrics(ff_bf_final, 100, count_alloc_failures(["OK"] * 10))
    assert ff_bf_metrics["free_total"] == 25
    assert ff_bf_metrics["largest_free"] == 15
    assert ff_bf_metrics["hole_count"] == 2
    assert ff_bf_metrics["internal_frag"] == 0
    assert ff_bf_metrics["external_frag"] == pytest.approx(0.4)
    assert ff_bf_metrics["utilization"] == pytest.approx(0.75)
    assert ff_bf_metrics["alloc_fail_count"] == 0

    # Trạng thái cuối (Bước 10) của Worst-Fit trên events_basic.csv
    wf_final = [
        Block(0, 25, "P7", 25),
        Block(25, 20, FREE, 0),
        Block(45, 8, "P4", 8),
        Block(53, 12, "P5", 12),
        Block(65, 30, "P6", 30),
        Block(95, 5, FREE, 0),
    ]
    wf_metrics = summary_metrics(wf_final, 100, count_alloc_failures(["OK"] * 10))
    assert wf_metrics["free_total"] == 25
    assert wf_metrics["largest_free"] == 20
    assert wf_metrics["hole_count"] == 2
    assert wf_metrics["internal_frag"] == 0
    assert wf_metrics["external_frag"] == pytest.approx(0.2)
    assert wf_metrics["utilization"] == pytest.approx(0.75)
    assert wf_metrics["alloc_fail_count"] == 0

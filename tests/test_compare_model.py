"""Kiểm thử cho src/gui/compare_model.py và nhật ký lỗi bước với dữ liệu lõi thật."""

import pytest

from src.core.allocator import Allocator
from src.core.metrics import summary_metrics
from src.gui.compare_model import build_compare_view
from src.gui.step_model import build_step_view


def _oracle_final_summaries() -> list[dict]:
    """Dữ liệu cuối bước 10 theo bảng 2.3 trong docs/metrics-oracle.md."""
    return [
        {
            "strategy": "worst_fit",
            "free_total": 25,
            "largest_free": 20,
            "external_frag": 1 - 20 / 25,
            "hole_count": 2,
            "internal_frag": 0,
            "utilization": 75 / 100,
            "alloc_fail_count": 0,
        },
        {
            "strategy": "first_fit",
            "free_total": 25,
            "largest_free": 15,
            "external_frag": 1 - 15 / 25,
            "hole_count": 2,
            "internal_frag": 0,
            "utilization": 75 / 100,
            "alloc_fail_count": 0,
        },
        {
            "strategy": "best_fit",
            "free_total": 25,
            "largest_free": 15,
            "external_frag": 1 - 15 / 25,
            "hole_count": 2,
            "internal_frag": 0,
            "utilization": 75 / 100,
            "alloc_fail_count": 0,
        },
    ]


def test_build_compare_view_orders_strategies_and_matches_oracle():
    """Sắp xếp đúng First-Fit, Best-Fit, Worst-Fit và khớp số liệu cuối docs/metrics-oracle.md."""
    shuffled = _oracle_final_summaries()
    rows = build_compare_view(shuffled)

    assert [row["strategy"] for row in rows] == ["first_fit", "best_fit", "worst_fit"]
    assert [row["strategy_label"] for row in rows] == ["First-Fit", "Best-Fit", "Worst-Fit"]

    first_fit, best_fit, worst_fit = rows

    assert first_fit["free_total"] == 25
    assert first_fit["largest_free"] == 15
    assert first_fit["external_frag"] == pytest.approx(0.4)
    assert first_fit["external_frag_display"] == "0.4000"
    assert first_fit["hole_count"] == 2
    assert first_fit["internal_frag"] == 0
    assert first_fit["utilization"] == pytest.approx(0.75)
    assert first_fit["utilization_display"] == "0.7500"
    assert first_fit["alloc_fail_count"] == 0

    assert best_fit["external_frag_display"] == "0.4000"
    assert best_fit["utilization_display"] == "0.7500"

    assert worst_fit["free_total"] == 25
    assert worst_fit["largest_free"] == 20
    assert worst_fit["external_frag"] == pytest.approx(0.2)
    assert worst_fit["external_frag_display"] == "0.2000"
    assert worst_fit["hole_count"] == 2
    assert worst_fit["internal_frag"] == 0
    assert worst_fit["utilization"] == pytest.approx(0.75)
    assert worst_fit["utilization_display"] == "0.7500"
    assert worst_fit["alloc_fail_count"] == 0


def test_build_compare_view_preserves_raw_floats_and_does_not_mutate_input():
    """Giữ nguyên số thực gốc (không làm tròn mất dữ liệu) và độc lập với dữ liệu đầu vào."""
    raw_ext = 1 / 3
    raw_util = 2 / 3
    summaries = [
        {
            "strategy": "First-Fit",
            "free_total": 30,
            "largest_free": 20,
            "external_frag": raw_ext,
            "hole_count": 2,
            "internal_frag": 1,
            "utilization": raw_util,
            "alloc_fail_count": 1,
        },
        {
            "strategy": "Best-Fit",
            "free_total": 30,
            "largest_free": 20,
            "external_frag": 0.3333,
            "hole_count": 2,
            "internal_frag": 0,
            "utilization": 0.7,
            "alloc_fail_count": 0,
        },
        {
            "strategy": "Worst-Fit",
            "free_total": 30,
            "largest_free": 15,
            "external_frag": 0.5,
            "hole_count": 2,
            "internal_frag": 0,
            "utilization": 0.7,
            "alloc_fail_count": 0,
        },
    ]

    rows = build_compare_view(summaries)

    assert rows[0]["external_frag"] == raw_ext
    assert rows[0]["external_frag_display"] == "0.3333"
    assert rows[0]["utilization"] == raw_util
    assert rows[0]["utilization_display"] == "0.6667"

    # Sửa dữ liệu đầu vào sau khi gọi hàm không làm đổi kết quả đã trả về
    summaries[0]["free_total"] = 999
    summaries[0]["external_frag"] = 0.99
    summaries.pop()

    assert rows[0]["free_total"] == 30
    assert rows[0]["external_frag"] == raw_ext
    assert len(rows) == 3


def test_build_compare_view_reports_missing_or_duplicate_strategy():
    """Báo lỗi rõ ràng khi thiếu hoặc trùng chiến lược."""
    missing_best = [item for item in _oracle_final_summaries() if item["strategy"] != "best_fit"]
    with pytest.raises(ValueError, match="Best-Fit"):
        build_compare_view(missing_best)

    duplicated_first = [
        _oracle_final_summaries()[1],
        _oracle_final_summaries()[1],
        _oracle_final_summaries()[0],
    ]
    with pytest.raises(ValueError, match="First-Fit"):
        build_compare_view(duplicated_first)


def test_build_step_view_with_real_core_error_outcomes():
    """Dùng build_step_view với kết quả thật từ Allocator cho CORE-07, CORE-05, CORE-06."""
    # Thiết lập bộ nhớ có 2 hố 15 KB bị ngăn bởi P1 (70 KB): [0..15 FREE][15..85 P1][85..100 FREE]
    alloc = Allocator(memory_size=100, min_split=2)
    assert alloc.allocate("P0", 15)[0] == "OK"
    assert alloc.allocate("P1", 70)[0] == "OK"
    assert alloc.free("P0")[0] == "OK"

    before_blocks = alloc.snapshot()
    expected_map_signature = [(b.start, b.size, b.pid) for b in before_blocks]

    # CORE-07: FAIL_NO_SPACE (tổng trống 30 KB nhưng mỗi hố chỉ 15 KB, xin 20 KB)
    outcome_07 = alloc.allocate("P2", 20)
    assert outcome_07 == ("FAIL_NO_SPACE", None, None)
    metrics_07 = summary_metrics(alloc.snapshot(), 100, alloc_fail_count=1)
    view_07 = build_step_view(
        {"step": 4, "op": "ALLOC", "pid": "P2", "size": 20},
        outcome_07,
        alloc.snapshot(),
        metrics_07,
    )

    # CORE-05: ERR_DUP_PID (xin trùng P1 đang giữ vùng)
    outcome_05 = alloc.allocate("P1", 10)
    assert outcome_05 == ("ERR_DUP_PID", None, None)
    metrics_05 = summary_metrics(alloc.snapshot(), 100, alloc_fail_count=1)
    view_05 = build_step_view(
        {"step": 5, "op": "ALLOC", "pid": "P1", "size": 10},
        outcome_05,
        alloc.snapshot(),
        metrics_05,
    )

    # CORE-06: ERR_UNKNOWN_PID (FREE tiến trình không tồn tại)
    outcome_06 = alloc.free("P99")
    assert outcome_06 == ("ERR_UNKNOWN_PID", None, None)
    metrics_06 = summary_metrics(alloc.snapshot(), 100, alloc_fail_count=1)
    view_06 = build_step_view(
        {"step": 6, "op": "FREE", "pid": "P99", "size": None},
        outcome_06,
        alloc.snapshot(),
        metrics_06,
    )

    for view, expected_code in (
        (view_07, "FAIL_NO_SPACE"),
        (view_05, "ERR_DUP_PID"),
        (view_06, "ERR_UNKNOWN_PID"),
    ):
        assert view["trace_row"]["result"] == expected_code
        assert view["trace_row"]["block_start"] is None
        assert view["trace_row"]["block_size"] is None
        assert view["trace_row"]["is_error"] is True
        assert view["banner"] is not None
        assert view["banner"]["code"] == expected_code
        assert all(not seg["is_highlighted"] for seg in view["memory_map"])
        assert [
            (seg["start"], seg["size"], seg["pid"]) for seg in view["memory_map"]
        ] == expected_map_signature

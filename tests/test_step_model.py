"""Kiểm thử cho src/gui/step_model.py (không cần mở cửa sổ GUI)."""

from dataclasses import dataclass

import pytest

from src.gui.step_model import build_step_view


@dataclass
class DummyBlock:
    start: int
    size: int
    pid: str
    requested_size: int = 0


def test_step_4_sample_from_wireframe_spec():
    """Kiểm tra trạng thái mẫu bước 4 (mục 5.2 của docs/gui-wireframe.md)."""
    event = {"step": 4, "op": "FREE", "pid": "P2", "size": None}
    outcome = ("OK", 10, 20)
    blocks = [
        DummyBlock(start=0, size=10, pid="P1", requested_size=10),
        DummyBlock(start=10, size=20, pid="FREE", requested_size=0),
        DummyBlock(start=30, size=15, pid="P3", requested_size=15),
        DummyBlock(start=45, size=55, pid="FREE", requested_size=0),
    ]
    metrics = {
        "free_total": 75,
        "largest_free": 55,
        "external_frag": 0.2667,
        "hole_count": 2,
        "internal_frag": 0,
        "utilization": 0.25,
        "alloc_fail_count": 0,
    }

    view = build_step_view(event, outcome, blocks, metrics)

    # Thứ tự khối: P1, hố 20 KB, P3, hố 55 KB
    assert [(seg["pid"], seg["size"]) for seg in view["memory_map"]] == [
        ("P1", 10),
        ("FREE", 20),
        ("P3", 15),
        ("FREE", 55),
    ]

    # Khối vừa giải phóng ở địa chỉ 10 KB được đánh dấu nổi bật
    highlighted = [seg for seg in view["memory_map"] if seg["is_highlighted"]]
    assert len(highlighted) == 1
    assert highlighted[0]["start"] == 10
    assert highlighted[0]["size"] == 20

    # Không gạch chéo hố trống (requested_size = 0 trên FREE không tạo internal_frag)
    for seg in view["memory_map"]:
        if seg["is_free"]:
            assert seg["internal_frag"] == 0
            assert seg["internal_frag_range"] is None

    assert view["block_table"] == [
        {"start": 0, "size": 10, "status": "ALLOC", "pid": "P1", "internal_frag": 0},
        {"start": 10, "size": 20, "status": "FREE", "pid": "-", "internal_frag": 0},
        {"start": 30, "size": 15, "status": "ALLOC", "pid": "P3", "internal_frag": 0},
        {"start": 45, "size": 55, "status": "FREE", "pid": "-", "internal_frag": 0},
    ]

    assert view["trace_row"] == {
        "step": 4,
        "op": "FREE",
        "pid": "P2",
        "size": None,
        "size_display": "-",
        "result": "OK",
        "block_start": 10,
        "block_size": 20,
        "is_error": False,
    }
    assert view["banner"] is None
    assert view["metrics"] == metrics


def test_internal_frag_20kb_for_19kb_and_step_independence():
    """Khối cấp 20 KB cho yêu cầu 19 KB chỉ đánh dấu 1 KB cuối khối; dữ liệu bước độc lập."""
    event = {"step": 1, "op": "ALLOC", "pid": "P1", "size": 19}
    outcome = ("OK", 0, 20)
    blocks = [
        DummyBlock(start=0, size=20, pid="P1", requested_size=19),
        DummyBlock(start=20, size=80, pid="FREE", requested_size=0),
    ]
    metrics = {
        "free_total": 80,
        "largest_free": 80,
        "external_frag": 0.0,
        "hole_count": 1,
        "internal_frag": 1,
        "utilization": 0.2,
        "alloc_fail_count": 0,
    }

    step1_view = build_step_view(event, outcome, blocks, metrics)

    p1_seg = step1_view["memory_map"][0]
    assert p1_seg["internal_frag"] == 1
    assert p1_seg["internal_frag_range"] == (19, 20)
    assert step1_view["block_table"][0]["internal_frag"] == 1

    # Thay đổi dữ liệu đầu vào ở bước tiếp theo không làm biến đổi kết quả bước 1
    blocks[0].pid = "FREE"
    blocks[0].requested_size = 0
    metrics["free_total"] = 100
    metrics["internal_frag"] = 0

    assert step1_view["memory_map"][0]["pid"] == "P1"
    assert step1_view["memory_map"][0]["internal_frag"] == 1
    assert step1_view["memory_map"][0]["internal_frag_range"] == (19, 20)
    assert step1_view["metrics"]["free_total"] == 80
    assert step1_view["metrics"]["internal_frag"] == 1


@pytest.mark.parametrize(
    ("error_code", "op", "pid", "size"),
    [
        ("FAIL_NO_SPACE", "ALLOC", "P6", 101),
        ("ERR_DUP_PID", "ALLOC", "P1", 10),
        ("ERR_UNKNOWN_PID", "FREE", "P99", None),
    ],
)
def test_error_outcomes_keep_trace_row_and_highlight_nothing(error_code, op, pid, size):
    """Với 3 mã lỗi trong đặc tả: vẫn có dòng nhật ký, không tô khối giả khi địa chỉ là None."""
    event = {"step": 8, "op": op, "pid": pid, "size": size}
    outcome = (error_code, None, None)
    blocks = [
        DummyBlock(start=0, size=10, pid="P1", requested_size=10),
        DummyBlock(start=10, size=90, pid="FREE", requested_size=0),
    ]
    metrics = {
        "free_total": 90,
        "largest_free": 90,
        "external_frag": 0.0,
        "hole_count": 1,
        "internal_frag": 0,
        "utilization": 0.1,
        "alloc_fail_count": 1 if error_code == "FAIL_NO_SPACE" else 0,
    }

    view = build_step_view(event, outcome, blocks, metrics)

    assert view["trace_row"]["step"] == 8
    assert view["trace_row"]["result"] == error_code
    assert view["trace_row"]["block_start"] is None
    assert view["trace_row"]["block_size"] is None
    assert view["trace_row"]["is_error"] is True

    assert view["banner"] is not None
    assert view["banner"]["code"] == error_code

    assert all(not seg["is_highlighted"] for seg in view["memory_map"])


def test_does_not_recompute_metrics():
    """Hàm giữ nguyên chỉ số truyền vào, không tự tính lại."""
    custom_metrics = {"free_total": 999, "custom_flag": True}
    view = build_step_view(
        {"step": 1, "op": "ALLOC", "pid": "P1", "size": 10},
        ("OK", 0, 10),
        [DummyBlock(start=0, size=10, pid="P1", requested_size=10)],
        custom_metrics,
    )

    assert view["metrics"] == {"free_total": 999, "custom_flag": True}

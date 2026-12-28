"""Chuẩn bị dữ liệu hiển thị từng bước cho giao diện GUI (không phụ thuộc Tkinter)."""

from __future__ import annotations

from typing import Any, Iterable, Mapping, Optional, Tuple

FREE = "FREE"
Outcome = Tuple[str, Optional[int], Optional[int]]


def _read_block_fields(block: Any) -> tuple[int, int, str, int]:
    """Đọc các trường của một khối nhớ từ object (dataclass) hoặc dict."""
    if isinstance(block, Mapping):
        start = int(block["start"])
        size = int(block["size"])
        pid = str(block["pid"])
        requested_size = int(block.get("requested_size", 0))
        return start, size, pid, requested_size

    start = int(block.start)
    size = int(block.size)
    pid = str(block.pid)
    requested_size = int(getattr(block, "requested_size", 0))
    return start, size, pid, requested_size


def build_step_view(
    event: Mapping[str, Any],
    outcome: Outcome,
    blocks: Iterable[Any],
    metrics: Mapping[str, Any],
) -> dict[str, Any]:
    """Chuyển đổi dữ liệu của một bước từ lõi thành cấu trúc hiển thị cho GUI.

    Hàm không tự chọn hố cấp phát và không tính lại chỉ số; chỉ chuẩn hóa
    và sao chép độc lập dữ liệu cho:
    - ``memory_map``: danh sách đoạn hiển thị trên bản đồ bộ nhớ (``tk.Canvas``)
    - ``block_table``: danh sách dòng cho bảng khối nhớ hiện tại (``ttk.Treeview``)
    - ``trace_row``: một dòng nhật ký sự kiện (``ttk.Treeview``)
    - ``metrics``: bản sao độc lập các chỉ số nhận từ lõi/metrics
    - ``banner``: thông tin cảnh báo khi ``outcome`` là mã lỗi, ngược lại ``None``
    """
    result_code, outcome_start, outcome_size = outcome
    is_error = result_code != "OK"

    ordered_blocks = sorted((_read_block_fields(b) for b in blocks), key=lambda item: item[0])

    memory_map: list[dict[str, Any]] = []
    block_table: list[dict[str, Any]] = []

    for start, size, pid, requested_size in ordered_blocks:
        is_free = pid == FREE
        effective_requested = 0 if is_free else requested_size
        internal_frag = 0 if is_free else max(0, size - effective_requested)
        internal_frag_range = (
            (start + effective_requested, start + size)
            if (not is_free and internal_frag > 0)
            else None
        )
        is_highlighted = (
            outcome_start is not None
            and outcome_size is not None
            and start == outcome_start
            and size == outcome_size
        )

        memory_map.append(
            {
                "start": start,
                "size": size,
                "end": start + size,
                "pid": pid,
                "is_free": is_free,
                "requested_size": effective_requested,
                "internal_frag": internal_frag,
                "internal_frag_range": internal_frag_range,
                "is_highlighted": is_highlighted,
            }
        )

        block_table.append(
            {
                "start": start,
                "size": size,
                "status": FREE if is_free else "ALLOC",
                "pid": "-" if is_free else pid,
                "internal_frag": internal_frag,
            }
        )

    raw_size = event.get("size")
    trace_row = {
        "step": int(event["step"]),
        "op": str(event["op"]),
        "pid": str(event["pid"]),
        "size": raw_size,
        "size_display": "-" if raw_size is None else str(raw_size),
        "result": result_code,
        "block_start": outcome_start,
        "block_size": outcome_size,
        "is_error": is_error,
    }

    banner = (
        {
            "level": "error",
            "code": result_code,
            "message": f"Step {trace_row['step']}: {trace_row['op']} {trace_row['pid']} -> {result_code}",
        }
        if is_error
        else None
    )

    return {
        "memory_map": memory_map,
        "block_table": block_table,
        "trace_row": trace_row,
        "metrics": dict(metrics),
        "banner": banner,
    }

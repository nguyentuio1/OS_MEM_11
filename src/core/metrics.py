"""Kiểm tra bất biến bản đồ bộ nhớ và tổng hợp chỉ số dung lượng theo từng bước."""

from collections.abc import Iterable, Sequence
from typing import Protocol

FREE = "FREE"
FAIL_NO_SPACE = "FAIL_NO_SPACE"


class MemoryBlock(Protocol):
    """Giao diện tối thiểu của một khối nhớ tương thích với Block."""

    start: int
    size: int
    pid: str
    requested_size: int


def validate_blocks(blocks: Sequence[MemoryBlock], memory_size: int) -> None:
    """Kiểm tra các bất biến của bản đồ bộ nhớ; ném ValueError nếu không hợp lệ."""
    if memory_size <= 0:
        raise ValueError(f"Kích thước bộ nhớ phải dương, nhận được: {memory_size}")
    if not blocks:
        raise ValueError("Danh sách khối nhớ không được rỗng")

    expected_start = 0
    seen_pids: set[str] = set()
    prev_was_free = False

    for index, block in enumerate(blocks):
        if block.size <= 0:
            raise ValueError(
                f"Khối #{index} ({block.pid}) có kích thước không dương: {block.size}"
            )
        if block.start < 0:
            raise ValueError(
                f"Khối #{index} ({block.pid}) có địa chỉ bắt đầu âm: {block.start}"
            )
        if block.start != expected_start:
            raise ValueError(
                f"Khối #{index} ({block.pid}) có địa chỉ không liên tục: "
                f"kỳ vọng start={expected_start}, nhận được start={block.start}"
            )
        if not isinstance(block.pid, str) or not block.pid.strip():
            raise ValueError(f"Khối #{index} có PID rỗng hoặc không hợp lệ")

        if block.pid == FREE:
            if prev_was_free:
                raise ValueError(
                    f"Phát hiện hai hố FREE đứng liền kề nhau tại khối #{index - 1} và #{index}"
                )
            if block.requested_size != 0:
                raise ValueError(
                    f"Khối FREE #{index} phải có requested_size=0, nhận được: {block.requested_size}"
                )
            prev_was_free = True
        else:
            if block.pid in seen_pids:
                raise ValueError(f"PID bị trùng lặp trong bản đồ bộ nhớ: {block.pid}")
            if block.requested_size <= 0 or block.requested_size > block.size:
                raise ValueError(
                    f"Khối #{index} ({block.pid}) có requested_size={block.requested_size} "
                    f"không hợp lệ với size={block.size}"
                )
            seen_pids.add(block.pid)
            prev_was_free = False

        expected_start += block.size

    if expected_start != memory_size:
        raise ValueError(
            f"Tổng kích thước các khối ({expected_start} KB) không khớp memory_size ({memory_size} KB)"
        )


def summarize(blocks: Sequence[MemoryBlock]) -> dict[str, int]:
    """Tính dung lượng trống, hố lớn nhất, số hố và phân mảnh nội từ danh sách khối."""
    free_total = 0
    largest_free = 0
    hole_count = 0
    internal_frag = 0

    for block in blocks:
        if block.pid == FREE:
            free_total += block.size
            if block.size > largest_free:
                largest_free = block.size
            hole_count += 1
        else:
            internal_frag += block.size - block.requested_size

    return {
        "free_total": free_total,
        "largest_free": largest_free,
        "hole_count": hole_count,
        "internal_frag": internal_frag,
    }


def summary_metrics(
    blocks: Sequence[MemoryBlock], memory_size: int, alloc_fail_count: int
) -> dict[str, int | float]:
    """Tính đủ 7 chỉ số đánh giá từ bản đồ bộ nhớ hợp lệ, giữ nguyên số thực gốc."""
    validate_blocks(blocks, memory_size)
    if type(alloc_fail_count) is not int or alloc_fail_count < 0:
        raise ValueError(
            f"alloc_fail_count phải là số nguyên không âm, nhận được: {alloc_fail_count}"
        )

    base = summarize(blocks)
    free_total = base["free_total"]
    largest_free = base["largest_free"]
    external_frag = 0.0 if free_total == 0 else 1.0 - (largest_free / free_total)
    used = sum(block.size for block in blocks if block.pid != FREE)
    utilization = used / memory_size

    return {
        **base,
        "external_frag": external_frag,
        "utilization": utilization,
        "alloc_fail_count": alloc_fail_count,
    }


def count_alloc_failures(results: Iterable[str]) -> int:
    """Đếm số lần cấp phát thất bại do hết vùng trống liên tục (FAIL_NO_SPACE)."""
    return sum(1 for result in results if result == FAIL_NO_SPACE)

"""Cấp phát bộ nhớ liên tục theo First-Fit, Best-Fit hoặc Worst-Fit. Đơn vị là KB."""

from __future__ import annotations

from dataclasses import replace
from typing import Optional, Tuple

from .blocks import Block, FREE

Outcome = Tuple[str, Optional[int], Optional[int]]


def _positive_int(value: int, name: str) -> None:
    if type(value) is not int or value <= 0:
        raise ValueError(f"{name} phải là số nguyên dương")


def _normalize_pid(pid: str) -> str:
    if not isinstance(pid, str) or pid.strip() in ("", FREE):
        raise ValueError("PID phải là chuỗi không rỗng và khác FREE")
    return pid.strip()


class Allocator:
    """Đầu vào sai định dạng gây ValueError. Lỗi nghiệp vụ trả (mã, None, None)."""

    def __init__(
        self, memory_size: int, min_split: int = 1, strategy: str = "first_fit"
    ):
        _positive_int(memory_size, "memory_size")
        _positive_int(min_split, "min_split")
        if strategy not in ("first_fit", "best_fit", "worst_fit"):
            raise ValueError("strategy phải là first_fit, best_fit hoặc worst_fit")
        self.strategy = strategy
        self.memory_size = memory_size
        self.min_split = min_split
        self._blocks = [Block(0, memory_size, FREE, 0)]

    def snapshot(self) -> list[Block]:
        """Sao chép từng khối theo thứ tự địa chỉ để lưu lại bước hiện tại."""
        return [replace(block) for block in self._blocks]

    def _select_hole(self, size: int) -> Optional[int]:
        """Trả chỉ số hố phù hợp, ưu tiên địa chỉ thấp khi bằng kích thước."""
        candidates = (
            i
            for i, block in enumerate(self._blocks)
            if block.pid == FREE and block.size >= size
        )
        if self.strategy == "first_fit":
            return next(candidates, None)

        # min và max giữ ứng viên đầu tiên khi các khóa bằng nhau.
        select = min if self.strategy == "best_fit" else max
        return select(candidates, key=lambda i: self._blocks[i].size, default=None)

    def allocate(self, pid: str, size: int) -> Outcome:
        """Trả mã kết quả, địa chỉ đầu và kích thước thực cấp."""
        pid = _normalize_pid(pid)
        _positive_int(size, "size")
        if any(block.pid == pid for block in self._blocks):
            return "ERR_DUP_PID", None, None

        i = self._select_hole(size)
        if i is None:
            return "FAIL_NO_SPACE", None, None

        hole = self._blocks[i]
        remainder = hole.size - size
        if remainder >= self.min_split:
            tail = Block(hole.start + size, remainder, FREE, 0)
            self._blocks.insert(i + 1, tail)
            hole.size = size

        hole.pid = pid
        hole.requested_size = size
        return "OK", hole.start, hole.size

    def free(self, pid: str) -> Outcome:
        """Trả mã kết quả, địa chỉ đầu và kích thước hố sau khi gộp."""
        pid = _normalize_pid(pid)
        blocks = self._blocks
        for i, block in enumerate(blocks):
            if block.pid != pid:
                continue

            # Hai hố kề nhau luôn được gộp ngay, nên mỗi phía có tối đa một hố.
            left = right = i
            if i > 0 and blocks[i - 1].pid == FREE:
                left -= 1
            if i + 1 < len(blocks) and blocks[i + 1].pid == FREE:
                right += 1

            start = blocks[left].start
            end = blocks[right].start + blocks[right].size
            blocks[left : right + 1] = [Block(start, end - start, FREE, 0)]
            return "OK", start, end - start

        return "ERR_UNKNOWN_PID", None, None

"""Cấp phát bộ nhớ liên tục theo First-Fit. Đơn vị là KB."""

from __future__ import annotations

from dataclasses import replace
from typing import Optional, Tuple

from .blocks import Block, FREE

Outcome = Tuple[str, Optional[int], Optional[int]]


def _positive_int(value: int, name: str) -> None:
    if type(value) is not int or value <= 0:
        raise ValueError(f"{name} phải là số nguyên dương")


class Allocator:
    def __init__(self, memory_size: int, min_split: int = 1):
        _positive_int(memory_size, "memory_size")
        _positive_int(min_split, "min_split")
        self.memory_size = memory_size
        self.min_split = min_split
        self._blocks = [Block(0, memory_size, FREE, 0)]

    def snapshot(self) -> list[Block]:
        """Sao chép từng khối theo thứ tự địa chỉ để lưu lại bước hiện tại."""
        return [replace(block) for block in self._blocks]

    def allocate(self, pid: str, size: int) -> Outcome:
        """Trả mã kết quả, địa chỉ đầu và kích thước thực cấp."""
        raise NotImplementedError

    def free(self, pid: str) -> Outcome:
        """Trả mã kết quả, địa chỉ đầu và kích thước hố sau khi gộp."""
        raise NotImplementedError

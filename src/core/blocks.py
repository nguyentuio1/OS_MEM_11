"""Mô hình khối nhớ dùng chung cho bộ cấp phát, chỉ số và giao diện."""

from dataclasses import dataclass

FREE = "FREE"


@dataclass
class Block:
    """Khối nhớ bắt đầu tại start, chiếm size KB kể cả phần dư."""

    start: int
    size: int
    pid: str
    requested_size: int

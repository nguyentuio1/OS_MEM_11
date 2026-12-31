"""Chạy mô phỏng trên các sự kiện đã chuẩn hóa, độc lập với CSV và giao diện."""

from collections.abc import Iterable
from dataclasses import dataclass

from .allocator import Allocator, Outcome
from .blocks import Block
from .metrics import count_alloc_failures, summary_metrics

STRATEGIES = ("first_fit", "best_fit", "worst_fit")


@dataclass
class Step:
    event: dict
    outcome: Outcome
    blocks: list[Block]
    metrics: dict[str, int | float]


@dataclass
class Comparison:
    traces: dict[str, list[Step]]
    summaries: list[dict]


def simulate(
    events: Iterable[dict], memory_size: int, min_split: int = 1,
    strategy: str = "first_fit",
) -> list[Step]:
    """Chạy một chiến lược từ bộ nhớ trống. FREE dùng size=None."""
    if strategy not in STRATEGIES:
        raise ValueError(f"Chiến lược không hợp lệ: {strategy}")
    if strategy == "first_fit":
        allocator = Allocator(memory_size, min_split)
    else:
        allocator = Allocator(memory_size, min_split, strategy=strategy)

    steps = []
    failures = 0
    for index, event in enumerate(events, 1):
        if type(event["step"]) is not int or event["step"] != index:
            raise ValueError(f"Số bước phải liên tiếp, cần bước {index}")
        op, pid, size = event["op"], event["pid"], event["size"]
        if op == "ALLOC":
            outcome = allocator.allocate(pid, size)
        elif op == "FREE" and size is None:
            outcome = allocator.free(pid)
        else:
            raise ValueError(f"Thao tác hoặc kích thước không hợp lệ ở bước {index}")

        # Chỉ đếm kết quả mới để không quét lại toàn bộ lịch sử.
        failures += count_alloc_failures((outcome[0],))
        blocks = allocator.snapshot()
        metrics = summary_metrics(blocks, memory_size, failures)
        steps.append(Step(dict(event), outcome, blocks, metrics))
    if not steps:
        raise ValueError("Cần ít nhất một sự kiện")
    return steps


def compare_strategies(
    events: Iterable[dict], memory_size: int, min_split: int = 1,
) -> Comparison:
    """Dùng cùng dữ liệu kể cả khi đầu vào chỉ đọc được một lần."""
    rows = tuple(dict(event) for event in events)
    traces = {}
    summaries = []
    for strategy in STRATEGIES:
        steps = simulate(rows, memory_size, min_split, strategy)
        traces[strategy] = steps
        summaries.append({"strategy": strategy, **steps[-1].metrics})
    return Comparison(traces, summaries)

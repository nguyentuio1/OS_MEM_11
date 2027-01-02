"""Chuẩn bị dữ liệu bảng so sánh ba chiến lược cho giao diện GUI (không phụ thuộc Tkinter)."""

from __future__ import annotations

from typing import Any, Iterable, Mapping

STRATEGY_ORDER: tuple[str, ...] = ("first_fit", "best_fit", "worst_fit")

STRATEGY_LABELS: dict[str, str] = {
    "first_fit": "First-Fit",
    "best_fit": "Best-Fit",
    "worst_fit": "Worst-Fit",
}

_STRATEGY_ALIASES: dict[str, str] = {
    "first_fit": "first_fit",
    "first-fit": "first_fit",
    "first fit": "first_fit",
    "best_fit": "best_fit",
    "best-fit": "best_fit",
    "best fit": "best_fit",
    "worst_fit": "worst_fit",
    "worst-fit": "worst_fit",
    "worst fit": "worst_fit",
}

REQUIRED_METRIC_FIELDS: tuple[str, ...] = (
    "free_total",
    "largest_free",
    "external_frag",
    "hole_count",
    "internal_frag",
    "utilization",
    "alloc_fail_count",
)


def _normalize_strategy(raw_strategy: Any) -> str:
    """Chuẩn hóa tên chiến lược về một trong ba khóa chuẩn."""
    if not isinstance(raw_strategy, str) or not raw_strategy.strip():
        raise ValueError("Thiếu tên chiến lược hợp lệ trong dữ liệu tổng hợp")

    key = raw_strategy.strip().lower()
    normalized = _STRATEGY_ALIASES.get(key)
    if normalized is None:
        raise ValueError(f"Chiến lược không hợp lệ: {raw_strategy!r}")
    return normalized


def build_compare_view(summaries: Iterable[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """Chuẩn hóa dữ liệu bảng so sánh ba chiến lược (First-Fit, Best-Fit, Worst-Fit).

    Hàm không tự tính lại chỉ số và không làm biến đổi dữ liệu đầu vào:
    - Sắp xếp cố định theo thứ tự ``First-Fit``, ``Best-Fit``, ``Worst-Fit``.
    - Giữ nguyên giá trị số gốc của cả 7 chỉ số và bổ sung chuỗi định dạng
      4 chữ số thập phân cho ``external_frag`` và ``utilization``.
    - Ném ``ValueError`` rõ ràng nếu thiếu chiến lược, trùng chiến lược hoặc thiếu cột chỉ số.
    """
    by_strategy: dict[str, Mapping[str, Any]] = {}

    for item in summaries:
        if not isinstance(item, Mapping):
            raise ValueError("Mỗi dòng tổng hợp phải là một ánh xạ (dict)")
        if "strategy" not in item:
            raise ValueError("Dòng tổng hợp thiếu trường 'strategy'")

        strategy_key = _normalize_strategy(item["strategy"])
        if strategy_key in by_strategy:
            label = STRATEGY_LABELS[strategy_key]
            raise ValueError(f"Bị trùng chiến lược trong dữ liệu so sánh: {label} ({strategy_key})")

        missing_fields = [field for field in REQUIRED_METRIC_FIELDS if field not in item]
        if missing_fields:
            missing_text = ", ".join(missing_fields)
            label = STRATEGY_LABELS[strategy_key]
            raise ValueError(f"Chiến lược {label} thiếu các chỉ số: {missing_text}")

        by_strategy[strategy_key] = item

    missing_strategies = [
        f"{STRATEGY_LABELS[key]} ({key})"
        for key in STRATEGY_ORDER
        if key not in by_strategy
    ]
    if missing_strategies:
        raise ValueError(f"Thiếu chiến lược trong dữ liệu so sánh: {', '.join(missing_strategies)}")

    rows: list[dict[str, Any]] = []
    for strategy_key in STRATEGY_ORDER:
        source = by_strategy[strategy_key]
        external_frag = float(source["external_frag"])
        utilization = float(source["utilization"])

        rows.append(
            {
                "strategy": strategy_key,
                "strategy_label": STRATEGY_LABELS[strategy_key],
                "free_total": int(source["free_total"]),
                "largest_free": int(source["largest_free"]),
                "external_frag": external_frag,
                "external_frag_display": f"{external_frag:.4f}",
                "hole_count": int(source["hole_count"]),
                "internal_frag": int(source["internal_frag"]),
                "utilization": utilization,
                "utilization_display": f"{utilization:.4f}",
                "alloc_fail_count": int(source["alloc_fail_count"]),
            }
        )

    return rows

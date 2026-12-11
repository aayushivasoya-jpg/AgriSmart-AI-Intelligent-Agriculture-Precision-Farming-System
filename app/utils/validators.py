from typing import Any


def validate_float_range(
    data: dict[str, Any],
    field: str,
    min_val: float,
    max_val: float,
    label: str | None = None,
) -> float:
    """Parse and validate a numeric field within [min_val, max_val]."""
    name = label or field
    if field not in data or data[field] is None or data[field] == "":
        raise ValueError(f"{name} is required.")
    try:
        val = float(data[field])
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be a valid number.") from exc
    if val < min_val or val > max_val:
        raise ValueError(f"{name} must be between {min_val} and {max_val}.")
    return val


def validate_required_str(data: dict[str, Any], field: str, label: str | None = None) -> str:
    name = label or field
    val = str(data.get(field, "")).strip()
    if not val:
        raise ValueError(f"{name} is required.")
    return val

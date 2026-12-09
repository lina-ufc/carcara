"""Shared pure-Python helpers for the dataviz modules (no Rhino imports)."""

from __future__ import annotations


def range_with_margin(data: list, margin_percent: float = 0):
    """Return (min_display, max_display, range_display) with optional margin."""
    if not data:
        return 0.0, 1.0, 1.0
    data_min = min(data)
    data_max = max(data)
    if data_min == data_max:
        data_min -= 0.5
        data_max += 0.5
    data_range = data_max - data_min
    margin_value = margin_percent * data_range / 100.0
    min_display = data_min - margin_value
    max_display = data_max
    range_display = max_display - min_display
    return min_display, max_display, range_display


def label_positions(min_val: float, max_val: float, num_labels: int) -> list:
    """Return evenly-spaced label values between min and max (num_labels total)."""
    if num_labels <= 0:
        return []
    if num_labels == 1:
        return [(min_val + max_val) / 2.0]
    step = (max_val - min_val) / float(num_labels - 1)
    return [min_val + i * step for i in range(num_labels)]


def format_number(value: float, decimals: int) -> str:
    fmt = "{{:.{}f}}".format(decimals)
    return fmt.format(value)


def interpolate_color(value: float, min_val: float, max_val: float,
                      color_list: list) -> tuple:
    """
    Interpolate across color_list (list of (r,g,b[,a]) tuples) for value.
    Returns (r, g, b, a) integers 0-255.
    Raises ValueError if color_list has < 2 entries.
    """
    if not color_list or len(color_list) < 2:
        raise ValueError("color_list must have at least 2 colors")
    if max_val == min_val:
        t = 0.5
    else:
        t = (value - min_val) / (max_val - min_val)
    t = max(0.0, min(1.0, t))
    num_segments = len(color_list) - 1
    segment = t * num_segments
    segment_index = int(segment)
    if segment_index >= num_segments:
        segment_index = num_segments - 1
        local_t = 1.0
    else:
        local_t = segment - segment_index
    c1 = color_list[segment_index]
    c2 = color_list[segment_index + 1]
    r = int(c1[0] + (c2[0] - c1[0]) * local_t)
    g = int(c1[1] + (c2[1] - c1[1]) * local_t)
    b = int(c1[2] + (c2[2] - c1[2]) * local_t)
    a = int(c1[3] + (c2[3] - c1[3]) * local_t) if len(c1) > 3 else 255
    return (r, g, b, a)

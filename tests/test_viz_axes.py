from crc_modules.viz._axes import (
    range_with_margin, label_positions, format_number, interpolate_color,
)


def test_range_with_margin():
    assert range_with_margin([0, 10], 10) == (-1.0, 10, 11.0)
    assert range_with_margin([5, 5]) == (4.5, 5.5, 1.0)
    assert range_with_margin([]) == (0.0, 1.0, 1.0)


def test_label_positions():
    assert label_positions(0, 10, 0) == []
    assert label_positions(0, 10, 1) == [5.0]
    assert label_positions(0, 10, 3) == [0, 5.0, 10.0]


def test_format_number():
    assert format_number(1.23456, 2) == "1.23"
    assert format_number(2, 0) == "2"


def test_interpolate_color():
    cols = [(0, 0, 0, 255), (100, 200, 50, 255)]
    assert interpolate_color(0, 0, 1, cols) == (0, 0, 0, 255)
    assert interpolate_color(1, 0, 1, cols) == (100, 200, 50, 255)
    assert interpolate_color(0.5, 0, 1, cols) == (50, 100, 25, 255)
    assert interpolate_color(3, 3, 3, cols)[0] == 50
    assert interpolate_color(0.5, 0, 1, [(0, 0, 0), (10, 10, 10)])[3] == 255
    import pytest
    with pytest.raises(ValueError):
        interpolate_color(0, 0, 1, [(0, 0, 0)])

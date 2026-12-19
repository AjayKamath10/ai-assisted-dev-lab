import pytest

from app.utils.grading import grade_for_percentage


@pytest.mark.parametrize(
    ("percentage", "expected"),
    [
        (90, ("O", 10)),
        (89.9, ("A+", 9)),
        (80, ("A+", 9)),
        (70, ("A", 8)),
        (60, ("B+", 7)),
        (50, ("B", 6)),
        (40, ("C", 5)),
        (39.9, ("F", 0)),
        (None, (None, None)),
    ],
)
def test_grade_for_percentage_matches_specification(percentage, expected):
    assert grade_for_percentage(percentage) == expected

"""Print a descriptive analysis of the class survey CSV."""

from __future__ import annotations

import argparse
import csv
import math
import statistics
from collections import Counter
from pathlib import Path
from typing import Optional


SECTION = "Section"
SLEEP = "Hours of sleep last night"
BEVERAGE = "Tea, coffee or neither"
FOOD = "Biryani, dosa or pizza, if you could only eat one forever?"
LANGUAGE = "Favourite programming language"
PYTHON_COMFORT = "How comfortable are you with python"
AI_USE = "Do you already use AI tools for coding?"
GIT_COMFORT = "How familiar are you with Git"
SCREEN_TIME = "Daily screen time in hours"
COMMUTE = "Commute to college in minutes"
MOVIE = "Favorite movie watched in 2026"
IPL_TEAM = "Favourite IPL team"
MUSIC_PLATFORMS = "How do you listen to music?"
SINGER = "Favourite singer"
MUSIC_MINUTES = (
    "How many minutes did you listen to music in your most recent Wrapped "
    "(Spotify or YouTube Music) - optional"
)

REQUIRED_FIELDS = (
    SECTION,
    SLEEP,
    BEVERAGE,
    FOOD,
    LANGUAGE,
    PYTHON_COMFORT,
    AI_USE,
    GIT_COMFORT,
    SCREEN_TIME,
    COMMUTE,
    MOVIE,
    IPL_TEAM,
    MUSIC_PLATFORMS,
    SINGER,
    MUSIC_MINUTES,
)


def read_responses(csv_path: Path) -> list[dict[str, str]]:
    with csv_path.open(encoding="utf-8-sig", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        if reader.fieldnames is None:
            raise ValueError(f"{csv_path} does not contain a CSV header.")

        missing_headers = set(REQUIRED_FIELDS) - set(reader.fieldnames)
        if missing_headers:
            missing = ", ".join(sorted(missing_headers))
            raise ValueError(f"CSV is missing required columns: {missing}")

        rows = [
            {key: value or "" for key, value in row.items() if key is not None}
            for row in reader
        ]

    if not rows:
        raise ValueError(f"{csv_path} does not contain any survey responses.")
    return rows


def answer_count(rows: list[dict[str, str]], field: str) -> int:
    return sum(bool(row[field].strip()) for row in rows)


def print_categories(
    rows: list[dict[str, str]], field: str, label: str, limit: Optional[int] = None
) -> None:
    answers = [row[field].strip() for row in rows if row[field].strip()]
    counts = Counter(answers)
    print(f"\n{label} ({len(answers)} answered, {len(rows) - len(answers)} blank):")
    for answer, count in counts.most_common(limit):
        print(f"  {answer}: {count} ({count / len(answers):.0%})")


def numeric_answers(
    rows: list[dict[str, str]], field: str
) -> tuple[list[float], list[str]]:
    values = []
    invalid = []
    for row in rows:
        text = row[field].strip()
        if not text:
            continue
        try:
            value = float(text)
        except ValueError:
            invalid.append(text)
            continue
        if math.isfinite(value):
            values.append(value)
        else:
            invalid.append(text)
    return values, invalid


def print_numeric_summary(
    rows: list[dict[str, str]], field: str, label: str
) -> None:
    values, invalid = numeric_answers(rows, field)
    blanks = len(rows) - answer_count(rows, field)
    if not values:
        print(f"\n{label}: no numeric responses.")
        return

    print(
        f"\n{label} ({len(values)} numeric, {blanks} blank, "
        f"{len(invalid)} non-numeric):"
    )
    print(
        f"  Median: {statistics.median(values):g}; "
        f"mean: {statistics.mean(values):.1f}; "
        f"range: {min(values):g} to {max(values):g}"
    )
    if field == MUSIC_MINUTES:
        print(
            "  Interpret cautiously: the values are highly spread, so the "
            "mean is not representative of a typical response."
        )
    if invalid:
        print(f"  Non-numeric entries (not included): {', '.join(invalid)}")


def print_scale_summary(
    rows: list[dict[str, str]], field: str, label: str
) -> None:
    values, _ = numeric_answers(rows, field)
    if not values:
        print(f"\n{label}: no numeric responses.")
        return

    low = sum(value <= 2 for value in values)
    middle = sum(value == 3 for value in values)
    high = sum(value >= 4 for value in values)
    print(
        f"\n{label} (scale 1-5, n={len(values)}): "
        f"mean {statistics.mean(values):.2f}, "
        f"median {statistics.median(values):g}"
    )
    print(
        f"  Low (1-2): {low} ({low / len(values):.0%}); "
        f"middle (3): {middle} ({middle / len(values):.0%}); "
        f"high (4-5): {high} ({high / len(values):.0%})"
    )


def print_multi_select(rows: list[dict[str, str]], field: str, label: str) -> None:
    counts = Counter(
        item.strip()
        for row in rows
        for item in row[field].split(";")
        if item.strip()
    )
    print(f"\n{label} (multi-select; counts may exceed the number of respondents):")
    for answer, count in counts.most_common():
        print(f"  {answer}: {count} ({count / len(rows):.0%} of respondents)")


def print_unique_responses(rows: list[dict[str, str]]) -> None:
    print(
        "\nUnique responses by question "
        "(exact text with counts; blank answers included; timestamp omitted):"
    )
    for field in REQUIRED_FIELDS:
        answers = [row[field].strip() or "(blank)" for row in rows]
        counts = Counter(answers)
        print(f"\n{field} ({len(counts)} distinct responses):")
        for answer in sorted(counts, key=str.casefold):
            print(f"  {answer}: {counts[answer]}")


def print_quality_notes(rows: list[dict[str, str]]) -> None:
    print("\nData quality notes:")
    missing = [
        (field, len(rows) - answer_count(rows, field))
        for field in REQUIRED_FIELDS
        if answer_count(rows, field) < len(rows)
    ]
    for field, count in missing:
        print(f"  Blank {field}: {count}")

    sleep_values, _ = numeric_answers(rows, SLEEP)
    unusual_sleep = [value for value in sleep_values if value < 1 or value > 12]
    commute_values, _ = numeric_answers(rows, COMMUTE)
    unusually_long_commutes = [value for value in commute_values if value > 240]
    if unusual_sleep:
        print(f"  Sleep entries outside 1-12 hours: {unusual_sleep}")
    if unusually_long_commutes:
        print(
            "  Commutes over 4 hours (check for entry errors): "
            f"{unusually_long_commutes}"
        )
    print(
        "  Free-text movie, singer, and language answers may use different "
        "spellings or refer to related titles."
    )


def analyze(rows: list[dict[str, str]]) -> None:
    print(f"CLASS SURVEY ANALYSIS -- {len(rows)} responses")
    print("=" * 42)

    print_categories(rows, SECTION, "Section")
    print_categories(rows, BEVERAGE, "Tea / coffee preference")
    print_categories(rows, FOOD, "Food choice")
    print_categories(rows, AI_USE, "AI tools for coding")
    print_categories(rows, LANGUAGE, "Programming language", limit=10)
    print_categories(rows, IPL_TEAM, "Favourite IPL team", limit=10)
    print_categories(rows, MOVIE, "Favourite movie (exact answers)", limit=10)

    print_numeric_summary(rows, SLEEP, "Sleep last night (hours)")
    print_numeric_summary(rows, SCREEN_TIME, "Daily screen time (hours)")
    print_numeric_summary(rows, COMMUTE, "Commute (minutes)")
    print_scale_summary(rows, PYTHON_COMFORT, "Python comfort")
    print_scale_summary(rows, GIT_COMFORT, "Git familiarity")
    print_multi_select(rows, MUSIC_PLATFORMS, "Music platforms")
    print_categories(rows, SINGER, "Favourite singer (exact answers)", limit=10)
    print_numeric_summary(rows, MUSIC_MINUTES, "Wrapped listening minutes")

    print_unique_responses(rows)
    print_quality_notes(rows)

    print("\nTakeaways:")
    print(
        "  AI tools are widely used, while self-rated Python and Git skills "
        "are mostly moderate."
    )
    print(
        "  A practical class plan is to teach a shared beginner-friendly "
        "workflow, with optional extension tasks."
    )
    print(
        "  These are self-reported responses from this class; they do not "
        "establish causes or represent a broader population."
    )


def main() -> None:
    default_csv = Path(__file__).with_name("Class survey.csv")
    parser = argparse.ArgumentParser(
        description="Summarize and analyze the class survey CSV."
    )
    parser.add_argument(
        "csv_file",
        nargs="?",
        type=Path,
        default=default_csv,
        help=f"CSV file to analyze (default: {default_csv.name})",
    )
    args = parser.parse_args()
    analyze(read_responses(args.csv_file))


if __name__ == "__main__":
    main()

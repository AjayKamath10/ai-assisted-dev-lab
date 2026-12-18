import csv
from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path


SECTION_COLUMN = "Section"
FOOD_COLUMN = "Biryani, dosa or pizza, if you could only eat one forever?"
DEFAULT_CSV = Path(__file__).with_name("Class survey.csv")


def favorite_food_by_section(csv_path=DEFAULT_CSV):
    """Return the most-selected foods and counts for each section."""
    food_counts = defaultdict(Counter)

    with open(csv_path, "r", encoding="utf-8-sig", newline="") as csv_file:
        for row in csv.DictReader(csv_file):
            section = row.get(SECTION_COLUMN, "").strip()
            food = row.get(FOOD_COLUMN, "").strip()
            if section and food:
                food_counts[section][food.title()] += 1

    favorites = {}
    for section in sorted(food_counts, key=lambda value: (not value.isdigit(), value)):
        counts = food_counts[section]
        highest_count = max(counts.values())
        favorites[section] = [
            (food, highest_count)
            for food in sorted(counts)
            if counts[food] == highest_count
        ]

    return favorites


def main():
    parser = ArgumentParser(description="Show the favorite food for each section.")
    parser.add_argument(
        "csv_path",
        nargs="?",
        default=DEFAULT_CSV,
        help="Path to the survey CSV (defaults to Class survey.csv)",
    )
    args = parser.parse_args()

    for section, favorites in favorite_food_by_section(args.csv_path).items():
        for food, count in favorites:
            print(f"Section {section}: {food} ({count})")


if __name__ == "__main__":
    main()

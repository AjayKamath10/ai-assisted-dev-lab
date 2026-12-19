import csv
import re
import statistics
from collections import Counter
from pathlib import Path


CSV_PATH = Path(__file__).with_name("Class survey.csv")

TEAM_COLUMN = "Favourite IPL team"
LANGUAGE_COLUMN = "Favourite programming language"
MUSIC_COLUMN = "How do you listen to music?"

TEAM_ALIASES = {
    "rcb": "Royal Challengers Bangalore (RCB)",
    "royal challengers bangalore": "Royal Challengers Bangalore (RCB)",
    "royal challengers bengaluru": "Royal Challengers Bangalore (RCB)",
    "csk": "Chennai Super Kings (CSK)",
    "chennai super kings": "Chennai Super Kings (CSK)",
    "mi": "Mumbai Indians",
    "mumbai indians": "Mumbai Indians",
    "kkr": "Kolkata Knight Riders (KKR)",
    "kolkata knight riders": "Kolkata Knight Riders (KKR)",
    "pbks": "Punjab Kings (PBKS)",
    "kxip": "Punjab Kings (PBKS)",
    "punjab kings": "Punjab Kings (PBKS)",
    "kings xi punjab": "Punjab Kings (PBKS)",
    "dc": "Delhi Capitals",
    "delhi capitals": "Delhi Capitals",
    "srh": "Sunrisers Hyderabad (SRH)",
    "sunrisers hyderabad": "Sunrisers Hyderabad (SRH)",
    "rr": "Rajasthan Royals (RR)",
    "rajasthan royals": "Rajasthan Royals (RR)",
    "gt": "Gujarat Titans (GT)",
    "gujarat titans": "Gujarat Titans (GT)",
    "lsg": "Lucknow Super Giants (LSG)",
    "lucknow super giants": "Lucknow Super Giants (LSG)",
}

LANGUAGE_ALIASES = {
    "c": "C",
    "c language": "C",
    "c programming": "C",
    "may be c": "C",
    "c++": "C++",
    "cpp": "C++",
    "c plus plus": "C++",
    "java": "Java",
    "python": "Python",
    "py": "Python",
    "python3": "Python",
    "python 3": "Python",
    "javascript": "JavaScript",
    "java script": "JavaScript",
    "js": "JavaScript",
    "rust": "Rust",
}

FIELD_HINTS = {
    TEAM_COLUMN: ("ipl", "team", "teams", "fan", "fans"),
    LANGUAGE_COLUMN: ("programming language", "language", "languages", "coding language"),
    MUSIC_COLUMN: ("music app", "music apps", "music service", "listen to music", "music platform"),
    "Favorite movie watched in 2026": ("movie", "movies", "film", "films"),
    "Favourite singer": ("singer", "singers", "artist", "artists"),
    "Do you already use AI tools for coding?": ("ai tools", "ai coding", "artificial intelligence"),
    "Tea, coffee or neither": ("tea", "coffee", "chai", "drink", "drinks"),
    "Biryani, dosa or pizza, if you could only eat one forever?": ("food", "biryani", "dosa", "pizza"),
    "Hours of sleep last night": ("sleep", "hours of sleep"),
    "How comfortable are you with python": ("python comfort", "comfortable with python"),
    "How familiar are you with Git": ("git", "git familiarity"),
    "Daily screen time in hours": ("screen time", "screen"),
    "Commute to college in minutes": ("commute", "travel time"),
    "Section": ("section", "class section"),
}


def _key(value):
    """Make labels comparable despite capitalization, spaces, and punctuation."""
    value = value.strip().casefold()
    value = re.sub(r"[^\w+#]+", " ", value)
    return " ".join(value.split())


def _column_for_question(question, headers):
    question_key = _key(question)

    # Prefer explicit field hints so a question such as "Which team wins?"
    # resolves to the team column even if it doesn't quote the CSV header.
    for column, hints in FIELD_HINTS.items():
        if column in headers and any(_key(hint) in question_key for hint in hints):
            return column

    # Support questions that include a full or partial CSV header.
    matching = [
        header for header in headers
        if _key(header) and _key(header) in question_key
    ]
    if matching:
        return max(matching, key=lambda header: len(_key(header)))

    # Questions can refer to an answer directly, e.g. "How many chose Python?"
    if LANGUAGE_COLUMN in headers and any(
        re.search(r"(?<!\w)" + re.escape(_key(alias)) + r"(?!\w)", question_key)
        for alias in LANGUAGE_ALIASES
    ):
        return LANGUAGE_COLUMN
    if TEAM_COLUMN in headers and any(
        re.search(r"(?<!\w)" + re.escape(_key(alias)) + r"(?!\w)", question_key)
        for alias in TEAM_ALIASES
    ):
        return TEAM_COLUMN

    # Last resort: resolve a distinct header from its meaningful words.
    stop_words = {"the", "of", "in", "how", "what", "which", "are", "is", "do", "did"}
    question_words = set(question_key.split()) - stop_words
    scored = []
    for header in headers:
        header_words = set(_key(header).split()) - stop_words
        overlap = len(question_words & header_words)
        if overlap:
            scored.append((overlap / max(len(header_words), 1), overlap, header))
    if scored:
        score, overlap, header = max(scored)
        if overlap >= 2 or score >= 0.6:
            return header
    return None


def _answers_for_cell(column, cell):
    value = cell.strip()
    if not value or _key(value) in {"na", "n a", "none", "null", "unknown", "-"}:
        return []

    if column == LANGUAGE_COLUMN:
        if _key(value) in {"python and c", "c and python"}:
            return ["Python", "C"]
        return [LANGUAGE_ALIASES.get(_key(value), value)]

    if column == TEAM_COLUMN:
        return [TEAM_ALIASES.get(_key(value), value)]

    if column == MUSIC_COLUMN:
        return [part.strip() for part in re.split(r"[;,]", value) if part.strip()]

    return [value]


def _counts_for_column(rows, column):
    counts = Counter()
    display_names = {}
    answered_rows = 0

    for row in rows:
        answers = _answers_for_cell(column, row.get(column, ""))
        if not answers:
            continue
        answered_rows += 1
        # A checkbox response contributes at most once per option.
        unique_answers = {_key(answer): answer for answer in answers}
        for normalized, answer in unique_answers.items():
            counts[normalized] += 1
            display_names.setdefault(normalized, answer)

    return counts, display_names, answered_rows


def _numeric_summary(rows, column):
    values = []
    for row in rows:
        raw = row.get(column, "").strip()
        if not raw:
            continue
        try:
            value = float(raw)
        except ValueError:
            continue
        if column == "Hours of sleep last night" and not 0 <= value <= 24:
            continue
        if column in {
            "How comfortable are you with python",
            "How familiar are you with Git",
        } and not 1 <= value <= 5:
            continue
        values.append(value)
    return values


def _question_value(question, column):
    """Find an explicitly named team or language in a count question."""
    aliases = TEAM_ALIASES if column == TEAM_COLUMN else LANGUAGE_ALIASES
    question_key = _key(question)
    for alias in sorted(aliases, key=len, reverse=True):
        alias_key = _key(alias)
        if re.search(r"(?<!\w)" + re.escape(alias_key) + r"(?!\w)", question_key):
            return aliases[alias]
    return None


def answer_question(question, csv_path=CSV_PATH):
    """Answer a natural-language question using a survey CSV.

    Handles category rankings/counts, named-value count questions, and
    numeric average/median questions. Returns a printable answer string.
    """
    try:
        with Path(csv_path).open("r", encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)
            if not reader.fieldnames:
                return "I couldn't find a header row in the survey CSV."
            headers = reader.fieldnames
            rows = list(reader)
    except FileNotFoundError:
        return f"Survey file not found: {csv_path}"
    except OSError as error:
        return f"Could not read the survey CSV: {error}"
    except csv.Error as error:
        return f"The survey CSV could not be parsed: {error}"

    column = _column_for_question(question, headers)
    if column is None:
        return (
            "I couldn't tell which survey topic you mean. Try asking about "
            "teams, programming languages, music apps, movies, singers, food, "
            "sleep, Git, Python comfort, AI tools, screen time, commute, or section."
        )

    if column in {
        "Hours of sleep last night",
        "How comfortable are you with python",
        "How familiar are you with Git",
        "Daily screen time in hours",
        "Commute to college in minutes",
    } and any(word in _key(question).split() for word in ("average", "mean", "median")):
        values = _numeric_summary(rows, column)
        if not values:
            return f"No valid numeric answers were found for {column!r}."
        result = (
            f"{column}: average {statistics.mean(values):.2f}, "
            f"median {statistics.median(values):.2f} "
            f"({len(values)} valid answers)."
        )
        if column == "Hours of sleep last night":
            result += " Values outside 0–24 hours were excluded."
        return result

    counts, display_names, answered_rows = _counts_for_column(rows, column)
    if not counts:
        return f"No nonblank answers were found for {column!r}."

    requested_value = _question_value(question, column)
    if requested_value and any(
        word in _key(question).split() for word in ("many", "count", "number")
    ):
        target_key = _key(requested_value)
        count = counts.get(target_key, 0)
        percentage = count * 100 / answered_rows if answered_rows else 0
        return (
            f"{requested_value}: {count} of {answered_rows} answered responses "
            f"({percentage:.1f}%)."
        )

    ordered = counts.most_common()
    top_count = ordered[0][1]
    leaders = [
        display_names[label] for label, count in ordered if count == top_count
    ]
    denominator = answered_rows
    response = (
        f"Top answer for {column}: {', '.join(leaders)} "
        f"({top_count} of {denominator} answered responses, "
        f"{top_count * 100 / denominator:.1f}%)."
    )

    asks_for_all = any(
        word in _key(question).split()
        for word in ("all", "every", "list", "distribution", "breakdown", "counts")
    )
    if asks_for_all:
        response += "\nAll answers:"
        for label, count in ordered:
            percentage = count * 100 / denominator if denominator else 0
            response += (
                f"\n  {display_names[label]}: {count} "
                f"({percentage:.1f}%)"
            )
        if column == MUSIC_COLUMN:
            response += "\n  Note: music apps allow multiple selections."
    return response


def main():
    print("Survey Q&A: ask about the class survey, or type 'quit' to exit.")
    print("Examples: Which IPL team is most popular? What languages are popular?")
    while True:
        try:
            question = input("\nAsk a question: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break
        if question.casefold() in {"quit", "exit", "q"}:
            print("Goodbye!")
            break
        if not question:
            continue
        print(answer_question(question))


if __name__ == "__main__":
    main()

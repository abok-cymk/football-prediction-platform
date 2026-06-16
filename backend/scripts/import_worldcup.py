from __future__ import annotations

import argparse
import csv
import re
from datetime import datetime
from pathlib import Path
from typing import Iterable


FIELDNAMES = [
    "match_id",
    "date",
    "league",
    "season",
    "home_team",
    "away_team",
    "home_goals",
    "away_goals",
    "result",
]

DATE_HEADER_RE = re.compile(r"^\s*▪\s*(?P<label>[^|]+?)\s*\|\s*(?P<date>.+?)\s*$")
GROUP_MATCH_RE = re.compile(
    r"^\s*(?P<time>\d{1,2}:\d{2})\s+UTC[+-]\d+\s+"
    r"(?P<home>.+?)\s+v\s+(?P<away>.+?)\s+"
    r"(?P<hg>\d+)-(?P<ag>\d+)"
    r"(?P<suffix>.*)@\s+(?P<venue>.+?)\s*$"
)
KNOCKOUT_MATCH_RE = re.compile(
    r"^\s*(?P<time>\d{1,2}:\d{2})\s+UTC[+-]\d+\s+"
    r"(?P<home>.+?)\s+(?P<hg>\d+)-(?P<ag>\d+)"
    r"(?P<suffix>.*)\s+(?P<away>.+?)\s+@\s+(?P<venue>.+?)\s*$"
)
PENALTY_RE = re.compile(r"(?P<hg>\d+)-(?P<ag>\d+)\s*pen\.", re.IGNORECASE)
MONTH_ABBR = {
    "Jan": 1,
    "Feb": 2,
    "Mar": 3,
    "Apr": 4,
    "May": 5,
    "Jun": 6,
    "Jul": 7,
    "Aug": 8,
    "Sep": 9,
    "Oct": 10,
    "Nov": 11,
    "Dec": 12,
}


def _first_value(row: dict[str, str], keys: Iterable[str]) -> str:
    for key in keys:
        value = row.get(key)
        if value:
            return value.strip()
    return ""


def _winner_from_score(home_goals: int, away_goals: int, suffix: str) -> str:
    penalty_match = PENALTY_RE.search(suffix)
    if penalty_match and home_goals == away_goals:
        pen_home = int(penalty_match.group("hg"))
        pen_away = int(penalty_match.group("ag"))
        if pen_home > pen_away:
            return "H"
        if pen_away > pen_home:
            return "A"

    if home_goals > away_goals:
        return "H"
    if away_goals > home_goals:
        return "A"
    return "D"


def _normalize_date(date_text: str, season: str) -> str:
    year_match = re.match(r"^(?P<year>\d{4})", season)
    if not date_text or not year_match:
        return date_text

    parts = date_text.split()
    if len(parts) < 3:
        return date_text

    weekday, month_abbr, day_text = parts[0], parts[1], parts[2]
    month = MONTH_ABBR.get(month_abbr[:3])
    if month is None:
        return date_text

    day = re.sub(r"\D", "", day_text)
    if not day:
        return date_text

    try:
        normalized = datetime(int(year_match.group("year")), month, int(day))
        return normalized.date().isoformat()
    except ValueError:
        return date_text


def _parse_match_line(line: str, current_date: str, season: str, league: str) -> dict[str, str] | None:
    if "@" not in line or not re.search(r"\d+-\d+", line):
        return None

    match = GROUP_MATCH_RE.match(line)
    if match:
        home_team = match.group("home").strip()
        away_team = match.group("away").strip()
        home_goals = int(match.group("hg"))
        away_goals = int(match.group("ag"))
        suffix = match.group("suffix") or ""
        return {
            "date": current_date,
            "league": league,
            "season": season,
            "home_team": home_team,
            "away_team": away_team,
            "home_goals": str(home_goals),
            "away_goals": str(away_goals),
            "result": _winner_from_score(home_goals, away_goals, suffix),
        }

    match = KNOCKOUT_MATCH_RE.match(line)
    if match:
        home_team = match.group("home").strip()
        away_team = match.group("away").strip()
        home_goals = int(match.group("hg"))
        away_goals = int(match.group("ag"))
        suffix = match.group("suffix") or ""
        return {
            "date": current_date,
            "league": league,
            "season": season,
            "home_team": home_team,
            "away_team": away_team,
            "home_goals": str(home_goals),
            "away_goals": str(away_goals),
            "result": _winner_from_score(home_goals, away_goals, suffix),
        }

    return None


def _iter_text_files(source_dir: Path) -> list[Path]:
    return [path for path in sorted(source_dir.rglob("*.txt")) if path.name != "NOTES.txt"]


def build_worldcup_csv(source_dir: Path, output_path: Path, default_league: str = "World Cup", default_season: str = "") -> int:
    rows: list[dict[str, str]] = []
    text_files = _iter_text_files(source_dir)

    if not text_files:
        raise ValueError(
            f"No match text files found under {source_dir}. Expected files like cup.txt and cup_finals.txt."
        )

    for text_path in text_files:
        season = default_season or text_path.parent.name
        current_date = ""
        with text_path.open("r", encoding="utf-8", newline="") as file_handle:
            for line in file_handle:
                stripped = line.rstrip()
                if not stripped:
                    continue

                date_match = DATE_HEADER_RE.match(stripped)
                if date_match:
                    current_date = _normalize_date(date_match.group("date").strip(), season)
                    continue

                parsed_row = _parse_match_line(stripped, current_date, season, default_league)
                if parsed_row:
                    rows.append(parsed_row)

    if not rows:
        raise ValueError(
            f"No match rows could be parsed from {source_dir}. Check that the OpenFootball World Cup text files are present."
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as file_handle:
        writer = csv.DictWriter(file_handle, fieldnames=FIELDNAMES)
        writer.writeheader()
        for match_id, row in enumerate(rows, start=1):
            writer.writerow(
                {
                    "match_id": str(match_id),
                    "date": row["date"],
                    "league": row["league"],
                    "season": row["season"],
                    "home_team": row["home_team"],
                    "away_team": row["away_team"],
                    "home_goals": row["home_goals"],
                    "away_goals": row["away_goals"],
                    "result": row["result"],
                }
            )

    return len(rows)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Combine OpenFootball World Cup text files into a normalized matches CSV.")
    parser.add_argument("--source-dir", required=True, help="Folder containing the OpenFootball World Cup text files")
    parser.add_argument("--output", default="backend/data/worldcup_matches.csv", help="Output CSV path")
    parser.add_argument("--league", default="World Cup", help="League name to write into the output CSV")
    parser.add_argument("--season", default="", help="Optional season override")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    source_dir = Path(args.source_dir)
    output_path = Path(args.output)
    count = build_worldcup_csv(source_dir, output_path, default_league=args.league, default_season=args.season)
    print(f"Wrote {count} rows to {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

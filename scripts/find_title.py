"""Check if a page title exists in a JSONL file of Wikipedia FA/GA page metadata."""

import json
from enum import Enum
import sys
from pathlib import Path
from typing import Optional, Annotated

import typer

app_help = """
main -- allows you to search Wikipedia FA/GA JSONL file for a page title.
run-tests -- tests the main app function
"""
app = typer.Typer(help=app_help)


class ArticleFilter(str, Enum):
    """Filter results to only featured articles (fa) or good articles (ga)."""

    ga = "ga"
    fa = "fa"


def find_title(jsonl_path: Path, title: str, filter_by: Optional[ArticleFilter]) -> Optional[dict]:
    """Search a JSONL file line-by-line for a record matching the given page title.

    Args:
        jsonl_path: Path to the JSONL file to search.
        title: The page title to look for.
        filter_by: If provided, only consider records where this field is true.

    Returns:
        The matching record as a dict, or None if not found.
    """
    with open(jsonl_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            record = json.loads(line)
            if filter_by and not record.get(filter_by.value):
                continue
            if record.get("page_title") == title:
                return record
    return None

@app.command()
def run_tests(test_data_file_path: Annotated[Path, typer.Argument(help="The file path to the test JSONL formatted data.")],
              wikipedia_data_dir: Annotated[Path, typer.Argument(help="")]
              ) -> None:
    """
    It searches for titles in each language's Wikipedia FA/GA JSONL file within `wikipedia_data_dir`.
    The JSONL file for each language should be in `wikipedia_data_dir` directory 
    and that the file name should match the two-letter language code (e.g. "en.jsonl", "da.jsonl").

    Each line in the test data file is a JSON array: [language, title, expected_type]
    - language:      two-letter language code (e.g. "en", "da")
    - title:         page title to search for
    - expected_type: "ga" or "fa" — the article classification that should be found
    """
    passed = 0
    failed = 0

    with test_data_file_path.open("r", encoding="utf-8") as f:
        for lineno, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue

            lang, title, expected_type = json.loads(line)
            jsonl_path = wikipedia_data_dir / f"{lang}.jsonl"

            if not jsonl_path.exists():
                print(f"[SKIP] line {lineno}: {jsonl_path} not found")
                continue

            result = find_title(jsonl_path, title, filter_by=ArticleFilter(expected_type))

            if result is not None:
                print(f"[PASS] line {lineno}: '{title}' ({lang}) found as {expected_type.upper()}")
                passed += 1
            else:
                print(f"[FAIL] line {lineno}: '{title}' ({lang}) NOT found as {expected_type.upper()}")
                failed += 1

    total = passed + failed
    print(f"\n{passed}/{total} tests passed")
    if failed:
        sys.exit(1)

@app.command()
def main(
    jsonl_file: Annotated[Path, typer.Argument(..., help="Path to the JSONL file to search.")],
    title: Annotated[str, typer.Argument(..., help="Page title to search for.")],
    filter_by: Annotated[Optional[ArticleFilter], typer.Option("--filter", "-f", help="Restrict search to 'ga' (good articles) or 'fa' (featured articles).")] = None,
) -> None:
    """Search a Wikipedia FA/GA JSONL file for a page title.

    Reads the file line-by-line so the entire file is never loaded into memory.
    Optionally restrict the search to only Good Articles (GA) or Featured Articles (FA) entries.

    Usage:
        python find_title.py data/wikipedia_fa_ga/da.jsonl "København"
        python find_title.py data/wikipedia_fa_ga/da.jsonl "København" --filter fa
        python find_title.py data/wikipedia_fa_ga/da.jsonl "Norge" -f ga
        python find_title.py --help
    """
    result = find_title(jsonl_file, title, filter_by)
    if result:
        typer.echo(f"Found: {result}")
    else:
        filter_msg = f" (filtered to {filter_by.value} only)" if filter_by else ""
        typer.echo(f"Title not found: '{title}'{filter_msg}")


if __name__ == "__main__":
    app()
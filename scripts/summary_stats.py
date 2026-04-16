"""Summary statistics for Wikipedia FA/GA JSONL data files.

Each line in the JSONL file is expected to have the following structure:
    {"page_id": int, "page_title": str, "ga": bool, "fa": bool}

where:
    ga  - True if the article is a Good Article
    fa  - True if the article is a Featured Article
"""

import json
from pathlib import Path

import typer


def summarise_jsonl(ga_fa_path: Path) -> None:
    """Read a JSONL file and print article count summary statistics.

    Counts the total number of articles, Good Articles (ga=True), and
    Featured Articles (fa=True) by streaming the file line-by-line.

    Args:
        ga_fa_path: Path to the JSONL file to process.
    """
    total = 0
    good_articles = 0
    featured_articles = 0

    with open(ga_fa_path, mode="r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            record = json.loads(line)
            total += 1
            if record.get("ga"):
                good_articles += 1
            if record.get("fa"):
                featured_articles += 1

    print(f"Total articles:     {total:>10,}")
    print(f"Good Articles (GA): {good_articles:>10,}")
    print(f"Featured Articles (FA):  {featured_articles:>10,}")


def main(
    path: Path = typer.Argument(
        help="Path to the JSONL file containing Wikipedia FA/GA article data.",
        exists=True,
        readable=True,
    ),
) -> None:
    """Print summary statistics for a Wikipedia FA/GA JSONL data file."""
    summarise_jsonl(path)


if __name__ == "__main__":
    typer.run(main)

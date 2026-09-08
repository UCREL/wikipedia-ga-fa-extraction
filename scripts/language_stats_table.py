import enum
import json
from pathlib import Path
from typing import Annotated

import typer
import yaml


class TableFormat(str, enum.Enum):
    MARKDOWN = "markdown"
    LATEX = "latex"


def count_articles(jsonl_path: Path) -> tuple[int, int, int]:
    """
    Count the total number of articles, Good Articles (GA), and Featured Articles (FA)
    in a JSONL file.

    Args:
        jsonl_path: Path to the JSONL file to process.

    Returns:
        A tuple of three integers: total, good_articles, and featured_articles.
    """
    total = good_articles = featured_articles = 0
    with open(jsonl_path, mode="r", encoding="utf-8") as f:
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
    return total, good_articles, featured_articles


def build_code_to_language(languages_yaml: Path) -> dict[str, str]:
    """Return a mapping of wikipedia_code -> language name from languages.yaml."""
    with open(languages_yaml, mode="r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return {entry["wikipedia_code"]: entry["language"] for entry in data["languages"]}

def generate_markdown_table(rows: list[tuple[str, str, int, int, int]]) -> str:
    table = ""
    # Performs sorting based on language name
    rows.sort(key=lambda r: r[0])

    col_lang = max(len("Language"), *(len(r[0]) for r in rows))
    col_code = max(len("Code"), *(len(r[1]) for r in rows))
    col_total = max(len("Total"), *(len(f"{r[2]:,}") for r in rows))
    col_ga = max(len("GA"), *(len(f"{r[3]:,}") for r in rows))
    col_fa = max(len("FA"), *(len(f"{r[4]:,}") for r in rows))

    header = (
        f"| {'Language':<{col_lang}} | "
        f"{'Code':<{col_code}} | "
        f"{'Total':>{col_total}} | "
        f"{'GA':>{col_ga}} | "
        f"{'FA':>{col_fa}} |"
    )
    separator = (
        f"| {'-'*3:^{col_lang}} | "
        f"{'-'*3:^{col_code}} | "
        f"{'-'*3:^{col_total}} | "
        f"{'-'*3:^{col_ga}} | "
        f"{'-'*3:^{col_fa}} |"
    )

    table += f"{header}\n"
    table += f"{separator}"
    for language, code, total, ga, fa in rows:
        table += (
            f"\n| {language:<{col_lang}} | "
            f"{code:<{col_code}} | "
            f"{total:>{col_total},} | "
            f"{ga:>{col_ga},} | "
            f"{fa:>{col_fa},} |"
        )
    return table


def generate_latex_table(rows: list[tuple[str, str, int, int, int]]) -> str:
    """Render the rows as a LaTeX ``tabular`` environment."""
    # Performs sorting based on language name
    rows.sort(key=lambda r: r[0])

    def escape(text: str) -> str:
        for char in ("\\", "&", "%", "$", "#", "_", "{", "}", "~", "^"):
            text = text.replace(char, f"\\{char}")
        return text

    lines = [
        r"\begin{tabular}{llrrr}",
        r"\hline",
        r"Language & Code & Total & GA & FA \\",
        r"\hline",
    ]
    for language, code, total, ga, fa in rows:
        lines.append(
            f"{escape(language)} & {escape(code)} & "
            f"{total:,} & {ga:,} & {fa:,} \\\\"
        )
    lines.append(r"\hline")
    lines.append(r"\end{tabular}")
    return "\n".join(lines)


def generate_table(
    rows: list[tuple[str, str, int, int, int]],
    table_format: TableFormat = TableFormat.MARKDOWN,
) -> str:
    if table_format is TableFormat.LATEX:
        return generate_latex_table(rows)
    return generate_markdown_table(rows)


def main(
    data_dir: Annotated[Path, typer.Argument(
        help="Directory containing per-language JSONL files.",
        exists=True,
        readable=True,
    )],
    languages_yaml: Annotated[Path, typer.Argument(
        help="Path to the languages.yaml file for language name lookup.",
        exists=True,
        readable=True,
    )],
    table_format: Annotated[TableFormat, typer.Option(
        "--format",
        help="Output format for the table.",
        case_sensitive=False,
    )] = TableFormat.MARKDOWN,
) -> None:
    """
    Prints a per-language table of Total, GA, and FA article counts.

    Reads all JSONL files under the `data_dir`, counts total, GA, and FA
    articles for each language, and prints a formatted table.

    The `languages_yaml` file is required to map Wikipedia codes to language names.
    """
    code_to_language = build_code_to_language(languages_yaml)

    # Tuple of (language, code, total, ga, fa)
    rows: list[tuple[str, str, int, int, int]] = []
    for jsonl_path in sorted(data_dir.glob("*.jsonl")):
        code = jsonl_path.stem
        language = code_to_language.get(code, None)
        if language is None:
            raise ValueError(f"Unknown language code: {code}")
        total, ga, fa = count_articles(jsonl_path)
        rows.append((language, code, total, ga, fa))
    print(generate_table(rows, table_format))
    


if __name__ == "__main__":
    typer.run(main)

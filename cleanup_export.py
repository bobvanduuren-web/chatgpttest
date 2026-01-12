#!/usr/bin/env python3
import argparse
from pathlib import Path

import pandas as pd


COLUMN_RENAME_MAP = {
    # "Oude kolom": "Nieuwe kolom",
}


def clean_dataframe(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, str], int]:
    cleaned = df.copy()

    if COLUMN_RENAME_MAP:
        cleaned = cleaned.rename(columns=COLUMN_RENAME_MAP)

    string_columns = cleaned.select_dtypes(include=["object"]).columns
    for column in string_columns:
        cleaned[column] = cleaned[column].map(
            lambda value: value.strip() if isinstance(value, str) else value
        )

    removed_rows = 0
    return cleaned, COLUMN_RENAME_MAP, removed_rows


def build_summary(
    input_path: Path,
    output_csv: Path,
    output_md: Path,
    row_count: int,
    column_count: int,
    removed_rows: int,
    column_mapping: dict[str, str],
) -> str:
    mapping_lines = [
        f"- `{old}` → `{new}`" for old, new in column_mapping.items()
    ] or ["- Geen kolommen hernoemd."]

    return "\n".join(
        [
            "# Managementsamenvatting",
            "",
            "## Overzicht",
            f"- Invoerbestand: `{input_path}`",
            f"- CSV-uitvoer: `{output_csv}`",
            f"- Samenvatting: `{output_md}`",
            "",
            "## Resultaten",
            f"- Aantal rijen: {row_count}",
            f"- Aantal kolommen: {column_count}",
            f"- Verwijderde rijen: {removed_rows}",
            "",
            "## Kolomwijzigingen",
            *mapping_lines,
            "",
            "## Opschoningsacties",
            "- Tekstwaarden opgeschoond door voor- en achterspaties te verwijderen.",
            "- Geen rijen verwijderd zonder expliciete melding.",
        ]
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Maak van een Excel-export een opgeschoonde CSV en een samenvatting."
    )
    parser.add_argument(
        "input",
        nargs="?",
        default="export.xlsx",
        help="Pad naar het Excel-bestand (default: export.xlsx)",
    )
    parser.add_argument(
        "--output-csv",
        default="opschoning.csv",
        help="Bestandspad voor de opgeschoonde CSV (default: opschoning.csv)",
    )
    parser.add_argument(
        "--output-md",
        default="samenvatting.md",
        help="Bestandspad voor de samenvatting (default: samenvatting.md)",
    )
    args = parser.parse_args()

    input_path = Path(args.input)
    output_csv = Path(args.output_csv)
    output_md = Path(args.output_md)

    df = pd.read_excel(input_path)
    cleaned, column_mapping, removed_rows = clean_dataframe(df)

    cleaned.to_csv(output_csv, index=False)

    summary = build_summary(
        input_path,
        output_csv,
        output_md,
        len(cleaned),
        cleaned.shape[1],
        removed_rows,
        column_mapping,
    )
    output_md.write_text(summary, encoding="utf-8")


if __name__ == "__main__":
    main()

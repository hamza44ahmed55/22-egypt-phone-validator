"""Checking a column of numbers from a file, and writing the answer back out.

A form checks one number; a mailing list has ten thousand and the job is to find
the ones that will never arrive. The report keeps the row number so a bad line
can be found in the original file, and a text field that came out of that file is
written with a leading apostrophe when it starts with =, +, - or @ so a
spreadsheet cannot run it as a formula.
"""

from __future__ import annotations

import csv
import io

from .validate import Result, validate

DANGEROUS_START = ("=", "+", "-", "@", "\t", "\r", "\n")


class CsvError(ValueError):
    """A file this tool will not guess its way through."""


def neutralise(text: str) -> str:
    if text.startswith(DANGEROUS_START):
        return "'" + text
    return text


def read_column(path: str, column: str) -> list[tuple[int, str]]:
    """Every row's number, with the line number a person would see in the file."""
    try:
        with open(path, encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            if reader.fieldnames is None:
                raise CsvError(f"{path} is empty")
            names = [name.strip() for name in reader.fieldnames]
            if column not in names:
                raise CsvError(f"{path} has no {column!r} column; it has {', '.join(names)}")
            rows: list[tuple[int, str]] = []
            for position, row in enumerate(reader, start=2):
                if any(key is None for key in row):
                    raise CsvError(f"line {position} has more cells than the header has columns")
                value = row.get(column) or ""
                rows.append((position, value.strip()))
            return rows
    except FileNotFoundError:
        raise CsvError(f"no file at {path}") from None
    except UnicodeDecodeError:
        raise CsvError(f"{path} is not text this tool can read") from None


def summarise(results: list[tuple[int, str, Result]]) -> dict:
    counts = {"mobile": 0, "landline": 0, "service": 0, "invalid": 0}
    for _, _, result in results:
        if result.ok:
            counts[result.kind] += 1
        else:
            counts[result.kind if result.kind in counts else "invalid"] += 1
    counts["rows"] = len(results)
    counts["usable"] = counts["mobile"] + counts["landline"]
    return counts


def write_report(path: str, results: list[tuple[int, str, Result]]) -> None:
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(["line", "typed", "ok", "kind", "national", "e164", "operator_or_area", "reason", "suggested"])
    for line, typed, result in results:
        writer.writerow(
            [
                line,
                neutralise(typed),
                "yes" if result.ok else "no",
                result.kind,
                result.national,
                result.e164,
                neutralise(result.operator or result.area or ""),
                neutralise(result.reason),
                neutralise(result.suggested or ""),
            ]
        )
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(buffer.getvalue())

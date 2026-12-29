"""The command line: one number, a column of them, or the plan itself."""

from __future__ import annotations

import argparse
import json
import sys

from . import csvio, plan
from .validate import validate

EXIT_ALL_GOOD = 0
EXIT_SOME_BAD = 1
EXIT_PROBLEM = 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="phone-check",
        description="Validate and format Egyptian phone numbers, and say what is wrong when they are wrong.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    one = sub.add_parser("check", help="check one number")
    one.add_argument("number")
    one.add_argument("--json", action="store_true")

    bulk = sub.add_parser("bulk", help="check a column of numbers in a CSV")
    bulk.add_argument("file")
    bulk.add_argument("--column", default="phone")
    bulk.add_argument("--csv-out", default=None)
    bulk.add_argument("--json", action="store_true")

    sub.add_parser("plan", help="print the numbering plan in force and where it came from")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "plan":
            print("\n".join(plan.describe()))
            return EXIT_ALL_GOOD
        if args.command == "check":
            return _check(args)
        return _bulk(args)
    except csvio.CsvError as exc:
        print(f"phone-check: {exc}", file=sys.stderr)
        return EXIT_PROBLEM
    except OSError as exc:
        print(f"phone-check: {exc}", file=sys.stderr)
        return EXIT_PROBLEM


def _check(args: argparse.Namespace) -> int:
    result = validate(args.number)
    if args.json:
        print(json.dumps(_as_dict(result), ensure_ascii=False, indent=1))
    else:
        print(render(result, args.number), end="")
    return EXIT_ALL_GOOD if result.ok else EXIT_SOME_BAD


def _bulk(args: argparse.Namespace) -> int:
    rows = csvio.read_column(args.file, args.column)
    if not rows:
        raise csvio.CsvError(f"{args.file} has a header and no numbers in it")
    results = [(line, typed, validate(typed)) for line, typed in rows]
    if args.csv_out:
        csvio.write_report(args.csv_out, results)
    counts = csvio.summarise(results)
    if args.json:
        print(
            json.dumps(
                {
                    "counts": counts,
                    "rows": [dict(line=line, typed=typed, **_as_dict(result)) for line, typed, result in results],
                },
                ensure_ascii=False,
                indent=1,
            )
        )
    else:
        print(f"{counts['rows']} rows · {counts['mobile']} mobile · {counts['landline']} landline · "
              f"{counts['service']} service · {counts['invalid']} invalid", end="")
        print(f" · {counts['usable']} usable\n")
        for line, typed, result in results:
            if result.ok:
                continue
            where = f"line {line}: {typed}" if typed else f"line {line}: (empty)"
            print(f"  {where}\n    {result.reason}" + (f"\n    did you mean {result.suggested}?" if result.suggested else ""))
        if counts["usable"] == counts["rows"]:
            print("Every number is one that can receive a message.")
    return EXIT_ALL_GOOD if counts["usable"] == counts["rows"] else EXIT_SOME_BAD


def render(result, typed: str) -> str:
    if result.ok:
        kind = result.kind
        detail = result.operator or result.area or ""
        return (
            f"{typed.strip()} is a {kind} number{(' on ' + detail) if detail else ''}.\n"
            f"  national      {result.national}\n"
            f"  international {result.e164}\n"
            f"  to read it    {result.formatted}\n"
        )
    out = [f"{typed.strip() or '(empty)'} is not a number that can receive a message.", f"  {result.reason}"]
    if result.suggested:
        out.append(f"  did you mean {result.suggested}?")
    return "\n".join(out) + "\n"


def _as_dict(result) -> dict:
    return {
        "ok": result.ok,
        "kind": result.kind,
        "national": result.national,
        "e164": result.e164,
        "formatted": result.formatted,
        "operator": result.operator,
        "area": result.area,
        "reason": result.reason,
        "suggested": result.suggested,
    }

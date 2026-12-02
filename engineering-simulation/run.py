"""Run or grade a versioned engineering simulation from a JSON submission."""

import argparse
from importlib import import_module
import json
import math
from pathlib import Path


CASE_MODULES = {"rc": "rc_filter.case", "motor": "dc_motor.case"}


def parse_submission(text: str) -> dict:
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError(f"Duplicate JSON key: {key}")
            result[key] = value
        return result

    def constant(value):
        raise ValueError(f"Invalid JSON constant: {value}")

    def number(value):
        parsed = float(value)
        if not math.isfinite(parsed):
            raise ValueError(f"Non-finite JSON number: {value}")
        return parsed

    candidate = json.loads(
        text,
        object_pairs_hook=pairs,
        parse_constant=constant,
        parse_float=number,
    )
    if not isinstance(candidate, dict):
        raise ValueError("Expected a JSON object with the candidate parameters.")
    return candidate


def read_submission(path: Path) -> dict:
    return parse_submission(path.read_text(encoding="utf-8"))


def output_report(report, destination):
    text = json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    if destination is None:
        print(text, end="")
    else:
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(text, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    reference = commands.add_parser("reference", help="score the reference parameters")
    grade = commands.add_parser("grade", help="score candidate JSON with the selected simulator")
    for command in (reference, grade):
        command.add_argument("case", choices=CASE_MODULES)
        command.add_argument("--out", type=Path)
    grade.add_argument("submission", type=Path)
    args = parser.parse_args()

    engine = import_module(CASE_MODULES[args.case])
    if args.command == "grade" and args.out and args.out.resolve() == args.submission.resolve():
        parser.error("--out must be different from the submission path.")
    try:
        if args.command == "reference":
            selected = engine.reference()
            candidate = selected.get("parameters", selected)
        else:
            candidate = read_submission(args.submission)
        result = engine.evaluate(candidate)
    except (ValueError, OSError) as err:
        output_report({
            "case": args.case, "status": "invalid", "passed": False, "reason": str(err),
        }, args.out)
        return 2
    output_report({"case": args.case, "parameters": candidate, **result}, args.out)
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

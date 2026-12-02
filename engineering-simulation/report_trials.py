"""Regrade the six raw Codex responses and summarize the observed pilot."""

import argparse
from importlib import import_module
import json
from pathlib import Path

from run import CASE_MODULES, output_report, parse_submission


def summarize(record):
    trials = record["trials"]
    expected = {(case, number) for case in CASE_MODULES for number in range(1, 4)}
    observed = {(trial["case"], trial["attempt"]) for trial in trials}
    if observed != expected or len(trials) != len(expected):
        raise ValueError("Expected three uniquely numbered attempts per case.")

    attempts = []
    counts = {}
    for case, module in CASE_MODULES.items():
        engine = import_module(module)
        case_scores = {"passed": 0, "feasible": 0, "optimal": 0, "total": 3}
        for trial in sorted(trials, key=lambda item: item["attempt"]):
            if trial["case"] != case:
                continue
            verdict = {"case": case, "attempt": trial["attempt"]}
            try:
                candidate = parse_submission(trial["raw_answer"])
                result = engine.evaluate(candidate)
            except ValueError as error:
                verdict.update({
                    "passed": False, "feasible": False, "optimal": False,
                    "failed_checks": [str(error)],
                })
            else:
                verdict.update({
                    "parameters": candidate,
                    "passed": result["passed"],
                    "feasible": result["all_constraints_met"],
                    "optimal": result["optimal"],
                    "checks": result["checks"],
                    "failed_checks": [
                        check["name"] for check in result["checks"] if not check["passed"]
                    ],
                })
            attempts.append(verdict)
            for metric in ("passed", "feasible", "optimal"):
                case_scores[metric] += int(verdict[metric])
        counts[case] = case_scores
    return {"counts": counts, "attempts": attempts}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    record = json.loads(args.record.read_text(encoding="utf-8"))
    output_report(summarize(record), args.out)


if __name__ == "__main__":
    main()

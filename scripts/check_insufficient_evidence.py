
#!/usr/bin/env python3
"""Test PipelineDoctor's insufficient-evidence handling."""

import argparse
from pathlib import Path

from parse_logs import classify_signal, redact


def inspect_log(path):
    """Check whether a log contains a recognised diagnostic signal."""

    if not path.exists():
        return {
            "status": "INSUFFICIENT_EVIDENCE",
            "reason": "Log file is missing.",
            "lines": [],
        }

    raw = path.read_text(encoding="utf-8", errors="replace")
    lines = raw.splitlines()

    if not lines:
        return {
            "status": "INSUFFICIENT_EVIDENCE",
            "reason": "Log file is empty.",
            "lines": [],
        }

    hits = [
        (i + 1, line)
        for i, line in enumerate(lines)
        if classify_signal(line)
    ]

    if not hits:
        return {
            "status": "INSUFFICIENT_EVIDENCE",
            "reason": "No specific diagnostic error was identified.",
            "lines": [],
        }

    return {
        "status": "DIAGNOSTIC_EVIDENCE_FOUND",
        "reason": "Recognised diagnostic signals were found.",
        "lines": hits,
    }


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--input",
        required=True,
        help="Path to a test log file",
    )

    args = parser.parse_args()
    path = Path(args.input)

    result = inspect_log(path)

    print("\n========== PipelineDoctor Evidence Check ==========\n")
    print("Input:", path)
    print("Status:", result["status"])

    if result["status"] == "INSUFFICIENT_EVIDENCE":
        print("Failure family: UNDETERMINED")
        print("\nEvidence:")
        print(result["reason"])

        print("\nSuggested next step:")
        print(
            "Retrieve the complete failed-step log and inspect "
            "the termination context."
        )

    else:
        print("\nRecognised diagnostic evidence:")

        for line_number, line in result["lines"]:
            print(f"{line_number}: {redact(line)}")

        print(
            "\nNote: Evidence detection is not a final "
            "failure-family classification."
        )

    print("\n===================================================\n")


if __name__ == "__main__":
    main()

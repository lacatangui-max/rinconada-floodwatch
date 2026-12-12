
"""Small project-management utilities for the CS 3110 capstone."""

import argparse
import csv
import sys
from pathlib import Path


def score_risks(csv_path: str) -> int:
    """Read a risk register, calculate likelihood x impact, and print results."""
    path = Path(csv_path)

    if not path.is_file():
        print(f"ERROR: Risk register not found: {path}")
        return 1

    required = {
        "id",
        "risk",
        "likelihood",
        "impact",
        "response",
        "status",
    }

    try:
        with path.open("r", encoding="utf-8-sig", newline="") as file:
            reader = csv.DictReader(file)

            if not reader.fieldnames or not required.issubset(
                set(reader.fieldnames)
            ):
                print(
                    "ERROR: CSV must contain these columns: "
                    + ", ".join(sorted(required))
                )
                return 1

            rows = list(reader)

        if not rows:
            print("ERROR: Risk register contains no risks.")
            return 1

        scored = []

        for line_number, row in enumerate(rows, start=2):
            try:
                likelihood = int(row["likelihood"])
                impact = int(row["impact"])
            except (TypeError, ValueError):
                print(
                    f"ERROR: Invalid likelihood or impact on CSV row "
                    f"{line_number}."
                )
                return 1

            if not 1 <= likelihood <= 5 or not 1 <= impact <= 5:
                print(
                    f"ERROR: Likelihood and impact must be from 1 to 5 "
                    f"on CSV row {line_number}."
                )
                return 1

            scored.append(
                {
                    **row,
                    "likelihood": likelihood,
                    "impact": impact,
                    "score": likelihood * impact,
                }
            )

        scored.sort(key=lambda item: item["score"], reverse=True)

        print("Risk Register Scoring")
        print("Scale: Likelihood 1-5; Impact 1-5; Score = Likelihood x Impact")
        print()

        headers = (
            "ID",
            "Risk",
            "Likelihood",
            "Impact",
            "Score",
            "Response",
            "Status",
        )

        print(
            f"{headers[0]:<8} {headers[1]:<65} "
            f"{headers[2]:<11} {headers[3]:<7} "
            f"{headers[4]:<7} {headers[5]:<65} {headers[6]}"
        )
        print("-" * 175)

        for item in scored:
            print(
                f"{item['id']:<8} "
                f"{item['risk'][:64]:<65} "
                f"{item['likelihood']:<11} "
                f"{item['impact']:<7} "
                f"{item['score']:<7} "
                f"{item['response'][:64]:<65} "
                f"{item['status']}"
            )

        print()
        print(f"Total risks scored: {len(scored)}")
        print("Scoring complete.")

    except OSError as error:
        print(f"ERROR: Could not read risk register: {error}")
        return 1

    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="CS 3110 project-management toolkit."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    risk_parser = subparsers.add_parser(
        "risk",
        help="Score risks using likelihood multiplied by impact.",
    )
    risk_parser.add_argument("csv_path", help="Path to the risk register CSV.")

    args = parser.parse_args()

    if args.command == "risk":
        return score_risks(args.csv_path)

    return 0


if __name__ == "__main__":
    sys.exit(main())

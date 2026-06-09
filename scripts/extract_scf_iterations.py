#!/usr/bin/env python3

import json
import re
import sys
from collections import Counter
from pathlib import Path


ITERATION_RE = re.compile(
    r"^\s*@(?P<label>[A-Za-z0-9+\-]+)\s+iter\s+(?P<iteration>\d+):"
)


def extract_scf_iterations(output_file: Path) -> dict:
    """Extract numeric SCF iteration counts from a Psi4 output file.

    This ignores SAD guess lines such as:
        @RHF iter SAD:

    and counts numeric iteration lines such as:
        @RHF iter   1:
        @DF-RHF iter   1:
        @UHF iter   8:
    """
    total_iterations = 0
    counts_by_label = Counter()

    with output_file.open("r", encoding="utf-8", errors="replace") as infile:
        for line in infile:
            match = ITERATION_RE.match(line)

            if not match:
                continue

            label = match.group("label")

            total_iterations += 1
            counts_by_label[label] += 1

    return {
        "source_file": str(output_file),
        "total_numeric_iterations": total_iterations,
        "by_label": dict(sorted(counts_by_label.items())),
    }


def main() -> None:
    if len(sys.argv) not in (2, 3):
        print(
            "Usage: python extract_scf_iterations.py <output.dat> [output.json]",
            file=sys.stderr,
        )
        sys.exit(1)

    output_file = Path(sys.argv[1])

    if len(sys.argv) == 3:
        json_file = Path(sys.argv[2])
    else:
        json_file = output_file.with_name("scf_iterations.json")

    data = extract_scf_iterations(output_file)

    with json_file.open("w", encoding="utf-8") as outfile:
        json.dump(data, outfile, indent=2)

    print(f"Wrote {json_file}")
    print(f"Total numeric SCF iterations: {data['total_numeric_iterations']}")
    print("Counts by label:")
    for label, count in data["by_label"].items():
        print(f"  {label}: {count}")


if __name__ == "__main__":
    main()
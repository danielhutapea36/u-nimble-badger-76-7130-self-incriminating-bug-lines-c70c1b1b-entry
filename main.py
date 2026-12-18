"""Self-Incriminating Bug Lines entry.

Writes one funny bug-report subject line, in which the reporter is
obviously the one at fault, to /output/entry.txt (program/v1 harness).

The gate requires /output/entry.txt to be UTF-8 text of 1 to 200
characters, not only white space, so the line is validated before it is
written and the program exits non-zero rather than writing bad output.
"""

import os
import sys
from pathlib import Path

LINE = "Calendar deleted my birthday \u2014 I told it I was born yesterday"

# The harness reads /output/entry.txt; MAKEFUN_OUTPUT only exists so the
# entry can be run and tested locally where /output does not exist.
OUTPUT_PATH = Path(os.environ.get("MAKEFUN_OUTPUT", "/output/entry.txt"))

MAX_CHARS = 200


def validate(line: str) -> None:
    """Raise ValueError unless the line can pass the competition gate."""
    if not line or not line.strip():
        raise ValueError("line must not be empty or only white space")
    if len(line) > MAX_CHARS:
        raise ValueError(f"line is {len(line)} chars, over the {MAX_CHARS} limit")
    if "\n" in line or "\r" in line:
        raise ValueError("line must be a single line with no line breaks")


def main() -> int:
    try:
        validate(LINE)
    except ValueError as exc:
        print(f"invalid entry line: {exc}", file=sys.stderr)
        return 1
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(LINE, encoding="utf-8")
    print(LINE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

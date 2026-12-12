#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Write one line: a dog's Yelp review of living with its owner.

The line won a 20-candidate pairwise gate (see BUILD-BRIEF.md): during
thunder the owner builds a blue blanket fort and hides behind the dog,
who calmly invoices for guard duty in cheese. It reverses the stock
thunder-fear premise, pins one household ritual, and closes with a
reviewer verdict — cowardly management, excellent benefits, would
protect him again.

Output contract (RULES.txt): one line of 1-199 UTF-8 characters, not
only whitespace, written to /output/entry.txt. The line is also printed.
"""

import os
import sys
from pathlib import Path

LINE = (
    "★★★★☆ During thunder, he builds us a blue blanket fort, hides "
    "behind me, and pays his guard in cheese — cowardly management, "
    "excellent benefits, would protect him again."
)

MAX_CHARS = 199

# Gate guard, checked at import: the sealed scorer rejects anything over
# 199 characters, so a future edit to LINE must fail loudly here (and in
# validate() below) rather than silently producing an invalid entry.
# Current line: 169 characters, stars and em dash included.
assert len(LINE) <= MAX_CHARS, f"LINE is {len(LINE)} chars, cap is {MAX_CHARS}"
assert "\n" not in LINE and "\r" not in LINE, "LINE must stay a single line"


def star_rating(line: str) -> int:
    """Filled stars in the leading Yelp rating, e.g. '★★★★☆' -> 4.

    A Yelp review without its rating reads as a plain sentence, so the
    rating is part of the entry's contract, not decoration: validate()
    requires exactly five star glyphs up front with at least one filled.
    """
    head = line.split(" ", 1)[0]
    if len(head) != 5 or any(ch not in "★☆" for ch in head):
        raise ValueError(f"line must open with a five-star rating, got {head!r}")
    return head.count("★")


def validate(line: str) -> None:
    if not line.strip():
        raise ValueError("line is empty or only whitespace")
    if "\n" in line or "\r" in line:
        raise ValueError("line must be a single line")
    if len(line) > MAX_CHARS:
        raise ValueError(f"line is {len(line)} characters, over the {MAX_CHARS} limit")
    if star_rating(line) == 0:
        raise ValueError("rating has no filled stars; the verdict needs a score")
    if not line.rstrip().endswith("."):
        raise ValueError("review must close with a full stop, like a posted review")
    line.encode("utf-8")  # must be valid UTF-8 text


def main() -> int:
    try:
        validate(LINE)
        out = Path(os.environ.get("ENTRY_OUTPUT", "/output/entry.txt"))
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(LINE + "\n", encoding="utf-8")
        # Round-trip verify: what the judge reads is exactly the gated line.
        written = out.read_text(encoding="utf-8").rstrip("\n")
        validate(written)
        if written != LINE:
            raise ValueError("round-trip mismatch: file content differs from LINE")
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(LINE)
    return 0


if __name__ == "__main__":
    sys.exit(main())

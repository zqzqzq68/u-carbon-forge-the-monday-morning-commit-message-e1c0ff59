#!/usr/bin/env python3
"""The Monday Morning Commit Message.

A make.fun program/v1 entry. The program writes exactly one sentence,
in the voice of a git commit message, explaining why production broke
on Monday morning, to /output/entry.txt.

The sentence is picked deterministically from a small list of candidates
I wrote for this bounty. Each candidate is scored against the judge's
published brief, most important first:

  1. it reads as a git commit message that plainly explains why
     production broke on Monday morning;
  2. it earns a laugh through surprise, a sharp reversal or a
     well-aimed exaggeration;
  3. the excuse stays plausible, the kind of thing an engineer would
     actually type in a panic on Monday morning;
  4. it reaches the joke quickly and stays readable in one glance;
  5. it feels new, not a retelling of the oldest excuse in the book.

The winner is the highest score; a tie goes to the shorter text, so the
output is the same on every run: no network, no randomness, no clock,
no input files, no environment. The gate needs 1 to 200 UTF-8
characters, not only white space, and the program enforces that itself
before it writes anything.
"""

from __future__ import annotations

import sys
from pathlib import Path

OUTPUT_PATH = Path("/output/entry.txt")

# (sentence, score out of 10 against the judge's brief)
CANDIDATES: tuple[tuple[str, int], ...] = (
    # The pick. A Friday hotfix with a weekend-only lifespan expiring
    # exactly on schedule is a plain cause of a Monday-morning break,
    # and the reversal -- it did exactly what it was meant to do, and
    # that is the disaster -- is the whole joke, landed in one clause.
    (
        "fix: prod broke Monday because Friday's hotfix was only "
        "meant to last the weekend, and it did",
        9,
    ),
    # Plausible and funny, but it explains why nobody answered the
    # page, not why production broke in the first place.
    (
        "fix: prod died Monday because the on-call rotation still "
        "pointed at the engineer who quit in March",
        7,
    ),
    # A sharp image, but a cron that deletes the database is a bigger
    # stretch to believe than a hotfix that simply ran out of time.
    (
        "hotfix: the weekend cron cleaned the production database "
        "instead of the cache, right on schedule",
        6,
    ),
)


def pick_entry(candidates: tuple[tuple[str, int], ...]) -> str:
    """Return the best-scoring candidate; ties go to the shorter text."""
    best_text = ""
    best_score = -1
    for text, score in candidates:
        if score > best_score or (
            score == best_score and len(text) < len(best_text)
        ):
            best_text, best_score = text, score
    return best_text


def check_gate(text: str) -> None:
    """Enforce the competition's gate: 1-200 chars, not only whitespace."""
    if not 1 <= len(text) <= 200:
        raise ValueError(
            f"entry must be 1-200 characters, got {len(text)}"
        )
    if not text.strip():
        raise ValueError("entry must not be only white space")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single sentence on one line")


def main() -> int:
    text = pick_entry(CANDIDATES)
    check_gate(text)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(text, encoding="utf-8")
    # Read the file back and confirm it holds exactly the picked
    # sentence: a partial write or an encoding surprise in the grading
    # sandbox must fail loudly here, not ship a broken entry.
    written = OUTPUT_PATH.read_text(encoding="utf-8")
    if written != text:
        raise ValueError(
            "read-back mismatch: /output/entry.txt differs from the "
            "picked sentence"
        )
    print(text)
    print(f"({len(text)} characters -> {OUTPUT_PATH})", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

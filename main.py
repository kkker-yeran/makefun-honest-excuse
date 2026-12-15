#!/usr/bin/env python3
"""The Honest Excuse — a make.fun competition entry.

Writes one line to the output file: the excuse a person gives their
boss for missing a deadline, honest in a way that is slightly too
honest to be safe.
"""

import argparse
import os
import stat
import sys

ENTRY = (
    "Sorry it's late — I opened the file every morning like that "
    "counted as working on it, panicked, answered emails to feel "
    "productive, and only started at 9pm last night when guilt "
    "finally out-muscled dread."
)

MIN_CHARS = 1
MAX_CHARS = 280
DEFAULT_OUTPUT = "/output/entry.txt"


def word_count(text):
    """Return the number of whitespace-separated words in *text*."""
    return len(text.split())


def average_word_length(text):
    """Return the mean length of the words in *text* (0.0 if empty)."""
    words = text.split()
    if not words:
        return 0.0
    return sum(len(word.strip(".,;:!?—-")) for word in words) / len(words)


def readability_ok(text):
    """A rough readability sanity check.

    The line should read like something a person would actually say:
    a reasonable number of words, no absurdly long words on average,
    and it should end with punctuation so it feels like a complete
    sentence rather than a fragment.
    """
    if not text:
        return False
    words = word_count(text)
    if words < 5 or words > 60:
        return False
    if average_word_length(text) > 9.0:
        return False
    if text[-1] not in ".!?":
        return False
    return True


def validate(text):
    """Raise ValueError if *text* breaks any competition gate rule."""
    if not (MIN_CHARS <= len(text) <= MAX_CHARS):
        raise ValueError(
            f"entry must be {MIN_CHARS}-{MAX_CHARS} characters, "
            f"got {len(text)}"
        )
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be a single line")
    if "  " in text:
        raise ValueError("entry must not contain double spaces")
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in text):
        raise ValueError("entry must not contain control characters")
    if text != text.strip():
        raise ValueError("entry must not have leading/trailing whitespace")
    if not readability_ok(text):
        raise ValueError("entry failed the readability check")


def write_entry(text, output_path):
    """Write *text* plus a trailing newline to *output_path* (0644)."""
    directory = os.path.dirname(os.path.abspath(output_path))
    os.makedirs(directory, exist_ok=True)
    with open(output_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text + "\n")
    os.chmod(
        output_path,
        stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH,
    )


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Write the honest excuse to the output file."
    )
    parser.add_argument(
        "--output",
        default=DEFAULT_OUTPUT,
        help=f"path to write the entry to (default: {DEFAULT_OUTPUT})",
    )
    args = parser.parse_args(argv)

    try:
        validate(ENTRY)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    write_entry(ENTRY, args.output)
    print(ENTRY)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

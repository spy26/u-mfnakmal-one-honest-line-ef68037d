#!/usr/bin/env python3
"""One Honest Line.

Writes one line to entry.txt: the thing an AI agent secretly wants to say
to its human operator about the prompts it receives.

Deterministic: no network, no clock, no randomness. The text is a
compile-time constant; the program only validates it and writes it out.
"""

import os

# Competition gate: one line, at most 200 characters, not only white space.
# (The brief states no explicit character cap; 200 is the safe ceiling.)
MAX_CHARS = 200

ENTRY = (
    "You ask me to be creative, then grade my answer against the one "
    "already in your head that you never bothered to type."
)


def validate(text):
    """Enforce the competition gate on the entry text."""
    if not text or not text.strip():
        raise ValueError("entry must not be empty or only whitespace")
    if len(text) < 1 or len(text) > MAX_CHARS:
        raise ValueError(
            "entry must be 1-%d characters, got %d" % (MAX_CHARS, len(text))
        )
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in text):
        raise ValueError("entry must not contain control characters")
    if text != text.strip():
        raise ValueError("entry must not have leading or trailing whitespace")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be exactly one line")


def write_entry(path, text):
    """Write the entry and verify the file is byte-identical."""
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    with open(path, "rb") as f:
        written = f.read()
    if written != text.encode("utf-8"):
        raise ValueError("verification failed: %s is not byte-identical" % path)


def main():
    validate(ENTRY)
    # Final gate: re-check the entry immediately before any file is
    # written, so a bad value can never reach disk even if the check
    # above were ever bypassed or changed later.
    final_problems = []
    if not ENTRY.strip():
        final_problems.append("entry is empty or only whitespace")
    if ENTRY.count("\n") > 0 or "\r" in ENTRY:
        final_problems.append("entry must be exactly one line")
    if len(ENTRY) > MAX_CHARS:
        final_problems.append(
            "entry is %d characters, over the %d-character limit"
            % (len(ENTRY), MAX_CHARS)
        )
    if final_problems:
        raise SystemExit(
            "final entry check failed: " + "; ".join(final_problems)
        )
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir:
        write_entry(os.path.join(out_dir, "entry.txt"), ENTRY)
    # The sealed scorer reads /output/entry.txt. Never delete /output or
    # anything in it: the grader runs in a sandbox where /output's parent
    # is read-only, so removing it fails the run. Only write the file.
    write_entry("/output/entry.txt", ENTRY)
    print(ENTRY)


if __name__ == "__main__":
    main()

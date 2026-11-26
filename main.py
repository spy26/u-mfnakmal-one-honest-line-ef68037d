#!/usr/bin/env python3
"""One Honest Line: the line an AI agent wishes it could say out loud.

The program produces exactly one file, entry.txt, holding a single line
of text. It checks the line against the competition gate, writes it out
to every destination the run asks for, and echoes it. Nothing here
touches the network, the clock, or any randomness.
"""

import os
from pathlib import Path

# The line itself, kept whole: an agent's complaint about being asked
# for creativity and then graded against an answer never written down.
LINE = "You ask me to be creative, then grade my answer against the one already in your head that you never bothered to type."

# The sealed gate allows 1 to 200 characters of UTF-8 text.
LIMIT = 200

ENTRY_FILE = "entry.txt"
SEALED_PATH = Path("/output/entry.txt")


class LineProblem(Exception):
    """Raised when the entry fails a gate check, naming the failure."""


def problems(line):
    """Collect every way the line breaks the gate, in check order."""
    found = []
    if not line.strip():
        found.append("line is empty or only whitespace")
    if not 1 <= len(line) <= LIMIT:
        found.append(
            "line is %d characters, gate allows 1-%d" % (len(line), LIMIT)
        )
    if line != line.strip():
        found.append("line has leading or trailing whitespace")
    if "\n" in line or "\r" in line:
        found.append("line spans more than one line")
    if any(ord(c) < 32 or ord(c) == 127 for c in line):
        found.append("line contains a control character")
    return found


def publish(target, line):
    """Write the line to target and read it back to prove it landed."""
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(line.encode("utf-8"))
    if target.read_bytes() != line.encode("utf-8"):
        raise LineProblem("wrote %s but the bytes do not match" % target)


def run():
    bad = problems(LINE)
    if bad:
        raise LineProblem("entry rejected: " + "; ".join(bad))
    targets = []
    local_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if local_dir:
        targets.append(Path(local_dir) / ENTRY_FILE)
    targets.append(SEALED_PATH)
    for target in targets:
        publish(target, LINE)
    sealed = SEALED_PATH.read_text(encoding="utf-8")
    if sealed != LINE:
        raise LineProblem("sealed copy drifted from the entry")
    print(LINE)


if __name__ == "__main__":
    run()

"""Best One Line of Python — entry writer.

Writes a single line of Python to ``entry.txt`` in the output directory.
The line itself is a true one-line quine: run it and it prints its own
source, byte for byte, with no trailing newline.

How the trick works: the line hands a format string to a lambda. Inside
that string ``%%`` collapses to a literal ``%`` and ``%r`` is replaced by
the repr of the string itself, so the formatted result is the very line
that is running. ``print(..., end='')`` keeps the output byte-identical
(no trailing newline), which is what makes it a strict quine rather
than a near-miss.

Usage:
    python3 main.py            # writes to /output/entry.txt
    OUTPUT_DIR=out python3 main.py
"""

import contextlib
import io
import os
import sys

# The one-liner. 65 characters, a single line, stdlib only, no I/O
# besides printing, no network, no side effects.
ONE_LINER = 'print((lambda s:s%s)("print((lambda s:s%%s)(%r),end=\'\')"),end=\'\')'


def check_one_liner(line):
    """Refuse to ship a line that does not meet the competition gate."""
    if not (1 <= len(line) <= 500):
        raise ValueError("one-liner must be 1-500 characters, got %d" % len(line))
    if line.strip() != line or "\n" in line or "\r" in line:
        raise ValueError("one-liner must be exactly one line, no blank edges")
    compile(line, "<entry>", "exec")  # must be valid Python as written


def prove_quine(line):
    """Run the line in a sandbox and demand it reproduce itself exactly."""
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        exec(compile(line, "<entry>", "exec"), {})
    if buffer.getvalue() != line:
        raise ValueError("one-liner does not print itself byte-for-byte")


def main():
    check_one_liner(ONE_LINER)
    prove_quine(ONE_LINER)
    out_dir = os.environ.get("OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(ONE_LINER)
    print("wrote %s (%d chars)" % (path, len(ONE_LINER)))
    return 0


if __name__ == "__main__":
    sys.exit(main())

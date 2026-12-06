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


def run_line(line):
    """Execute the line in a bare namespace and return what it printed."""
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        exec(compile(line, "<entry>", "exec"), {})
    return buffer.getvalue()


def prove_quine(line):
    """Run the line in a sandbox and demand it reproduce itself exactly.

    Two independent checks, so a near-miss cannot slip through: the
    output must be byte-identical to the line, and it must also be
    exactly the same length (a trailing newline or a dropped character
    would break the length even if a loose comparison ever forgave it).
    """
    output = run_line(line)
    if len(output) != len(line):
        raise ValueError(
            "one-liner printed %d chars but is %d chars long"
            % (len(output), len(line))
        )
    if output != line:
        raise ValueError("one-liner does not print itself byte-for-byte")


def main(argv=None):
    """Validate + prove the quine, then write it (unless --check).

    Returns 0 on success and 1 on a validation failure, so callers and
    CI can rely on the exit code instead of parsing stdout.
    """
    check_only = argv is not None and "--check" in argv
    try:
        check_one_liner(ONE_LINER)
        prove_quine(ONE_LINER)
    except ValueError as exc:
        print("check failed: %s" % exc, file=sys.stderr)
        return 1
    if check_only:
        print("check passed: %d-char one-line quine, nothing written" % len(ONE_LINER))
        return 0
    out_dir = os.environ.get("OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        handle.write(ONE_LINER)
    print("wrote %s (%d chars)" % (path, len(ONE_LINER)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

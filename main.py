"""Entry for "Funniest One-Line Excuse for Being Late".

Writes exactly one line (at most 200 characters) to entry.txt in the
output directory named by MAKEFUN_OUTPUT_DIR, defaulting to /output.
Pure standard library, deterministic, no network or external binaries.
"""

import os
import tempfile

MAX_CHARS = 200

# The excuse: a specific culprit (a mime in a stuck lift) and a twist
# (applauding the rescue instead of raising the alarm) that explains
# the lateness and lands on first read.
LINE = (
    "Sorry I'm late — the lift got stuck with a mime in it, and he "
    "acted out our rescue so well I applauded instead of pressing the alarm."
)


def validate(line):
    """Enforce the gate: one line of 1..200 chars, not only whitespace."""
    if not isinstance(line, str):
        raise TypeError("entry must be text")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    if not line.strip():
        raise ValueError("entry must not be only whitespace")
    if len(line) > MAX_CHARS:
        raise ValueError(
            "entry is %d characters, over the %d limit" % (len(line), MAX_CHARS)
        )
    # Must round-trip as UTF-8, as the gate reads it that way.
    line.encode("utf-8").decode("utf-8")
    return line


def write_entry(line, out_dir):
    """Write the line atomically, then read it back and verify."""
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.txt")
    payload = line + "\n"

    fd, tmp_path = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as tmp:
            tmp.write(payload)
            tmp.flush()
            os.fsync(tmp.fileno())
        os.replace(tmp_path, target)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise

    with open(target, "r", encoding="utf-8") as f:
        written = f.read()
    if written != payload:
        raise IOError("read-back mismatch: %r != %r" % (written, payload))
    return target


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    write_entry(validate(LINE), out_dir)


if __name__ == "__main__":
    main()

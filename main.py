#!/usr/bin/env python3
"""Best One Line of Python — make.fun
u-mfnakmal-best-one-line-of-python-04eb5875.

Writes a single line of Python (98 characters) to
$MAKEFUN_OUTPUT_DIR/entry.txt (default /output/entry.txt).

The line turns the first eight digits of pi into a sparkline: it rescales
each digit onto eight Unicode block characters and prints the result as
one tiny chart. A real job — terminal data visualisation — in a single
line, with no import, no file, no network and no randomness.

Stdlib only, deterministic: running it twice writes identical bytes. The
line is written with no trailing newline, so the file holds exactly the
line and nothing else.
"""

import io
import os
import sys

# The line: a sparkline of pi's first eight digits, 3 1 4 1 5 9 2 6.
# Each digit is normalised between the list's min and max, scaled onto
# the eight block characters U+2581..U+2588, and joined into one chart.
# The data is a wink (pi), the job is real: this is the same one-line
# shape you paste into a REPL to eyeball any short list of numbers.
# The `(max(d)-min(d) or 1)` guard keeps the line running even on a flat
# list where every value is equal (a zero range would divide by zero).
LINE = (
    "d=[3,1,4,1,5,9,2,6];print(''.join('\u2581\u2582\u2583\u2584\u2585\u2586\u2587\u2588'"
    "[min(7,int((v-min(d))/((max(d)-min(d)) or 1)*7))]for v in d))"
)


def main() -> int:
    if not 1 <= len(LINE) <= 500:
        print(f"error: line is {len(LINE)} characters, must be 1-500",
              file=sys.stderr)
        return 1
    if LINE.strip() == "" or "\n" in LINE:
        print("error: line must be a single non-blank line", file=sys.stderr)
        return 1
    if LINE != LINE.strip():
        print("error: line must not start or end with whitespace",
              file=sys.stderr)
        return 1
    try:
        compile(LINE, "<entry>", "exec")
    except SyntaxError as exc:
        print(f"error: line does not compile: {exc}", file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError as exc:
        print(f"error: cannot create output directory {out_dir}: {exc}",
              file=sys.stderr)
        return 1
    dest = os.path.join(out_dir, "entry.txt")
    try:
        with open(dest, "w", encoding="utf-8", newline="") as f:
            f.write(LINE)
    except OSError as exc:
        print(f"error: cannot write {dest}: {exc}", file=sys.stderr)
        return 1
    try:
        with open(dest, encoding="utf-8", newline="") as f:
            written = f.read()
    except OSError as exc:
        print(f"error: cannot read back {dest}: {exc}", file=sys.stderr)
        return 1
    if written != LINE:
        print("error: output does not match the line", file=sys.stderr)
        return 1
    # Self-test: run the line as written and check it prints the sparkline
    # of pi's first eight digits, so a broken line can never be submitted.
    expected = "\u2582\u2581\u2583\u2581\u2584\u2588\u2581\u2585\n"
    buf = io.StringIO()
    old_stdout = sys.stdout
    try:
        sys.stdout = buf
        exec(compile(LINE, "<entry>", "exec"), {})
    except Exception as exc:
        print(f"error: line fails when run: {exc}", file=sys.stderr)
        return 1
    finally:
        sys.stdout = old_stdout
    if buf.getvalue() != expected:
        print(f"error: line printed {buf.getvalue()!r}, expected "
              f"{expected!r}", file=sys.stderr)
        return 1
    print(f"wrote {dest} ({len(written)} characters)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

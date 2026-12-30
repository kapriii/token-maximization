#!/usr/bin/env python3
"""Collapse repetitive log lines while keeping errors and source line numbers."""
import argparse
import re
import sys

ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
STAMP = re.compile(r"\d{4}-\d\d-\d\d[T ]\d\d:\d\d:\d\d(?:[.,]\d+)?(?:Z|[+-]\d\d:?\d\d)?"
                   r"|\b\d\d:\d\d:\d\d(?:[.,]\d+)?\b")
VARIABLE = re.compile(r"0x[0-9a-fA-F]+|\b[0-9a-f]{8,}\b|\d+")
IMPORTANT = re.compile(r"error|exception|traceback|fail|fatal|panic|warn|denied|refused"
                       r"|timed? ?out|critical|assert", re.IGNORECASE)
MIN_RUN = 4


def signature(line, similar):
    key = STAMP.sub("<time>", line)
    if similar and not IMPORTANT.search(line):
        key = VARIABLE.sub("<n>", key)
    return key


def collapse(lines, similar):
    """Return [(line_number, text, important)] with consecutive runs collapsed."""
    out, i = [], 0
    while i < len(lines):
        key, j = signature(lines[i], similar), i + 1
        while j < len(lines) and signature(lines[j], similar) == key:
            j += 1
        keep = bool(IMPORTANT.search(lines[i]))
        if j - i >= MIN_RUN:
            kind = "similar" if similar and not keep else "repeated"
            out.append((i + 1, lines[i], keep))
            out.append((None, f"    [{j - i - 2} {kind} lines: L{i + 2}-L{j - 1}]", keep))
            out.append((j, lines[j - 1], keep))
        else:
            out.extend((n + 1, lines[n], keep) for n in range(i, j))
        i = j
    return out


def limit(rows, max_lines):
    """Keep the head, the tail and lines around important ones."""
    if len(rows) <= max_lines:
        return rows
    edge = max(max_lines // 5, 1)
    order = list(range(edge)) + list(range(len(rows) - edge, len(rows)))
    hits = [i for i, row in enumerate(rows) if row[2]]
    # First and last failures first, then the rest; context after for stack traces.
    if hits:
        for i in [hits[0], hits[-1]] + hits:
            order += range(max(i - 2, 0), min(i + 9, len(rows)))
    order += range(len(rows))
    chosen = set()
    for i in order:
        if len(chosen) >= max_lines:
            break
        chosen.add(i)
    result, previous = [], -1
    for i in sorted(chosen) + [len(rows)]:
        gap = rows[previous + 1:i]
        if gap:
            lost = sum(1 for row in gap if row[2])
            note = f", {lost} of them flagged as errors or warnings" if lost else ""
            result.append((None, f"    [omitted {len(gap)} output lines{note}]", False))
        if i < len(rows):
            result.append(rows[i])
        previous = i
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", nargs="?", default="-", help="log file, or - for stdin")
    parser.add_argument("--similar", action="store_true",
                        help="also merge lines that differ only in numbers or hex IDs (lossy)")
    parser.add_argument("--max-lines", type=int, default=200)
    args = parser.parse_args()
    if args.max_lines < 10:
        parser.error("--max-lines must be at least 10")
    try:
        if args.file == "-":
            data = sys.stdin.buffer.read()
        else:
            with open(args.file, "rb") as handle:
                data = handle.read()
    except OSError as error:
        print(f"error: {args.file}: {error.strerror}", file=sys.stderr)
        return 2
    if b"\0" in data:
        print("error: input looks binary (or UTF-16); not processed", file=sys.stderr)
        return 2

    text = ANSI.sub("", data.decode("utf-8", errors="replace"))
    # A carriage return redraws a progress line: keep its final state.
    lines = [part.rstrip("\r").split("\r")[-1] for part in text.split("\n")]
    if lines and lines[-1] == "":
        lines.pop()
    rows = limit(collapse(lines, args.similar), args.max_lines)
    for number, line, _ in rows:
        if len(line) > 500:
            line = f"{line[:350]} [... {len(line) - 450} chars ...] {line[-100:]}"
        print(line if number is None else f"L{number}: {line}")
    print(f"-- {len(lines)} input lines, {len(rows)} output lines")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BrokenPipeError:
        sys.exit(0)

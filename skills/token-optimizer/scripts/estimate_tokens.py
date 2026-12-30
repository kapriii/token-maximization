#!/usr/bin/env python3
"""Rough token estimate for text files and directories. Not a tokenizer."""
import argparse
import os
import sys

SKIP_DIRS = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build"}
MAX_BYTES = 5_000_000


def estimate(text):
    # Heuristic: ~3.7 ASCII characters or ~1.5 non-ASCII characters per token.
    ascii_chars = sum(1 for c in text if c < "\x80")
    return round(ascii_chars / 3.7 + (len(text) - ascii_chars) / 1.5)


def read_text(path):
    """Return (text, None) or (None, reason)."""
    try:
        if not os.path.isfile(path):
            return None, "not a regular file"
        if os.path.getsize(path) > MAX_BYTES:
            return None, "larger than 5 MB"
        with open(path, "rb") as handle:
            data = handle.read()
        if b"\0" in data:
            return None, "binary"
        return data.decode("utf-8"), None
    except UnicodeDecodeError:
        return None, "not UTF-8"
    except OSError as error:
        return None, error.strerror or str(error)


def walk(path):
    if not os.path.isdir(path):
        yield path
        return
    for root, dirs, files in os.walk(path):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(files):
            yield os.path.join(root, name)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+")
    parser.add_argument("--top", type=int, default=15, help="largest files to list")
    args = parser.parse_args()

    rows, skipped, missing = [], [], []
    for path in args.paths:
        if not os.path.exists(path):
            missing.append(path)
            continue
        for item in walk(path):
            text, reason = read_text(item)
            if reason:
                skipped.append((item, reason))
            else:
                rows.append((estimate(text), item))

    for path in missing:
        print(f"error: not found: {path}", file=sys.stderr)
    rows.sort(key=lambda row: (-row[0], row[1]))
    for tokens, item in rows[: max(args.top, 0)]:
        print(f"{tokens:>9}  {item}")
    total = sum(row[0] for row in rows)
    print(f"Estimated total: ~{total} tokens in {len(rows)} file(s); "
          f"treat as roughly {round(total * 0.75)}-{round(total * 1.25)}.")
    if skipped:
        shown = "; ".join(f"{p} ({r})" for p, r in skipped[:5])
        print(f"Skipped {len(skipped)}: {shown}")
    return 1 if missing or (skipped and not rows) else 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Mechanical checks for Skills and instruction files. Standard library only."""
import argparse
import os
import re
import sys

ALLOWED = {"name", "description", "license", "allowed-tools", "metadata", "compatibility"}
LINK = re.compile(r"\]\(([^)\s]+)\)")
CODE_PATH = re.compile(r"(?<![\w/.}-])((?:scripts|references|assets)/[\w./-]+\.\w+)")


def tokens(text):
    ascii_chars = sum(1 for c in text if c < "\x80")
    return round(ascii_chars / 3.7 + (len(text) - ascii_chars) / 1.5)


def frontmatter(text):
    """Return (fields, body). Reads top-level keys only; fields is None if absent."""
    match = re.match(r"---\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|$)", text, re.DOTALL)
    if not match:
        return None, text
    fields, key = {}, None
    for line in match.group(1).splitlines():
        top = re.match(r"([A-Za-z][\w-]*):\s*(.*)$", line)
        if top:
            key, value = top.group(1), top.group(2).strip()
            fields[key] = "" if value in (">", "|", ">-", "|-") else value.strip("\"'")
        elif key and line.startswith((" ", "\t")):
            fields[key] = (fields[key] + " " + line.strip()).strip()
    return fields, text[match.end():]


def check_frontmatter(path, fields, errors):
    if fields is None:
        errors.append(f"{path}: missing frontmatter")
        return
    name, description = fields.get("name", ""), fields.get("description", "")
    folder = os.path.basename(os.path.dirname(os.path.abspath(path)))
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) or len(name) > 64:
        errors.append(f"{path}: invalid or missing name '{name}'")
    elif name != folder:
        errors.append(f"{path}: name '{name}' differs from folder '{folder}'")
    if not description:
        errors.append(f"{path}: missing description")
    elif len(description) > 1024 or "<" in description or ">" in description:
        errors.append(f"{path}: description over 1024 characters or has angle brackets")
    for extra in sorted(set(fields) - ALLOWED):
        errors.append(f"{path}: key '{extra}' is not in the portable Agent Skills set")


def check_references(path, text, errors):
    base = os.path.dirname(os.path.abspath(path))
    targets = {t.split("#")[0] for t in LINK.findall(text)
               if not re.match(r"[a-z]+:|#", t)}
    if os.path.basename(path) == "SKILL.md":
        targets |= set(CODE_PATH.findall(text))
    for target in sorted(filter(None, targets)):
        if not os.path.exists(os.path.join(base, target)):
            errors.append(f"{path}: broken reference '{target}'")


def collect(root):
    if os.path.isfile(root):
        return [root]
    found = []
    for base, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in {".git", "node_modules"})
        found += [os.path.join(base, f) for f in sorted(files)
                  if f == "SKILL.md" or f == "CLAUDE.md"
                  or (f.endswith(".md") and os.path.basename(base) == "references")]
    return found


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path")
    args = parser.parse_args()
    files = collect(args.path) if os.path.exists(args.path) else []
    if not files:
        print(f"error: no instruction files found at {args.path}", file=sys.stderr)
        return 2

    errors, warnings, seen = [], [], {}
    for path in files:
        try:
            with open(path, encoding="utf-8-sig") as handle:
                text = handle.read()
        except (OSError, UnicodeDecodeError) as error:
            errors.append(f"{path}: cannot read ({error})")
            continue
        fields, body = frontmatter(text)
        if os.path.basename(path) == "SKILL.md":
            check_frontmatter(path, fields, errors)
            described = tokens((fields or {}).get("description", ""))
            print(f"{path}: description ~{described}, body ~{tokens(body)} tokens")
            if len(body.splitlines()) > 500:
                warnings.append(f"{path}: body over 500 lines; move detail to references/")
        else:
            print(f"{path}: ~{tokens(text)} tokens")
        check_references(path, text, errors)

        start = text[: len(text) - len(body)].count("\n")
        fenced = False
        for number, line in enumerate(body.splitlines(), start + 1):
            if line.lstrip().startswith("```"):
                fenced = not fenced
                continue
            key = " ".join(line.lstrip(" -*0123456789.").lower().split())
            if not fenced and len(key) >= 40:
                seen.setdefault(key, []).append(f"{path}:{number}")

    warnings += [f"repeated line at {', '.join(places)}"
                 for places in seen.values() if len(places) > 1]
    for item in errors:
        print(f"ERROR {item}")
    for item in warnings:
        print(f"WARN  {item}")
    print(f"{len(errors)} error(s), {len(warnings)} warning(s). Token counts are estimates.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())

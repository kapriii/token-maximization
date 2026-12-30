---
name: context-engineering
description: Retrieves only the information a task needs. Use when exploring a large codebase or document set, reading large files or long logs, compressing repetitive output, or choosing how to manage context during long tool-heavy work.
license: MIT
metadata:
  attribution: "Adapted from claude-context-optimizer, Copyright (c) 2026 Egor Fedorov, MIT"
---

# Context Engineering

## Retrieve

1. State what you need to find before searching.
2. Search (grep, glob, symbol or heading search), then read the matching line ranges with enough surrounding code to understand them.
3. Read the whole file when it is small, when you will rewrite it, or when behaviour depends on the whole of it.
4. Reuse what is already in context. Re-read if the file may have changed (your edits, commands, formatters, git, the user) or the content has left context.
5. Stop once the evidence answers the question. Before claiming something does not exist, widen the search.

## Logs and large output

Filter at the source when possible. For a saved log, run `python3 scripts/compress_log.py FILE` from this skill's folder; output keeps source line numbers. Open the original lines before drawing conclusions from anything collapsed or omitted.

## Keep evidence

Cite `path:line`, URL or page for findings. Quote errors exactly.

## Priority

Current request and constraints, then code or text being changed, then direct dependencies and tests, then background.

For long sessions, subagents or choosing between compaction and a fresh start, read [references/techniques.md](references/techniques.md).

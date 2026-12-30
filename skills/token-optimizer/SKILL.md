---
name: token-optimizer
description: Measures or estimates token use and cuts waste in replies and tool output. Use when the user asks how many tokens something takes, why context or usage limits fill quickly, or how to make responses and tool results shorter, or asks to sharpen a vague prompt.
license: MIT
metadata:
  attribution: "Adapted from claude-context-optimizer, Copyright (c) 2026 Egor Fedorov, MIT"
---

# Token Optimizer

## Measure

1. Prefer exact figures the environment reports (`/context` or `/usage` in Claude Code, API `usage` fields, the API token counter).
2. Otherwise estimate and label it an estimate. For files, run `python3 scripts/estimate_tokens.py PATH...` from this skill's folder.
3. Without code execution: about 4 characters per token for English, fewer for code and non-Latin scripts. Give a range.

## Diagnose

Name the largest sources first: long history re-sent each turn, large files or attachments, verbose command output, repeated reads or retries, oversized instruction files, unused MCP tools. Report only what you can observe.

## Reduce

- Replies: answer first; no restated question, repeated summary or unrequested alternatives. Show changed code, not whole unchanged files, unless a full file is requested.
- Commands: use quiet or filter flags, and limit matches. Keep exit status, first error, file and line, and failure counts.
- Retries: after a failure, change something based on new evidence before trying again.
- Tool calls: skip those whose result would not change what you do next.

## Sharpen a prompt

Rewrite with goal, context, exact scope, constraints, what done looks like and output format, as short as the task allows. Ask at most one question, for an essential unknown. Do not do the task unless asked.

## Claims

State savings only as before and after measurements or clearly labelled estimates. Never promise a percentage, and never claim control over hidden reasoning. Keep verification, safety notes and requested detail even when they cost tokens.

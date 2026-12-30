---
name: context-optimizer
description: Keeps conversation and project state compact. Use to hand off or summarize a session, continue in a new chat, digest a long document for further work, or turn repeatedly pasted background into reusable Project instructions or CLAUDE.md.
license: MIT
metadata:
  attribution: "Adapted from claude-context-optimizer, Copyright (c) 2026 Egor Fedorov, MIT"
---

# Context Optimizer

Write in the user's language. Keep what changes the next action; drop the rest.

## Always preserve

Exact names, numbers, paths, versions, commands and error messages; constraints and preferences; decisions with a short reason; failed attempts and why they failed; open questions. Never turn a guess into a fact. Mark anything unverified.

## Drop

Greetings, superseded drafts, resolved detours, repeated statements, and file or log contents that can be reopened by path. If a newer decision replaces an older one, keep the newer and note the change only if it prevents a repeat mistake.

## Session handoff

One code block, about 300 words; go longer rather than lose an item from "Always preserve".

- **Goal**
- **Decisions** (with reasons)
- **Current state** (what exists, where, what was verified)
- **Failed** (tried and why not)
- **Next step** and open questions
- **Constraints**

Offer a handoff unprompted at most once, only when a long conversation reaches a natural break. In Claude Code, mention that `/compact` keeps working in place; `/clear` plus the handoff gives a clean start.

## Long document digest

For continued work, record: what it is; a section map with page or line references; key claims, figures and requirements with their references; gaps. Reopen the original for exact wording and for legal, financial or safety questions.

## Recurring instructions

Collect what the user keeps re-supplying and split it:

- **Instructions:** short imperative lines, only those that change answers.
- **Reference material:** long texts kept as separate files and opened when needed.

Placement: claude.ai Project instructions and knowledge; in Claude Code, `CLAUDE.md` for rules needed in most tasks, pointing to other files for the rest. Do not edit an existing instruction file without being asked.

---
name: skill-compressor
description: Audits and shortens SKILL.md, CLAUDE.md and other instruction files without losing rules. Use when the user wants a Skill or prompt instructions made lighter, deduplicated, checked for conflicts, or split into reference files.
license: MIT
---

# Skill Compressor

## Workflow

1. Audit: `python3 scripts/audit_skill.py PATH` from this skill's folder (a skill, a plugin root or one Markdown file). It checks frontmatter, size, repeated lines and broken references. It cannot judge meaning or find conflicts.
2. Read the files and list every distinct rule, trigger, command and exception.
3. Find duplicates and conflicts. Do not pick a winner between conflicting rules silently; show both and ask, unless precedence is stated.
4. Before editing, read [references/checklist.md](references/checklist.md).
5. Edit only if asked; otherwise propose the diff. Keep the original recoverable (version control or a copy).
6. Re-audit, then confirm each listed rule still exists in the body or in a linked reference. Report before and after estimates.

Stop when further cuts would remove a rule or make one ambiguous.

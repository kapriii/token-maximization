# Compression checklist

## Keep
- Frontmatter `name` (unchanged) and a description that says what the skill does and when to use it.
- Hard rules, safety limits, exceptions, order of steps, exact commands, paths and output formats.
- A reason, when it helps apply a rule to cases the rule does not name.
- License and attribution notices.

## Cut
- Explanations of things the model already knows.
- The same rule stated twice; keep it where it is applied.
- Introductions, motivation, closing summaries.
- Multiple examples that teach the same point.

## Move to `references/`
- Material needed only for some tasks: long examples, API tables, edge cases, per-platform notes.
- Link each file from SKILL.md and say when to open it. An unlinked file is effectively lost.
- Keep references one level deep.

Do not move a rule that applies to every run: splitting it out adds a read and risks skipping it.

## Description
It is loaded even when the skill is not used, so keep it short, but keep the words a user would actually say. Narrowing it can stop the skill from activating. Maximum 1024 characters, no angle brackets.

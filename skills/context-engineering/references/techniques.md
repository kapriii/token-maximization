# Context-management techniques

| Situation | Technique |
|---|---|
| Long task, same goal | Claude Code: `/compact`, saying what must be kept |
| Unrelated new task | Claude Code: `/clear`. claude.ai: new chat |
| Wide exploration that would flood context | Claude Code: delegate to a subagent; ask for a short answer with `path:line` |
| Facts needed across sessions | A notes file, `CLAUDE.md`, or claude.ai Project knowledge |
| Many MCP tools loaded but unused | Turn off the servers not needed for this task |
| Very large data | Query or aggregate with code; bring back results, not rows |

A subagent spends its own tokens. Use one when it keeps a lot of material out of the main conversation, not for one known file or a single search.

Compaction is lossy. Before it, record exact values and decisions that must survive.

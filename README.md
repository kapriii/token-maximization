# Maximization

A Claude plugin for spending fewer tokens. It has four Skills of its own, and it bundles the full Claude Code tooling of claude-context-optimizer: the `/cco` commands, hooks and three subagents.

## Goals

Keep what Claude reads and writes proportional to the task, and keep the facts the task depends on. Correctness comes before token count.

## Skills

| Skill | Use it for | Script |
|---|---|---|
| `context-optimizer` | Session handoffs, long document digests, moving repeated background into Project instructions or `CLAUDE.md` | none |
| `token-optimizer` | Measuring or estimating usage, finding what fills the context, trimming replies and command output | `estimate_tokens.py` |
| `skill-compressor` | Auditing and shortening `SKILL.md`, `CLAUDE.md` and other instruction files | `audit_skill.py` |
| `context-engineering` | Targeted search and line-range reads, compressing logs, choosing a context-management technique | `compress_log.py` |

The boundaries: `context-optimizer` handles what carries over between turns and sessions, while `context-engineering` handles what gets loaded during a task. `token-optimizer` measures and trims output. `skill-compressor` edits instruction files.

## Claude Code features

- `/maximization:cco` shows the session board, and `/maximization:cco help` lists the other commands (audit, budget, task, pack and more).
- Hooks track usage, warn about waste and can block a repeat read of a file that looks unchanged and still in context.
- `maximization:context-analyzer` reviews usage patterns. The `maximization:scout` and `maximization:runner` subagents do exploration and long test runs on a cheaper model. A short policy asking Claude to use them is added at session start; set `"orchestrate": false` in `~/.claude-context-optimizer/config.json` to stop that.

These need Node.js. To turn off read blocking, delete the `PreToolUse` entry in `hooks/hooks.json`. Data stays in `~/.claude-context-optimizer/`, which the original plugin also uses, so don't enable both.

## Structure

```
maximization/
├── .claude-plugin/   # plugin.json, marketplace.json
├── skills/           # four Skills and cco
├── agents/           # scout, runner, context-analyzer
├── hooks/            # hooks.json
├── src/              # Node scripts for cco and hooks
├── package.json
├── LICENSE
└── README.md
```

## Installation

### Claude Code

Inside a session, using the path to this folder:

```
/plugin marketplace add /path/to/maximization
/plugin install maximization@maximization-local
```

Or load it for one session without installing:

```
claude --plugin-dir /path/to/maximization
```

### Claude.ai

On the Plugins page, choose Add, then Upload plugin, and select the ZIP of this folder. Your plan or organization settings may limit this. Scripts need code execution turned on. This upload path has not been tested with this plugin.

## Usage

Ask in plain language:

- "Write a handoff so I can continue in a new chat."
- "Why is my context filling up so fast?"
- "Audit this SKILL.md and propose a shorter version."
- "Find where the retry limit is set without reading the whole repo."

In Claude Code you can also invoke a Skill by name, for example `/maximization:context-optimizer`.

The scripts run on their own too, with Python 3:

```bash
python3 skills/token-optimizer/scripts/estimate_tokens.py src docs
python3 skills/skill-compressor/scripts/audit_skill.py .
python3 skills/context-engineering/scripts/compress_log.py build.log --max-lines 100
npm test 2>&1 | python3 skills/context-engineering/scripts/compress_log.py
```

A pipeline like the last one returns the script's exit status. In bash, use `set -o pipefail` if you need the test command's status.

`compress_log.py` collapses runs of four or more consecutive lines that differ only by timestamp. `--similar` also merges lines that differ in numbers or hex IDs, which can hide a changed value such as a status code. Lines that look like errors or warnings are never merged that way. When output exceeds `--max-lines`, the script favors the first and last errors and reports how many lines it left out. Omission markers don't count toward the limit.

## Compatibility

| Feature | Claude Code | Claude.ai |
|---|---|---|
| Skill instructions | Yes | Yes |
| Python scripts | Yes, with Python 3 | With code execution |
| `/compact`, `/clear`, `/context`, subagents | Yes | Not available |
| Plugin marketplace commands | Yes | Not used |

## Tested

With Claude Code 2.1.358, Node 22 and Python 3.12 on Linux:

- Version 2.0.0 passed `claude plugin validate`, installed into a clean profile, and passed the built-in doctor and a hook smoke test.
- The original test suite gave 385 passes and 2 failures on this version. Both failing tests expect the original's Skill folders, which were replaced here.

Not tested: a live Claude session, the Claude.ai upload, Windows and macOS. No token savings have been measured.

## Limitations

- Skills are instructions. Claude may not activate or follow them every time.
- Hooks and `/cco` don't work in Claude.ai chat.
- The plugin cannot control hidden model reasoning and promises no percentage of savings.
- Token figures and cost reports are estimates.
- Read blocking can be wrong if a file or the context changed in a way the hook did not see.

## License and attribution

MIT, see [LICENSE](LICENSE).

`src/`, `hooks/`, `agents/`, `skills/cco/` and `package.json` come from [claude-context-optimizer](https://github.com/egorfedorov/claude-context-optimizer) by Egor Fedorov (MIT, commit `921e431`), with names changed to fit this plugin. The guidance in the four Skills is partly adapted from the same project. The Python scripts were written for this project.

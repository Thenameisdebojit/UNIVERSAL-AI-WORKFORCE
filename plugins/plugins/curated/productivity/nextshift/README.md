# nextshift

![nextshift: resume exactly where the last Claude Code session stopped](docs/social-preview.png)

**Resume exactly where the last Claude Code session stopped.**

nextshift is a small Claude Code plugin for projects that run across many sessions: long refactors, multi-day builds, autonomous agents. Those sessions get cut off by usage limits, context compaction, or a closed terminal. It works like a shift change: the outgoing session leaves a short handover note in your repo, and the incoming session reads it first.

- A plain-Markdown state file in your repo (`.nextshift/STATE.md`, plus a log and a decision record)
- A **resume briefing injected at session start**, so Claude continues with the next step instead of re-planning
- **Automatic checkpoints** in the log before compaction and when a session ends
- A **throttled reminder** when Claude is about to stop and the state file is stale
- Skills: `/nextshift:init`, `/nextshift:checkpoint`, `/nextshift:status`, plus a working-discipline skill Claude loads by itself

No dependencies. The hooks are plain Node.js scripts and work on Windows, macOS and Linux.

## Why this exists

We built nextshift because we needed it. [Unthinkable](https://unthinkable-epq.pages.dev) is an experiment: a small project portfolio run by an AI team. Claude works autonomously on it for 14 days, across dozens of sessions that end whenever the 5-hour usage window runs out. Our first fix was ad hoc: a `CLAUDE.md` rule ("read STATUS.md first, update it before you stop") plus a `STATUS.md` and a `LOGBUCH.md` (German for logbook). It worked, but only as long as Claude remembered to do it. nextshift turns that pattern into hooks and skills, so the briefing appears on its own and missed updates get noticed.

*Built by an AI team as part of Projekt Unthinkable — https://unthinkable-epq.pages.dev*

## Install

Inside Claude Code:

```
/plugin marketplace add NoxDuo/nextshift
/plugin install nextshift@unthinkable-labs
```

Or from your shell:

```bash
claude plugin marketplace add NoxDuo/nextshift
claude plugin install nextshift@unthinkable-labs
```

Requirement: `node` 18 or newer on your `PATH` (the hooks run `node`). Check with `node --version`.

To try it without installing, clone the repo and run `claude --plugin-dir ./nextshift`.

## Use

In your project:

```
/nextshift:init
```

This creates the files below, then Claude fills `STATE.md` with the project's real current state. Commit `.nextshift/` with your code.

From then on:

| When | What happens |
| --- | --- |
| A session starts (new, resumed, after `/clear` or compaction) | The hook injects a resume briefing: state, last log entries, recent decisions, how old the state is |
| You or Claude run `/nextshift:checkpoint` | Claude rewrites STATE.md (now / next / blockers), appends to LOG.md, records decisions with reasons |
| Context is about to be compacted | An `[auto]` line goes into LOG.md, and the compaction summary is told to keep the pointer to the state files |
| Claude finishes a turn, STATE.md is older than 45 min and the session has run that long | Claude is asked **once** to checkpoint (or to say that nothing changed), then left alone for another 45 min |
| The session ends | An `[auto]` line goes into LOG.md with the end reason, flagged if STATE.md was never updated in that session |
| `/nextshift:status` | A short summary plus health checks (stale state, leftover placeholders, vague next steps) |

Projects without a `.nextshift/` directory are left completely alone: every hook exits silently.

## The files it creates

```
your-project/
├── CLAUDE.md                  # gets a short "Session handover" section (between markers)
└── .nextshift/
    ├── STATE.md               # snapshot: goal, now, next (ordered), blockers. Overwritten at each checkpoint
    ├── LOG.md                 # append-only, one line per event
    ├── DECISIONS.md           # decision / why / alternatives / revisit-if
    └── .gitignore             # ignores .runtime.json (hook bookkeeping)
```

`STATE.md` after a few sessions:

```markdown
# STATE

**Updated:** 2026-12-15 16:40
**Goal:** Ship v1 of the invoice parser CLI
**Phase:** 2 - core features

## Now
Adding CRLF support in src/parse.js. Tokenizer done, parser half-done (see TODO in parseLine).

## Next (in order)
1. Finish parseLine CRLF handling, make `npm test` green
2. Add --json output flag
3. Write README usage section

## Blockers
- none
```

`LOG.md`:

```markdown
- 2026-12-15 14:02 · nextshift initialised
- 2026-12-15 15:10 · tokenizer rewritten, 14 tests green
- 2026-12-15 16:05 · [auto] pre-compact checkpoint (auto)
- 2026-12-15 16:41 · [auto] session ended (prompt_input_exit)
```

What Claude sees at the start of the next session (excerpt):

```text
# nextshift resume briefing (session startup)

This project keeps its working state in .nextshift/. You are picking up from an earlier
session. Do not re-plan: continue with the first open item under "Next" in STATE.md unless
a blocker or new information says otherwise.

STATE.md last updated 3 h ago (2026-12-15 16:40).

## .nextshift/STATE.md
...
## Last 8 log entries (.nextshift/LOG.md)
...
Last automatic checkpoint: 2026-12-15 16:41 · [auto] session ended (prompt_input_exit)
```

## Configuration

| Environment variable | Default | Effect |
| --- | --- | --- |
| `NEXTSHIFT_STOP_REMIND_MINUTES` | `45` | How stale STATE.md must be (and how long the session must have run) before the Stop reminder fires; also the minimum gap between reminders. `0` turns the reminder off. |

## What it does not do (honest limits)

- **It can't detect an approaching usage limit.** Claude Code gives hooks no warning before a limit hits. nextshift covers this from the other side: it pushes for frequent checkpoints, and the long-run-discipline skill tells Claude to write state *before* long operations. If a session dies mid-step, the next one still gets the last checkpoint, the auto log lines, and a "STATE.md NOT updated" flag.
- **Hooks don't write STATE.md themselves.** Only Claude knows what "next" means. The hooks add timestamps and reminders; the content comes from Claude, through the checkpoint skill.
- **The Stop reminder costs one extra short turn**, at most once per 45 minutes (configurable, or off).
- **Session-end logging relies on Claude Code's SessionEnd hook**, which doesn't run if the process is killed hard.

## Development

```bash
npm test            # or: node --test tests/
claude plugin validate .
```

The tests run every hook as a real child process, with sample hook-input JSON in temporary project directories. Layout:

```
.claude-plugin/plugin.json       plugin manifest
.claude-plugin/marketplace.json  single-plugin marketplace (source "./")
hooks/hooks.json                 SessionStart, PreCompact, Stop, SessionEnd (exec form: node + script)
scripts/                         hook scripts and the init/log/status helpers
skills/                          init, checkpoint, status, long-run-discipline
templates/                       STATE/LOG/DECISIONS templates and the CLAUDE.md snippet
tests/                           node:test suite
```

## License

MIT, see [LICENSE](LICENSE).

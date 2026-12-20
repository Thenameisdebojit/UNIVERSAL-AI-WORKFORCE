---
name: long-run-discipline
description: Working discipline for long-running or autonomous projects that span many Claude Code sessions, which usage limits, compaction or a closed terminal can cut off at any moment. Use when a project has a .nextshift/ directory, when the user says work will continue over days or many sessions, or when working autonomously without the user present.
---

# Long-running project discipline

Assume this session can end at any moment without warning. Everything the next session needs must already be on disk. Memory of this conversation will be gone.

## Start of a session
- The SessionStart hook has injected a resume briefing if `.nextshift/STATE.md` exists. Trust it, then open the files it points to before acting.
- Continue with the first open item under **Next**. Do not re-plan from scratch unless a blocker, a failed assumption, or new information from the user forces it, and log why if you do.
- If the briefing says STATE.md is behind LOG.md, or the last session ended with "STATE.md NOT updated", reconstruct the state from LOG.md, `git log` and the working tree first, and fix STATE.md before doing new work.

## During the session
- **Checkpoint early and often.** After every finished step, before anything long-running (big refactors, long test suites, deployments, large subagent batches), and whenever you notice the session has been long. A checkpoint is cheap; losing an hour of context is not. Use `/nextshift:checkpoint`.
- **Write state before limits hit, not after.** If you suspect the usage window or the context is running out, checkpoint now, then continue.
- **Keep Next ordered and concrete.** "Fix tests" is bad. "Fix failing test `parser.test.js > handles CRLF` (expects LF, see src/parse.js:42)" is good. The first item must be startable cold.
- **Record decisions with the why.** Every non-obvious choice goes into DECISIONS.md with its reason and alternatives. A decision without a reason gets re-opened by the next session, and that costs a session.
- **Make work resumable.** Prefer small, finished, committed steps over large half-done ones. If you must stop mid-step, write in **Now** exactly which files are half-edited and what remains.
- **Log, don't narrate.** LOG.md gets one line per event that matters (finished X, found Y, switched to Z because W). It is append-only; never rewrite history there.

## Before the session ends
- Update STATE.md (now / next / blockers), append to LOG.md, record decisions. Then stop.
- If you are blocked on the user, put the exact question or action needed under **Blockers**, so they can answer between sessions.

## Hygiene
- STATE.md stays short (a screen or two). Move finished items out of it.
- Commit `.nextshift/` together with the work it describes, so the state and the code never disagree.
- Never put secrets (API keys, passwords, tokens) into the state files; they are meant to be committed.

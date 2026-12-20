---
name: checkpoint
description: Save the current working state for the next session. Updates .nextshift/STATE.md (now / next / blockers), appends to LOG.md and records decisions with reasons in DECISIONS.md. Use after finishing a step, before long or risky operations, when a usage limit or context compaction may be near, or when the user is about to stop.
argument-hint: "[short note about what just happened]"
---

# Checkpoint

Write the state so that a fresh session with no memory of this conversation can continue in two minutes. Be fast: a checkpoint should take one or two tool calls, not a long detour.

If `.nextshift/STATE.md` does not exist, tell the user to run `/nextshift:init` and stop.

1. **Read** `.nextshift/STATE.md` (you must read it before editing).

2. **Rewrite STATE.md** so it is true right now:
   - `**Updated:**` current date and time.
   - **Now**: what is in progress and exactly where it stands: file paths, half-finished steps, the command to re-run, what you were about to try. If nothing is in progress, say so.
   - **Next (in order)**: concrete actions, most important first. Remove finished items. The first item must be startable without extra context.
   - **Blockers**: what is blocked, on whom or what, and the workaround meanwhile. Write "none" if none.
   - **Done (recent)**: add what was finished; keep only the last few items here.
   - **Notes for the next session**: gotchas you discovered (environment quirks, things that look wrong but are intentional).
   - Keep it short. STATE.md is a snapshot, not a history. History goes to LOG.md.

3. **Append to LOG.md** one line per meaningful event since the last checkpoint (use the helper for consistent timestamps):

   ```
   node "${CLAUDE_PLUGIN_ROOT}/scripts/log.js" "what happened"
   ```

   Note given by the user, if any: $ARGUMENTS

4. **Decisions**: for each non-obvious choice made since the last checkpoint (picked a library, dropped an approach, changed scope), append an entry to `.nextshift/DECISIONS.md` with Decision / Why / Alternatives considered / Revisit if. Skip this step if no decision was made.

5. Confirm in one line: "Checkpoint saved: <first Next item>".

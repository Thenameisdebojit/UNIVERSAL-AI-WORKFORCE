---
name: init
description: Set up nextshift session handover in this project. Creates .nextshift/STATE.md, LOG.md, DECISIONS.md and a CLAUDE.md section, then fills STATE.md with the real current state.
argument-hint: "[--no-claude-md]"
disable-model-invocation: true
---

# Initialise nextshift

1. Run the init script from the project root (it never overwrites existing files):

   ```
   node "${CLAUDE_PLUGIN_ROOT}/scripts/init.js" . $ARGUMENTS
   ```

   Report what it created or kept.

2. Fill in `.nextshift/STATE.md` with the real state of this project, replacing every `<placeholder>`:
   - Look at what you already know from this conversation, the README, existing status/todo/notes files, and `git log --oneline -15` if this is a git repository.
   - If the project already has its own status or log files (for example `STATUS.md`, `TODO.md`, `NOTES.md`), carry the open items over and mention the old file under "Notes for the next session". Do not delete the user's files.
   - "Next" must be an ordered list of concrete actions. The first item must be something a fresh session can start on immediately.
   - If you don't know the goal, ask the user in one question rather than inventing one.

3. If there are decisions already made in the conversation or the project history, record them in `.nextshift/DECISIONS.md` using the template block (always with the "Why").

4. Append a log line:

   ```
   node "${CLAUDE_PLUGIN_ROOT}/scripts/log.js" "nextshift set up; STATE.md filled"
   ```

5. Tell the user in 3-4 lines what was created, that `.nextshift/` should be committed to git (only `.runtime.json` is ignored), and that new sessions will now get a resume briefing automatically.

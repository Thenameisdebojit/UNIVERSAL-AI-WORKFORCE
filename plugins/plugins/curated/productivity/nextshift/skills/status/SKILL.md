---
name: status
description: Summarise the project's handover state from .nextshift/ (where things stand, what's next, blockers, recent log and decisions).
disable-model-invocation: true
---

# Status

Run:

```
node "${CLAUDE_PLUGIN_ROOT}/scripts/status.js" .
```

Then give the user a short summary (at most about 12 lines):

- **Where we are:** goal, phase, what is in progress.
- **Next:** the first 3 items, in order.
- **Blockers:** list them, or "none".
- **Recent activity:** 2-3 most relevant log entries, and when STATE.md was last updated.
- **Health:** flag problems you notice: STATE.md older than the latest real log entries, a last session that ended with "STATE.md NOT updated this session", placeholders still in STATE.md, an empty or vague "Next" list. Suggest `/nextshift:checkpoint` if the state looks stale.

Do not change any files.

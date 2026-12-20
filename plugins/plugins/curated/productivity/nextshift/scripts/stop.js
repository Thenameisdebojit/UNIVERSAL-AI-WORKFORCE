#!/usr/bin/env node
'use strict';
// Stop hook: a throttled reminder. When STATE.md hasn't been touched for a while
// during an active session, ask Claude once to checkpoint before it stops.
// Stays silent otherwise, so ordinary short answers are never held up.
//
// NEXTSHIFT_STOP_REMIND_MINUTES (default 45): staleness threshold and the
// minimum gap between reminders. Set to 0 to turn the reminder off.

const core = require('./lib/core');

function thresholdMinutes() {
  const raw = process.env.NEXTSHIFT_STOP_REMIND_MINUTES;
  if (raw === undefined || raw === '') return 45;
  const n = Number(raw);
  return Number.isFinite(n) && n >= 0 ? n : 45;
}

(async () => {
  try {
    const input = await core.readStdinJson();
    if (input.stop_hook_active) return; // already continuing because of a stop hook
    const minutes = thresholdMinutes();
    if (minutes === 0) return;
    const root = core.findProjectRoot(input);
    if (!root) return;
    const p = core.paths(root);
    const stateM = core.mtimeMs(p.state);
    if (stateM === null) return;

    const now = Date.now();
    const limit = minutes * 60000;
    if (now - stateM < limit) return; // state is fresh enough

    const rt = core.readRuntime(root);
    rt.sessions = rt.sessions || {};
    const sid = input.session_id || 'unknown';
    const sess = rt.sessions[sid] || (rt.sessions[sid] = { firstSeen: now });
    if (now - sess.firstSeen < limit) { core.writeRuntime(root, rt); return; } // session too young to nag
    if (sess.lastReminder && now - sess.lastReminder < limit) return; // reminded recently
    sess.lastReminder = now;
    core.writeRuntime(root, rt);

    process.stdout.write(JSON.stringify({
      decision: 'block',
      reason: `nextshift: .nextshift/STATE.md was last updated ${core.humanAge(now - stateM)}. ` +
        'Before you finish, take one short step to checkpoint: update STATE.md (done / next in order / blockers) ' +
        'and append a line to .nextshift/LOG.md, or follow /nextshift:checkpoint. ' +
        'If nothing changed that the next session needs to know, say so in one line and stop.',
    }));
  } catch (err) {
    process.stderr.write(`nextshift stop: ${err && err.message}\n`);
  }
})();

#!/usr/bin/env node
'use strict';
// SessionEnd hook: append an automatic log line so the next session can see
// when and how the last one ended, and whether STATE.md was updated in it.
// Must stay fast: SessionEnd hooks share a short time budget.

const core = require('./lib/core');

(async () => {
  try {
    const input = await core.readStdinJson();
    const root = core.findProjectRoot(input);
    if (!root) return;
    const p = core.paths(root);
    const reason = input.reason || 'other';

    let note = '';
    const stateM = core.mtimeMs(p.state);
    const rt = core.readRuntime(root);
    const sess = rt.sessions && input.session_id ? rt.sessions[input.session_id] : null;
    if (stateM === null) note = ', STATE.md missing';
    else if (sess && stateM < sess.firstSeen) note = ', STATE.md NOT updated this session';
    if (sess) { delete rt.sessions[input.session_id]; core.writeRuntime(root, rt); }

    core.appendLog(root, `session ended (${reason})${note}`, { auto: true });
  } catch (err) {
    process.stderr.write(`nextshift session-end: ${err && err.message}\n`);
  }
})();

#!/usr/bin/env node
'use strict';
// PreCompact hook: log an automatic checkpoint line and tell the compaction
// summary to keep the pointer to the state files. Never blocks compaction.

const core = require('./lib/core');

(async () => {
  try {
    const input = await core.readStdinJson();
    const root = core.findProjectRoot(input);
    if (!root) return;
    const trigger = input.trigger || 'unknown';
    core.appendLog(root, `pre-compact checkpoint (${trigger})`, { auto: true });

    const stateAge = core.mtimeMs(core.paths(root).state);
    const age = stateAge === null ? 'missing' : `last updated ${core.humanAge(Date.now() - stateAge)}`;
    // PreCompact stdout becomes instructions for the compaction summary.
    process.stdout.write([
      'This project uses nextshift: its durable working state lives in .nextshift/STATE.md (now / next / blockers),',
      `.nextshift/LOG.md and .nextshift/DECISIONS.md. STATE.md is ${age}.`,
      'In the summary, state explicitly which item under "Next" was in progress, any work done since STATE.md was last',
      'updated, and that STATE.md and LOG.md must be updated soon after compaction.',
    ].join(' '));
  } catch (err) {
    process.stderr.write(`nextshift pre-compact: ${err && err.message}\n`);
  }
})();

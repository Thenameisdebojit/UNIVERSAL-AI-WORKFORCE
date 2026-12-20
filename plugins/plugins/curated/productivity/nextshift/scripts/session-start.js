#!/usr/bin/env node
'use strict';
// SessionStart hook: inject a resume briefing when .nextshift/STATE.md exists.
// Silent (no output) in projects that don't use nextshift.

const core = require('./lib/core');

(async () => {
  try {
    const input = await core.readStdinJson();
    const root = core.findProjectRoot(input);
    if (!root) return;

    // Remember when this session started (used by the Stop reminder).
    if (input.session_id) {
      const rt = core.readRuntime(root);
      rt.sessions = rt.sessions || {};
      if (!rt.sessions[input.session_id]) rt.sessions[input.session_id] = { firstSeen: Date.now() };
      const ids = Object.keys(rt.sessions);
      if (ids.length > 20) {
        ids.sort((a, b) => rt.sessions[a].firstSeen - rt.sessions[b].firstSeen)
          .slice(0, ids.length - 20).forEach((id) => delete rt.sessions[id]);
      }
      core.writeRuntime(root, rt);
    }

    const briefing = core.buildBriefing(root, { source: input.source });
    if (!briefing) return;
    process.stdout.write(JSON.stringify({
      hookSpecificOutput: { hookEventName: 'SessionStart', additionalContext: briefing },
    }));
  } catch (err) {
    // Never break a session because of the briefing.
    process.stderr.write(`nextshift session-start: ${err && err.message}\n`);
  }
})();

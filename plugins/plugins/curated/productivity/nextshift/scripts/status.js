#!/usr/bin/env node
'use strict';
// Print the same resume briefing the SessionStart hook injects.
// Usage: node status.js [project-dir]

const path = require('path');
const core = require('./lib/core');

const dirArg = process.argv[2];
const root = core.findUp(dirArg ? path.resolve(dirArg) : process.cwd());
if (!root) {
  process.stdout.write('nextshift: not initialised here (no .nextshift/ directory). Run /nextshift:init.\n');
  process.exit(0);
}
const briefing = core.buildBriefing(root, { maxStateChars: 20000, logLines: 15 });
process.stdout.write((briefing || 'nextshift: .nextshift/ exists but STATE.md is missing. Run /nextshift:init to recreate it.') + '\n');

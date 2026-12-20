#!/usr/bin/env node
'use strict';
// Append a timestamped line to .nextshift/LOG.md.
// Usage: node log.js "what happened"

const core = require('./lib/core');

const text = process.argv.slice(2).join(' ').trim();
if (!text) {
  process.stderr.write('usage: node log.js "what happened"\n');
  process.exit(1);
}
const root = core.findUp(process.cwd());
if (!root) {
  process.stderr.write('nextshift: no .nextshift/ directory found here or above. Run /nextshift:init first.\n');
  process.exit(1);
}
process.stdout.write(core.appendLog(root, text) + '\n');

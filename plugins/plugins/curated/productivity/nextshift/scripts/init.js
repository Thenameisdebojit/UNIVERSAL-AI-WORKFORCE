#!/usr/bin/env node
'use strict';
// Create .nextshift/ with STATE.md, LOG.md, DECISIONS.md and add the handover
// snippet to CLAUDE.md. Never overwrites existing files.
//
// Usage: node init.js [project-dir] [--no-claude-md]

const fs = require('fs');
const path = require('path');
const core = require('./lib/core');

const args = process.argv.slice(2);
const noClaudeMd = args.includes('--no-claude-md');
const dirArg = args.find((a) => !a.startsWith('--'));
const root = path.resolve(dirArg || process.cwd());
const templates = path.join(__dirname, '..', 'templates');
const today = core.stamp();

function fromTemplate(name) {
  return fs.readFileSync(path.join(templates, name), 'utf8').replace(/\r\n/g, '\n').replace(/\{\{DATE\}\}/g, today);
}

const p = core.paths(root);
fs.mkdirSync(p.dir, { recursive: true });
const report = [];

for (const [file, tpl] of [[p.state, 'STATE.md'], [p.log, 'LOG.md'], [p.decisions, 'DECISIONS.md']]) {
  const rel = path.relative(root, file).split(path.sep).join('/');
  if (fs.existsSync(file)) { report.push(`kept     ${rel} (already exists)`); continue; }
  fs.writeFileSync(file, fromTemplate(tpl), 'utf8');
  report.push(`created  ${rel}`);
}

const gi = path.join(p.dir, '.gitignore');
if (!fs.existsSync(gi)) {
  fs.writeFileSync(gi, `${core.FILES.runtime}\n`, 'utf8');
  report.push(`created  ${core.STATE_DIR}/.gitignore (ignores hook bookkeeping)`);
}

if (!noClaudeMd) {
  const claudeMd = path.join(root, 'CLAUDE.md');
  const snippet = fromTemplate('CLAUDE-snippet.md');
  const existing = core.readText(claudeMd);
  if (existing !== null && existing.includes('<!-- nextshift:start -->')) {
    report.push('kept     CLAUDE.md (nextshift section already present)');
  } else if (existing === null) {
    fs.writeFileSync(claudeMd, snippet, 'utf8');
    report.push('created  CLAUDE.md with the nextshift section');
  } else {
    fs.appendFileSync(claudeMd, (existing.endsWith('\n') ? '\n' : '\n\n') + snippet, 'utf8');
    report.push('appended nextshift section to CLAUDE.md');
  }
}

process.stdout.write(`nextshift init in ${root}\n${report.map((l) => '  ' + l).join('\n')}\n`);

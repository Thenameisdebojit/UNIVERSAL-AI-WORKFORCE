'use strict';
// Shared helpers for nextshift hooks and scripts. No dependencies.

const fs = require('fs');
const path = require('path');
const os = require('os');

const STATE_DIR = '.nextshift';
const FILES = {
  state: 'STATE.md',
  log: 'LOG.md',
  decisions: 'DECISIONS.md',
  runtime: '.runtime.json', // hook bookkeeping, safe to delete, gitignored by init
};

// Read all of stdin (hook input JSON). Resolves {} on empty or invalid input.
function readStdinJson() {
  return new Promise((resolve) => {
    if (process.stdin.isTTY) return resolve({});
    let data = '';
    process.stdin.setEncoding('utf8');
    process.stdin.on('data', (c) => { data += c; });
    process.stdin.on('end', () => {
      try { resolve(data.trim() ? JSON.parse(data) : {}); } catch { resolve({}); }
    });
    process.stdin.on('error', () => resolve({}));
  });
}

// Walk up from `start` looking for a .nextshift directory. Stops at the
// filesystem root or the user's home directory.
function findUp(start) {
  if (!start) return null;
  let dir = path.resolve(start);
  const home = path.resolve(os.homedir());
  for (;;) {
    const candidate = path.join(dir, STATE_DIR);
    try { if (fs.statSync(candidate).isDirectory()) return dir; } catch { /* keep looking */ }
    const parent = path.dirname(dir);
    if (parent === dir || dir === home) return null;
    dir = parent;
  }
}

// Find the project root that holds .nextshift/. Prefers CLAUDE_PROJECT_DIR,
// then the hook input's cwd, then the process cwd.
function findProjectRoot(input) {
  const starts = [process.env.CLAUDE_PROJECT_DIR, input && input.cwd, process.cwd()];
  for (const s of starts) {
    const hit = findUp(s);
    if (hit) return hit;
  }
  return null;
}

function paths(root) {
  const dir = path.join(root, STATE_DIR);
  return {
    dir,
    state: path.join(dir, FILES.state),
    log: path.join(dir, FILES.log),
    decisions: path.join(dir, FILES.decisions),
    runtime: path.join(dir, FILES.runtime),
  };
}

function readText(file) {
  try { return fs.readFileSync(file, 'utf8').replace(/^\uFEFF/, '').replace(/\r\n/g, '\n'); } catch { return null; }
}

function mtimeMs(file) {
  try { return fs.statSync(file).mtimeMs; } catch { return null; }
}

function pad(n) { return String(n).padStart(2, '0'); }

// Local time as "YYYY-MM-DD HH:MM" (human readable, sortable).
function stamp(d = new Date()) {
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}`;
}

// Append one log line: "- YYYY-MM-DD HH:MM · text". Creates LOG.md if needed.
function appendLog(root, text, { auto = false } = {}) {
  const p = paths(root);
  const clean = String(text).replace(/\s*\r?\n\s*/g, ' ').trim();
  if (!clean) return null;
  const line = `- ${stamp()} · ${auto ? '[auto] ' : ''}${clean}`;
  let prefix = '';
  const existing = readText(p.log);
  if (existing === null) prefix = '# Log\n\nAppend-only. Newest at the bottom.\n\n';
  else if (existing.length && !existing.endsWith('\n')) prefix = '\n';
  fs.mkdirSync(p.dir, { recursive: true });
  fs.appendFileSync(p.log, prefix + line + '\n', 'utf8');
  return line;
}

function readRuntime(root) {
  try { return JSON.parse(fs.readFileSync(paths(root).runtime, 'utf8')) || {}; } catch { return {}; }
}

function writeRuntime(root, data) {
  try { fs.writeFileSync(paths(root).runtime, JSON.stringify(data, null, 2) + '\n', 'utf8'); } catch { /* best effort */ }
}

// Drop HTML comments (templates keep example blocks inside them).
function stripComments(text) { return text.replace(/<!--[\s\S]*?-->/g, ''); }

// Log entries are lines that start with "- " (list items).
function logEntries(logText) {
  if (!logText) return [];
  return stripComments(logText).split('\n').filter((l) => /^\s*[-*] \S/.test(l)).map((l) => l.trim());
}

// Decision headings: "## ..." lines in DECISIONS.md.
function decisionTitles(text) {
  if (!text) return [];
  return stripComments(text).split('\n').filter((l) => /^##\s+\S/.test(l)).map((l) => l.replace(/^##\s+/, '').trim());
}

function truncate(text, max) {
  if (text.length <= max) return text;
  return text.slice(0, max).replace(/\n[^\n]*$/, '') + `\n[... truncated, read the full file ...]`;
}

function humanAge(ms) {
  const min = Math.round(ms / 60000);
  if (min < 1) return 'just now';
  if (min < 60) return `${min} min ago`;
  const h = Math.round(min / 60);
  if (h < 48) return `${h} h ago`;
  return `${Math.round(h / 24)} days ago`;
}

// Build the resume briefing from the state files. Returns null when there is
// no STATE.md.
function buildBriefing(root, { source, maxStateChars = 6000, logLines = 8 } = {}) {
  const p = paths(root);
  const state = readText(p.state);
  if (state === null) return null;

  const entries = logEntries(readText(p.log));
  const manual = entries.filter((l) => !l.includes('[auto]'));
  const lastAuto = entries.filter((l) => l.includes('[auto]')).slice(-1)[0];
  const decisions = decisionTitles(readText(p.decisions));
  const stateAge = mtimeMs(p.state);
  const now = Date.now();

  const rel = (f) => path.relative(root, f).split(path.sep).join('/');
  const out = [];
  out.push(`# nextshift resume briefing${source ? ` (session ${source})` : ''}`);
  out.push('');
  out.push(`This project keeps its working state in ${rel(p.dir)}/. You are picking up from an earlier session. Do not re-plan: continue with the first open item under "Next" in STATE.md unless a blocker or new information says otherwise.`);
  if (stateAge !== null) {
    out.push('');
    out.push(`STATE.md last updated ${humanAge(now - stateAge)} (${stamp(new Date(stateAge))}).`);
    const newestLog = mtimeMs(p.log);
    if (newestLog !== null && newestLog - stateAge > 10 * 60000 && manual.length) {
      out.push('Note: LOG.md has entries newer than STATE.md. Check the latest log entries; STATE.md may be behind.');
    }
  }
  out.push('');
  out.push(`## ${rel(p.state)}`);
  out.push('');
  out.push(truncate(state.trim(), maxStateChars));
  if (manual.length) {
    out.push('');
    out.push(`## Last ${Math.min(logLines, manual.length)} log entries (${rel(p.log)})`);
    out.push('');
    out.push(...manual.slice(-logLines));
  }
  if (lastAuto) {
    out.push('');
    out.push(`Last automatic checkpoint: ${lastAuto.replace(/^[-*]\s+/, '')}`);
  }
  if (decisions.length) {
    out.push('');
    out.push(`## Recent decisions (${rel(p.decisions)}, ${decisions.length} total)`);
    out.push('');
    out.push(...decisions.slice(-3).map((t) => `- ${t}`));
  }
  out.push('');
  out.push('Before this session ends or a usage limit gets close, run /nextshift:checkpoint (or update STATE.md and LOG.md directly).');
  return out.join('\n');
}

module.exports = {
  STATE_DIR, FILES, readStdinJson, findUp, findProjectRoot, paths, readText, mtimeMs,
  stamp, appendLog, readRuntime, writeRuntime, logEntries, decisionTitles, buildBriefing, humanAge,
};

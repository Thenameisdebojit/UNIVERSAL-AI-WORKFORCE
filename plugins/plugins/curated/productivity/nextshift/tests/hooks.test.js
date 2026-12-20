'use strict';
// Runs every hook and helper script as a real child process with sample stdin
// JSON in a temporary project directory, and checks its output and side effects.
// Run: node --test tests/

const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('fs');
const os = require('os');
const path = require('path');
const { spawnSync } = require('child_process');

const ROOT = path.resolve(__dirname, '..');
const S = (name) => path.join(ROOT, 'scripts', name);

function env(extra = {}) {
  const e = { ...process.env, CLAUDE_PLUGIN_ROOT: ROOT, ...extra };
  delete e.CLAUDE_PROJECT_DIR;
  delete e.NEXTSHIFT_STOP_REMIND_MINUTES;
  for (const [k, v] of Object.entries(extra)) if (v === undefined) delete e[k]; else e[k] = v;
  return e;
}

function run(script, { input, args = [], cwd, extraEnv } = {}) {
  const r = spawnSync(process.execPath, [S(script), ...args], {
    input: input === undefined ? '' : (typeof input === 'string' ? input : JSON.stringify(input)),
    cwd: cwd || os.tmpdir(),
    env: env(extraEnv),
    encoding: 'utf8',
    timeout: 15000,
  });
  return { code: r.status, out: r.stdout, err: r.stderr };
}

const created = [];
process.on('exit', () => { for (const d of created) { try { fs.rmSync(d, { recursive: true, force: true }); } catch { /* ignore */ } } });

function tmpProject() {
  const d = fs.mkdtempSync(path.join(os.tmpdir(), 'nextshift-test-'));
  created.push(d);
  return d;
}

function initProject(opts = []) {
  const dir = tmpProject();
  const r = run('init.js', { args: [dir, ...opts] });
  assert.equal(r.code, 0, r.err);
  return dir;
}

const ns = (dir, f) => path.join(dir, '.nextshift', f);
const read = (f) => fs.readFileSync(f, 'utf8');
const ago = (file, minutes) => { const t = new Date(Date.now() - minutes * 60000); fs.utimesSync(file, t, t); };
const base = (dir, extra) => ({ session_id: 'sess-1', transcript_path: path.join(dir, 't.jsonl'), cwd: dir, ...extra });

// ---------- init ----------

test('init creates the three state files, .gitignore and the CLAUDE.md section', () => {
  const dir = initProject();
  for (const f of ['STATE.md', 'LOG.md', 'DECISIONS.md', '.gitignore']) assert.ok(fs.existsSync(ns(dir, f)), f);
  assert.match(read(ns(dir, 'STATE.md')), /## Next \(in order\)/);
  assert.doesNotMatch(read(ns(dir, 'STATE.md')), /\{\{DATE\}\}/);
  assert.match(read(ns(dir, 'LOG.md')), /^- \d{4}-\d\d-\d\d \d\d:\d\d · nextshift initialised$/m);
  assert.match(read(path.join(dir, 'CLAUDE.md')), /<!-- nextshift:start -->/);
  assert.equal(read(ns(dir, '.gitignore')).trim(), '.runtime.json');
});

test('init is idempotent and never overwrites existing files', () => {
  const dir = tmpProject();
  fs.writeFileSync(path.join(dir, 'CLAUDE.md'), '# My project\nkeep me\n');
  run('init.js', { args: [dir] });
  fs.writeFileSync(ns(dir, 'STATE.md'), 'my real state\n');
  const r = run('init.js', { args: [dir] });
  assert.equal(r.code, 0);
  assert.match(r.out, /kept\s+\.nextshift\/STATE\.md/);
  assert.equal(read(ns(dir, 'STATE.md')), 'my real state\n');
  const claude = read(path.join(dir, 'CLAUDE.md'));
  assert.ok(claude.startsWith('# My project\nkeep me\n'));
  assert.equal(claude.split('<!-- nextshift:start -->').length, 2, 'snippet added exactly once');
});

test('init --no-claude-md leaves CLAUDE.md alone', () => {
  const dir = initProject(['--no-claude-md']);
  assert.ok(!fs.existsSync(path.join(dir, 'CLAUDE.md')));
});

// ---------- SessionStart ----------

test('SessionStart: silent in a project without .nextshift', () => {
  const dir = tmpProject();
  const r = run('session-start.js', { input: base(dir, { hook_event_name: 'SessionStart', source: 'startup' }) });
  assert.equal(r.code, 0);
  assert.equal(r.out, '');
});

test('SessionStart: injects briefing with state, log entries and decisions as additionalContext', () => {
  const dir = initProject();
  fs.writeFileSync(ns(dir, 'STATE.md'), '# STATE\n\n## Now\nWriting the parser\n\n## Next (in order)\n1. Fix CRLF test\n2. Ship v1\n\n## Blockers\n- none\n');
  fs.appendFileSync(ns(dir, 'LOG.md'), '- 2026-12-15 10:00 · finished tokenizer\n- 2026-12-15 11:00 · [auto] session ended (other)\n');
  fs.appendFileSync(ns(dir, 'DECISIONS.md'), '\n## 2026-12-15: Use plain Node\n- **Why:** no deps\n');
  const r = run('session-start.js', { input: base(dir, { hook_event_name: 'SessionStart', source: 'resume' }) });
  assert.equal(r.code, 0, r.err);
  const json = JSON.parse(r.out);
  assert.equal(json.hookSpecificOutput.hookEventName, 'SessionStart');
  const ctx = json.hookSpecificOutput.additionalContext;
  assert.match(ctx, /nextshift resume briefing \(session resume\)/);
  assert.match(ctx, /1\. Fix CRLF test/);
  assert.match(ctx, /finished tokenizer/);
  assert.match(ctx, /Last automatic checkpoint: .*session ended/);
  assert.match(ctx, /Use plain Node/);
  assert.match(ctx, /Do not re-plan/);
});

test('SessionStart: finds .nextshift from a subdirectory and via CLAUDE_PROJECT_DIR', () => {
  const dir = initProject();
  const sub = path.join(dir, 'src', 'deep');
  fs.mkdirSync(sub, { recursive: true });
  let r = run('session-start.js', { input: base(sub, { source: 'startup' }) });
  assert.ok(JSON.parse(r.out).hookSpecificOutput.additionalContext.includes('STATE.md'));
  r = run('session-start.js', { input: { source: 'startup', cwd: os.tmpdir() }, extraEnv: { CLAUDE_PROJECT_DIR: dir } });
  assert.ok(JSON.parse(r.out).hookSpecificOutput.additionalContext.includes('STATE.md'));
});

test('SessionStart: truncates a huge STATE.md and handles CRLF', () => {
  const dir = initProject();
  fs.writeFileSync(ns(dir, 'STATE.md'), ('## Next (in order)\r\n' + '1. step with a long description\r\n'.repeat(1000)));
  const r = run('session-start.js', { input: base(dir, { source: 'startup' }) });
  const ctx = JSON.parse(r.out).hookSpecificOutput.additionalContext;
  assert.ok(ctx.length < 9000, `briefing too long: ${ctx.length}`);
  assert.match(ctx, /truncated/);
  assert.doesNotMatch(ctx, /\r/);
});

test('SessionStart: warns when LOG.md is newer than STATE.md', () => {
  const dir = initProject();
  ago(ns(dir, 'STATE.md'), 120);
  fs.appendFileSync(ns(dir, 'LOG.md'), '- 2026-12-15 12:00 · did more work\n');
  const r = run('session-start.js', { input: base(dir, { source: 'startup' }) });
  assert.match(JSON.parse(r.out).hookSpecificOutput.additionalContext, /STATE\.md may be behind/);
});

test('SessionStart: survives empty and invalid stdin', () => {
  const dir = initProject();
  for (const input of ['', 'not json{']) {
    const r = run('session-start.js', { input, cwd: dir });
    assert.equal(r.code, 0);
    assert.ok(JSON.parse(r.out).hookSpecificOutput.additionalContext.length > 0);
  }
});

test('SessionStart: ignores the commented example in the DECISIONS.md template and a UTF-8 BOM', () => {
  const dir = initProject();
  fs.writeFileSync(ns(dir, 'STATE.md'), '\uFEFF# STATE\n');
  const ctx = JSON.parse(run('session-start.js', { input: base(dir, { source: 'startup' }) }).out).hookSpecificOutput.additionalContext;
  assert.doesNotMatch(ctx, /Recent decisions/);
  assert.doesNotMatch(ctx, /\uFEFF/);
});

// ---------- PreCompact ----------

test('PreCompact: appends an [auto] checkpoint line and prints summary instructions', () => {
  const dir = initProject();
  const r = run('pre-compact.js', { input: base(dir, { hook_event_name: 'PreCompact', trigger: 'auto', custom_instructions: null }) });
  assert.equal(r.code, 0, r.err);
  assert.match(read(ns(dir, 'LOG.md')), /^- \d{4}-\d\d-\d\d \d\d:\d\d · \[auto\] pre-compact checkpoint \(auto\)$/m);
  assert.match(r.out, /\.nextshift\/STATE\.md/);
  assert.ok(r.out.length < 10000);
});

test('PreCompact: does nothing without .nextshift', () => {
  const dir = tmpProject();
  const r = run('pre-compact.js', { input: base(dir, { trigger: 'manual' }) });
  assert.equal(r.code, 0);
  assert.equal(r.out, '');
  assert.ok(!fs.existsSync(path.join(dir, '.nextshift')));
});

// ---------- Stop ----------

test('Stop: silent when STATE.md is fresh', () => {
  const dir = initProject();
  const r = run('stop.js', { input: base(dir, { hook_event_name: 'Stop', stop_hook_active: false }) });
  assert.equal(r.code, 0);
  assert.equal(r.out, '');
});

test('Stop: silent when the session itself is young, even if STATE.md is old', () => {
  const dir = initProject();
  ago(ns(dir, 'STATE.md'), 300);
  run('session-start.js', { input: base(dir, { source: 'startup' }) });
  const r = run('stop.js', { input: base(dir, { stop_hook_active: false }) });
  assert.equal(r.out, '');
});

test('Stop: blocks once with a checkpoint reminder when state is stale in a long session, then stays quiet', () => {
  const dir = initProject();
  ago(ns(dir, 'STATE.md'), 300);
  fs.writeFileSync(ns(dir, '.runtime.json'), JSON.stringify({ sessions: { 'sess-1': { firstSeen: Date.now() - 200 * 60000 } } }));
  const r1 = run('stop.js', { input: base(dir, { stop_hook_active: false }) });
  const json = JSON.parse(r1.out);
  assert.equal(json.decision, 'block');
  assert.match(json.reason, /checkpoint/);
  // Second stop right after: throttled.
  const r2 = run('stop.js', { input: base(dir, { stop_hook_active: false }) });
  assert.equal(r2.out, '');
});

test('Stop: never blocks when stop_hook_active is true or the reminder is disabled', () => {
  const dir = initProject();
  ago(ns(dir, 'STATE.md'), 300);
  const rt = JSON.stringify({ sessions: { 'sess-1': { firstSeen: Date.now() - 200 * 60000 } } });
  fs.writeFileSync(ns(dir, '.runtime.json'), rt);
  assert.equal(run('stop.js', { input: base(dir, { stop_hook_active: true }) }).out, '');
  assert.equal(run('stop.js', { input: base(dir, {}), extraEnv: { NEXTSHIFT_STOP_REMIND_MINUTES: '0' } }).out, '');
});

test('Stop: silent without .nextshift', () => {
  const dir = tmpProject();
  assert.equal(run('stop.js', { input: base(dir, {}) }).out, '');
});

// ---------- SessionEnd ----------

test('SessionEnd: logs the end reason and flags a session that never updated STATE.md', () => {
  const dir = initProject();
  ago(ns(dir, 'STATE.md'), 60);
  run('session-start.js', { input: base(dir, { source: 'startup' }) });
  const r = run('session-end.js', { input: base(dir, { hook_event_name: 'SessionEnd', reason: 'prompt_input_exit' }) });
  assert.equal(r.code, 0, r.err);
  assert.match(read(ns(dir, 'LOG.md')), /\[auto\] session ended \(prompt_input_exit\), STATE\.md NOT updated this session$/m);
});

test('SessionEnd: plain end line when STATE.md was updated during the session', () => {
  const dir = initProject();
  fs.writeFileSync(ns(dir, '.runtime.json'), JSON.stringify({ sessions: { 'sess-1': { firstSeen: Date.now() - 60000 } } }));
  fs.writeFileSync(ns(dir, 'STATE.md'), '# STATE\nupdated\n');
  run('session-end.js', { input: base(dir, { reason: 'clear' }) });
  const log = read(ns(dir, 'LOG.md'));
  assert.match(log, /\[auto\] session ended \(clear\)$/m);
  assert.doesNotMatch(log, /NOT updated/);
  assert.deepEqual(JSON.parse(read(ns(dir, '.runtime.json'))).sessions, {});
});

test('SessionEnd: fast enough for the SessionEnd budget', () => {
  const dir = initProject();
  const t = Date.now();
  run('session-end.js', { input: base(dir, { reason: 'other' }) });
  assert.ok(Date.now() - t < 1500, `took ${Date.now() - t} ms`);
});

// ---------- helpers ----------

test('log.js appends a timestamped line; status.js prints the briefing', () => {
  const dir = initProject();
  const l = run('log.js', { args: ['decided', 'to', 'ship'], cwd: dir });
  assert.equal(l.code, 0, l.err);
  assert.match(read(ns(dir, 'LOG.md')), /· decided to ship$/m);
  const s = run('status.js', { args: [dir] });
  assert.match(s.out, /nextshift resume briefing/);
  assert.match(s.out, /decided to ship/);
});

test('log.js fails clearly outside a nextshift project; status.js explains', () => {
  const dir = tmpProject();
  const l = run('log.js', { args: ['x'], cwd: dir });
  assert.equal(l.code, 1);
  assert.match(l.err, /nextshift:init/);
  assert.match(run('status.js', { args: [dir] }).out, /not initialised/);
});

// ---------- manifests ----------

test('manifests are valid JSON and reference existing scripts', () => {
  const plugin = JSON.parse(read(path.join(ROOT, '.claude-plugin', 'plugin.json')));
  const market = JSON.parse(read(path.join(ROOT, '.claude-plugin', 'marketplace.json')));
  assert.equal(plugin.name, 'nextshift');
  assert.equal(market.plugins[0].name, plugin.name);
  assert.equal(market.plugins[0].source, './');
  const hooks = JSON.parse(read(path.join(ROOT, 'hooks', 'hooks.json'))).hooks;
  for (const ev of ['SessionStart', 'PreCompact', 'Stop', 'SessionEnd']) {
    const h = hooks[ev][0].hooks[0];
    assert.equal(h.command, 'node');
    const script = h.args[0].replace('${CLAUDE_PLUGIN_ROOT}', ROOT);
    assert.ok(fs.existsSync(script), script);
  }
  for (const s of ['init', 'checkpoint', 'status', 'long-run-discipline']) {
    const md = read(path.join(ROOT, 'skills', s, 'SKILL.md'));
    assert.match(md, /^---\n[\s\S]*?description: .+[\s\S]*?\n---\n/, s);
  }
});

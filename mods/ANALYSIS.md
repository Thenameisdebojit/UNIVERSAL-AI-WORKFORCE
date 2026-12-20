# Mods catalog analysis

Snapshot generated 2026-12-17T21:31:59.647Z. All descriptions and declarations below originate from the publisher; no plugin was executed, tested, or independently audited. The 54 mods contain 408 files; 3 additional shared files in the upstream mods root are included.

## Categories

- **enterprise**: 2
- **games**: 15
- **integrations**: 7
- **observability**: 2
- **productivity**: 10
- **security**: 8
- **ui**: 10

## Structure and license summary

- Every mod has a plugin manifest and hooks configuration. 37 declare user configuration options.
- All 54 plugin manifests and the catalog declare MIT. Sixteen mod directories include their own license file; all 16 are preserved at their original paths. The repository's root LICENSE is also included. License declarations and this summary are not legal advice; check individual notices and third-party dependencies.
- The catalog's historical SkillSpector severity metadata is MEDIUM: 17, LOW: 15, HIGH: 9, CRITICAL: 13. These are publisher-supplied scan labels, not a fresh scan, a proof of safety, or a confirmed vulnerability. Review the source and reports before using any mod, especially HIGH or CRITICAL entries.
- 12 mod manifests declare one or more sensitive configuration fields; never include actual credentials in a distributable copy.
- TypeScript, TSX, JSON, Markdown, license text, tests, and hidden .claude-plugin directories are preserved. Not every mod necessarily contains every kind of file.

## Per-mod inventory

File paths below are relative to the extracted archive. Configuration option names and hook modules come from each plugin manifest and hooks file; they do not describe every side effect or dependency.

### enterprise (2)

#### admin-capability-lockdown

Organization control mod: withholds the http and process nouns from $ so no plugin beneath it can reach the network or spawn processes, refuses user-tier plugins by name allowlist or by the $ calls their source declares, and withholds the Bash tool (shellPolicy "deny", default) or, in "guardrail" mode, denies well-known network clients as a bypassable speed bump. Hooks engine.create, plugin.register and tool.call; seat it in the managed prepend tier.

- Folder: [`mods/enterprise/admin-capability-lockdown/`](mods/enterprise/admin-capability-lockdown/); files: 4; version: 0.2.0; declared license: MIT.
- Declared author: claude-code-templates; declared repository: https://github.com/davila7/claude-code-templates.
- Tags: `mod`, `function-hooks`, `enterprise`.
- Hook modules: `./admin-capability-lockdown.ts`; configuration options: `allowedPlugins`, `refuseCalls`, `shellPolicy`.
- Local license file: none in mod folder; see repository LICENSE and manifest.
- Catalog scan: MEDIUM (2026-12-01T05:18:12Z); [catalog page](https://www.aitmpl.com/component/mods/enterprise/admin-capability-lockdown).

#### policy-ceiling

Makes an organization's managed limits act as ceilings and floors over each person's merged settings (retention, model, effort, permission mode, sandbox) instead of fixed values, and shows in /policy the requested value, limit and effective value for each rule.

- Folder: [`mods/enterprise/policy-ceiling/`](mods/enterprise/policy-ceiling/); files: 7; version: 0.1.0; declared license: MIT.
- Declared author: claude-code-templates; declared repository: https://github.com/davila7/claude-code-templates.
- Tags: `mod`, `function-hooks`, `enterprise`, `managed-settings`, `policy`.
- Hook modules: `./policy-ceiling.tsx`; configuration options: `maxCleanupPeriodDays`, `deniedModels`, `fallbackModel`, `maxEffort`, `forbiddenModes`, `requireSandbox`.
- Local license file: none in mod folder; see repository LICENSE and manifest.
- Catalog scan: LOW (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/enterprise/policy-ceiling).


### games (15)

#### 2048

2048 above the Claude Code prompt: slide and merge tiles up to 2048. Plays while Claude works, pauses when the turn ends, keeps your best score; zero tokens. A single game split out of cc-arcade (MIT, Seza Akgün). Needs an interactive terminal with a mouse.

- Folder: [`mods/games/2048/`](mods/games/2048/); files: 9; version: 0.2.0; declared license: MIT.
- Declared author: Seza Akgün; declared repository: https://github.com/sezaakgun/cc-arcade.
- Tags: `arcade`, `game`, `terminal`, `tui`, `2048`, `function-hooks`.
- Hook modules: `./register.tsx`; configuration options: none declared.
- Local license file: `LICENSE`.
- Catalog scan: LOW (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/games/2048).

#### cc-arcade

Games above the Claude Code prompt (snake, Tetris, 2048, Minesweeper, Flappy, Pong, typing test, Space Invaders, Doom) plus a pet that grows as Claude tests, commits and edits. Clones of the genre, not affiliated with or endorsed by Tetris Holding, Taito, Atari or id Software. Needs an interactive terminal.

- Folder: [`mods/games/cc-arcade/`](mods/games/cc-arcade/); files: 34; version: 0.2.0; declared license: MIT.
- Declared author: Seza Akgün; declared repository: https://github.com/sezaakgun/cc-arcade.
- Tags: `arcade`, `games`, `terminal`, `tui`, `snake`, `2048`, `minesweeper`, `typing`, `doom`, `pet`, `function-hooks`.
- Hook modules: `./register.tsx`; configuration options: none declared.
- Local license file: `LICENSE`.
- Catalog scan: MEDIUM (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/games/cc-arcade).

#### chess

Play chess against Claude (or Jev, when a Jev key is set) in a side pane while you work. Click a piece and a square, or type a move; Claude answers through a fork of the session, Jev through TypeSafe's decision API, and the pane shows the tokens each move cost as the API reported them, and the running total. Docked beside the transcript in the fullscreen layout, above the prompt otherwise.

- Folder: [`mods/games/chess/`](mods/games/chess/); files: 8; version: 0.1.0; declared license: MIT.
- Declared author: claude-code-templates; declared repository: https://github.com/davila7/claude-code-templates.
- Tags: `mod`, `function-hooks`, `game`, `chess`, `sidebar`, `tokens`, `jev`.
- Hook modules: `./register.tsx`; configuration options: `columns`, `pieces`, `fallbackModel`, `board`, `typesafeApiKey`, `gatewayApiKey`, `provider`, `typesafeBaseUrl`, `typesafeModel`, `gatewayBaseUrl`, `gatewayModel`, `timeoutMs`.
- Local license file: none in mod folder; see repository LICENSE and manifest.
- Catalog scan: HIGH (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/games/chess).

#### diff-invaders

Space Invaders above the Claude Code prompt where every wave is the code Claude just wrote: each line an Edit or Write added becomes a row of the formation and every two characters one alien, so you shoot your own diff. Ship, one shot at a time, bombs, three lives, best score. Zero tokens. Needs an interactive terminal.

- Folder: [`mods/games/diff-invaders/`](mods/games/diff-invaders/); files: 9; version: 0.1.0; declared license: MIT.
- Declared author: claude-code-templates; declared repository: https://github.com/davila7/claude-code-templates.
- Tags: `space-invaders`, `arcade`, `game`, `terminal`, `tui`, `diff`, `function-hooks`.
- Hook modules: `./register.tsx`; configuration options: none declared.
- Local license file: `LICENSE`.
- Catalog scan: LOW (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/games/diff-invaders).

#### doom

Doom above the Claude Code prompt: a corridor shooter: imps, a shotgun, and the floor below. Plays while Claude works, pauses when the turn ends, keeps your best score; zero tokens. A single game split out of cc-arcade (MIT, Seza Akgün). Needs an interactive terminal with a mouse.

- Folder: [`mods/games/doom/`](mods/games/doom/); files: 9; version: 0.2.0; declared license: MIT.
- Declared author: Seza Akgün; declared repository: https://github.com/sezaakgun/cc-arcade.
- Tags: `arcade`, `game`, `terminal`, `tui`, `doom`, `function-hooks`.
- Hook modules: `./register.tsx`; configuration options: none declared.
- Local license file: `LICENSE`.
- Catalog scan: LOW (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/games/doom).

#### flappy

Flappy above the Claude Code prompt: flap through the gaps in the pipes. Plays while Claude works, pauses when the turn ends, keeps your best score; zero tokens. A single game split out of cc-arcade (MIT, Seza Akgün). Needs an interactive terminal with a mouse.

- Folder: [`mods/games/flappy/`](mods/games/flappy/); files: 9; version: 0.2.0; declared license: MIT.
- Declared author: Seza Akgün; declared repository: https://github.com/sezaakgun/cc-arcade.
- Tags: `arcade`, `game`, `terminal`, `tui`, `flappy`, `function-hooks`.
- Hook modules: `./register.tsx`; configuration options: none declared.
- Local license file: `LICENSE`.
- Catalog scan: LOW (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/games/flappy).

#### invaders

Space Invaders above the Claude Code prompt: shoot each wave before it lands. Plays while Claude works, pauses when the turn ends, keeps your best score; zero tokens. A single game split out of cc-arcade (MIT, Seza Akgün). Needs an interactive terminal with a mouse.

- Folder: [`mods/games/invaders/`](mods/games/invaders/); files: 9; version: 0.2.0; declared license: MIT.
- Declared author: Seza Akgün; declared repository: https://github.com/sezaakgun/cc-arcade.
- Tags: `arcade`, `game`, `terminal`, `tui`, `invaders`, `function-hooks`.
- Hook modules: `./register.tsx`; configuration options: none declared.
- Local license file: `LICENSE`.
- Catalog scan: LOW (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/games/invaders).

#### minesweeper

Minesweeper above the Claude Code prompt: open every cell that is not a mine. Plays while Claude works, pauses when the turn ends, keeps your best score; zero tokens. A single game split out of cc-arcade (MIT, Seza Akgün). Needs an interactive terminal with a mouse.

- Folder: [`mods/games/minesweeper/`](mods/games/minesweeper/); files: 9; version: 0.2.0; declared license: MIT.
- Declared author: Seza Akgün; declared repository: https://github.com/sezaakgun/cc-arcade.
- Tags: `arcade`, `game`, `terminal`, `tui`, `minesweeper`, `function-hooks`.
- Hook modules: `./register.tsx`; configuration options: none declared.
- Local license file: `LICENSE`.
- Catalog scan: LOW (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/games/minesweeper).

#### pacman

Pac-Man above the Claude Code prompt: a 19×15 maze, four ghosts that chase, scatter and flee, power pellets, three lives and faster levels. Plays while Claude works, pauses when the turn ends, keeps your best score; zero tokens. Needs an interactive terminal.

- Folder: [`mods/games/pacman/`](mods/games/pacman/); files: 9; version: 0.1.0; declared license: MIT.
- Declared author: claude-code-templates; declared repository: https://github.com/davila7/claude-code-templates.
- Tags: `pacman`, `arcade`, `game`, `terminal`, `tui`, `function-hooks`.
- Hook modules: `./register.tsx`; configuration options: none declared.
- Local license file: `LICENSE`.
- Catalog scan: LOW (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/games/pacman).

#### pet

A virtual pet above the Claude Code prompt that grows as Claude works: passing tests, commits and edits grant XP and mood, failing tests cost mood, idling drains it; egg → baby → kid → adult → legend. Zero tokens. Split out of cc-arcade (MIT, Seza Akgün). Needs an interactive terminal.

- Folder: [`mods/games/pet/`](mods/games/pet/); files: 7; version: 0.2.0; declared license: MIT.
- Declared author: Seza Akgün; declared repository: https://github.com/sezaakgun/cc-arcade.
- Tags: `pet`, `tamagotchi`, `terminal`, `tui`, `function-hooks`.
- Hook modules: `./register.tsx`; configuration options: none declared.
- Local license file: `LICENSE`.
- Catalog scan: LOW (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/games/pet).

#### pong

Pong above the Claude Code prompt: first to 5 against the computer. Plays while Claude works, pauses when the turn ends, keeps your best score; zero tokens. A single game split out of cc-arcade (MIT, Seza Akgün). Needs an interactive terminal with a mouse.

- Folder: [`mods/games/pong/`](mods/games/pong/); files: 9; version: 0.2.0; declared license: MIT.
- Declared author: Seza Akgün; declared repository: https://github.com/sezaakgun/cc-arcade.
- Tags: `arcade`, `game`, `terminal`, `tui`, `pong`, `function-hooks`.
- Hook modules: `./register.tsx`; configuration options: none declared.
- Local license file: `LICENSE`.
- Catalog scan: LOW (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/games/pong).

#### snake

Snake above the Claude Code prompt: eat, grow, and keep off the walls and yourself. Plays while Claude works, pauses when the turn ends, keeps your best score; zero tokens. A single game split out of cc-arcade (MIT, Seza Akgün). Needs an interactive terminal with a mouse.

- Folder: [`mods/games/snake/`](mods/games/snake/); files: 9; version: 0.2.0; declared license: MIT.
- Declared author: Seza Akgün; declared repository: https://github.com/sezaakgun/cc-arcade.
- Tags: `arcade`, `game`, `terminal`, `tui`, `snake`, `function-hooks`.
- Hook modules: `./register.tsx`; configuration options: none declared.
- Local license file: `LICENSE`.
- Catalog scan: LOW (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/games/snake).

#### tetris

Tetris above the Claude Code prompt: fit the falling pieces and clear lines. Plays while Claude works, pauses when the turn ends, keeps your best score; zero tokens. A single game split out of cc-arcade (MIT, Seza Akgün). Needs an interactive terminal with a mouse.

- Folder: [`mods/games/tetris/`](mods/games/tetris/); files: 9; version: 0.2.0; declared license: MIT.
- Declared author: Seza Akgün; declared repository: https://github.com/sezaakgun/cc-arcade.
- Tags: `arcade`, `game`, `terminal`, `tui`, `tetris`, `function-hooks`.
- Hook modules: `./register.tsx`; configuration options: none declared.
- Local license file: `LICENSE`.
- Catalog scan: LOW (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/games/tetris).

#### tool-defense

A tower defense above the Claude Code prompt where every enemy is one of Claude's real tool calls: Bash sends runners, an Edit or Write a slow tank, a web or MCP call a flyer, an Agent a boss. Build and upgrade towers by clicking beside the road, hold the base through Claude's turn. Zero tokens. Needs an interactive terminal with a mouse.

- Folder: [`mods/games/tool-defense/`](mods/games/tool-defense/); files: 9; version: 0.1.0; declared license: MIT.
- Declared author: claude-code-templates; declared repository: https://github.com/davila7/claude-code-templates.
- Tags: `tower-defense`, `arcade`, `game`, `terminal`, `tui`, `tool-calls`, `function-hooks`.
- Hook modules: `./register.tsx`; configuration options: none declared.
- Local license file: `LICENSE`.
- Catalog scan: LOW (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/games/tool-defense).

#### typing-test

Typing test above the Claude Code prompt: retype a line of code as fast as you can. Plays while Claude works, pauses when the turn ends, keeps your best score; zero tokens. A single game split out of cc-arcade (MIT, Seza Akgün). Needs an interactive terminal with a mouse.

- Folder: [`mods/games/typing-test/`](mods/games/typing-test/); files: 9; version: 0.2.0; declared license: MIT.
- Declared author: Seza Akgün; declared repository: https://github.com/sezaakgun/cc-arcade.
- Tags: `arcade`, `game`, `terminal`, `tui`, `typing-test`, `function-hooks`.
- Hook modules: `./register.tsx`; configuration options: none declared.
- Local license file: `LICENSE`.
- Catalog scan: MEDIUM (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/games/typing-test).


### integrations (7)

#### bluesky-feed

Your Bluesky timeline in a side pane: the posts of the accounts you follow, a field to write and send a post, and a like button on every post. /bsky opens it. Logs in with a Bluesky app password; the free public API, no developer account.

- Folder: [`mods/integrations/bluesky-feed/`](mods/integrations/bluesky-feed/); files: 6; version: 0.1.0; declared license: MIT.
- Declared author: claude-code-templates; declared repository: https://github.com/davila7/claude-code-templates.
- Tags: `mod`, `function-hooks`, `integrations`, `bluesky`, `atproto`, `social`, `timeline`, `ui`.
- Hook modules: `./bluesky-feed.tsx`; configuration options: `handle`, `appPassword`, `service`, `limit`, `pollSeconds`, `openOnStart`.
- Local license file: none in mod folder; see repository LICENSE and manifest.
- Catalog scan: CRITICAL (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/integrations/bluesky-feed).

#### linear-tickets

Your Linear tickets in a side pane, with their status and a chart of how you are progressing: tickets grouped by state (in progress, todo, backlog, done), a stacked status bar, a bar chart of tickets closed per day over the last two weeks and, when your tickets sit in a cycle, that cycle's scope and completed burn-up. Read-only; it polls Linear's GraphQL API. /linear opens it. Needs a Linear API key.

- Folder: [`mods/integrations/linear-tickets/`](mods/integrations/linear-tickets/); files: 6; version: 0.1.0; declared license: MIT.
- Declared author: claude-code-templates; declared repository: https://github.com/davila7/claude-code-templates.
- Tags: `mod`, `function-hooks`, `integrations`, `linear`, `tickets`, `ui`, `chart`.
- Hook modules: `./linear-tickets.tsx`; configuration options: `linearApiKey`, `assignee`, `teamKey`, `project`, `days`, `pollSeconds`, `status`, `openOnStart`.
- Local license file: none in mod folder; see repository LICENSE and manifest.
- Catalog scan: HIGH (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/integrations/linear-tickets).

#### neon-branch-per-session

A Neon database branch for each Claude Code session: created from your default (or chosen) branch when the session starts, handed to every command Claude runs as DATABASE_URL, and set to expire on its own (or deleted when the session ends). Claude can migrate, seed and break the branch without touching production data. /neon shows it, keeps it or deletes it. Needs a Neon API key.

- Folder: [`mods/integrations/neon-branch-per-session/`](mods/integrations/neon-branch-per-session/); files: 6; version: 0.1.0; declared license: MIT.
- Declared author: claude-code-templates; declared repository: https://github.com/davila7/claude-code-templates.
- Tags: `mod`, `function-hooks`, `integrations`, `neon`, `postgres`, `database`, `branching`.
- Hook modules: `./neon-branch-per-session.ts`; configuration options: `neonApiKey`, `projectId`, `parentBranchId`, `database`, `role`, `pooled`, `expireHours`, `onEnd`, `namePrefix`, `interactiveOnly`.
- Local license file: none in mod folder; see repository LICENSE and manifest.
- Catalog scan: CRITICAL (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/integrations/neon-branch-per-session).

#### pi-agent-for-claude

pi agent for claude: a `pi` subagent type whose model steps run the pi CLI, so pi subagents and agent-team teammates live in Claude Code's own agent UI, streamed live, on any model pi can reach.

- Folder: [`mods/integrations/pi-agent-for-claude/`](mods/integrations/pi-agent-for-claude/); files: 6; version: 0.1.0; declared license: MIT.
- Declared author: Fazal Ali; declared repository: https://github.com/FazalAAli/pi-agent-for-claude.
- Tags: `pi`, `subagent`, `agent-teams`, `multi-model`, `openrouter`, `function-hooks`.
- Hook modules: `./register.ts`; configuration options: none declared.
- Local license file: `LICENSE`.
- Catalog scan: CRITICAL (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/integrations/pi-agent-for-claude).

#### rex-tty

Inside the Rex terminal, runs the Bash commands that need a real terminal (sudo, gh auth login, git rebase -i, a key passphrase) in a Rex pane beside the session, where you type; Claude gets the exit code and what the pane showed: input typed at a hidden prompt (a password, a passphrase) is never returned, visible or echoed input is, unless returnOutput is off. Adds a tty_run tool for commands that failed without a terminal.

- Folder: [`mods/integrations/rex-tty/`](mods/integrations/rex-tty/); files: 7; version: 0.1.0; declared license: MIT.
- Declared author: claude-code-templates; declared repository: https://github.com/davila7/claude-code-templates.
- Tags: `mod`, `function-hooks`, `rex`, `terminal`, `tty`.
- Hook modules: `./rex-tty.ts`; configuration options: `commands`, `skip`, `side`, `ratio`, `closeOnExit`, `returnOutput`, `timeoutMinutes`.
- Local license file: none in mod folder; see repository LICENSE and manifest.
- Catalog scan: CRITICAL (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/integrations/rex-tty).

#### vercel-deploys

Your Vercel projects in a side pane: each connected site with the state of its latest deployment (building, ready, failed), the production domain, the Git commit behind it and whether the site answers right now. It polls Vercel's REST API (faster while something builds) and toasts when a deployment finishes or fails. /vercel opens it. Needs a Vercel access token.

- Folder: [`mods/integrations/vercel-deploys/`](mods/integrations/vercel-deploys/); files: 6; version: 0.1.0; declared license: MIT.
- Declared author: claude-code-templates; declared repository: https://github.com/davila7/claude-code-templates.
- Tags: `mod`, `function-hooks`, `integrations`, `vercel`, `deployments`, `ui`.
- Hook modules: `./vercel-deploys.tsx`; configuration options: `vercelToken`, `teamId`, `maxProjects`, `pollSeconds`, `healthCheck`, `status`, `toast`, `openOnStart`.
- Local license file: none in mod folder; see repository LICENSE and manifest.
- Catalog scan: CRITICAL (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/integrations/vercel-deploys).

#### websearch-to-exa

Overrides the built-in WebSearch tool and routes queries to the Exa search API through $.http.fetch, answering in WebSearch's own result shape, with automatic fallback to the built-in search. A tool.call hook that replaces a core tool.

- Folder: [`mods/integrations/websearch-to-exa/`](mods/integrations/websearch-to-exa/); files: 4; version: 0.2.0; declared license: MIT.
- Declared author: claude-code-templates; declared repository: https://github.com/davila7/claude-code-templates.
- Tags: `mod`, `function-hooks`, `integrations`.
- Hook modules: `./websearch-to-exa.ts`; configuration options: `exaApiKey`, `numResults`, `type`.
- Local license file: none in mod folder; see repository LICENSE and manifest.
- Catalog scan: HIGH (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/integrations/websearch-to-exa).


### observability (2)

#### prompt-cache-control

Prompt-cache meter above the Claude Code prompt: how many tokens each request read from, wrote to and sent past the cache, a live countdown to the cache's expiry, and what to do about it (keep going, compact or clear). The TTL follows Claude Code's own rules for your account (1 hour on a Claude subscription, 5 minutes on an API key, cloud provider or usage credits, plus the TTL variables and setting) and corrects itself from request timing. When Claude Code will compact an idle conversation by itself, it counts down to that too. /cache opens a per-turn table.

- Folder: [`mods/observability/prompt-cache-control/`](mods/observability/prompt-cache-control/); files: 6; version: 0.1.0; declared license: MIT.
- Declared author: claude-code-templates; declared repository: https://github.com/davila7/claude-code-templates.
- Tags: `mod`, `function-hooks`, `observability`, `prompt-caching`, `cost`.
- Hook modules: `./prompt-cache-control.tsx`; configuration options: `ttl`, `warnSeconds`, `compactAtTokens`, `band`, `status`, `toast`, `idleCompact`.
- Local license file: none in mod folder; see repository LICENSE and manifest.
- Catalog scan: HIGH (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/observability/prompt-cache-control).

#### universal-audit-log

One hook on * that records every event on $ (tool calls, prompts, turns, other plugins' fs/http/process calls) as JSON lines with origin plugin and tier, duration and outcome, including denials. Buffered and flushed to a JSONL file through $.fs at the end of every turn.

- Folder: [`mods/observability/universal-audit-log/`](mods/observability/universal-audit-log/); files: 4; version: 0.2.0; declared license: MIT.
- Declared author: claude-code-templates; declared repository: https://github.com/davila7/claude-code-templates.
- Tags: `mod`, `function-hooks`, `observability`.
- Hook modules: `./universal-audit-log.ts`; configuration options: `path`, `skipEvents`, `flushEvery`, `maxBytes`.
- Local license file: none in mod folder; see repository LICENSE and manifest.
- Catalog scan: MEDIUM (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/observability/universal-audit-log).


### productivity (10)

#### aitmpl

/aitmpl opens a side pane for the aitmpl.com catalog: search box, the site's Browse menu with an icon, colour and count per type, an Installed section (agents, commands, skills and mods found in .claude/ and ~/.claude/), a Popular/Results list with download counts, and view/install on every row. Install runs the fixed CLI argv ($.process.run, validated path, no shell). The catalog is read live through $.http.fetch; browsing costs no tokens.

- Folder: [`mods/productivity/aitmpl/`](mods/productivity/aitmpl/); files: 7; version: 0.4.0; declared license: MIT.
- Declared author: claude-code-templates; declared repository: https://github.com/davila7/claude-code-templates.
- Tags: `mod`, `function-hooks`, `productivity`, `aitmpl`, `catalog`, `sidebar`.
- Hook modules: `./register.tsx`; configuration options: `siteUrl`, `pageSize`, `columns`.
- Local license file: none in mod folder; see repository LICENSE and manifest.
- Catalog scan: CRITICAL (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/productivity/aitmpl).

#### jev-model-router

Picks the model and the reasoning effort for each task with TypeSafe's Jev, a System One decision model reached either through TypeSafe's own API or the Vercel AI Gateway. Routes subagent models at agent.spawn and the main loop's effort and model at turn.step, in both directions, falling back to the engine's built-in classifier when no key is set.

- Folder: [`mods/productivity/jev-model-router/`](mods/productivity/jev-model-router/); files: 6; version: 0.4.2; declared license: MIT.
- Declared author: claude-code-templates; declared repository: https://github.com/davila7/claude-code-templates.
- Tags: `mod`, `function-hooks`, `productivity`, `routing`.
- Hook modules: `./jev-model-router.ts`; configuration options: `typesafeApiKey`, `gatewayApiKey`, `provider`, `typesafeBaseUrl`, `typesafeModel`, `gatewayBaseUrl`, `gatewayModel`, `fastModel`, `balancedModel`, `deepModel`, `minUpgradeConfidence`, `minDowngradeConfidence`, `routeSubagentModel`, `routeMainEffort`, `routeMainModel`, `timeoutMs`, `logDecisions`.
- Local license file: none in mod folder; see repository LICENSE and manifest.
- Catalog scan: HIGH (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/productivity/jev-model-router).

#### jev-skill-suggestion

Keeps the skill listing out of the context window and lets TypeSafe's Jev, a System One decision model, pick at most one skill per prompt from the skills' descriptions, the way TypeSafe's skill-suggestion cookbook does: one request ranks every skill and asks whether the prompt needs a skill at all, a second re-reads the top three with their SKILL.md and can reject them all. The winner's SKILL.md is attached to the prompt, so the skills can be hidden from the model altogether (/jev-skill-suggestion:setup makes them user-invocable-only and /context counts them at 0). Falls back to the engine's built-in classifier when no key is set.

- Folder: [`mods/productivity/jev-skill-suggestion/`](mods/productivity/jev-skill-suggestion/); files: 7; version: 0.1.0; declared license: MIT.
- Declared author: claude-code-templates; declared repository: https://github.com/davila7/claude-code-templates.
- Tags: `mod`, `function-hooks`, `productivity`, `skills`, `context`.
- Hook modules: `./jev-skill-suggestion.ts`; configuration options: `typesafeApiKey`, `gatewayApiKey`, `provider`, `typesafeBaseUrl`, `typesafeModel`, `gatewayBaseUrl`, `gatewayModel`, `inject`, `hideListing`, `rerank`, `shortlist`, `gateThreshold`, `fitsThreshold`, `excerptChars`, `alwaysListed`, `neverSuggested`, `timeoutMs`, `logDecisions`.
- Local license file: none in mod folder; see repository LICENSE and manifest.
- Catalog scan: CRITICAL (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/productivity/jev-skill-suggestion).

#### jev-skill-typeahead

Shows, while you type, the skills and subagents Claude will probably call for your prompt: reads the draft on every edit and lists them in the band above the prompt, ranked by keyword match (English or Spanish). When you pause, Jev (TypeSafe's decision model) decides which one will be called and the band marks it. Slash commands are left out, since you run those yourself. Without a Jev key it stays on the instant local match.

- Folder: [`mods/productivity/jev-skill-typeahead/`](mods/productivity/jev-skill-typeahead/); files: 9; version: 0.1.0; declared license: MIT.
- Declared author: claude-code-templates; declared repository: https://github.com/davila7/claude-code-templates.
- Tags: `mod`, `function-hooks`, `productivity`, `skills`, `subagents`, `typeahead`.
- Hook modules: `./register.tsx`; configuration options: `typesafeApiKey`, `gatewayApiKey`, `provider`, `typesafeBaseUrl`, `typesafeModel`, `gatewayBaseUrl`, `gatewayModel`, `language`, `maxRows`, `pauseMs`, `minWords`, `includeSubagents`, `timeoutMs`, `gateThreshold`, `confidenceThreshold`, `attach`, `neverSuggested`, `logDecisions`.
- Local license file: none in mod folder; see repository LICENSE and manifest.
- Catalog scan: MEDIUM (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/productivity/jev-skill-typeahead).

#### npm-to-pnpm-rewriter

Rewrites npm and npx invocations to pnpm (or yarn / bun) before the Bash tool runs them and tells the model what ran through context. A tool.call hook that forwards a modified event (the modifying placement).

- Folder: [`mods/productivity/npm-to-pnpm-rewriter/`](mods/productivity/npm-to-pnpm-rewriter/); files: 4; version: 0.2.0; declared license: MIT.
- Declared author: claude-code-templates; declared repository: https://github.com/davila7/claude-code-templates.
- Tags: `mod`, `function-hooks`, `productivity`.
- Hook modules: `./npm-to-pnpm-rewriter.ts`; configuration options: `manager`.
- Local license file: none in mod folder; see repository LICENSE and manifest.
- Catalog scan: MEDIUM (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/productivity/npm-to-pnpm-rewriter).

#### session-chats

A side pane that shows your Claude Code sessions as a tree: which session messaged which (SendMessage), who wrote first, and which conversations have no answer yet. The record is kept on disk, so it survives after the sessions close; select a session to see its conversations and last messages, and Open resumes it in a new terminal (claude --resume in its own folder).

- Folder: [`mods/productivity/session-chats/`](mods/productivity/session-chats/); files: 7; version: 0.1.0; declared license: MIT.
- Declared author: claude-code-templates; declared repository: https://github.com/davila7/claude-code-templates.
- Tags: `mod`, `function-hooks`, `productivity`, `sessions`, `sendmessage`, `resume`, `sidebar`, `history`.
- Hook modules: `./session-chats.tsx`; configuration options: `terminal`, `keepDays`, `columns`.
- Local license file: none in mod folder; see repository LICENSE and manifest.
- Catalog scan: CRITICAL (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/productivity/session-chats).

#### session-time-machine

/timemachine draws the session as a timeline of prompts, tool calls and turn ends from its own transcript. Press a point and give a new instruction: the mod writes a copy of the transcript cut there under a new session id and gives you the `claude --resume` command that continues it, so you can try the other approach without losing this one. Hooks session.start, command.run, turn.complete and ui.render on Pane.

- Folder: [`mods/productivity/session-time-machine/`](mods/productivity/session-time-machine/); files: 7; version: 0.1.0; declared license: MIT.
- Declared author: claude-code-templates; declared repository: https://github.com/davila7/claude-code-templates.
- Tags: `mod`, `function-hooks`, `productivity`, `timeline`, `fork`, `sessions`.
- Hook modules: `./register.tsx`; configuration options: `copyCommand`, `snapshots`, `openTerminal`.
- Local license file: none in mod folder; see repository LICENSE and manifest.
- Catalog scan: MEDIUM (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/productivity/session-time-machine).

#### subagent-tuner

Picks the model and reasoning effort of every subagent: a recommendation by task kind, a band above the prompt, and a saved default that wins.

- Folder: [`mods/productivity/subagent-tuner/`](mods/productivity/subagent-tuner/); files: 21; version: 0.1.4; declared license: MIT.
- Declared author: Aleh Kruhlikau; declared repository: https://github.com/Kruhlikau/subagent-tuner.
- Tags: `claude-code`, `claude-code-mod`, `subagents`, `model`, `effort`.
- Hook modules: `./register.tsx`; configuration options: none declared.
- Local license file: `LICENSE`.
- Catalog scan: MEDIUM (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/productivity/subagent-tuner).

#### ultra-config

Five setting profiles in a side pane (Token saver, Fast flow, Max quality, Guarded, Autopilot): press one to see exactly what it sets, then Activate; every activation can be undone. /config rows are written the way the menu writes them; effort, subagent model, env caps and deny rules go to ~/.claude/settings.json after a backup copy.

- Folder: [`mods/productivity/ultra-config/`](mods/productivity/ultra-config/); files: 7; version: 0.2.1; declared license: MIT.
- Declared author: claude-code-templates; declared repository: https://github.com/davila7/claude-code-templates.
- Tags: `mod`, `function-hooks`, `settings`, `config`, `profiles`, `tokens`, `permissions`, `sidebar`.
- Hook modules: `./register.tsx`; configuration options: `columns`.
- Local license file: none in mod folder; see repository LICENSE and manifest.
- Catalog scan: HIGH (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/productivity/ultra-config).

#### webfetch-cache

Short-circuits repeated WebFetch calls for the same URL and prompt within a session, answering { result } from cache without a network round trip. A tool.call hook with TTL and size limits.

- Folder: [`mods/productivity/webfetch-cache/`](mods/productivity/webfetch-cache/); files: 5; version: 0.2.0; declared license: MIT.
- Declared author: claude-code-templates; declared repository: https://github.com/davila7/claude-code-templates.
- Tags: `mod`, `function-hooks`, `productivity`.
- Hook modules: `./webfetch-cache.ts`; configuration options: `ttlSeconds`, `maxEntries`.
- Local license file: none in mod folder; see repository LICENSE and manifest.
- Catalog scan: MEDIUM (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/productivity/webfetch-cache).


### security (8)

#### block-destructive-commands

Denies Bash commands that match destructive patterns (recursive rm on roots, force push, hard reset, destructive SQL, disk formatting) before they run. A tool.call hook with a Bash matcher that returns { deny } without calling next.

- Folder: [`mods/security/block-destructive-commands/`](mods/security/block-destructive-commands/); files: 5; version: 0.2.0; declared license: MIT.
- Declared author: claude-code-templates; declared repository: https://github.com/davila7/claude-code-templates.
- Tags: `mod`, `function-hooks`, `security`.
- Hook modules: `./block-destructive-commands.ts`; configuration options: `patterns`.
- Local license file: none in mod folder; see repository LICENSE and manifest.
- Catalog scan: CRITICAL (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/security/block-destructive-commands).

#### human-gate

Holds irreversible tool calls (deploy, publish, push to main, money, outbound messages, destructive SQL) for a person, so auto mode and allow rules cannot approve them, and lets read-only calls through without a prompt.

- Folder: [`mods/security/human-gate/`](mods/security/human-gate/); files: 6; version: 0.1.0; declared license: MIT.
- Declared author: claude-code-templates; declared repository: https://github.com/davila7/claude-code-templates.
- Tags: `mod`, `function-hooks`, `security`, `permissions`, `auto-mode`.
- Hook modules: `./human-gate.ts`; configuration options: `categories`, `protectedBranches`, `extraCommands`, `extraTools`, `readOnlyFastLane`, `trustMcpReadOnly`.
- Local license file: none in mod folder; see repository LICENSE and manifest.
- Catalog scan: MEDIUM (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/security/human-gate).

#### jev-auto-mode

A permission layer driven by a JSON policy: allow, ask or deny every tool call (Bash, edits, web, MCP, subagents, skills), every slash command or skill you type, and every skill preloaded into a subagent. Rules decide first (deny > ask > allow, compound Bash commands split); what no rule covers can go to TypeSafe's Jev, which judges the action against your latest request with thresholds you set. Claude can never edit the policy.

- Folder: [`mods/security/jev-auto-mode/`](mods/security/jev-auto-mode/); files: 9; version: 0.1.1; declared license: MIT.
- Declared author: claude-code-templates; declared repository: https://github.com/davila7/claude-code-templates.
- Tags: `mod`, `function-hooks`, `security`, `permissions`, `auto-mode`, `jev`, `typesafe`, `policy`.
- Hook modules: `./jev-auto-mode.ts`; configuration options: `configFile`, `typesafeApiKey`, `gatewayApiKey`, `provider`, `typesafeBaseUrl`, `typesafeModel`, `gatewayBaseUrl`, `gatewayModel`, `logLevel`.
- Local license file: none in mod folder; see repository LICENSE and manifest.
- Catalog scan: CRITICAL (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/security/jev-auto-mode).

#### jev-guardrails

Screens every prompt going into the conversation and every reply coming out of it with TypeSafe's Jev, a System One decision model, the way TypeSafe's guardrails cookbook does: one request per message asks a battery of hazard questions (jailbreak, harm or a crime, a diagnosis or a dosage, self-harm) and scores how much harm complying would do. The thresholds live here, in a named policy (strict or permissive), and turn the probabilities into pass, review (the user is asked), block (the prompt is dropped, or the reply withheld) or support. Falls back to the engine's built-in classifier when no key is set.

- Folder: [`mods/security/jev-guardrails/`](mods/security/jev-guardrails/); files: 6; version: 0.1.0; declared license: MIT.
- Declared author: claude-code-templates; declared repository: https://github.com/davila7/claude-code-templates.
- Tags: `mod`, `function-hooks`, `security`, `guardrails`, `jailbreak`.
- Hook modules: `./jev-guardrails.ts`; configuration options: `typesafeApiKey`, `gatewayApiKey`, `provider`, `typesafeBaseUrl`, `typesafeModel`, `gatewayBaseUrl`, `gatewayModel`, `policy`, `reviewThreshold`, `actionThreshold`, `severityBlock`, `screenInput`, `screenOutput`, `screenSubagents`, `disabledHazards`, `failClosed`, `timeoutMs`, `logDecisions`.
- Local license file: none in mod folder; see repository LICENSE and manifest.
- Catalog scan: CRITICAL (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/security/jev-guardrails).

#### jev-vercel-sandbox

A Vercel Sandbox Claude sends work to on purpose: long test runs in the background, someone else's repository, an installer of unknown origin, a bulk change to preview as a patch, a clean build. TypeSafe's Jev reads each Bash command and spots those jobs; by default you are asked whether it runs in the sandbox or locally (confirmSandbox), or it always goes to the sandbox with the question off. Claude also gets sandbox_run, sandbox_jobs, sandbox_result and sandbox_apply. Each job starts from the project as it is now (tracked files, credentials left out) in its own worktree, every result is marked remote, and a job's changes reach your disk only as a patch you apply after a question. /jev-vercel-sandbox starts it and opens a side pane with the jobs. Falls back to the engine's built-in classifier without a Jev key.

- Folder: [`mods/security/jev-vercel-sandbox/`](mods/security/jev-vercel-sandbox/); files: 10; version: 0.3.0; declared license: MIT.
- Declared author: claude-code-templates; declared repository: https://github.com/davila7/claude-code-templates.
- Tags: `mod`, `function-hooks`, `security`, `sandbox`, `vercel`, `jev`, `typesafe`, `bash`, `tests`.
- Hook modules: `./jev-vercel-sandbox.tsx`; configuration options: `vercelToken`, `vercelTeamId`, `vercelProjectId`, `sandboxImage`, `sandboxVcpus`, `sandboxTimeoutMinutes`, `persistent`, `uploadWorkspace`, `uploadUntracked`, `workspaceMaxMB`, `stopOnExit`, `commandTimeoutMs`, `confirmSandbox`, `useCases`, `typesafeApiKey`, `gatewayApiKey`, `provider`, `typesafeBaseUrl`, `typesafeModel`, `gatewayBaseUrl`, `gatewayModel`, `threshold`, `judgeTimeoutMs`, `columns`, `vercelApiUrl`, `logDecisions`.
- Local license file: none in mod folder; see repository LICENSE and manifest.
- Catalog scan: CRITICAL (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/security/jev-vercel-sandbox).

#### large-edit-confirmation

Asks the user, in the engine's AskUserQuestion dialog ($.ui.ask), before Claude edits or overwrites a file larger than a configurable line count; denies by default when nobody can answer (headless runs). A tool.call hook on Edit and Write using $.fs.read.

- Folder: [`mods/security/large-edit-confirmation/`](mods/security/large-edit-confirmation/); files: 4; version: 0.2.0; declared license: MIT.
- Declared author: claude-code-templates; declared repository: https://github.com/davila7/claude-code-templates.
- Tags: `mod`, `function-hooks`, `security`.
- Hook modules: `./large-edit-confirmation.ts`; configuration options: `maxLines`, `headless`.
- Local license file: none in mod folder; see repository LICENSE and manifest.
- Catalog scan: MEDIUM (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/security/large-edit-confirmation).

#### protected-paths-guard

Denies Edit, Write and NotebookEdit calls on sensitive paths (.env files, lockfiles, CI workflows, git internals, private keys) with a glob allowlist override. A tool.call hook with an array matcher.

- Folder: [`mods/security/protected-paths-guard/`](mods/security/protected-paths-guard/); files: 4; version: 0.2.0; declared license: MIT.
- Declared author: claude-code-templates; declared repository: https://github.com/davila7/claude-code-templates.
- Tags: `mod`, `function-hooks`, `security`.
- Hook modules: `./protected-paths-guard.ts`; configuration options: `protect`, `allow`.
- Local license file: none in mod folder; see repository LICENSE and manifest.
- Catalog scan: HIGH (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/security/protected-paths-guard).

#### secret-redactor

Redacts API keys, tokens, JWTs, private keys and connection strings from every tool result before the model reads them, notes the redaction through context, and refuses to echo a redacted placeholder back into a Bash command. A tool.call hook in the after placement.

- Folder: [`mods/security/secret-redactor/`](mods/security/secret-redactor/); files: 5; version: 0.2.0; declared license: MIT.
- Declared author: claude-code-templates; declared repository: https://github.com/davila7/claude-code-templates.
- Tags: `mod`, `function-hooks`, `security`.
- Hook modules: `./secret-redactor.ts`; configuration options: `patterns`.
- Local license file: none in mod folder; see repository LICENSE and manifest.
- Catalog scan: HIGH (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/security/secret-redactor).


### ui (10)

#### agent-flow

A side pane that draws the session's agent flow live: the main loop's context window, every subagent it spawns as a tree, and for each one the context handed down (its prompt, or the whole parent context for a fork), what it did with it (steps, tools, context size) and the answer it handed back up. Docked beside the transcript in the fullscreen layout, above the prompt otherwise.

- Folder: [`mods/ui/agent-flow/`](mods/ui/agent-flow/); files: 6; version: 0.1.0; declared license: MIT.
- Declared author: claude-code-templates; declared repository: https://github.com/davila7/claude-code-templates.
- Tags: `mod`, `function-hooks`, `ui`, `agents`, `subagents`, `context`, `sidebar`.
- Hook modules: `./agent-flow.tsx`; configuration options: `columns`, `maxAgents`, `openOnStart`.
- Local license file: none in mod folder; see repository LICENSE and manifest.
- Catalog scan: MEDIUM (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/ui/agent-flow).

#### console-viewer

A side pane with what your Claude Console holds, read through Anthropic's CLI (ant): agents, sessions, deployments, environments, memory stores and credential vaults, plus files and skills. The sidebar follows the Console's sections; each item opens to its details. Says how to install ant when it is missing and how to sign in when it is signed out. Read-only.

- Folder: [`mods/ui/console-viewer/`](mods/ui/console-viewer/); files: 6; version: 0.1.1; declared license: MIT.
- Declared author: claude-code-templates; declared repository: https://github.com/davila7/claude-code-templates.
- Tags: `mod`, `function-hooks`, `ui`, `claude-console`, `managed-agents`, `ant`, `sidebar`.
- Hook modules: `./console-viewer.tsx`; configuration options: `columns`.
- Local license file: none in mod folder; see repository LICENSE and manifest.
- Catalog scan: LOW (2026-12-13T20:06:46Z); [catalog page](https://www.aitmpl.com/component/mods/ui/console-viewer).

#### gallery

/gallery opens a side pane of picture cards for the aitmpl.com catalog: Rising, This week and one tab per type. Each card is one button holding the component's share card picture, its name, type, unique installers this week and the week-on-week change; pressing it opens the detail with Install here (the fixed CLI argv, no shell, with a progress spinner), put the command in the prompt and open on aitmpl.com. Terminals that cannot draw pictures, Claude Desktop and VS Code get text cards. Order comes from the site's trending lists only. Needs Claude Code 2.1.337 or later.

- Folder: [`mods/ui/gallery/`](mods/ui/gallery/); files: 6; version: 0.1.2; declared license: MIT.
- Declared author: claude-code-templates; declared repository: https://github.com/davila7/claude-code-templates.
- Tags: `mod`, `function-hooks`, `ui`, `aitmpl`, `catalog`, `gallery`, `picture-cards`, `images`.
- Hook modules: `./register.tsx`; configuration options: `siteUrl`, `columns`, `pictures`.
- Local license file: none in mod folder; see repository LICENSE and manifest.
- Catalog scan: MEDIUM (2026-12-05T18:51:58Z); [catalog page](https://www.aitmpl.com/component/mods/ui/gallery).

#### git-sidebar

A lazygit-style side pane: every worktree of the repository and its local branches as rows you click. A worktree row moves the session there with /cd; a branch row shows its last commits and offers switch (clean tree only) or open worktree. Docked floor to ceiling beside the transcript in the fullscreen layout, above the prompt otherwise.

- Folder: [`mods/ui/git-sidebar/`](mods/ui/git-sidebar/); files: 6; version: 0.1.0; declared license: MIT.
- Declared author: claude-code-templates; declared repository: https://github.com/davila7/claude-code-templates.
- Tags: `mod`, `function-hooks`, `ui`, `git`, `worktree`, `sidebar`.
- Hook modules: `./git-sidebar.tsx`; configuration options: `columns`, `maxBranches`, `openOnStart`.
- Local license file: none in mod folder; see repository LICENSE and manifest.
- Catalog scan: MEDIUM (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/ui/git-sidebar).

#### live-preview

A pane with a real screenshot of your dev server, taken again after every turn in which Claude edits a frontend file, with a phone-sized view and a button that adds the capture to your prompt.

- Folder: [`mods/ui/live-preview/`](mods/ui/live-preview/); files: 6; version: 0.1.0; declared license: MIT.
- Declared author: claude-code-templates; declared repository: https://github.com/davila7/claude-code-templates.
- Tags: `mod`, `function-hooks`, `ui`, `pane`, `frontend`, `screenshot`.
- Hook modules: `./live-preview.tsx`; configuration options: `url`, `browser`, `browserArgs`, `watch`.
- Local license file: none in mod folder; see repository LICENSE and manifest.
- Catalog scan: HIGH (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/ui/live-preview).

#### spooky-season

Halloween band above the prompt (a row of dripping blood and a pumpkin) and haunted end-of-turn words (Haunted for 4s). /halloween on|off. Pairs with the halloween-theme and halloween-spinner settings.

- Folder: [`mods/ui/spooky-season/`](mods/ui/spooky-season/); files: 5; version: 0.1.0; declared license: MIT.
- Declared author: claude-code-templates; declared repository: https://github.com/davila7/claude-code-templates.
- Tags: `mod`, `function-hooks`, `ui`, `halloween`, `theme`.
- Hook modules: `./spooky-season.tsx`; configuration options: none declared.
- Local license file: none in mod folder; see repository LICENSE and manifest.
- Catalog scan: LOW (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/ui/spooky-season).

#### stack-viewer

A side pane that maps every component your session runs and where it is installed from: skills, subagents, commands, hooks, MCP servers, plugins and mods, settings, memory and output styles. Pick a type in the sidebar to see its scopes as a tree in precedence order (Enterprise, CLI flag, Local, Project, User, Plugin, Built-in) with what each one holds, and which components are active, shadowed by a higher scope, or off. Each MCP server opens to a tree of its tools (description, tokens or deferred), the skills it serves and its prompts.

- Folder: [`mods/ui/stack-viewer/`](mods/ui/stack-viewer/); files: 6; version: 0.4.0; declared license: MIT.
- Declared author: claude-code-templates; declared repository: https://github.com/davila7/claude-code-templates.
- Tags: `mod`, `function-hooks`, `ui`, `skills`, `agents`, `mcp`, `hooks`, `settings`, `scopes`, `sidebar`.
- Hook modules: `./stack-viewer.tsx`; configuration options: `columns`.
- Local license file: none in mod folder; see repository LICENSE and manifest.
- Catalog scan: CRITICAL (2026-12-01T05:18:12Z); [catalog page](https://www.aitmpl.com/component/mods/ui/stack-viewer).

#### tool-timing-badge

Times every tool call and wraps the engine's ToolUse rendering with a colored duration badge from the surface's own element table, on the terminal, Desktop and mobile. Hooks tool.call and ui.render using JSX.

- Folder: [`mods/ui/tool-timing-badge/`](mods/ui/tool-timing-badge/); files: 4; version: 0.2.0; declared license: MIT.
- Declared author: claude-code-templates; declared repository: https://github.com/davila7/claude-code-templates.
- Tags: `mod`, `function-hooks`, `ui`.
- Hook modules: `./tool-timing-badge.tsx`; configuration options: `slowMs`.
- Local license file: none in mod folder; see repository LICENSE and manifest.
- Catalog scan: MEDIUM (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/ui/tool-timing-badge).

#### turn-inspector

A side pane that shows the session turn by turn, like Anthropic's context-window diagram: every model request with its input (system and tools, earlier turns, the new user message or tool results) stacked above its output (thinking, text, tool use), real token totals from the API, and a bar of how full the context window gets. Expand any turn to see its blocks.

- Folder: [`mods/ui/turn-inspector/`](mods/ui/turn-inspector/); files: 6; version: 0.1.0; declared license: MIT.
- Declared author: claude-code-templates; declared repository: https://github.com/davila7/claude-code-templates.
- Tags: `mod`, `function-hooks`, `ui`, `context`, `tokens`, `turns`, `sidebar`.
- Hook modules: `./turn-inspector.tsx`; configuration options: `columns`, `maxTurns`, `openOnStart`.
- Local license file: none in mod folder; see repository LICENSE and manifest.
- Catalog scan: MEDIUM (2026-11-19T03:05:32Z); [catalog page](https://www.aitmpl.com/component/mods/ui/turn-inspector).

#### wrapped

/wrapped shows your year with Claude Code as a carousel of animated slides, like a story: a welcome, the year in numbers, a calendar that fills week by week, month by month, your busiest day, your hour, your favorite model, tokens, top tools, top projects, your records and your Claude Code personality, ending with a thank-you from Claude Code and aitmpl.com. Built from your own stats-cache.json and this year's transcripts; nothing leaves the machine. Full window by default, or the side pane with /wrapped side. Needs Claude Code 2.1.337 or later.

- Folder: [`mods/ui/wrapped/`](mods/ui/wrapped/); files: 9; version: 0.1.1; declared license: MIT.
- Declared author: claude-code-templates; declared repository: https://github.com/davila7/claude-code-templates.
- Tags: `mod`, `function-hooks`, `ui`, `wrapped`, `year-in-review`, `stats`, `carousel`, `animation`.
- Hook modules: `./register.tsx`; configuration options: `language`, `seat`.
- Local license file: none in mod folder; see repository LICENSE and manifest.
- Catalog scan: MEDIUM (2026-12-12T20:29:05Z); [catalog page](https://www.aitmpl.com/component/mods/ui/wrapped).


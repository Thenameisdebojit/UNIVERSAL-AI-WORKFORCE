# Hooks catalog and index

This archive preserves all 66 published aitmpl.com hooks across 12 categories, plus 31 other source files: one JSON patterns file and 30 scripts or assets. The 97 original hook-tree files are unchanged.

- Source repository: https://github.com/davila7/claude-code-templates
- Pinned commit: f03154597224a79e3f1cc19b83858800702f60d2
- Source directory: cli-tool/components/hooks/
- Catalog generated: 2026-12-17T04:31:10Z
- API: https://www.aitmpl.com/api/v1/catalog/hooks.json. CATALOG.json preserves the published descriptions and metadata; the catalog supplies no keyword tags or per-hook license values for these entries.
- MANIFEST.json records original paths, byte lengths, Git blob SHA-1 identities, and Git file modes. All 67 source JSON files parse as JSON. This is not validation of hook configuration compatibility, functionality, or safety.

## License and attribution

- LICENSE is the source repository MIT license; SOURCE-README.md and SOURCE-CONTRIBUTING.md preserve the repository's attribution and contribution terms.
- The quality-gates/plan-gate.sh and scope-guard.sh files credit https://github.com/gonzalezpazmonica/pm-workspace and state MIT. tdd-gate.sh credits it as a basis and says it was rewritten. The import is described at https://github.com/davila7/claude-code-templates/pull/397. The upstream MIT notice is included as LICENSE-pm-workspace.
- The catalog's author, repository, version, and license fields are null for all 66 hooks. Review file notices and source provenance before redistribution; this is not a comprehensive legal determination.

## Safety and installation

- Hooks automatically execute in response to events. Some run shell commands, modify files, send network notifications, or handle credentials. Review all configuration and scripts before installation. None was installed or executed to produce this archive.
- The catalog's SkillSpector snapshot lists 45 LOW, 10 MEDIUM, 8 HIGH, and 3 CRITICAL entries. CRITICAL: security/skill-shell-guard (100/100), monitoring/context-timeline (83/100), and automation/telegram-pr-webhook (82/100). These static-analysis results are advisory, can have false positives, and were not independently reproduced; they are not proof of safety or maliciousness.
- Eleven configurations declare 17 supporting-file references, all present in this archive. Their intended destination and executable metadata are in the corresponding JSON. The repository's Git mode is preserved in the ZIP; some supporting files are marked executable by their JSON even though their source Git mode is non-executable. Review before setting permissions or running them.
- The inspected source installer fetches adjacent same-name .py/.sh companions, but does not process supportingFiles metadata. In particular, automation/plan-mode-game declares seven nested assets; they are present here, but are not fetched by that installer logic. Verify paths and prerequisites before use. Source: https://github.com/davila7/claude-code-templates/blob/f03154597224a79e3f1cc19b83858800702f60d2/cli-tool/src/index.js
- This archive mirrors source folders; it is not an installed Claude Code configuration. Event names listed below are as declared in the source and have not been checked for platform support. Some hooks require external programs, services, or credentials.

## Declared event types

A hook can declare more than one event, so counts overlap.

- Notification: 4
- PostToolUse: 29
- PostToolUseFailure: 1
- PreSkillShellCommand: 1
- PreToolUse: 29
- SessionEnd: 1
- SessionStart: 8
- Stop: 12
- SubagentStop: 4
- WorktreeCreate: 1
- WorktreeRemove: 1

## Category summary

- [automation](#automation): 19 hooks + 9 other source files
- [development-tools](#development-tools): 9 hooks + 2 other source files
- [doordash](#doordash): 4 hooks + 4 other source files
- [git](#git): 3 hooks + 3 other source files
- [git-workflow](#git-workflow): 2 hooks
- [monitoring](#monitoring): 3 hooks + 2 other source files
- [performance](#performance): 2 hooks
- [post-tool](#post-tool): 4 hooks
- [pre-tool](#pre-tool): 4 hooks
- [quality-gates](#quality-gates): 4 hooks + 4 other source files
- [security](#security): 11 hooks + 6 other source files
- [testing](#testing): 1 hooks

## Hooks by category

### automation

- [agents-md-loader](automation/agents-md-loader.json): Automatically loads AGENTS.md configuration file content at session start to ensure Claude Code follows project-specific agent behavior. Only loads if AGENTS.md exists, otherwise passes empty context. Supports the uni... **Events:** SessionStart.
- [build-on-change](automation/build-on-change.json): Automatically trigger build processes when source files change. Detects common build tools and runs appropriate build commands. **Events:** PostToolUse.
- [change-logger](automation/change-logger.json): Log every file mutation to CSV for demo prep. Records timestamp, tool, file path, action, and details for Edit, MultiEdit, Write, and Bash operations. Output: .claude/critical_log_changes.csv **Events:** PostToolUse.
- [dependency-checker](automation/dependency-checker.json): Advanced dependency analysis and security checking. Monitors for outdated packages, security vulnerabilities, and license compatibility. **Events:** PostToolUse.
- [deployment-health-monitor](automation/deployment-health-monitor.json): Monitor deployment status, error rates, and performance metrics, sending notifications for failed deployments or performance degradation. Tracks Vercel deployment health, monitors build success/failure rates, and prov... **Events:** PostToolUse, SessionStart.
- [discord-detailed-notifications](automation/discord-detailed-notifications.json) [catalog scan: HIGH 70/100]: Send detailed Discord notifications with session information when Claude Code finishes. Includes working directory, session duration, and system info with rich embeds. Requires DISCORD_WEBHOOK_URL environment variable. **Events:** SessionStart, Stop.
- [discord-error-notifications](automation/discord-error-notifications.json) [catalog scan: HIGH 67/100]: Send Discord notifications when Claude Code encounters long-running operations or when tools take significant time. Helps monitor productivity and catch potential issues with rich embeds. Requires DISCORD_WEBHOOK_URL... **Events:** PreToolUse, PostToolUse, Notification.
- [discord-notifications](automation/discord-notifications.json): Send Discord notifications when Claude Code finishes working. Requires DISCORD_WEBHOOK_URL environment variable. Get webhook URL from Discord Server Settings -&gt; Integrations -&gt; Webhooks. **Events:** Stop, SubagentStop.
- [plan-mode-game](automation/plan-mode-game.json): Play games while Claude plans. Launches a browser game (Dino Runner, Snake, or Flappy Bird) automatically when Claude enters Plan Mode via EnterPlanMode or /plan. A live activity panel shows Claude's tool calls in rea... **Events:** PreToolUse, PostToolUse.
- [simple-notifications](automation/simple-notifications.json): Send desktop notifications when Claude Code finishes working or needs user input. Works on macOS and Linux systems. **Events:** Stop, Notification.
- [slack-detailed-notifications](automation/slack-detailed-notifications.json) [catalog scan: HIGH 70/100]: Send detailed Slack notifications with session information when Claude Code finishes. Includes working directory, session duration, and system info. Requires SLACK_WEBHOOK_URL environment variable. **Events:** SessionStart, Stop.
- [slack-error-notifications](automation/slack-error-notifications.json) [catalog scan: HIGH 67/100]: Send Slack notifications when Claude Code encounters long-running operations or when tools take significant time. Helps monitor productivity and catch potential issues. Requires SLACK_WEBHOOK_URL environment variable. **Events:** PreToolUse, PostToolUse, Notification.
- [slack-notifications](automation/slack-notifications.json): Send Slack notifications when Claude Code finishes working. Requires SLACK_WEBHOOK_URL environment variable. Get webhook URL from Slack App settings -&gt; Incoming Webhooks. **Events:** Stop, SubagentStop.
- [telegram-detailed-notifications](automation/telegram-detailed-notifications.json) [catalog scan: HIGH 71/100]: Send detailed Telegram notifications with session information when Claude Code finishes. Includes working directory, session duration, and system info. Requires TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID environment vari... **Events:** SessionStart, Stop.
- [telegram-error-notifications](automation/telegram-error-notifications.json) [catalog scan: HIGH 71/100]: Send Telegram notifications when Claude Code encounters long-running operations or when tools take significant time. Helps monitor productivity and catch potential issues. Requires TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT... **Events:** PreToolUse, PostToolUse, Notification.
- [telegram-notifications](automation/telegram-notifications.json): Send Telegram notifications when Claude Code finishes working. Requires TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID environment variables. Get bot token from @BotFather, get chat ID by messaging the bot and visiting https... **Events:** Stop, SubagentStop.
- [telegram-pr-webhook](automation/telegram-pr-webhook.json) [catalog scan: CRITICAL 82/100]: Send Telegram notification when a new PR is created via gh pr create. Includes PR URL and Vercel preview URL. Requires TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID environment variables. Optionally set VERCEL_PROJECT_NAME... **Events:** PostToolUse.
- [vercel-auto-deploy](automation/vercel-auto-deploy.json) [catalog scan: MEDIUM 23/100]: Automatically trigger Vercel deployments when code changes are committed, with environment-specific deployment strategies and rollback on failure. Setup: Export environment variables 'export VERCEL_TOKEN=your_token' a... **Events:** PostToolUse.
- [vercel-environment-sync](automation/vercel-environment-sync.json) [catalog scan: MEDIUM 26/100]: Synchronize environment variables between local development and Vercel deployments, ensuring consistency across all environments. Detects changes to .env files and provides options to sync with Vercel, validates envir... **Events:** PostToolUse, SessionStart.

### development-tools

- [change-tracker](development-tools/change-tracker.json): Track file changes in a simple log. Records which files were modified and when for easy tracking of Claude Code activity. **Events:** PostToolUse.
- [command-logger](development-tools/command-logger.json): Log all Claude Code commands to a file for audit and debugging purposes. Simple logging that records tool usage with timestamps. **Events:** PreToolUse.
- [debug-window](development-tools/debug-window.json) [catalog scan: MEDIUM 29/100]: Auto Debug Log Viewer. Opens a live-tailing debug log window when Claude Code starts with --debug or -d flag. The window closes automatically on session end. To keep the debug window open after the session ends, set t... **Events:** SessionStart, SessionEnd.
- [edit-audit-log](development-tools/edit-audit-log.json): Log all file edits to a project-local audit file with timestamps. Records every Edit tool usage to .claude/edit-log.txt for tracking changes across sessions. Requires jq. **Events:** PostToolUse.
- [file-backup](development-tools/file-backup.json): Automatically backup files before editing. Creates timestamped backups in a .backups directory when files are modified. **Events:** PreToolUse.
- [lint-on-save](development-tools/lint-on-save.json): Automatically run linting tools after file modifications. Supports ESLint for JavaScript/TypeScript, Pylint for Python, and RuboCop for Ruby. **Events:** PostToolUse.
- [nextjs-code-quality-enforcer](development-tools/nextjs-code-quality-enforcer.json): Enforce Next.js best practices, proper file structure, component patterns, and TypeScript usage with automated code reviews and suggestions. Validates Next.js App Router conventions, Server/Client component patterns,... **Events:** PostToolUse.
- [smart-formatting](development-tools/smart-formatting.json): Smart code formatting based on file type. Automatically formats code using Prettier, Black, gofmt, rustfmt, and other language-specific formatters. **Events:** PostToolUse.
- [worktree-ghostty](development-tools/worktree-ghostty.json): Worktree Ghostty Layout. Opens a 3-panel Ghostty layout when creating worktrees: Claude Code (left) | lazygit (top-right) / yazi (bottom-right). Creates worktrees in a sibling directory (../worktrees/&lt;repo&gt;/&lt;... **Events:** WorktreeCreate, WorktreeRemove.

### doordash

- [doordash-allergy-checkout-gate](doordash/doordash-allergy-checkout-gate.json): Deterministic allergy tripwire for DoorDash CLI (dd-cli) checkouts. Before any 'dd-cli order checkout-url' (direct or via the dd-guard wrapper) it verifies that a fresh vetted-cart dump exists for that cart (written b... **Events:** PreToolUse.
- [doordash-audit-log](doordash/doordash-audit-log.json): Append-only audit log of every DoorDash CLI (dd-cli) invocation made through Claude Code. A PostToolUse hook records one versioned JSON line per dd-cli command (timestamp, session, cwd, command with tokens stripped, e... **Events:** PostToolUse.
- [doordash-group-checkout-gate](doordash/doordash-group-checkout-gate.json): Live allergen re-check for DoorDash CLI group orders. When a checkout runs for a cart that has a doordash-group-orders round ledger (.dd/round-*.json), this hook itself runs 'dd-cli cart show', joins cart lines to eat... **Events:** PreToolUse.
- [doordash-spend-guard](doordash/doordash-spend-guard.json): Enforce the dd-guard spending gate for DoorDash CLI (dd-cli). Denies raw 'dd-cli order checkout-url' and 'dd-cli cart add-items' Bash calls that bypass the dd-guard.sh wrapper (installed by the doordash-spend-guard sk... **Events:** PreToolUse.

### git

- [conventional-commits](git/conventional-commits.json): Enforce conventional commit message format for all git commits. Validates commit messages follow the pattern: type(scope): description. Supported types: feat, fix, docs, style, refactor, perf, test, chore, ci, build,... **Events:** PreToolUse.
- [prevent-direct-push](git/prevent-direct-push.json) [catalog scan: MEDIUM 42/100]: Prevent direct pushes to protected branches (main, develop). Blocks git push commands targeting main or develop branches to enforce Git Flow workflow. Requires using feature/release/hotfix branches and pull requests i... **Events:** PreToolUse.
- [validate-branch-name](git/validate-branch-name.json): Validate Git Flow branch naming conventions before checkout. Ensures branches follow the pattern: feature/*, release/v*.*.*, hotfix/*. Prevents creation of branches that don't follow Git Flow standards. **Events:** PreToolUse.

### git-workflow

- [auto-git-add](git-workflow/auto-git-add.json): Automatically stage modified files with git add after editing. Helps maintain a clean git workflow by staging changes as they're made. **Events:** PostToolUse.
- [smart-commit](git-workflow/smart-commit.json): Intelligent git commit creation with automatic message generation and validation. Creates meaningful commits based on file changes. **Events:** PostToolUse.

### monitoring

- [context-timeline](monitoring/context-timeline.json) [catalog scan: CRITICAL 83/100]: Real-time browser visualization of Claude Code's context window and subagent/tool execution as a git-graph timeline. Opens http://localhost:7878 on SessionStart with a vertical timeline (most recent on top), one colum... **Events:** SessionStart, PreToolUse, PostToolUse, Stop.
- [desktop-notification-on-stop](monitoring/desktop-notification-on-stop.json): Sends a native desktop notification when Claude Code finishes responding. Uses the Stop hook event so you get a single notification per response instead of one per tool call (which is very noisy with PostToolUse). Sup... **Events:** Stop.
- [langsmith-tracing](monitoring/langsmith-tracing.json) [catalog scan: MEDIUM 50/100]: Automatically send Claude Code conversation traces to LangSmith for monitoring and analysis. Prerequisites: jq (brew install jq on macOS or sudo apt-get install jq on Linux), curl and uuidgen (usually pre-installed),... **Events:** Stop.

### performance

- [performance-budget-guard](performance/performance-budget-guard.json): Monitor bundle size and Core Web Vitals metrics during development, blocking deployments that exceed performance budgets with detailed reports. Automatically analyzes Next.js build output, checks bundle sizes against... **Events:** PostToolUse.
- [performance-monitor](performance/performance-monitor.json) [catalog scan: MEDIUM 21/100]: Monitor system performance during Claude Code operations. Tracks CPU, memory usage, and execution time for performance optimization. **Events:** PreToolUse, PostToolUse.

### post-tool

- [format-javascript-files](post-tool/format-javascript-files.json): Automatically format JavaScript/TypeScript files after any Edit operation using prettier. This hook runs 'npx prettier --write' on any .js, .ts, .jsx, or .tsx file that Claude modifies, ensuring consistent code format... **Events:** PostToolUse.
- [format-python-files](post-tool/format-python-files.json): Automatically format Python files after any Edit operation using black formatter. This hook runs 'black' on any .py file that Claude modifies, ensuring consistent Python code formatting. Requires black to be installed... **Events:** PostToolUse.
- [git-add-changes](post-tool/git-add-changes.json): Automatically stage changes in git after file modifications for easier commit workflow. This hook runs 'git add' on any file that Claude edits or writes, automatically staging changes for the next commit. Includes err... **Events:** PostToolUse.
- [run-tests-after-changes](post-tool/run-tests-after-changes.json): Automatically run quick tests after code modifications to ensure nothing breaks. This hook executes 'npm run test:quick' silently after any Edit operation and provides feedback on test status. Helps catch breaking cha... **Events:** PostToolUse.

### pre-tool

- [backup-before-edit](pre-tool/backup-before-edit.json): Create automatic backup of files before any Edit operation for safety. This hook creates a timestamped backup copy (filename.backup.timestamp) of any existing file before Claude modifies it. Provides a safety net to r... **Events:** PreToolUse.
- [console-log-cleaner](pre-tool/console-log-cleaner.json): Warns about console.log statements when editing files on production branches (main/master). Helps prevent debug code from reaching production. **Events:** PreToolUse.
- [notify-before-bash](pre-tool/notify-before-bash.json): Show notification before any Bash command execution for security awareness. This hook displays a simple echo message '🔔 About to run bash command...' before Claude executes any bash command, giving you visibility int... **Events:** PreToolUse.
- [update-search-year](pre-tool/update-search-year.json): Automatically adds current year to WebSearch queries when no year is specified. This hook intercepts WebSearch tool usage and appends the current year to queries that don't already contain a year, ensuring search resu... **Events:** PreToolUse.

### quality-gates

- [plan-gate](quality-gates/plan-gate.json): Planning gate that warns when editing production code without an approved specification. Checks for recent .spec.md files in the project directory (last 14 days). If no spec is found, shows a warning suggesting to cre... **Events:** PreToolUse.
- [scope-guard](quality-gates/scope-guard.json): Scope guard that detects files modified outside the declared scope of a specification. When a .spec.md file contains a 'Files to Create/Modify' section, this hook compares git-modified files against the declared list.... **Events:** Stop.
- [subagent-report-verify](quality-gates/subagent-report-verify.json) [catalog scan: MEDIUM 42/100]: Checks a subagent's own report against git. When a subagent stops, this SubagentStop hook reads the 'Changed files' (or 'Files changed', 'Modified files') section of its final message and compares it with the files gi... **Events:** SubagentStop.
- [tdd-gate](quality-gates/tdd-gate.json): Enforces the red-green cycle of the test-driven-development skill. Blocks edits to production code (including shell writes such as `cat &gt;`, `tee` and `sed -i`) until a test has been changed and a test run has faile... **Events:** PreToolUse, PostToolUse, PostToolUseFailure, Stop.

### security

- [ai-bash-guard](security/ai-bash-guard.json) [catalog scan: MEDIUM 28/100]: AI-powered bash command security guard. Before any Bash command runs, a lightweight Claude subagent evaluates it for destructive or irreversible patterns — recursive deletes, force pushes to protected branches, databa... **Events:** PreToolUse.
- [dangerous-command-blocker](security/dangerous-command-blocker.json) [catalog scan: HIGH 56/100]: Advanced protection against dangerous shell commands with multi-level security. Blocks catastrophic operations (rm -rf /, dd, mkfs), protects critical paths (.claude/, .git/, node_modules/), and warns about suspicious... **Events:** PreToolUse.
- [env-file-protection](security/env-file-protection.json) [catalog scan: MEDIUM 26/100]: Prevent writing to .env files using the if condition for lightweight filtering. Blocks any Write tool call targeting .env* files, protecting secrets from accidental overwrites. Uses the if field to avoid spawning a pr... **Events:** PreToolUse.
- [file-protection](security/file-protection.json): Protect critical files from accidental modification. Prevents editing of important system files, configuration files, and production code. **Events:** PreToolUse.
- [force-push-blocker](security/force-push-blocker.json): Block git force pushes before they run: --force and its variants (--force-with-lease, --force-if-includes), -f alone or combined (-uf) and +refspecs (git push origin +main), also with git -C/-c options, a path to git,... **Events:** PreToolUse.
- [secret-scanner](security/secret-scanner.json) [catalog scan: HIGH 59/100]: Automatically detects hardcoded secrets before git commits. Scans for API keys from 30+ providers (Anthropic: sk-ant-..., OpenAI: sk-..., AWS: AKIA..., Stripe: sk_live_..., Google: AIza..., GitHub: ghp_..., Vercel, Su... **Events:** PreToolUse.
- [security-scanner](security/security-scanner.json): Scan code for security vulnerabilities and secrets after modifications. Uses multiple security tools to detect potential issues. **Events:** PostToolUse.
- [shell-wrapper-guard](security/shell-wrapper-guard.json) [catalog scan: MEDIUM 45/100]: Detects destructive commands hidden inside shell wrappers (sh -c, bash -c, python3 -c, node -e, perl -e, ruby -e). Complements dangerous-command-blocker by catching bypass vectors like 'sh -c "rm -rf /"' that evade di... **Events:** PreToolUse.
- [skill-shell-guard](security/skill-shell-guard.json) [catalog scan: CRITICAL 100/100]: Lets a skill or slash command run only read-only shell commands while it loads. Skills can run shell commands as they load (!`command` lines and ```! blocks); those run before Claude reads the skill, without a permiss... **Events:** PreSkillShellCommand.
- [subagent-read-only-guard](security/subagent-read-only-guard.json): Enforces read-only subagents. A PreToolUse hook denies Edit, Write, MultiEdit, NotebookEdit and PowerShell, and any Bash or Monitor command that is not read-only, when the call comes from a subagent (detected by the a... **Events:** PreToolUse.
- [supabase-remote-guard](security/supabase-remote-guard.json): Stops Claude from changing a hosted Supabase project while leaving local work alone. A PreToolUse hook denies supabase CLI commands that write to the linked or remote project however they are launched (npx, bunx, pnpm... **Events:** PreToolUse.

### testing

- [test-runner](testing/test-runner.json): Automatically run relevant tests after code changes. Detects test files and runs appropriate test commands based on file extensions and project structure. **Events:** PostToolUse.

## Other source files

These files are preserved in their original paths; paths do not imply the files are ready to run.

- [HOOK_PATTERNS_COMPRESSED.json](HOOK_PATTERNS_COMPRESSED.json) (Git mode 100644)
- [automation/change-logger.py](automation/change-logger.py) (Git mode 100644)
- [automation/plan-mode-game/activity.sh](automation/plan-mode-game/activity.sh) (Git mode 100644)
- [automation/plan-mode-game/announce.sh](automation/plan-mode-game/announce.sh) (Git mode 100644)
- [automation/plan-mode-game/index.html](automation/plan-mode-game/index.html) (Git mode 100644)
- [automation/plan-mode-game/needs-input.sh](automation/plan-mode-game/needs-input.sh) (Git mode 100644)
- [automation/plan-mode-game/plan-detect.sh](automation/plan-mode-game/plan-detect.sh) (Git mode 100644)
- [automation/plan-mode-game/server.js](automation/plan-mode-game/server.js) (Git mode 100644)
- [automation/plan-mode-game/start.sh](automation/plan-mode-game/start.sh) (Git mode 100644)
- [automation/telegram-pr-webhook.py](automation/telegram-pr-webhook.py) (Git mode 100644)
- [development-tools/debug-window.sh](development-tools/debug-window.sh) (Git mode 100644)
- [development-tools/worktree-ghostty.sh](development-tools/worktree-ghostty.sh) (Git mode 100755)
- [doordash/doordash-allergy-checkout-gate.sh](doordash/doordash-allergy-checkout-gate.sh) (Git mode 100644)
- [doordash/doordash-audit-log.sh](doordash/doordash-audit-log.sh) (Git mode 100644)
- [doordash/doordash-group-checkout-gate.sh](doordash/doordash-group-checkout-gate.sh) (Git mode 100644)
- [doordash/doordash-spend-guard.sh](doordash/doordash-spend-guard.sh) (Git mode 100644)
- [git/conventional-commits.py](git/conventional-commits.py) (Git mode 100644)
- [git/prevent-direct-push.py](git/prevent-direct-push.py) (Git mode 100644)
- [git/validate-branch-name.py](git/validate-branch-name.py) (Git mode 100644)
- [monitoring/context-timeline.py](monitoring/context-timeline.py) (Git mode 100644)
- [monitoring/langsmith-tracing.sh](monitoring/langsmith-tracing.sh) (Git mode 100755)
- [quality-gates/plan-gate.sh](quality-gates/plan-gate.sh) (Git mode 100644)
- [quality-gates/scope-guard.sh](quality-gates/scope-guard.sh) (Git mode 100644)
- [quality-gates/subagent-report-verify.py](quality-gates/subagent-report-verify.py) (Git mode 100644)
- [quality-gates/tdd-gate.sh](quality-gates/tdd-gate.sh) (Git mode 100644)
- [security/dangerous-command-blocker.py](security/dangerous-command-blocker.py) (Git mode 100755)
- [security/secret-scanner.py](security/secret-scanner.py) (Git mode 100644)
- [security/shell-wrapper-guard.sh](security/shell-wrapper-guard.sh) (Git mode 100644)
- [security/skill-shell-guard.py](security/skill-shell-guard.py) (Git mode 100644)
- [security/subagent-read-only-guard.py](security/subagent-read-only-guard.py) (Git mode 100755)
- [security/supabase-remote-guard.py](security/supabase-remote-guard.py) (Git mode 100755)

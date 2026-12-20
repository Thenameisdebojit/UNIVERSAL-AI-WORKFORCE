# Settings catalog and index

This archive preserves all 90 published aitmpl.com settings across 14 categories, plus 4 companion Python scripts present in the source tree. All 94 original source files are unmodified.

- Source repository: https://github.com/davila7/claude-code-templates
- Pinned commit: f03154597224a79e3f1cc19b83858800702f60d2
- Source directory: cli-tool/components/settings/
- Catalog generated: 2026-12-17T04:31:10Z
- Catalog API: https://www.aitmpl.com/api/v1/catalog/settings.json. CATALOG.json contains the original catalog descriptions and metadata. The catalog supplies no keyword tags and no individual license values for these entries.
- MANIFEST.json lists original byte lengths and Git blob SHA-1 identities. Verification checked the 90 JSON files parse as JSON and the source files match that Git snapshot; it did not validate settings schema compatibility or behavior.

## Licensing and attribution

- LICENSE is the source repository's MIT license; SOURCE-README.md and SOURCE-CONTRIBUTING.md preserve its attribution and contribution terms.
- environment/claude-lean-slim.json credits https://github.com/JacobTheJacobs/claude-lean; that project's MIT notice is LICENSE-claude-lean. statusline/ccx-handoff-statusline references the separate https://github.com/aaronwong1999/ccx tool; its MIT notice is LICENSE-ccx. These notices were retrieved from the upstream projects and are included for attribution, not as an assertion that every setting shares those authors or licenses.
- The catalog's author, repository, version, and license fields are null for all 90 entries. Review source files, attribution, and applicable terms before redistribution.

## Important usage notes

- These are source templates, not a ready-to-apply settings.json. The upstream CLI removes the template metadata fields description and files before merging; files can also encode additional files to install. Do not blindly paste all templates into one configuration. See https://github.com/davila7/claude-code-templates/blob/f03154597224a79e3f1cc19b83858800702f60d2/cli-tool/src/index.js.
- The 34 files with a statusLine field are alternatives for one configuration key. Model, telemetry, permissions, hooks, and other settings may overlap or conflict. Review each setting and back up your configuration before merging.
- Four statusline JSON files reference Python companions at .claude/scripts/. Their source copies are included under statusline/ in this archive; the source CLI normally installs companions into .claude/scripts/. Some other settings need external tools, credentials, services, or scripts. authentication/api-key-helper.json references an external script not included here.
- Permission and MCP templates can broaden access; status lines, hooks, authentication helpers, and credential helpers can execute commands. Some configurations call external APIs or reference tokens. Review code and network behavior before use; none was executed or installed for this archive.
- The website's component-content endpoint for global/aws-credentials returned HTTP 404 when checked, but the original valid JSON is included from the Git source.
- The catalog's SkillSpector snapshot reports 80 LOW and 10 MEDIUM entries, with no HIGH or CRITICAL entries. These are upstream static-analysis hints, not proof of safety, and were not independently reproduced.

## Setting types observed

Counts below can overlap because one template can set several top-level fields: statusLine 34, env 24, permissions 10, model 5, advisorModel 5, hooks 3, apiKeyHelper 1, awsAuthRefresh 1, awsCredentialExport 1.

## Category summary

- [api](#api): 4 settings
- [appearance](#appearance): 2 settings
- [authentication](#authentication): 3 settings
- [cleanup](#cleanup): 2 settings
- [environment](#environment): 11 settings
- [git](#git): 1 settings
- [global](#global): 6 settings
- [hooks](#hooks): 2 settings
- [mcp](#mcp): 4 settings
- [model](#model): 8 settings
- [partnerships](#partnerships): 2 settings
- [permissions](#permissions): 8 settings
- [statusline](#statusline): 33 settings + 4 scripts
- [telemetry](#telemetry): 4 settings

## Settings by category

### api

- [bedrock-configuration](api/bedrock-configuration.json): Configure Claude Code to use Amazon Bedrock for AI model access. Enables enterprise-grade deployment with AWS billing and compliance features, ideal for organizations already using AWS infrastructure. **Fields:** env.
- [corporate-proxy](api/corporate-proxy.json): Configure proxy settings for corporate network environments. Allows Claude Code to work behind corporate firewalls and proxy servers while maintaining security compliance with enterprise network policies. **Fields:** env.
- [custom-headers](api/custom-headers.json): Add custom headers to API requests for specialized authentication or routing requirements. Useful for enterprise deployments with custom authentication systems or API gateways that require additional metadata. **Fields:** env.
- [vertex-configuration](api/vertex-configuration.json): Connect Claude Code with Google Vertex AI to access Anthropic's Claude models through Google Cloud Platform. Automatically configures all available Claude models (Sonnet, Haiku, Opus) with enterprise-grade infrastruct... **Fields:** env.

### appearance

- [halloween-spinner](appearance/halloween-spinner.json): Halloween words for the spinner that animates while Claude works: Conjuring, Brewing, Haunting, Summoning and more replace the built-in verbs. Uses the spinnerVerbs setting (mode replace). Remove the spinnerVerbs key... **Fields:** spinnerVerbs.
- [halloween-theme](appearance/halloween-theme.json): Halloween color theme for the terminal: pumpkin-orange logo and accents, blood-red prompt border, bone-colored text, ghost-green success and hex-purple plan mode. Writes the theme to ~/.claude/themes/halloween.json (t... **Fields:** theme, files.

### authentication

- [api-key-helper](authentication/api-key-helper.json) [catalog scan: MEDIUM 26/100]: Configure a custom script to dynamically generate authentication tokens. The script will be executed to obtain fresh API keys, useful for environments with rotating credentials or temporary access tokens. TTL is set t... **Fields:** apiKeyHelper, env.
- [force-claudeai-login](authentication/force-claudeai-login.json): Restrict authentication to Claude.ai accounts only. This prevents users from logging in with Anthropic Console accounts, ensuring all access goes through the Claude.ai platform for consistent user experience and billing. **Fields:** forceLoginMethod.
- [force-console-login](authentication/force-console-login.json): Restrict authentication to Anthropic Console accounts only. This ensures all usage is billed through the API billing system and prevents access via Claude.ai accounts, ideal for enterprise environments with centralize... **Fields:** forceLoginMethod.

### cleanup

- [retention-7-days](cleanup/retention-7-days.json): Set chat transcript retention to 7 days for privacy. **Fields:** cleanupPeriodDays.
- [retention-90-days](cleanup/retention-90-days.json): Set chat transcript retention to 90 days for extended history. **Fields:** cleanupPeriodDays.

### environment

- [bash-timeouts](environment/bash-timeouts.json): Configure timeout settings for bash command execution. Prevents long-running commands from hanging indefinitely while allowing sufficient time for complex operations like builds and deployments. **Fields:** env.
- [claude-lean-slim](environment/claude-lean-slim.json): Turn off Claude Code's background requests you never see: next-prompt suggestions, session titles, away recaps, agent progress summaries and idle check-ins. Each one re-sends the conversation. Measured with a logging... **Fields:** env.
- [code-mode](environment/code-mode.json) [catalog scan: MEDIUM 33/100]: Install in User settings (~/.claude/settings.json): Claude Code ignores this variable in project and local settings. Turns on Code Mode (experimental, Claude Code 2.1.323+), where Claude writes JavaScript that makes s... **Fields:** env.
- [dependency-cooldown](environment/dependency-cooldown.json) [catalog scan: MEDIUM 36/100]: Install in User settings to cover every project. Dependency cooldown: npm, pnpm and uv skip any version published less than 7 days ago in everything Claude Code starts (Bash commands, npx/uvx MCP servers, hooks), so a... **Fields:** env, permissions.
- [development-utils](environment/development-utils.json): Enhanced development environment configuration with useful utilities and debugging features. Includes built-in ripgrep usage, terminal title updates, and directory maintenance for improved developer experience. **Fields:** env.
- [force-terminal-images](environment/force-terminal-images.json): Only for terminals that support kitty's Unicode placeholders (undocumented variable, checked on Claude Code 2.1.337, user or local settings). Makes Claude Code draw pictures in a terminal it does not recognise: by def... **Fields:** env.
- [friday-deploy-warning](environment/friday-deploy-warning.json): Replaces the default spinner verbs with a humorous 'Don't Deploy On Fridays' reminder. Every time Claude is thinking, the spinner will display this message as a lighthearted warning against risky end-of-week deployments. **Fields:** spinnerVerbs.
- [idle-compaction-early](environment/idle-compaction-early.json): Start idle compaction at 100K tokens instead of 200K (Claude Code 2.1.290+). A terminal conversation left idle for about 54 minutes is compacted before its one-hour prompt cache expires, so the next message does not r... **Fields:** env.
- [idle-compaction-off](environment/idle-compaction-off.json): Turn off idle compaction (Claude Code 2.1.290+). By default, a terminal conversation over 200K tokens (CLAUDE_CODE_IDLE_COMPACT_MIN_TOKENS) that sits idle for about 54 minutes is compacted before its one-hour prompt c... **Fields:** idleCompaction.
- [performance-optimization](environment/performance-optimization.json): Optimize Claude Code performance by adjusting token limits and disabling non-essential features. Reduces API costs and improves response times for development workflows focused on code quality over conversational feat... **Fields:** env.
- [privacy-focused](environment/privacy-focused.json): Maximize privacy by disabling all telemetry, error reporting, and non-essential network traffic. Ideal for sensitive development environments or organizations with strict data privacy requirements. **Fields:** env.

### git

- [git-flow-settings](git/git-flow-settings.json) [catalog scan: MEDIUM 25/100]: Complete Git Flow configuration with statusline, permissions, environment variables, and workflow enforcement. Displays real-time Git Flow status, prevents direct pushes to main/develop, allows feature/release/hotfix... **Fields:** statusLine, permissions, env, hooks.

### global

- [aws-credentials](global/aws-credentials.json): Configure AWS credential management for Bedrock integration. Set up custom scripts for credential refresh and export, useful for environments with rotating AWS credentials or SSO integration. **Fields:** awsAuthRefresh, awsCredentialExport.
- [company-announcements](global/company-announcements.json): Display custom company announcements in Claude Code. Replace the example messages in the 'companyAnnouncements' array with your own organization's announcements, guidelines, or reminders. **Fields:** companyAnnouncements.
- [concise-mode](global/concise-mode.json): Make Claude Code as concise as possible: sets the Concise output style so responses lead with results and skip preamble, and turns off non-essential chat noise (spinner tips, away recap, verbose output). Ideal for exp... **Fields:** outputStyle, spinnerTipsEnabled, awaySummaryEnabled, verbose.
- [custom-model](global/custom-model.json): Override the default Claude model with a custom or alternative model configuration. Useful for testing new model versions or using organization-specific model deployments. **Fields:** model, env.
- [git-commit-settings](global/git-commit-settings.json): Configure git commit behavior including the co-authored-by signature. Disable the Claude co-authorship line if you prefer clean commit history or have organizational policies against AI attribution. **Fields:** includeCoAuthoredBy.
- [spinner-tips-override](global/spinner-tips-override.json): Customize the spinner tips shown while Claude is thinking. Replace the example tip string in the 'tips' array with your own custom messages. Set 'excludeDefault: true' to show only your custom tips, or 'false' to mix... **Fields:** spinnerTipsOverride.

### hooks

- [subagent-lifecycle-logger](hooks/subagent-lifecycle-logger.json): Audit trail for subagent invocations using SubagentStart and SubagentStop lifecycle hooks. Every time Claude spawns or finishes a subagent, a timestamped JSON entry is appended to .claude/agent-log.jsonl — recording t... **Fields:** hooks.
- [subagents-explore-only](hooks/subagents-explore-only.json): Turns every subagent into a read-only explorer. A SubagentStart hook injects an instruction into each subagent's context (built-in, custom and plugin agents alike) before its first prompt: investigate with read-only t... **Fields:** hooks.

### mcp

- [disable-risky-servers](mcp/disable-risky-servers.json): Disable specific MCP servers that may pose security risks or are not needed for your workflow. This blacklist approach allows most servers while blocking potentially problematic integrations. **Fields:** disabledMcpjsonServers.
- [enable-all-project-servers](mcp/enable-all-project-servers.json): Automatically approve and enable all MCP servers defined in project .mcp.json files. This setting bypasses manual approval prompts for project-defined MCP servers, streamlining development workflow in trusted environm... **Fields:** enableAllProjectMcpServers.
- [enable-specific-servers](mcp/enable-specific-servers.json): Enable only specific MCP servers from .mcp.json files. This provides granular control over which MCP integrations are active, allowing you to selectively enable trusted or required servers while blocking others. **Fields:** enabledMcpjsonServers.
- [mcp-timeouts](mcp/mcp-timeouts.json): Configure timeout settings for MCP server operations. Adjust startup and tool execution timeouts to accommodate slower systems or complex MCP server operations while preventing indefinite hangs. **Fields:** env.

### model

- [fable-5-2-advisor](model/fable-5-2-advisor.json): Use Claude Fable 5.2 as the advisor your main model consults at decision points (before committing to an approach, on a recurring error, before declaring a task done). It can advise any main model that supports the ad... **Fields:** advisorModel.
- [haiku-5-5-advisor](model/haiku-5-5-advisor.json): Use Claude Haiku 5.5 as the advisor your main model consults at decision points (before committing to an approach, on a recurring error, before declaring a task done). The cheapest advisor, for these main models: Haik... **Fields:** advisorModel.
- [opus-5-5-advisor](model/opus-5-5-advisor.json): Use Claude Opus 5.5 as the advisor your main model consults at decision points (before committing to an approach, on a recurring error, before declaring a task done). It can advise any main model except Fable (Haiku,... **Fields:** advisorModel.
- [sonnet-5-5-advisor](model/sonnet-5-5-advisor.json): Use Claude Sonnet 5.5 as the advisor your main model consults at decision points (before committing to an approach, on a recurring error, before declaring a task done). A lower-cost second opinion for these main model... **Fields:** advisorModel.
- [sonnet-opus-advisor-haiku-subagents](model/sonnet-opus-advisor-haiku-subagents.json): Sonnet as the main model, Opus as the advisor it consults at decision points, and Haiku for every subagent, including agents whose definition pins another model (remove CLAUDE_CODE_SUBAGENT_MODEL_FORCE to let them kee... **Fields:** model, advisorModel, env.
- [use-haiku](model/use-haiku.json): Use Claude Haiku 5.5 as the main model, the fastest and lowest-cost option for simple, well-scoped tasks. Pinned to the full model ID (claude-haiku-5-5), so it stays on Haiku 5.5 instead of following the 'haiku' alias... **Fields:** model.
- [use-opus](model/use-opus.json): Use Claude Opus 5.5 as the main model, for complex reasoning, large refactors and long agentic tasks. Pinned to the full model ID (claude-opus-5-5), so it stays on Opus 5.5 instead of following the 'opus' alias. Requi... **Fields:** model.
- [use-sonnet](model/use-sonnet.json): Use Claude Sonnet 5.5 as the main model, for day-to-day coding with a 1M token context window. Pinned to the full model ID (claude-sonnet-5-5), so it stays on Sonnet 5.5 instead of following the 'sonnet' alias. Requir... **Fields:** model.

### partnerships

- [glm-coding-plan](partnerships/glm-coding-plan.json): GLM Coding Plan - Top-tier open-source coding performance powered by GLM-4.6, the top-ranked model on Code Arena leaderboard. Starting at $3/month with state-of-the-art reasoning, debugging, and code generation. Seaml... **Fields:** env, alwaysThinkingEnabled.
- [minimax-provider](partnerships/minimax-provider.json): MiniMax AI Provider - Configure Claude Code to use MiniMax's Anthropic-compatible API. MiniMax-M3 supports a 1,000,000-token context window and text, image, and video input. MiniMax-M2.7 remains available as an altern... **Fields:** env.

### permissions

- [additional-directories](permissions/additional-directories.json): Grant access to additional directories outside the current project. Useful for monorepo setups, shared libraries, or when working with documentation stored in separate repositories. **Fields:** permissions.
- [allow-git-operations](permissions/allow-git-operations.json): Allow common git operations for version control workflow. Permits git status, diff, add, commit, and push operations while maintaining security by requiring explicit permission for potentially destructive operations. **Fields:** permissions.
- [allow-npm-commands](permissions/allow-npm-commands.json): Allow common npm development commands (lint, test, build, start). **Fields:** permissions.
- [deny-sensitive-files](permissions/deny-sensitive-files.json): Deny access to sensitive files like environment variables and secrets. **Fields:** permissions.
- [development-mode](permissions/development-mode.json): Comprehensive permissions for active development. Allows most development tools and operations while maintaining security boundaries. Ideal for trusted development environments where productivity is prioritized. **Fields:** permissions.
- [mintlify-mcp-confirm-writes](permissions/mintlify-mcp-confirm-writes.json): Ask before Claude runs a Mintlify admin MCP tool that publishes, merges, deletes or has site-wide effect: publish (which can also merge the pull request), discard, delete_node, move_node (renames page paths), update_c... **Fields:** permissions.
- [read-only-mode](permissions/read-only-mode.json): Restrict Claude to read-only operations for code review and analysis. Prevents any file modifications or command executions, making it safe for exploring unfamiliar codebases or conducting security audits. **Fields:** permissions.
- [stripe-mcp-confirm-writes](permissions/stripe-mcp-confirm-writes.json): Ask before Claude runs a Stripe MCP tool that writes data, moves money or starts a Stripe Atlas company formation; read and docs tools still run freely. Stripe's MCP docs recommend client-side tool approval, since Str... **Fields:** permissions.

### statusline

- [asset-pipeline-controller-statusline](statusline/asset-pipeline-controller-statusline.json): Asset pipeline controller monitoring texture processing, model optimization, audio compression, and platform-specific variants. Tracks asset processing queue status, file size optimizations, LOD generation progress, a... **Fields:** statusLine.
- [bug-circus-statusline](statusline/bug-circus-statusline.json): Turn debugging into a circus performance! Watch performers juggle bugs while the audience reacts to your coding show with dynamic applause and reactions. Displays: Show number (incremental counter), Rotating performer... **Fields:** statusLine.
- [ccx-handoff-statusline](statusline/ccx-handoff-statusline.json): Status line for people who move a task between Claude Code and Codex with ccx (macOS). Shows the model, how much of Claude's and Codex's current 5-hour window is used, and whether this conversation is linked to a Code... **Fields:** statusLine.
- [cloudflare-pages-deployment-monitor](statusline/cloudflare-pages-deployment-monitor.json) [catalog scan: MEDIUM 27/100]: Real-time Cloudflare Pages deployment monitor with clickable deploy link. Shows build status, time since last deployment, and a clickable OSC 8 hyperlink to the deployment URL (Cmd+click). Setup: Export environment va... **Fields:** statusLine.
- [code-casino-statusline](statusline/code-casino-statusline.json): Roll the dice with your code! Persistent chip tracking with wins and losses based on random dice rolls. Watch your coding fortune rise and fall. Displays: Chip count (starts at 100, persistent across session), Two ran... **Fields:** statusLine.
- [code-spaceship-statusline](statusline/code-spaceship-statusline.json): Navigate through space on your coding journey. Track fuel consumption, travel distance, and warp levels. The ship's condition reflects your coding momentum. Displays: Ship condition (🚀 full fuel 80%+, 🛸 low fuel 40-... **Fields:** statusLine.
- [colorful-statusline](statusline/colorful-statusline.json): Colorful status line with ANSI color codes for enhanced visual appeal. Uses colors to distinguish between different information types: blue for model, green for directory, yellow for git branch. **Fields:** statusLine.
- [command-statusline](statusline/command-statusline.json): Configure a custom status line using a shell command that receives session context via JSON stdin. The script can display model name, current directory, git branch, or any dynamic information. Create your script at ~/... **Fields:** statusLine.
- [context-monitor](statusline/context-monitor.json) [catalog scan: MEDIUM 22/100]: Real-time Claude Code context usage monitor with visual progress bars, color-coded alerts, session analytics (cost, duration, lines changed), and auto-compact warnings. Tracks conversation context consumption and prov... **Fields:** statusLine.
- [data-ocean-statusline](statusline/data-ocean-statusline.json): Dive deep into an ocean of code. Track depth based on file count, encounter different sea creatures, and occasionally discover treasure while surfing the data waves. Displays: Random wave patterns (🌊 ocean, 🌀 whirlp... **Fields:** statusLine.
- [deadline-countdown](statusline/deadline-countdown.json) [catalog scan: MEDIUM 22/100]: Deadline day statusline with git branch, changed files count, and countdown timer to a configurable deadline. Color-coded urgency. Set DEADLINE_TIME env var (HH:MM, default 15:30) to customize. **Fields:** statusLine.
- [emotion-theater-statusline](statusline/emotion-theater-statusline.json): A theatrical display of coding emotions and activities. Random mood faces and dynamic activity detection based on file types present in your project. Displays: Random mood faces (😴 sleepy, 😅 laughing, 🤔 thinking, ���... **Fields:** statusLine.
- [game-performance-monitor-statusline](statusline/game-performance-monitor-statusline.json): Game engine performance monitor tracking FPS targets, draw calls, memory usage, and build optimization. Displays target framerate compliance, polygon count optimization status, texture memory usage, build size trackin... **Fields:** statusLine.
- [git-branch-statusline](statusline/git-branch-statusline.json): Display current model, directory, and git branch with change indicators in the status line. Shows model name, folder name, active branch, and count of uncommitted changes for complete development context. **Fields:** statusLine.
- [git-flow-status](statusline/git-flow-status.json): Display comprehensive Git Flow status with branch type, sync status, and change indicators. Shows branch type icon (🌿 feature, 🚀 release, 🔥 hotfix), commits ahead/behind, modified/added/deleted files, and merge tar... **Fields:** statusLine.
- [minimal-statusline](statusline/minimal-statusline.json): Simple minimal status line showing only model name and current directory. Clean and distraction-free display perfect for focused development sessions where you want minimal visual clutter. **Fields:** statusLine.
- [multiplatform-build-status-statusline](statusline/multiplatform-build-status-statusline.json): Multi-platform build status tracker for game development showing build completion across iOS, Android, PC, and WebGL platforms. Displays build progress percentages, platform-specific error counts, app store readiness... **Fields:** statusLine.
- [neon-database-context](statusline/neon-database-context.json) [catalog scan: MEDIUM 22/100]: Neon database context statusline showing project name, active branch, compute state, and autoscaling CU range. Uses only Neon REST API (no SQL connections needed). Helps avoid mistakes like running migrations on the w... **Fields:** statusLine.
- [neon-database-dev](statusline/neon-database-dev.json) [catalog scan: MEDIUM 22/100]: Development-focused Neon monitor showing connection status, response time, and database activity. Perfect for daily development work. Setup: Add variables to your project's .env file or export them: NEON_ENDPOINT, NEO... **Fields:** statusLine.
- [neon-database-resources](statusline/neon-database-resources.json) [catalog scan: MEDIUM 22/100]: Resource-focused Neon monitor showing storage usage, compute consumption, and cost tracking. Perfect for monitoring resource usage and billing. Setup: Add variables to your project's .env file or export them: NEON_END... **Fields:** statusLine.
- [productivity-rainbow-statusline](statusline/productivity-rainbow-statusline.json): A colorful celebration of your coding journey. Dynamic rainbow colors that cycle with time, energy levels based on time of day, and productivity streaks. Displays: Rainbow symbol (🌈), Cycling colors (🔴🟠🟡🟢🔵🟣 cha... **Fields:** statusLine.
- [programmer-tamagotchi-statusline](statusline/programmer-tamagotchi-statusline.json): A virtual pet that evolves based on your coding activity. Health and happiness change over time, creating an emotional connection with your coding sessions. Displays: Pet emoji (🐱 healthy, 😺 good, 😿 tired, 💀 exhau... **Fields:** statusLine.
- [programming-fitness-tracker-statusline](statusline/programming-fitness-tracker-statusline.json): Track your coding fitness with steps and calories burned through programming. Earn badges and monitor your coding intensity levels. Displays: Activity intensity (🚶 walking 0-29% cycle, 🏃 running 30-69% cycle, 💨 spr... **Fields:** statusLine.
- [project-info-statusline](statusline/project-info-statusline.json): Display comprehensive project information including model, directory, Node.js version, and Claude Code version. Perfect for multi-project environments where you need full context about your development setup. **Fields:** statusLine.
- [rpg-status-bar-statusline](statusline/rpg-status-bar-statusline.json): Level up your coding skills like in an RPG. Gain experience with each session, advance through classes from Novice to Archmage, and track your health and mana. Displays: Class progression (Novice 1-4, Wizard 5-9, Arch... **Fields:** statusLine.
- [time-statusline](statusline/time-statusline.json): Status line with timestamp showing model, directory, and current time. Useful for tracking session duration and maintaining awareness of time during long coding sessions. **Fields:** statusLine.
- [unity-project-dashboard-statusline](statusline/unity-project-dashboard-statusline.json): Unity project dashboard displaying scene info, build target, asset pipeline status, and Unity version. Shows current scene name, active platform (iOS/Android/PC/WebGL), asset processing queue status, memory usage warn... **Fields:** statusLine.
- [vercel-deployment-monitor](statusline/vercel-deployment-monitor.json): Real-time Vercel deployment monitor with clickable deploy link. Shows build status, time since last deployment, and a clickable OSC 8 hyperlink to the deployment URL (Cmd+click). Setup: Export environment variables 'e... **Fields:** statusLine.
- [vercel-error-alert-system](statusline/vercel-error-alert-system.json): Intelligent error monitoring system that tracks deployment failures and build issues. Automatically sends desktop notifications when errors are detected and maintains error count tracking. Features building status mon... **Fields:** statusLine.
- [vercel-multi-env-status](statusline/vercel-multi-env-status.json): Monitors both production and preview environments simultaneously with color-coded status indicators. Perfect for teams managing multiple deployment targets. Shows real-time status of your latest production and preview... **Fields:** statusLine.
- [virtual-code-garden-statusline](statusline/virtual-code-garden-statusline.json): Watch your code garden grow with each session. Plants evolve from seeds to trees based on your activity, with dynamic weather effects. Displays: Plant stages (🌱 seed 0-9, 🌿 sprout 10-19, 🍃 sapling 20-29, 🌳 tree 30... **Fields:** statusLine.
- [worktree-context-statusline](statusline/worktree-context-statusline.json): Minimal worktree-aware status line showing project name, git branch, model, and accurate context usage. In a linked git worktree it shows the main project name instead of the worktree folder and marks the branch with... **Fields:** statusLine.
- [zero-config-deployment-monitor](statusline/zero-config-deployment-monitor.json): Auto-detecting Vercel deployment monitor with zero configuration required. Automatically discovers your Vercel auth token from CLI config (macOS: ~/Library/Application Support/com.vercel.cli/auth.json, Linux: ~/.confi... **Fields:** statusLine.

### telemetry

- [custom-telemetry](telemetry/custom-telemetry.json): Custom telemetry configuration with different endpoint. **Fields:** env.
- [disable-telemetry](telemetry/disable-telemetry.json): Disable Claude Code telemetry for privacy. **Fields:** env.
- [enable-telemetry](telemetry/enable-telemetry.json): Enable Claude Code telemetry for usage analytics and improvements. **Fields:** env.
- [langsmith-tracing](telemetry/langsmith-tracing.json): Configure LangSmith tracing environment variables for Claude Code observability. Sends conversation traces to LangSmith for monitoring and analysis. Requires: LangSmith account and API key from https://smith.langchain... **Fields:** env.

## Companion scripts

- [ccx-handoff-statusline.py](statusline/ccx-handoff-statusline.py): ccx Handoff Statusline for Claude Code.
- [context-monitor.py](statusline/context-monitor.py): Claude Code Context Monitor.
- [deadline-countdown.py](statusline/deadline-countdown.py): Deadline Countdown Statusline.
- [worktree-context-statusline.py](statusline/worktree-context-statusline.py): Worktree Context Statusline for Claude Code.

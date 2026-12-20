# Commands catalog and index

This archive preserves all 288 published aitmpl.com command entries across 25 categories, plus 60 nested Markdown files in the same source tree that the catalog does not list. The original 348 command-tree files are unmodified.

- Source: https://github.com/davila7/claude-code-templates
- Pinned commit: f03154597224a79e3f1cc19b83858800702f60d2
- Source directory: cli-tool/components/commands/
- Catalog snapshot generated: 2026-12-17T04:31:10Z
- API: https://www.aitmpl.com/api/v1/catalog/commands.json. CATALOG.json preserves descriptions and all published metadata; the catalog has no keyword tags or per-command license values for these entries.
- MANIFEST.json records original file sizes and Git blob SHA-1 identities. Hash verification checks completeness and byte identity, not safety or correctness.
- The 60 extra files are 10 Google Workspace personas and 50 recipes, kept under google-workspace/personas/ and google-workspace/recipes/. They do not appear among the site's 288 catalog entries.
- Two names appear in multiple categories: commit and release. If using an installer that writes commands into one flat directory, identical filenames can overwrite one another; retain their category paths.
- The source command azure/appinsights-instrumentation.md references guides, an example Bicep file, and a PowerShell script that are not present in the source command folder. They are not included or reconstructed here. Some commands also require separately installed tools and services.

## Licensing and attribution

- LICENSE and SOURCE-README.md are the source repository's MIT license and original README; SOURCE-CONTRIBUTING.md preserves its contribution terms.
- The source records 107 Google Workspace components migrated and converted from https://github.com/googleworkspace/cli in https://github.com/davila7/claude-code-templates/pull/403. The upstream Apache 2.0 license is included as LICENSE-googleworkspace-cli. A root NOTICE was not found in the upstream repository when checked. These files have been adapted upstream into command components; see the PR for the documented changes.
- https://github.com/davila7/claude-code-templates/pull/262 documents four commands converted from notedit/happy-coding-agent (now notedit/happy-skills); its MIT notice is LICENSE-happy-skills. https://github.com/davila7/claude-code-templates/pull/263 documents seven converted commands from github/awesome-copilot; its MIT notice is LICENSE-awesome-copilot.
- The source README credits 21 commands to hesreallyhim/awesome-claude-code and labels that source CC0. The upstream list's current license notice, LICENSE-awesome-claude-code-current, instead states CC BY-NC-ND 4.0; its historical LICENSE was CC0 in 2025 before changing. Both legal texts are provided for reference as LICENSE-CC0-1.0.txt and LICENSE-CC-BY-NC-ND-4.0.txt. The catalog does not identify which individual commands came from that source. Do not assume a single license for every file; confirm provenance and applicable terms before redistribution.
- Individual source files may contain further attribution. Inclusion of notices is not a complete legal determination.

## Security and use

The catalog's SkillSpector snapshot reports 268 LOW, 19 MEDIUM and one HIGH entry, with no CRITICAL entries. The HIGH flag is deployment/deployment-monitoring (51/100), scanned 2026-11-19. These are upstream static-analysis hints, not proof of maliciousness or safety, and were not independently reproduced. Read commands before running them; some can use shell tools, send data or make changes.

## Category summary

Catalog entries + additional nested source files:

- [analysis](#analysis): 1 catalogued
- [automation](#automation): 5 catalogued
- [azure](#azure): 2 catalogued
- [database](#database): 9 catalogued
- [deployment](#deployment): 11 catalogued
- [design](#design): 1 catalogued
- [documentation](#documentation): 10 catalogued
- [doordash](#doordash): 5 catalogued
- [game-development](#game-development): 5 catalogued
- [git](#git): 5 catalogued
- [git-workflow](#git-workflow): 14 catalogued
- [google-workspace](#google-workspace): 47 catalogued + 60 additional
- [marketing](#marketing): 5 catalogued
- [nextjs-vercel](#nextjs-vercel): 10 catalogued
- [orchestration](#orchestration): 15 catalogued
- [performance](#performance): 10 catalogued
- [project-management](#project-management): 20 catalogued
- [security](#security): 6 catalogued
- [setup](#setup): 15 catalogued
- [simulation](#simulation): 10 catalogued
- [svelte](#svelte): 16 catalogued
- [sync](#sync): 14 catalogued
- [team](#team): 14 catalogued
- [testing](#testing): 17 catalogued
- [utilities](#utilities): 21 catalogued

## Published commands by category

### analysis

- [supply-chain-audit](analysis/supply-chain-audit.md): Audit a project for software supply chain risk, including dependency vulnerabilities, lockfile issues, malicious package indicators, SBOM coverage, and license concerns.

### automation

- [act](automation/act.md): Execute GitHub Actions locally using act
- [ci-pipeline](automation/ci-pipeline.md): Manage and automate CI/CD pipeline configuration with GitHub Actions, multi-environment support, and deployment strategies
- [husky](automation/husky.md): Run comprehensive CI checks and fix issues until repository is in working state
- [szamlazz](automation/szamlazz.md): Issue, cancel, and fetch Hungarian invoices via the szamlazz.hu Agent API — with NAV taxpayer lookup and automatic partner cache
- [workflow-orchestrator](automation/workflow-orchestrator.md): Orchestrate complex automation workflows with task dependencies, scheduling, and cross-platform execution

### azure

- [appinsights-instrumentation](azure/appinsights-instrumentation.md): Instrument a webapp to send useful telemetry data to Azure App Insights
- [azure-role-selector](azure/azure-role-selector.md): When user is asking for guidance for which role to assign to an identity given desired permissions, this agent helps them understand the role that will meet the requirements with least privilege access and how to appl...

### database

- [snowflake-semanticview](database/snowflake-semanticview.md): Create, alter, and validate Snowflake semantic views using Snowflake CLI (snow). Use when asked to build or troubleshoot semantic views/semantic layer definitions with CREATE/ALTER SEMANTIC VIEW, to validate semantic-...
- [supabase-backup-manager](database/supabase-backup-manager.md): Manage Supabase database backups with automated scheduling and recovery procedures
- [supabase-data-explorer](database/supabase-data-explorer.md): Explore and analyze Supabase database data with intelligent querying and visualization
- [supabase-migration-assistant](database/supabase-migration-assistant.md): Generate and manage Supabase database migrations with automated testing and validation
- [supabase-performance-optimizer](database/supabase-performance-optimizer.md): Optimize Supabase database performance with intelligent analysis and recommendations
- [supabase-realtime-monitor](database/supabase-realtime-monitor.md): Monitor and optimize Supabase realtime connections with performance analysis and debugging
- [supabase-schema-sync](database/supabase-schema-sync.md): Synchronize database schema with Supabase using MCP integration
- [supabase-security-audit](database/supabase-security-audit.md): Conduct comprehensive Supabase security audit with RLS analysis and vulnerability assessment
- [supabase-type-generator](database/supabase-type-generator.md): Generate TypeScript types from Supabase schema with automatic synchronization and validation

### deployment

- [add-changelog](deployment/add-changelog.md): Generate and maintain project changelog with Keep a Changelog format
- [blue-green-deployment](deployment/blue-green-deployment.md): Implement blue-green deployment strategy with zero-downtime switching, health validation, and automatic rollback
- [changelog-demo-command](deployment/changelog-demo-command.md): Demonstrate changelog automation features with real examples and validation
- [ci-setup](deployment/ci-setup.md): Setup comprehensive CI/CD pipeline with automated testing, building, and deployment
- [containerize-application](deployment/containerize-application.md): Containerize application with optimized Docker configuration, security, and multi-stage builds
- [deployment-monitoring](deployment/deployment-monitoring.md) **[Catalog scan: HIGH 51/100]**: Comprehensive deployment monitoring with observability, alerting, health checks, and performance tracking
- [hotfix-deploy](deployment/hotfix-deploy.md): Deploy critical hotfixes with emergency procedures, validation, and rollback capabilities
- [prepare-release](deployment/prepare-release.md): Prepare and validate release packages with comprehensive testing, documentation, and automation
- [rollback-deploy](deployment/rollback-deploy.md): Rollback deployment to previous version with safety checks, database considerations, and monitoring
- [setup-automated-releases](deployment/setup-automated-releases.md): Setup automated release workflows with semantic versioning, conventional commits, and comprehensive automation
- [setup-kubernetes-deployment](deployment/setup-kubernetes-deployment.md): Configure comprehensive Kubernetes deployment with manifests, security, scaling, and production best practices

### design

- [web-design-reviewer](design/web-design-reviewer.md): This skill enables visual inspection of websites running locally or remotely to identify and fix design issues. Triggers on requests like "review website design", "check the UI", "fix the layout", "find design problem...

### documentation

- [create-architecture-documentation](documentation/create-architecture-documentation.md): Generate comprehensive architecture documentation with diagrams, ADRs, and interactive visualization
- [create-onboarding-guide](documentation/create-onboarding-guide.md): Create comprehensive developer onboarding guide with environment setup, workflows, and interactive tutorials
- [doc-api](documentation/doc-api.md): Generate comprehensive API documentation from code with interactive examples and testing capabilities
- [docs-maintenance](documentation/docs-maintenance.md): Use PROACTIVELY to implement comprehensive documentation maintenance systems with quality assurance, validation, and automated updates
- [generate-api-documentation](documentation/generate-api-documentation.md): Auto-generate API reference documentation with multiple output formats and automated deployment
- [interactive-documentation](documentation/interactive-documentation.md): Use PROACTIVELY to create interactive documentation platforms with live examples, code playgrounds, and user engagement features
- [load-llms-txt](documentation/load-llms-txt.md): Load and process external documentation context from llms.txt files or custom sources
- [migration-guide](documentation/migration-guide.md): Create comprehensive migration guides with step-by-step procedures, validation, and rollback strategies
- [troubleshooting-guide](documentation/troubleshooting-guide.md): Generate systematic troubleshooting documentation with diagnostic procedures, common issues, and automated solutions
- [update-docs](documentation/update-docs.md): Systematically update project documentation with implementation status, API changes, and synchronized content

### doordash

- [doordash-budget](doordash/doordash-budget.md): View DoorDash spend vs caps, edit the dd-guard spending policy interactively, and reconcile the intent ledger against real order history
- [doordash-lunch](doordash/doordash-lunch.md): Team lunch orchestration via DoorDash CLI - build a group round, emit checkout with split table, track payer rotation
- [doordash-playbook](doordash/doordash-playbook.md): Manage saved DoorDash order playbooks (list, add from order history, remove, inspect) stored in ~/.claude/dd-cli/playbooks.json
- [doordash-profile](doordash/doordash-profile.md): Manage the dietary profile (allergens with severity tiers, diets, dislikes) used by doordash-allergy-shield to vet DoorDash carts
- [doordash-report](doordash/doordash-report.md): Spend and activity report for agent-driven DoorDash ordering - reconciles the audit log against real order history and renders totals, per-restaurant breakdown, repeat rate, and abandoned-cart rate

### game-development

- [game-analytics-integration](game-development/game-analytics-integration.md): Use PROACTIVELY to implement game analytics systems with player behavior tracking, performance monitoring, and business intelligence integration
- [game-asset-pipeline](game-development/game-asset-pipeline.md): Use PROACTIVELY to build automated game asset processing pipelines with optimization, validation, and multi-platform delivery systems
- [game-performance-profiler](game-development/game-performance-profiler.md): Use PROACTIVELY to analyze game performance bottlenecks and generate optimization recommendations across multiple platforms
- [game-testing-framework](game-development/game-testing-framework.md): Use PROACTIVELY to implement comprehensive game testing frameworks with automated validation, performance testing, and multi-platform verification
- [unity-project-setup](game-development/unity-project-setup.md): Use PROACTIVELY to set up professional Unity game development projects with industry-standard structure, essential packages, and platform-optimized configurations

### git

- [feature](git/feature.md): Create a new Git Flow feature branch from develop with proper naming and tracking
- [finish](git/finish.md): Complete and merge current Git Flow branch (feature/release/hotfix) with proper cleanup and tagging
- [flow-status](git/flow-status.md): Display comprehensive Git Flow status including branch type, sync status, changes, and merge targets
- [hotfix](git/hotfix.md): Create a new Git Flow hotfix branch from main for emergency production fixes
- [release](git/release.md): Create a new Git Flow release branch from develop with version bumping and changelog generation

### git-workflow

- [branch-cleanup](git-workflow/branch-cleanup.md): Use PROACTIVELY to clean up merged branches, stale remotes, and organize branch structure
- [commit](git-workflow/commit.md): Create well-formatted commits with conventional commit format and emoji
- [create-pr](git-workflow/create-pr.md): Create a new branch, commit changes, and submit a pull request.
- [create-pull-request](git-workflow/create-pull-request.md): Create a pull request with GitHub CLI following the project conventions
- [create-worktrees](git-workflow/create-worktrees.md): This command fetches all open pull requests using GitHub CLI, then creates a git worktree for each PR's branch in the ./tree/&lt;BRANCH_NAME&gt; directory.
- [fix-github-issue](git-workflow/fix-github-issue.md): Analyze and fix a GitHub issue by number, with tests and a commit
- [gemini-review](git-workflow/gemini-review.md): Transform Gemini Code Assist PR reviews into prioritized TodoLists with automated execution
- [git-bisect-helper](git-workflow/git-bisect-helper.md): Use PROACTIVELY to guide automated git bisect sessions for finding regression commits with smart test execution
- [pr-review](git-workflow/pr-review.md): Review a pull request from product, developer, quality, security, DevOps and UI/UX perspectives
- [update-branch-name](git-workflow/update-branch-name.md): Rename the current branch to a descriptive name based on its changes against main
- [worktree-check](git-workflow/worktree-check.md): Check current worktree status, branch, and assigned task
- [worktree-cleanup](git-workflow/worktree-cleanup.md): Clean up merged worktrees and their branches
- [worktree-deliver](git-workflow/worktree-deliver.md): Commit, push, and create PR from the current worktree
- [worktree-init](git-workflow/worktree-init.md): Create parallel worktrees for multi-task development with Ghostty panels

### google-workspace

- [gws-admin](google-workspace/gws-admin.md): Google Workspace Admin SDK: Manage users, groups, and devices.
- [gws-admin-reports](google-workspace/gws-admin-reports.md): Google Workspace Admin SDK: Audit logs and usage reports.
- [gws-alertcenter](google-workspace/gws-alertcenter.md): Google Workspace Alert Center: Manage Workspace security alerts.
- [gws-apps-script](google-workspace/gws-apps-script.md): Google Apps Script: Manage and execute Apps Script projects.
- [gws-apps-script-push](google-workspace/gws-apps-script-push.md): Google Apps Script: Upload local files to an Apps Script project.
- [gws-calendar](google-workspace/gws-calendar.md): Google Calendar: Manage calendars and events.
- [gws-calendar-agenda](google-workspace/gws-calendar-agenda.md): Google Calendar: Show upcoming events across all calendars.
- [gws-calendar-insert](google-workspace/gws-calendar-insert.md): Google Calendar: Create a new event.
- [gws-chat](google-workspace/gws-chat.md): Google Chat: Manage Chat spaces and messages.
- [gws-chat-send](google-workspace/gws-chat-send.md): Google Chat: Send a message to a space.
- [gws-classroom](google-workspace/gws-classroom.md): Google Classroom: Manage classes, rosters, and coursework.
- [gws-cloudidentity](google-workspace/gws-cloudidentity.md): Google Cloud Identity: Manage identity groups and memberships.
- [gws-docs](google-workspace/gws-docs.md): Read and write Google Docs.
- [gws-docs-write](google-workspace/gws-docs-write.md): Google Docs: Append text to a document.
- [gws-drive](google-workspace/gws-drive.md): Google Drive: Manage files, folders, and shared drives.
- [gws-drive-upload](google-workspace/gws-drive-upload.md): Google Drive: Upload a file with automatic metadata.
- [gws-events](google-workspace/gws-events.md): Subscribe to Google Workspace events.
- [gws-events-renew](google-workspace/gws-events-renew.md): Google Workspace Events: Renew/reactivate Workspace Events subscriptions.
- [gws-events-subscribe](google-workspace/gws-events-subscribe.md): Google Workspace Events: Subscribe to Workspace events and stream them as NDJSON.
- [gws-forms](google-workspace/gws-forms.md): Read and write Google Forms.
- [gws-gmail](google-workspace/gws-gmail.md): Gmail: Send, read, and manage email.
- [gws-gmail-send](google-workspace/gws-gmail-send.md): Gmail: Send an email.
- [gws-gmail-triage](google-workspace/gws-gmail-triage.md): Gmail: Show unread inbox summary (sender, subject, date).
- [gws-gmail-watch](google-workspace/gws-gmail-watch.md): Gmail: Watch for new emails and stream them as NDJSON.
- [gws-groupssettings](google-workspace/gws-groupssettings.md): Manage Google Groups settings.
- [gws-keep](google-workspace/gws-keep.md): Manage Google Keep notes.
- [gws-licensing](google-workspace/gws-licensing.md): Google Workspace Enterprise License Manager: Manage product licenses.
- [gws-meet](google-workspace/gws-meet.md): Manage Google Meet conferences.
- [gws-modelarmor](google-workspace/gws-modelarmor.md): Google Model Armor: Filter user-generated content for safety.
- [gws-modelarmor-create-template](google-workspace/gws-modelarmor-create-template.md): Google Model Armor: Create a new Model Armor template.
- [gws-modelarmor-sanitize-prompt](google-workspace/gws-modelarmor-sanitize-prompt.md): Google Model Armor: Sanitize a user prompt through a Model Armor template.
- [gws-modelarmor-sanitize-response](google-workspace/gws-modelarmor-sanitize-response.md): Google Model Armor: Sanitize a model response through a Model Armor template.
- [gws-people](google-workspace/gws-people.md): Google People: Manage contacts and profiles.
- [gws-reseller](google-workspace/gws-reseller.md): Google Workspace Reseller: Manage Workspace subscriptions.
- [gws-shared](google-workspace/gws-shared.md): gws CLI: Shared patterns for authentication, global flags, and output formatting.
- [gws-sheets](google-workspace/gws-sheets.md): Google Sheets: Read and write spreadsheets.
- [gws-sheets-append](google-workspace/gws-sheets-append.md): Google Sheets: Append a row to a spreadsheet.
- [gws-sheets-read](google-workspace/gws-sheets-read.md): Google Sheets: Read values from a spreadsheet.
- [gws-slides](google-workspace/gws-slides.md): Google Slides: Read and write presentations.
- [gws-tasks](google-workspace/gws-tasks.md): Google Tasks: Manage task lists and tasks.
- [gws-vault](google-workspace/gws-vault.md): Google Vault: Manage eDiscovery holds and exports.
- [gws-workflow](google-workspace/gws-workflow.md): Google Workflow: Cross-service productivity workflows.
- [gws-workflow-email-to-task](google-workspace/gws-workflow-email-to-task.md): Google Workflow: Convert a Gmail message into a Google Tasks entry.
- [gws-workflow-file-announce](google-workspace/gws-workflow-file-announce.md): Google Workflow: Announce a Drive file in a Chat space.
- [gws-workflow-meeting-prep](google-workspace/gws-workflow-meeting-prep.md): Google Workflow: Prepare for your next meeting: agenda, attendees, and linked docs.
- [gws-workflow-standup-report](google-workspace/gws-workflow-standup-report.md): Google Workflow: Today's meetings + open tasks as a standup summary.
- [gws-workflow-weekly-digest](google-workspace/gws-workflow-weekly-digest.md): Google Workflow: Weekly summary: this week's meetings + unread email count.

### marketing

- [publisher-all](marketing/publisher-all.md): Generate content for ALL platforms at once (X, LinkedIn, Medium, Dev.to)
- [publisher-devto](marketing/publisher-devto.md): Generate Dev.to RSS feed from all blog posts for automatic syndication
- [publisher-linkedin](marketing/publisher-linkedin.md): Generate LinkedIn posts from blog content with automatic media attachment via LinkedIn API
- [publisher-medium](marketing/publisher-medium.md): Convert blog posts to Medium-ready HTML format with image upload markers
- [publisher-x](marketing/publisher-x.md): Generate copy-pastable X/Twitter threads from blog posts, articles, PDFs, or URLs with 3 format options

### nextjs-vercel

- [nextjs-api-tester](nextjs-vercel/nextjs-api-tester.md): Test and validate Next.js API routes with comprehensive test scenarios
- [nextjs-bundle-analyzer](nextjs-vercel/nextjs-bundle-analyzer.md): Analyze and optimize Next.js bundle size with detailed recommendations
- [nextjs-component-generator](nextjs-vercel/nextjs-component-generator.md): Generate optimized React components for Next.js with TypeScript and best practices
- [nextjs-middleware-creator](nextjs-vercel/nextjs-middleware-creator.md): Create optimized Next.js middleware with authentication, rate limiting, and routing logic
- [nextjs-migration-helper](nextjs-vercel/nextjs-migration-helper.md): Comprehensive Next.js migration assistant for Pages Router to App Router, JavaScript to TypeScript, and modern patterns
- [nextjs-performance-audit](nextjs-vercel/nextjs-performance-audit.md): Comprehensive Next.js performance audit with actionable optimization recommendations
- [nextjs-scaffold](nextjs-vercel/nextjs-scaffold.md): Create a new Next.js application with best practices and optimal configuration
- [vercel-deploy-optimize](nextjs-vercel/vercel-deploy-optimize.md): Optimize and deploy Next.js application to Vercel with performance monitoring
- [vercel-edge-function](nextjs-vercel/vercel-edge-function.md): Generate optimized Vercel Edge Functions with geolocation, authentication, and data transformation
- [vercel-env-sync](nextjs-vercel/vercel-env-sync.md): Synchronize environment variables between local development and Vercel deployments

### orchestration

- [archive](orchestration/archive.md): Properly archive completed orchestrations while preserving valuable data, metrics, and lessons learned for future reference.
- [commit](orchestration/commit.md): Create git commits aligned with task completion, maintaining clean version control synchronized with task progress.
- [feature-analyzer](orchestration/feature-analyzer.md): Turn ideas into fully formed designs and specs through natural collaborative dialogue. Use before implementing new features or making significant changes.
- [feature-dev](orchestration/feature-dev.md): Guided feature development with codebase understanding and architecture focus
- [feature-pipeline](orchestration/feature-pipeline.md): Execute implementation tasks from a design document. Tasks are tracked as markdown checkboxes directly in the design file.
- [find](orchestration/find.md): Search and locate tasks across all orchestrations using various criteria.
- [log](orchestration/log.md): Log work from orchestrated tasks to external project management tools like Linear, Obsidian, Jira, or GitHub Issues.
- [move](orchestration/move.md): Move tasks between status folders following the task management protocol.
- [optimize](orchestration/optimize.md): Analyze and optimize task orchestrations to improve efficiency, reduce bottlenecks, and maximize team productivity.
- [remove](orchestration/remove.md): Safely remove a task from the orchestration system, updating all references and dependencies.
- [report](orchestration/report.md): Generate comprehensive reports on task execution, progress, and metrics.
- [resume](orchestration/resume.md): Resume work on existing task orchestrations after session loss or context switch.
- [start](orchestration/start.md): Initiates the task orchestration workflow using the three-agent system (task-orchestrator, task-decomposer, and dependency-analyzer) to create a comprehensive execution plan.
- [status](orchestration/status.md): Check the current status of tasks in the orchestration system with various filtering and reporting options.
- [sync](orchestration/sync.md): Synchronize task status with git commits, ensuring consistency between version control and task tracking.

### performance

- [add-performance-monitoring](performance/add-performance-monitoring.md): Setup comprehensive application performance monitoring with metrics, alerting, and observability
- [implement-caching-strategy](performance/implement-caching-strategy.md): Design and implement comprehensive caching solutions for improved performance and scalability
- [optimize-api-performance](performance/optimize-api-performance.md): Comprehensive API performance optimization with response time reduction, throughput improvement, and scalability enhancements
- [optimize-build](performance/optimize-build.md): Optimize build processes and speed
- [optimize-bundle-size](performance/optimize-bundle-size.md): Reduce and optimize bundle sizes through analysis, configuration, and code splitting strategies
- [optimize-database-performance](performance/optimize-database-performance.md): Optimize database queries, indexing, and performance for improved response times and scalability
- [optimize-memory-usage](performance/optimize-memory-usage.md): Comprehensive memory usage optimization with leak detection, garbage collection tuning, and memory profiling
- [performance-audit](performance/performance-audit.md): Comprehensive performance audit with metrics, bottleneck identification, and optimization recommendations
- [setup-cdn-optimization](performance/setup-cdn-optimization.md): Configure CDN for optimal content delivery, caching, and global performance optimization
- [system-behavior-simulator](performance/system-behavior-simulator.md): Simulate system performance under various loads with capacity planning, bottleneck identification, and optimization strategies.

### project-management

- [add-package](project-management/add-package.md): Add and configure new package to workspace with proper structure and dependencies
- [add-to-changelog](project-management/add-to-changelog.md): Add entry to project changelog following Keep a Changelog format
- [create-feature](project-management/create-feature.md): Scaffold new feature with boilerplate code, tests, and documentation
- [create-jtbd](project-management/create-jtbd.md): Create Jobs-to-be-Done (JTBD) analysis for product features
- [create-prd](project-management/create-prd.md): Create Product Requirements Document (PRD) for new features
- [create-prp](project-management/create-prp.md): Create comprehensive Product Requirement Prompt (PRP) with research and validation
- [github-issues](project-management/github-issues.md): Create, update, and manage GitHub issues using MCP tools. Use this skill when users want to create bug reports, feature requests, or task issues, update existing issues, add labels/assignees/milestones, or manage issu...
- [init-project](project-management/init-project.md): Initialize new project with essential structure, configuration, and development environment setup
- [milestone-tracker](project-management/milestone-tracker.md): Track and analyze project milestone progress with predictive analytics
- [nuget-manager](project-management/nuget-manager.md): Manage NuGet packages in .NET projects/solutions. Use this skill when adding, removing, or updating NuGet package versions. It enforces using `dotnet` CLI for package management and provides strict procedures for dire...
- [pac-configure](project-management/pac-configure.md): Initialize Product as Code (PAC) project structure with templates and configuration
- [pac-create-epic](project-management/pac-create-epic.md): Create new PAC epic following Product as Code specification
- [pac-create-ticket](project-management/pac-create-ticket.md): Create new PAC ticket within an epic following Product as Code specification
- [pac-update-status](project-management/pac-update-status.md): Update PAC ticket status and track progress in Product as Code workflow
- [pac-validate](project-management/pac-validate.md): Validate Product as Code project structure and files for PAC specification compliance
- [project-health-check](project-management/project-health-check.md): Analyze overall project health and generate comprehensive metrics report
- [project-timeline-simulator](project-management/project-timeline-simulator.md): Simulate project outcomes with variable modeling, risk assessment, and resource optimization
- [project-to-linear](project-management/project-to-linear.md): Sync project structure and requirements to Linear workspace with comprehensive task breakdown
- [release](project-management/release.md): Prepare and execute project release with version management and changelog updates
- [todo](project-management/todo.md): Manage project todos in todos.md file

### security

- [add-authentication-system](security/add-authentication-system.md): Implement secure user authentication system with chosen method and security best practices
- [dependency-audit](security/dependency-audit.md): Audit dependencies for security vulnerabilities, license compliance, and update recommendations
- [penetration-test](security/penetration-test.md): Perform penetration testing and vulnerability assessment on application
- [secrets-scanner](security/secrets-scanner.md): Scan codebase for exposed secrets, credentials, and sensitive information
- [security-audit](security/security-audit.md): Perform comprehensive security assessment and vulnerability analysis
- [security-hardening](security/security-hardening.md): Harden application security configuration with comprehensive security controls

### setup

- [create-database-migrations](setup/create-database-migrations.md): Create and manage database migrations with proper versioning and rollback support
- [design-database-schema](setup/design-database-schema.md): Design optimized database schemas with proper relationships, constraints, and performance considerations
- [design-rest-api](setup/design-rest-api.md): Design RESTful API architecture with comprehensive endpoints, authentication, and documentation
- [implement-graphql-api](setup/implement-graphql-api.md): Implement GraphQL API with comprehensive schema, resolvers, and real-time subscriptions
- [migrate-to-typescript](setup/migrate-to-typescript.md): Migrate JavaScript project to TypeScript with proper typing and tooling setup
- [setup-ci-cd-pipeline](setup/setup-ci-cd-pipeline.md): Setup comprehensive CI/CD pipeline with automated testing, deployment, and monitoring
- [setup-development-environment](setup/setup-development-environment.md): Setup comprehensive development environment with tools, configurations, and workflows
- [setup-docker-containers](setup/setup-docker-containers.md): Setup Docker containerization with multi-stage builds and development workflows
- [setup-formatting](setup/setup-formatting.md): Configure comprehensive code formatting tools with consistent style enforcement
- [setup-linting](setup/setup-linting.md): Configure comprehensive code linting and quality analysis tools with automated enforcement
- [setup-monitoring-observability](setup/setup-monitoring-observability.md): Setup comprehensive monitoring and observability with metrics, logging, tracing, and alerting
- [setup-monorepo](setup/setup-monorepo.md): Configure monorepo project structure with comprehensive workspace management and build orchestration
- [setup-rate-limiting](setup/setup-rate-limiting.md): Implement comprehensive API rate limiting with advanced algorithms and user-specific policies
- [update-dependencies](setup/update-dependencies.md): Update and modernize project dependencies with comprehensive testing and compatibility checks
- [vercel-analytics](setup/vercel-analytics.md): Set up Vercel Analytics and Speed Insights for React/Vite projects

### simulation

- [business-scenario-explorer](simulation/business-scenario-explorer.md): Explore multiple business timeline scenarios with comprehensive risk analysis and strategic optimization
- [constraint-modeler](simulation/constraint-modeler.md): Model system constraints with validation, dependency mapping, and optimization strategies
- [decision-tree-explorer](simulation/decision-tree-explorer.md): Explore complex decision branches with probability analysis, expected value calculation, and optimization
- [digital-twin-creator](simulation/digital-twin-creator.md): Create calibrated digital twins with real-world validation, scenario testing, and decision optimization
- [future-scenario-generator](simulation/future-scenario-generator.md): Generate comprehensive future scenarios with plausibility scoring, trend integration, and strategic implications
- [market-response-modeler](simulation/market-response-modeler.md): Model comprehensive market and customer responses with segment analysis, behavioral prediction, and optimization
- [monte-carlo-simulator](simulation/monte-carlo-simulator.md): Run Monte Carlo simulations with probability distributions, confidence intervals, and statistical analysis
- [simulation-calibrator](simulation/simulation-calibrator.md): Calibrate simulation accuracy with systematic validation, bias detection, and continuous improvement
- [system-dynamics-modeler](simulation/system-dynamics-modeler.md): Model complex system dynamics with feedback loops, delays, and emergent behavior analysis
- [timeline-compressor](simulation/timeline-compressor.md): Compress real-world timelines into rapid simulation cycles with accelerated learning and decision optimization

### svelte

- [svelte-a11y](svelte/svelte-a11y.md): Audit and improve accessibility in Svelte/SvelteKit applications, ensuring WCAG compliance and inclusive user experiences.
- [svelte-component](svelte/svelte-component.md): Create new Svelte components with best practices, TypeScript support, and testing
- [svelte-debug](svelte/svelte-debug.md): Help debug Svelte and SvelteKit issues by analyzing error messages, stack traces, and common problems.
- [svelte-migrate](svelte/svelte-migrate.md): Migrate Svelte/SvelteKit projects between versions, adopt new features like runes, and handle breaking changes.
- [svelte-optimize](svelte/svelte-optimize.md): Optimize Svelte/SvelteKit applications for performance, including bundle size reduction, rendering optimization, and loading performance.
- [svelte-scaffold](svelte/svelte-scaffold.md): Scaffold new SvelteKit projects, features, or modules with best practices and optimal project structure.
- [svelte-storybook](svelte/svelte-storybook.md): General-purpose Storybook assistance for SvelteKit projects, including setup guidance, best practices, and common tasks.
- [svelte-storybook-migrate](svelte/svelte-storybook-migrate.md): Migrate Storybook configurations and stories to newer versions, including Svelte CSF v5 and @storybook/sveltekit framework.
- [svelte-storybook-mock](svelte/svelte-storybook-mock.md): Mock SvelteKit modules and functionality in Storybook stories for isolated component development.
- [svelte-storybook-setup](svelte/svelte-storybook-setup.md): Initialize and configure Storybook for SvelteKit projects with optimal settings and structure.
- [svelte-storybook-story](svelte/svelte-storybook-story.md): Create comprehensive Storybook stories for Svelte components using modern patterns and best practices.
- [svelte-storybook-troubleshoot](svelte/svelte-storybook-troubleshoot.md): Diagnose and fix common Storybook issues in SvelteKit projects, including build errors, module problems, and configuration issues.
- [svelte-test](svelte/svelte-test.md): Create comprehensive tests for Svelte components and SvelteKit routes, including unit tests, component tests, and E2E tests.
- [svelte-test-coverage](svelte/svelte-test-coverage.md): Analyze test coverage, identify testing gaps, and provide recommendations for improving test coverage in Svelte/SvelteKit projects.
- [svelte-test-fix](svelte/svelte-test-fix.md): Troubleshoot and fix failing tests in Svelte/SvelteKit projects, including debugging test issues and resolving common testing problems.
- [svelte-test-setup](svelte/svelte-test-setup.md): Set up comprehensive testing infrastructure for Svelte/SvelteKit projects, including unit testing, component testing, and E2E testing frameworks.

### sync

- [bidirectional-sync](sync/bidirectional-sync.md): Enable comprehensive bidirectional GitHub-Linear synchronization with conflict resolution
- [bulk-import-issues](sync/bulk-import-issues.md): Bulk import GitHub issues to Linear with comprehensive progress tracking and error handling
- [cross-reference-manager](sync/cross-reference-manager.md): Manage cross-platform reference links between GitHub and Linear with integrity checking
- [issue-to-linear-task](sync/issue-to-linear-task.md): Convert individual GitHub issues to Linear tasks with comprehensive data preservation
- [linear-task-to-issue](sync/linear-task-to-issue.md): Convert Linear tasks to GitHub issues with relationship preservation and metadata mapping
- [sync-automation-setup](sync/sync-automation-setup.md): Setup comprehensive automated synchronization workflows with monitoring and CI/CD integration
- [sync-conflict-resolver](sync/sync-conflict-resolver.md): Resolve synchronization conflicts with intelligent strategies and automated resolution
- [sync-health-monitor](sync/sync-health-monitor.md): Monitor and diagnose GitHub-Linear sync health with performance analytics and automated troubleshooting
- [sync-issues-to-linear](sync/sync-issues-to-linear.md): Sync GitHub issues to Linear workspace with comprehensive field mapping and rate limit management
- [sync-linear-to-issues](sync/sync-linear-to-issues.md): Sync Linear tasks to GitHub issues with state mapping and attachment handling
- [sync-migration-assistant](sync/sync-migration-assistant.md): Comprehensive migration assistant for large-scale GitHub-Linear data transitions with validation and rollback
- [sync-pr-to-task](sync/sync-pr-to-task.md): Link GitHub pull requests to Linear tasks with automated state synchronization and workflow integration
- [sync-status](sync/sync-status.md): Monitor GitHub-Linear sync health status with performance metrics and diagnostics
- [task-from-pr](sync/task-from-pr.md): Create Linear tasks from GitHub pull requests with intelligent content extraction and task sizing

### team

- [architecture-review](team/architecture-review.md): Comprehensive architecture review with design patterns analysis and improvement recommendations
- [decision-quality-analyzer](team/decision-quality-analyzer.md): Analyze team decision quality with bias detection, scenario testing, and process improvement recommendations
- [dependency-mapper](team/dependency-mapper.md): Map project and task dependencies with critical path analysis and circular dependency detection
- [estimate-assistant](team/estimate-assistant.md): Generate accurate task estimates using historical data, complexity analysis, and team velocity metrics
- [issue-triage](team/issue-triage.md): Intelligent issue triage with automatic categorization, prioritization, and team assignment
- [memory-spring-cleaning](team/memory-spring-cleaning.md): Clean and organize project memory files with implementation synchronization and pattern updates
- [migration-assistant](team/migration-assistant.md): Comprehensive system migration assistance with planning, analysis, execution, and rollback capabilities
- [retrospective-analyzer](team/retrospective-analyzer.md): Analyze team retrospectives with quantitative metrics and actionable insights generation
- [session-learning-capture](team/session-learning-capture.md): Capture and document session learnings with automatic knowledge integration and memory updates
- [sprint-planning](team/sprint-planning.md): Plan and organize sprint workflows with Linear integration and capacity analysis
- [standup-report](team/standup-report.md): Generate comprehensive daily standup reports with team activity analysis and progress tracking
- [team-knowledge-mapper](team/team-knowledge-mapper.md): Map team knowledge and expertise with skill gap analysis and learning path recommendations
- [team-velocity-tracker](team/team-velocity-tracker.md): Track and analyze team velocity with predictive forecasting and performance optimization recommendations
- [team-workload-balancer](team/team-workload-balancer.md): Analyze and optimize team workload distribution with skill matching and capacity planning

### testing

- [add-mutation-testing](testing/add-mutation-testing.md): Setup comprehensive mutation testing with framework selection and CI integration
- [add-property-based-testing](testing/add-property-based-testing.md): Implement property-based testing with framework selection and invariant identification
- [e2e-setup](testing/e2e-setup.md): Configure comprehensive end-to-end testing suite with framework selection and CI integration
- [flaky-test-triage](testing/flaky-test-triage.md): Detect, isolate, and remediate non-deterministic or flaky tests through stress-repetition and root-cause analysis
- [generate-test-cases](testing/generate-test-cases.md): Generate comprehensive test cases with automatic analysis and coverage optimization
- [generate-tests](testing/generate-tests.md): Generate a complete test file for a specified source file or component. Use when the user explicitly asks to write, create, or generate tests for a specific file.
- [regression-triage](testing/regression-triage.md): Triage a regression by comparing the failing path against the last known good commit
- [setup-comprehensive-testing](testing/setup-comprehensive-testing.md): Setup complete testing infrastructure with framework configuration and CI integration
- [setup-load-testing](testing/setup-load-testing.md): Configure comprehensive load testing with performance metrics and bottleneck identification
- [setup-visual-testing](testing/setup-visual-testing.md): Setup comprehensive visual regression testing with cross-browser and responsive testing
- [test-automation-orchestrator](testing/test-automation-orchestrator.md): Orchestrate comprehensive test automation with intelligent execution and optimization
- [test-changelog-automation](testing/test-changelog-automation.md): Automate changelog testing workflow with CI integration and validation
- [test-coverage](testing/test-coverage.md): Analyze and improve test coverage with comprehensive reporting and gap identification
- [test-quality-analyzer](testing/test-quality-analyzer.md): Analyze test suite quality with comprehensive metrics and improvement recommendations
- [testing_plan_integration](testing/testing_plan_integration.md): Create comprehensive integration testing plan with inline tests and refactoring recommendations
- [webapp-testing](testing/webapp-testing.md): Toolkit for interacting with and testing local web applications using Playwright. Supports verifying frontend functionality, debugging UI behavior, capturing browser screenshots, and viewing browser logs.
- [write-tests](testing/write-tests.md): Write comprehensive unit and integration tests with proper mocking and coverage

### utilities

- [all-tools](utilities/all-tools.md): Display all available development tools
- [architecture-scenario-explorer](utilities/architecture-scenario-explorer.md): Explore architectural decisions through systematic scenario analysis with trade-off evaluation and future-proofing assessment.
- [check-file](utilities/check-file.md): Perform comprehensive analysis of $ARGUMENTS to identify code quality issues, security vulnerabilities, and optimization opportunities.
- [clean](utilities/clean.md): Fix all black, isort, flake8 and mypy issues in the entire codebase
- [clean-branches](utilities/clean-branches.md): Clean up merged and stale git branches
- [cleanup-cache](utilities/cleanup-cache.md): Clean system caches (npm, Homebrew, Yarn, browsers, Python/ML) to free disk space
- [code-permutation-tester](utilities/code-permutation-tester.md): Test multiple code variations through simulation before implementation with quality gates and performance prediction.
- [code-review](utilities/code-review.md): Comprehensive code quality review with security, performance, and architecture analysis
- [code-to-task](utilities/code-to-task.md): Convert code analysis to Linear tasks
- [context-prime](utilities/context-prime.md): Load project context by reading README.md and listing the tracked files
- [debug-error](utilities/debug-error.md): Systematically debug and fix errors
- [directory-deep-dive](utilities/directory-deep-dive.md): Analyze directory structure and purpose
- [explain-code](utilities/explain-code.md): Analyze and explain code functionality
- [fix-issue](utilities/fix-issue.md): Identify and resolve code issues
- [generate-linear-worklog](utilities/generate-linear-worklog.md): Generate a technical work log comment for a Linear issue from recent git commits
- [git-status](utilities/git-status.md): Show detailed git repository status
- [initref](utilities/initref.md): Build reference docs in /ref summarizing the implementation details of this project
- [prime](utilities/prime.md): Enhanced AI mode for complex tasks
- [refactor-code](utilities/refactor-code.md): Intelligently refactor and improve code quality
- [screenshot-analyzer](utilities/screenshot-analyzer.md): Analyze product screenshots to extract features and generate development task lists.
- [ultra-think](utilities/ultra-think.md): Multi-framework structured analysis: surfaces hidden assumptions, generates competing solutions, stress-tests each with adversarial reasoning, and delivers confidence-calibrated recommendations

## Additional Google Workspace files not listed in the catalog

### personas

- [persona-content-creator](google-workspace/personas/persona-content-creator.md): Create, organize, and distribute content across Workspace.
- [persona-customer-support](google-workspace/personas/persona-customer-support.md): Manage customer support — track tickets, respond, escalate issues.
- [persona-event-coordinator](google-workspace/personas/persona-event-coordinator.md): Plan and manage events — scheduling, invitations, and logistics.
- [persona-exec-assistant](google-workspace/personas/persona-exec-assistant.md): Manage an executive's schedule, inbox, and communications.
- [persona-hr-coordinator](google-workspace/personas/persona-hr-coordinator.md): Handle HR workflows — onboarding, announcements, and employee comms.
- [persona-it-admin](google-workspace/personas/persona-it-admin.md): Administer IT — manage users, monitor security, configure Workspace.
- [persona-project-manager](google-workspace/personas/persona-project-manager.md): Coordinate projects — track tasks, schedule meetings, and share docs.
- [persona-researcher](google-workspace/personas/persona-researcher.md): Organize research — manage references, notes, and collaboration.
- [persona-sales-ops](google-workspace/personas/persona-sales-ops.md): Manage sales workflows — track deals, schedule calls, client comms.
- [persona-team-lead](google-workspace/personas/persona-team-lead.md): Lead a team — run standups, coordinate tasks, and communicate.

### recipes

- [recipe-audit-external-sharing](google-workspace/recipes/recipe-audit-external-sharing.md): Find and review Google Drive files shared outside the organization.
- [recipe-backup-sheet-as-csv](google-workspace/recipes/recipe-backup-sheet-as-csv.md): Export a Google Sheets spreadsheet as a CSV file for local backup or processing.
- [recipe-batch-invite-to-event](google-workspace/recipes/recipe-batch-invite-to-event.md): Add a list of attendees to an existing Google Calendar event and send notifications.
- [recipe-batch-rename-files](google-workspace/recipes/recipe-batch-rename-files.md): Rename multiple Google Drive files matching a pattern to follow a consistent naming convention.
- [recipe-batch-reply-to-emails](google-workspace/recipes/recipe-batch-reply-to-emails.md): Find Gmail messages matching a query and send a standard reply to each one.
- [recipe-block-focus-time](google-workspace/recipes/recipe-block-focus-time.md): Create recurring focus time blocks on Google Calendar to protect deep work hours.
- [recipe-bulk-download-folder](google-workspace/recipes/recipe-bulk-download-folder.md): List and download all files from a Google Drive folder.
- [recipe-cancel-and-notify](google-workspace/recipes/recipe-cancel-and-notify.md): Delete a Google Calendar event and send a cancellation email via Gmail.
- [recipe-collect-form-responses](google-workspace/recipes/recipe-collect-form-responses.md): Retrieve and review responses from a Google Form.
- [recipe-compare-sheet-tabs](google-workspace/recipes/recipe-compare-sheet-tabs.md): Read data from two tabs in a Google Sheet to compare and identify differences.
- [recipe-copy-sheet-for-new-month](google-workspace/recipes/recipe-copy-sheet-for-new-month.md): Duplicate a Google Sheets template tab for a new month of tracking.
- [recipe-create-classroom-course](google-workspace/recipes/recipe-create-classroom-course.md): Create a Google Classroom course and invite students.
- [recipe-create-doc-from-template](google-workspace/recipes/recipe-create-doc-from-template.md): Copy a Google Docs template, fill in content, and share with collaborators.
- [recipe-create-events-from-sheet](google-workspace/recipes/recipe-create-events-from-sheet.md): Read event data from a Google Sheets spreadsheet and create Google Calendar entries for each row.
- [recipe-create-expense-tracker](google-workspace/recipes/recipe-create-expense-tracker.md): Set up a Google Sheets spreadsheet for tracking expenses with headers and initial entries.
- [recipe-create-feedback-form](google-workspace/recipes/recipe-create-feedback-form.md): Create a Google Form for feedback and share it via Gmail.
- [recipe-create-gmail-filter](google-workspace/recipes/recipe-create-gmail-filter.md): Create a Gmail filter to automatically label, star, or categorize incoming messages.
- [recipe-create-meet-space](google-workspace/recipes/recipe-create-meet-space.md): Create a Google Meet meeting space and share the join link.
- [recipe-create-presentation](google-workspace/recipes/recipe-create-presentation.md): Create a new Google Slides presentation and add initial slides.
- [recipe-create-shared-drive](google-workspace/recipes/recipe-create-shared-drive.md): Create a Google Shared Drive and add members with appropriate roles.
- [recipe-create-task-list](google-workspace/recipes/recipe-create-task-list.md): Set up a new Google Tasks list with initial tasks.
- [recipe-create-vacation-responder](google-workspace/recipes/recipe-create-vacation-responder.md): Enable a Gmail out-of-office auto-reply with a custom message and date range.
- [recipe-deploy-apps-script](google-workspace/recipes/recipe-deploy-apps-script.md): Push local files to a Google Apps Script project.
- [recipe-draft-email-from-doc](google-workspace/recipes/recipe-draft-email-from-doc.md): Read content from a Google Doc and use it as the body of a Gmail message.
- [recipe-email-drive-link](google-workspace/recipes/recipe-email-drive-link.md): Share a Google Drive file and email the link with a message to recipients.
- [recipe-find-free-time](google-workspace/recipes/recipe-find-free-time.md): Query Google Calendar free/busy status for multiple users to find a meeting slot.
- [recipe-find-large-files](google-workspace/recipes/recipe-find-large-files.md): Identify large Google Drive files consuming storage quota.
- [recipe-forward-labeled-emails](google-workspace/recipes/recipe-forward-labeled-emails.md): Find Gmail messages with a specific label and forward them to another address.
- [recipe-generate-report-from-sheet](google-workspace/recipes/recipe-generate-report-from-sheet.md): Read data from a Google Sheet and create a formatted Google Docs report.
- [recipe-label-and-archive-emails](google-workspace/recipes/recipe-label-and-archive-emails.md): Apply Gmail labels to matching messages and archive them to keep your inbox clean.
- [recipe-log-deal-update](google-workspace/recipes/recipe-log-deal-update.md): Append a deal status update to a Google Sheets sales tracking spreadsheet.
- [recipe-organize-drive-folder](google-workspace/recipes/recipe-organize-drive-folder.md): Create a Google Drive folder structure and move files into the right locations.
- [recipe-plan-weekly-schedule](google-workspace/recipes/recipe-plan-weekly-schedule.md): Review your Google Calendar week, identify gaps, and add events to fill them.
- [recipe-post-mortem-setup](google-workspace/recipes/recipe-post-mortem-setup.md): Create a Google Docs post-mortem, schedule a Google Calendar review, and notify via Chat.
- [recipe-reschedule-meeting](google-workspace/recipes/recipe-reschedule-meeting.md): Move a Google Calendar event to a new time and automatically notify all attendees.
- [recipe-review-meet-participants](google-workspace/recipes/recipe-review-meet-participants.md): Review who attended a Google Meet conference and for how long.
- [recipe-review-overdue-tasks](google-workspace/recipes/recipe-review-overdue-tasks.md): Find Google Tasks that are past due and need attention.
- [recipe-save-email-attachments](google-workspace/recipes/recipe-save-email-attachments.md): Find Gmail messages with attachments and save them to a Google Drive folder.
- [recipe-save-email-to-doc](google-workspace/recipes/recipe-save-email-to-doc.md): Save a Gmail message body into a Google Doc for archival or reference.
- [recipe-schedule-recurring-event](google-workspace/recipes/recipe-schedule-recurring-event.md): Create a recurring Google Calendar event with attendees.
- [recipe-search-and-export-emails](google-workspace/recipes/recipe-search-and-export-emails.md): Find Gmail messages matching a query and export them for review.
- [recipe-send-personalized-emails](google-workspace/recipes/recipe-send-personalized-emails.md): Read recipient data from Google Sheets and send personalized Gmail messages to each row.
- [recipe-send-team-announcement](google-workspace/recipes/recipe-send-team-announcement.md): Send a team announcement via both Gmail and a Google Chat space.
- [recipe-share-doc-and-notify](google-workspace/recipes/recipe-share-doc-and-notify.md): Share a Google Docs document with edit access and email collaborators the link.
- [recipe-share-event-materials](google-workspace/recipes/recipe-share-event-materials.md): Share Google Drive files with all attendees of a Google Calendar event.
- [recipe-share-folder-with-team](google-workspace/recipes/recipe-share-folder-with-team.md): Share a Google Drive folder and all its contents with a list of collaborators.
- [recipe-sync-contacts-to-sheet](google-workspace/recipes/recipe-sync-contacts-to-sheet.md): Export Google Contacts directory to a Google Sheets spreadsheet.
- [recipe-transfer-file-ownership](google-workspace/recipes/recipe-transfer-file-ownership.md): Transfer ownership of Google Drive files from one user to another.
- [recipe-triage-security-alerts](google-workspace/recipes/recipe-triage-security-alerts.md): List and review Google Workspace security alerts from Alert Center.
- [recipe-watch-drive-changes](google-workspace/recipes/recipe-watch-drive-changes.md): Subscribe to change notifications on a Google Drive file or folder.

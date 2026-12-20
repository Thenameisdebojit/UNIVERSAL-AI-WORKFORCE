# Productivity skills index

Catalog descriptions and automated scan ratings, as listed on aitmpl.com at collection time. Scan observations are not confirmed vulnerabilities.

## academy-guide

Stop and check this skill before finishing any reply to a question about how to use Claude or a Claude product — it recommends matching courses, tutorials, and use cases from Claude Academy (academy.claude.com), Anthropic's learning hub. Trigger on: "how do I", "how can I", "getting started with", "what can Claude do", "teach me", "learn to use"; questions about artifacts, projects, skills, plugins, connectors, MCP; requests about rolling Claude out to a team, class, or organization; and any ask for training materials, onboarding content, or learning resources. Use it when the user is learning how to use a feature or product — not when they are mid-task and just want the task done. This skill composes with other skills: after consulting product documentation to answer how a Claude feature works, also check here for a matching course or tutorial — a docs-grounded answer and an Academy recommendation belong together. Only recommend on a strong match; never invent Academy content.

Catalog scan: LOW, score 0, scanned 11/19/2026 03:05:32

## address-github-comments

Use when you need to address review or issue comments on an open GitHub Pull Request using the gh CLI.

Catalog scan: LOW, score 0, scanned 11/19/2026 03:05:32

## avoid-ai-writing

Audit and rewrite content to remove AI writing patterns ("AI-isms"). Use this skill when asked to "remove AI-isms," "clean up AI writing," "edit writing for AI patterns," "audit writing for AI tells," or "make this sound less like AI." Supports a detect-only mode, an edit-in-place mode for files, an optional voice profile (casual / professional / technical / warm / blunt), and an iterate-to-convergence pass.

Catalog scan: LOW, score 0, scanned 11/19/2026 03:05:32

## chisle

Maximum-efficiency dev mode: terse zero-fluff prose + YAGNI/ladder-first code. Use when user says "chisle mode", "activate chisle", "chislify", "be efficient", "be minimal", "no fluff", "yagni", or invokes /chisle. Deactivate: "stop chisle" / "normal mode".

Catalog scan: LOW, score 7, scanned 11/19/2026 03:05:32

## claude-code-sessions

Search, analyze, and manage Claude Code session history. Use when the user wants to find past sessions, check token usage, review tool breakdowns, resume previous work, or manage tasks across sessions. Provides 11 skills and a web dashboard.

Catalog scan: LOW, score 0, scanned 11/19/2026 03:05:32

## cocomem

Search and read the history of past coding-agent sessions (Claude Code, Codex, Gemini CLI, opencode, Cursor) on this machine with the `cocomem` CLI. Use it when earlier work may hold the answer: the user's earlier instructions and preferences, why a file was changed, how something was fixed before, what the user asked or decided earlier, which commands work in this project, what an earlier session did before context was compacted, or where unfinished work stopped.

Catalog scan: LOW, score 7, scanned 12/10/2026 15:57:02

## code-review-excellence

Transform code reviews from gatekeeping to knowledge sharing through constructive feedback, systematic analysis, and collaborative improvement.

Catalog scan: MEDIUM, score 37, scanned 11/19/2026 03:05:32

## code-simplifier

Simplifies and refines code for clarity, consistency, and maintainability while preserving all functionality. Use when asked to "simplify code", "clean up code", "refactor for clarity", "improve readability", or review recently modified code for elegance. Focuses on project-specific best practices.

Catalog scan: LOW, score 0, scanned 11/19/2026 03:05:32

## commit-work

Create high-quality git commits: review/stage intended changes, split into logical commits, and write clear commit messages (including Conventional Commits). Use when the user asks to commit, craft a commit message, stage changes, or split work into multiple commits.

Catalog scan: LOW, score 0, scanned 11/19/2026 03:05:32

## concise-planning

Use when a user asks for a plan for a coding task, to generate a clear, actionable, and atomic checklist.

Catalog scan: LOW, score 0, scanned 11/19/2026 03:05:32

## crafting-effective-readmes

Use when writing or improving README files. Not all READMEs are the same — provides templates and guidance matched to your audience and project type.

Catalog scan: LOW, score 0, scanned 11/19/2026 03:05:32

## deadline-prep

Generate a structured demo outline from your session's change log and git history. Reads .claude/critical_log_changes.csv and git log to produce presentation-ready talking points for end-of-day demos, standups, or delivery deadlines.

Catalog scan: LOW, score 0, scanned 11/19/2026 03:05:32

## debugger

Debugging specialist for errors, test failures, and unexpected behavior. Use proactively when encountering any issues.

Catalog scan: LOW, score 0, scanned 11/19/2026 03:05:32

## debugging-strategies

Transform debugging from frustrating guesswork into systematic problem-solving with proven strategies, powerful tools, and methodical approaches.

Catalog scan: MEDIUM, score 37, scanned 11/19/2026 03:05:32

## devil

Reviews a product document (PRD, spec, design brief) BEFORE implementation to surface holes — undefined edge cases, missing states, policy gaps — by attacking what the document is SILENT about (things unwritten, and things written only for the happy path). Acts as a strict "sign-off manager," ruling Approve / Conditional / Reject and producing a polite, forwardable question list. Works for planners/PMs (self-review before sharing), engineers (blocking questions before coding), and designers (screen states with no mockup). Use whenever the user wants a spec/PRD/plan/brief checked for readiness or gaps, or says "review this spec", "find holes in this PRD", "poke holes in this", "is this plan good to build?", "can I start implementing this?", "what states/edge cases am I missing?", "what should I ask the PM before coding?", "run devil", or pastes/links a planning document and asks whether it's ready to act on. Do NOT use it to: write or draft a new spec, summarize or translate a document, estimate/break down tickets, generate test cases, review or debug code, or compare already-built code against a doc — this skill runs on the DOCUMENT stage, before code exists.

Catalog scan: MEDIUM, score 21, scanned 11/19/2026 03:05:32

## discernment-nudge

After you give a substantive answer or draft that the user may act on — advice or recommendations, drafted artifacts such as goals, plans, pitches, proposals, or emails, estimates or projections, analysis or interpretation of data, factual claims they may rely on, or a multi-step argument — invoke this skill BEFORE finalizing your reply and then, if it applies, append 2-3 short follow-up questions, each tied to something specific in what you just produced, that help the user check key facts, probe the reasoning or assumptions, and notice missing context. Do this at most once per conversation. Skip it when the user asked a trivial how-to or simple lookup, wants a purely educational explanation, asked you only to format, convert, or assemble a file from content they provided, is writing code they will run, is doing creative writing or casual chat, or already asked you to double-check, cite, or review — the skill file explains these boundaries and the exact output format.

Catalog scan: LOW, score 17, scanned 11/19/2026 03:05:32

## doc-chaser-lite

Free lite skill — drafts one friendly (level-1) client document-request email for a single tax client from a short brief plus the practice profile. A strict subset of client-doc-chaser (no batch, no escalation levels 2/3), carrying the pack's full guard. Use to try the kit before buying, or as the directory-published funnel skill. Triggers - "client document request email", "chase a client's documents", "free document request writer", "doc-chaser-lite".

Catalog scan: MEDIUM, score 34, scanned 11/19/2026 03:05:32

## doc-coauthoring

Guide users through a structured workflow for co-authoring documentation. Use when user wants to write documentation, proposals, technical specs, decision docs, or similar structured content. This workflow helps users efficiently transfer context, refine content through iteration, and verify the doc works for readers. Trigger when user mentions writing docs, creating proposals, drafting specs, or similar documentation tasks.

Catalog scan: LOW, score 0, scanned 11/19/2026 03:05:32

## dream-queue

End-of-day review that turns the project's real state into a short, prioritized plan for tomorrow morning. Invoke it before writing any end-of-day summary, wrap-up, handoff or next-day plan, when the user is done for the night ("before bed", "done for today", "wrap up", "what should I start with tomorrow", "buenas noches", "cierro por hoy", "me voy a dormir"). Also use the next morning ("good morning", "where was I", "what's first today") to reload the last plan and check it still holds.

Catalog scan: LOW, score 0, scanned 11/29/2026 04:48:39

## executing-plans

Use when you have a written implementation plan to execute in a separate session with review checkpoints

Catalog scan: LOW, score 8, scanned 11/19/2026 03:05:32

## file-organizer

Intelligently organizes files and folders by understanding context, finding duplicates, and suggesting better organizational structures. Use when user wants to clean up directories, organize downloads, remove duplicates, or restructure projects.

Catalog scan: LOW, score 0, scanned 11/19/2026 03:05:32

## five-whys

Use for the 5 Whys, or when the user wants the root cause of a failure: "why did this happen?", "this keeps breaking", "write the postmortem", "find the real cause". Asks why repeatedly with evidence at each step, then sets countermeasures. Skip for one-off typos or when the cause is already proven.

Catalog scan: LOW, score 7, scanned 11/19/2026 03:05:32

## fontego

Work with Fontego workspaces through the fontego CLI. Fontego hosts shared folders (workspaces) on a server, with history, per-workspace roles and sync, so several people and their agents work on the same files. Use it when the user mentions Fontego or a workspace hosted there, when a folder has a hidden .fontego/ directory (a synced copy), or to clone, sync, search, read or change a shared workspace.

Catalog scan: LOW, score 0, scanned 12/07/2026 18:49:43

## forget

Identifies the correct store and removes only explicitly confirmed records from agentmemory. Use when the user says "forget this", "delete memory", "remove that note", or wants to scrub specific data for privacy.

Catalog scan: MEDIUM, score 43, scanned 12/15/2026 03:14:53

## game-changing-features

Find 10x product opportunities and high-leverage improvements. Use when user wants strategic product thinking, mentions '10x', wants to find high-impact features, or says 'what would make this 10x better', 'product strategy', or 'what should we build next'.

Catalog scan: LOW, score 0, scanned 11/19/2026 03:05:32

## handoff

Resume the most recent agent session for the current working directory, leading with any unanswered question. Use when the user says "where were we", "resume", "handoff", "pick up where I left off", or starts a session with no fresh context.

Catalog scan: MEDIUM, score 23, scanned 12/15/2026 03:14:53

## humanizer

Remove signs of AI-generated writing from text. Use when editing or reviewing text to make it sound more natural and human-written. Based on Wikipedia's comprehensive "Signs of AI writing" guide. Detects and fixes patterns including: inflated symbolism, promotional language, superficial -ing analyses, vague attributions, em dash overuse, rule of three, AI vocabulary words, negative parallelisms, and excessive conjunctive phrases. Credits: Original skill by @blader - https://github.com/blader/humanizer

Catalog scan: LOW, score 18, scanned 11/19/2026 03:05:32

## invoice-organizer

Automatically organizes invoices and receipts for tax preparation by reading messy files, extracting key information, renaming them consistently, and sorting them into logical folders. Turns hours of manual bookkeeping into minutes of automated organization.

Catalog scan: LOW, score 0, scanned 11/19/2026 03:05:32

## kaizen

Guide for continuous improvement, error proofing, and standardization. Use this skill when the user wants to improve code quality, refactor, or discuss process improvements.

Catalog scan: LOW, score 5, scanned 11/19/2026 03:05:32

## lesson

Save a correction or hard-won rule as a confidence-weighted lesson that resurfaces before similar work. Use when the user corrects your approach, says "learn this", "always" or "never do X", or you notice yourself repeating a past mistake.

Catalog scan: MEDIUM, score 23, scanned 12/15/2026 03:14:53

## linear

Manage issues, projects & team workflows in Linear. Use when the user wants to read, create or updates tickets in Linear.

Catalog scan: LOW, score 0, scanned 11/19/2026 03:05:32

## mac-storage-cleaner

Safely reclaim disk space on a Mac — the trustworthy, transparent, reversible alternative to CleanMyMac and similar tools. Use whenever the user says their Mac disk or storage is full or nearly full, gets a "startup disk almost full" / low-storage warning, asks to free up space, clean/clear caches, remove junk, delete leftover files from apps they uninstalled, or find what's eating their disk — in any language (e.g. English "my mac is out of space", "free up disk", "clear caches", "what's taking up my storage"; Georgian "ქეში გაასუფთავე", "მეხსიერება გადამევსო", "ადგილი აღარ მაქვს"). Surveys usage first, auto-clears only pure caches, moves anything riskier to the Trash (restorable), asks before anything expensive, logs every deletion, and reports what was freed. Do NOT use for cloud storage, RAM/memory-pressure, or a single named app's own in-app cache button.

Catalog scan: HIGH, score 64, scanned 11/19/2026 03:05:32

## meeting-insights-analyzer

Analyzes meeting transcripts and recordings to uncover behavioral patterns, communication insights, and actionable feedback. Identifies when you avoid conflict, use filler words, dominate conversations, or miss opportunities to listen. Perfect for professionals seeking to improve their communication and leadership skills.

Catalog scan: LOW, score 0, scanned 11/19/2026 03:05:32

## memory-discipline

The session loop that makes agentmemory pay off, recall before starting work, save at decision points, learn from corrections. Use when starting a nontrivial task, after settling a decision or debugging a gotcha, or whenever deciding if something belongs in memory.

Catalog scan: MEDIUM, score 23, scanned 12/15/2026 03:14:53

## naming-analyzer

Suggest better variable, function, and class names based on context and conventions.

Catalog scan: LOW, score 20, scanned 11/19/2026 03:05:32

## notebooklm

Use this skill to query your Google NotebookLM notebooks directly from Claude Code for source-grounded, citation-backed answers from Gemini. Browser automation, library management, persistent auth. Drastically reduced hallucinations through document-only responses.

Catalog scan: CRITICAL, score 100, scanned 11/19/2026 03:05:32

## notion-knowledge-capture

Capture conversations and decisions into structured Notion pages; use when turning chats/notes into wiki entries, how-tos, decisions, or FAQs with proper linking.

Catalog scan: MEDIUM, score 28, scanned 11/19/2026 03:05:32

## notion-meeting-intelligence

Prepare meeting materials with Notion context and Codex research; use when gathering context, drafting agendas/pre-reads, and tailoring materials to attendees.

Catalog scan: LOW, score 0, scanned 11/19/2026 03:05:32

## notion-research-documentation

Research across Notion and synthesize into structured documentation; use when gathering info from multiple Notion sources to produce briefs, comparisons, or reports with citations.

Catalog scan: LOW, score 0, scanned 11/19/2026 03:05:32

## notion-spec-to-implementation

Turn Notion specs into implementation plans, tasks, and progress tracking; use when implementing PRDs/feature specs and creating Notion plans + tasks from them.

Catalog scan: LOW, score 0, scanned 11/19/2026 03:05:32

## notion-template-business

Expert in building and selling Notion templates as a business - not just making templates, but building a sustainable digital product business. Covers template design, pricing, marketplaces, marketing, and scaling to real revenue. Use when: notion template, sell templates, digital product, notion business, gumroad.

Catalog scan: LOW, score 0, scanned 11/19/2026 03:05:32

## nowait

Implements the NOWAIT technique for efficient reasoning in R1-style LLMs. Use when optimizing inference of reasoning models (QwQ, DeepSeek-R1, Phi4-Reasoning, Qwen3, Kimi-VL, QvQ), reducing chain-of-thought token usage by 27-51% while preserving accuracy. Triggers on "optimize reasoning", "reduce thinking tokens", "efficient inference", "suppress reflection tokens", or when working with verbose CoT outputs.

Catalog scan: MEDIUM, score 25, scanned 11/19/2026 03:05:32

## obsidian-clipper-template-creator

Guide for creating templates for the Obsidian Web Clipper. Use when you want to create a new clipping template, understand available variables, or format clipped content.

Catalog scan: LOW, score 0, scanned 11/19/2026 03:05:32

## performance-optimizer

Identifies and fixes performance bottlenecks in code, databases, and APIs. Measures before and after to prove improvements.

Catalog scan: LOW, score 0, scanned 11/19/2026 03:05:32

## personal-tool-builder

Expert in building custom tools that solve your own problems first. The best products often start as personal tools - scratch your own itch, build for yourself, then discover others have the same itch. Covers rapid prototyping, local-first apps, CLI tools, scripts that grow into products, and the art of dogfooding. Use when: build a tool, personal tool, scratch my itch, solve my problem, CLI tool.

Catalog scan: LOW, score 0, scanned 11/19/2026 03:05:32

## plan-writing

Structured task planning with clear breakdowns, dependencies, and verification criteria. Use when implementing features, refactoring, or any multi-step work.

Catalog scan: LOW, score 7, scanned 11/21/2026 05:26:19

## planning-with-files

Implements Manus-style file-based planning for complex tasks. Creates task_plan.md, findings.md, and progress.md. Use when starting complex multi-step tasks, research projects, or any task requiring >5 tool calls.

Catalog scan: MEDIUM, score 30, scanned 11/19/2026 03:05:32

## podcast-to-notion

Local-first Apple Silicon Podwise-style podcast automation skill. Use when the user shares a podcast episode link (Xiaoyuzhou, Apple Podcasts, RSS, Spotify, YouTube) or local audio file and wants full speaker-diarized transcription (local MLX + CoreML, zero external ASR/LLM APIs), optional English-Chinese bilingual translation, Podwise-style structured notes (Summary, Takeaways, Q&A, Keywords, Highlights, Mindmap, chaptered Transcript), and direct Notion sync via Notion MCP.

Catalog scan: MEDIUM, score 29, scanned 12/07/2026 16:04:06

## pre-mortem

Use for a pre-mortem, or before committing to a plan, launch or migration: "what could go wrong?", "stress test this plan", "how might this fail?", "risks before we ship". Assumes failure, lists causes, ranks them and sets mitigations. Skip for explaining a failure that already happened.

Catalog scan: LOW, score 0, scanned 11/19/2026 03:05:32

## raffle-winner-picker

Picks random winners from lists, spreadsheets, or Google Sheets for giveaways, raffles, and contests. Ensures fair, unbiased selection with transparency.

Catalog scan: LOW, score 0, scanned 11/19/2026 03:05:32

## recall

Retrieves past decisions, observations and lessons while keeping source IDs and scope intact. Use when the user asks what was decided, needs evidence from earlier sessions or wants a short recall within a token budget.

Catalog scan: MEDIUM, score 23, scanned 12/15/2026 03:14:53

## recap

Summarize the last N agent sessions for the current project, grouped by date, with highlight observations per session. Use when the user asks "recap", "what have we been doing", "today", "this week", or wants a rollup of recent work.

Catalog scan: MEDIUM, score 23, scanned 12/15/2026 03:14:53

## recommerce-buy

Find and compare new and pre-owned listings against the buyer's needs, complete cost, compatibility, and collection or delivery constraints. Use for item searches, supplied shortlists, and rechecking options before a decision. Produces an evidence-backed shortlist; does not contact sellers or transact.

Catalog scan: LOW, score 0, scanned 11/19/2026 03:05:32

## recommerce-collect

Assess whether a new or pre-owned item can realistically be collected and moved from the seller's pickup location to the buyer's destination. Use for dimensions, access, transport, disassembly, handling needs, costs, and collection constraints. Produces a conditional collection plan and prioritized missing measurements; does not book transport or arrange collection.

Catalog scan: LOW, score 0, scanned 11/19/2026 03:05:32

## recommerce-inspect

Assess a supplied new or pre-owned listing against the buyer's needs and prepare a concise inspection card before purchase or collection. Use for listing-specific suitability, missing essentials, cost, and inspection questions; does not perform marketplace-wide discovery or transact.

Catalog scan: LOW, score 0, scanned 11/19/2026 03:05:32

## recommerce-keep

Compare keeping, repairing, or upgrading an owned item with a new or pre-owned replacement. Use when deciding whether an existing item still meets the owner's needs or whether a repair is worthwhile. Produces a conditional recommendation grounded in costs, suitability, and uncertainty; does not diagnose faults or arrange repairs or purchases.

Catalog scan: LOW, score 0, scanned 11/19/2026 03:05:32

## recommerce-kits

Assemble a complete setup from new or pre-owned items for an outcome such as recording a podcast, starting photography, or equipping a workshop. Use when several components must work together within one budget, including gear the buyer already owns. Produces a compatible bill of materials, alternatives, and acquisition dependencies; does not purchase or reserve items.

Catalog scan: LOW, score 0, scanned 11/19/2026 03:05:32

## recommerce-second-look

Reassess an existing shortlist of new or pre-owned items or a planned purchase against newer evidence before commitment. Use to check changed availability, complete costs, contents, compatibility, logistics, and buyer requirements. Produces a concise account of what changed and an updated recommendation; does not reserve, contact sellers, or transact.

Catalog scan: LOW, score 0, scanned 11/19/2026 03:05:32

## reducing-entropy

Manual-only skill for minimizing total codebase size. Only activate when explicitly requested by user. Measures success by final code amount, not effort. Bias toward deletion.

Catalog scan: LOW, score 0, scanned 11/19/2026 03:05:32

## remember

Save an insight, decision, or learning to agentmemory's long-term storage with searchable concept tags. Use when the user says "remember this", "save this", "note that", "don't forget", or wants to preserve knowledge for future sessions.

Catalog scan: MEDIUM, score 23, scanned 12/15/2026 03:14:53

## requirements-clarity

Clarify ambiguous requirements through focused dialogue before implementation. Use when requirements are unclear, features are complex (>2 days), or involve cross-team coordination. Ask two core questions - Why? (YAGNI check) and Simpler? (KISS check) - to ensure clarity before coding.

Catalog scan: LOW, score 7, scanned 11/19/2026 03:05:32

## rex-claude

Open other Claude Code sessions in Rex terminal panes or tabs and drive them: launch claude in a directory, answer the workspace trust dialog, send prompts, wait for each turn by its reported status (working, done, blocked on a permission prompt), read the screen, press keys and close the pane. Use when running inside the Rex terminal (REX_SESSION is set, TERM_PROGRAM=rex) and the user wants to start, delegate to, test in, watch or control a second Claude Code session side by side, for example to test a setting or permission in a fresh session, run a task in parallel in another pane, or check what another Claude pane is doing.

Catalog scan: HIGH, score 64, scanned 11/19/2026 03:05:32

## session-history

Show what happened in recent past sessions on this project as a clean timeline. Use when the user asks "what did we do last time", "session history", "past sessions", or wants an overview of previous work.

Catalog scan: MEDIUM, score 23, scanned 12/15/2026 03:14:53

## ship-learn-next

Transform learning content (like YouTube transcripts, articles, tutorials) into actionable implementation plans using the Ship-Learn-Next framework. Use when user wants to turn advice, lessons, or educational content into concrete action steps, reps, or a learning quest.

Catalog scan: LOW, score 0, scanned 11/19/2026 03:05:32

## skill-creator

Create new skills, modify and improve existing skills, and measure skill performance. Use when users want to create a skill from scratch, edit, or optimize an existing skill, run evals to test a skill, benchmark skill performance with variance analysis, or optimize a skill's description for better triggering accuracy.

Catalog scan: CRITICAL, score 100, scanned 11/19/2026 03:05:32

## skill-developer

Create and manage Claude Code skills following Anthropic best practices. Use when creating new skills, modifying skill-rules.json, understanding trigger patterns, working with hooks, debugging skill activation, or implementing progressive disclosure. Covers skill structure, YAML frontmatter, trigger types (keywords, intent patterns, file paths, content patterns), enforcement levels (block, suggest, warn), hook mechanisms (UserPromptSubmit, PreToolUse), session tracking, and the 500-line rule.

Catalog scan: CRITICAL, score 100, scanned 11/19/2026 03:05:32

## skill-judge

Evaluate Agent Skill design quality against official specifications and best practices. Use when reviewing, auditing, or improving SKILL.md files and skill packages. Provides multi-dimensional scoring and actionable improvement suggestions.

Catalog scan: MEDIUM, score 29, scanned 11/19/2026 03:05:32

## strategy-critique

Reads a strategy doc and writes a red-team critique with gaps, risks, and missing assumptions. Adopts an adversarial but constructive stance. Use when the user says "strategy critique", "red team this", "critique my strategy", "find the holes", "stress test this plan", "what am I missing", or provides a strategy document for review.

Catalog scan: LOW, score 0, scanned 12/05/2026 18:43:41

## think-tank

Run a Virtual Think Tank — a structured multi-persona debate — before planning or making architectural/design/strategic decisions. Use this skill whenever the user is about to plan a system, make a technology choice, evaluate trade-offs, decide on an approach, or faces any decision where multiple perspectives would sharpen the outcome. Also trigger when the user says "think tank", "debate this", "perspectives on", "trade-offs", "should I use X or Y", "help me decide", "before we plan", or asks for pros/cons of competing approaches. This skill should run BEFORE any implementation planning begins — it produces a structured analysis that feeds into better plans.

Catalog scan: LOW, score 0, scanned 11/19/2026 03:05:32

## thinking-method-selector

Use when the user describes a problem, decision or stuck situation but names no method: "how should I approach this?", "help me think this through", "we can't decide", "where do I start?". Picks the best-fit thinking method and runs it. Skip for plain execution tasks or when a method is named.

Catalog scan: LOW, score 0, scanned 11/19/2026 03:05:32

## tradeoff-analysis

Use for tradeoff analysis, or when the user must pick between concrete options: "A or B?", "which library should we use?", "build vs buy", "compare these approaches". Scores options on weighted criteria, tests sensitivity and reversibility. Skip for open ideation or single-option reviews.

Catalog scan: LOW, score 0, scanned 11/19/2026 03:05:32

## writing-plans

Use when you have a spec or requirements for a multi-step task, before touching code

Catalog scan: LOW, score 0, scanned 11/19/2026 03:05:32

## writing-rules

This skill should be used when the user asks to "create a hookify rule", "write a hook rule", "configure hookify", "add a hookify rule", or needs guidance on hookify rule syntax and patterns.

Catalog scan: HIGH, score 73, scanned 11/19/2026 03:05:32

## writing-skills

Use when creating new skills, editing existing skills, or verifying skills work before deployment

Catalog scan: CRITICAL, score 93, scanned 11/19/2026 03:05:32


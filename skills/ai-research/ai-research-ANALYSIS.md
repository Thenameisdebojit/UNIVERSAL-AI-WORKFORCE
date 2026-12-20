# AI research skills: analysis

## Scope and provenance

This report covers all 132 ai-research skills in the AI Templates catalog. The category folders are copied from commit `1a5e039970db62f018b841bc62cfc0e377ac02a9`, with all 1,542 source files retained byte-for-byte. Each folder contains a SKILL.md; two folders contain separate license files. The skills are guidance and reference materials, not a guarantee that their dependencies are installed.

Source: https://github.com/davila7/claude-code-templates/tree/1a5e039970db62f018b841bc62cfc0e377ac02a9/cli-tool/components/skills/ai-research
Catalog: https://www.aitmpl.com/api/v1/catalog/skills.json

## How to use the collection

- Agents, orchestration, memory and tools: agent-*, autonomous-*, multi-agent and related skills.
- Model development: data processing, distributed training, fine-tuning, post-training, architectures, tokenization and emerging techniques.
- Serving and optimization: inference-serving and quantization/optimization skills.
- Application development: prompt engineering, RAG, vector stores, evaluation, observability and safety.
- Research communication: ml-paper-writing and deep-research.
- Each overview below preserves the catalog description as an identifying summary; topic headings are selected from the actual skill document. Some catalog descriptions are abbreviated by the site. Consult the original SKILL.md and supporting files for complete instructions.

## Safety and dependencies

Many skills describe commands or third-party services that require separate installation, credentials, computing resources, or paid APIs. Review scripts and permissions before use. In particular, the catalog describes `loki-mode` as requiring a dangerous permission-bypass flag and autonomous operations. Do not enable that mode without understanding and approving its access and side effects. This package has not run or installed any of the included scripts.

## License notes

The source repository MIT license is included separately. The original category contains `loki-mode/LICENSE` and `openai-docs/LICENSE.txt` within those folders. Some frontmatter declares other terms: 17 skills identify vibeship-spawner-skills as Apache 2.0, gemini-api-agent-platform identifies google/skills as Apache 2.0, and many identify MIT. A metadata label alone is not a complete license or attribution. Preserve included notices and check original upstream terms before redistribution or reuse.

## Individual skill overviews

### agent-evaluation

**Focus:** Testing and benchmarking LLM agents including behavioral testing, capability assessment, reliability metrics, and production monitoring—where even top agents achieve less than 50% on real-world benchmarks Use when: agent testing, agent evaluation, benchmark agents, agent reliability, test agent.

- Source files: 1 including SKILL.md.
- Topics in the skill: Capabilities; Requirements; Patterns; Anti-Patterns; ⚠️ Sharp Edges
- Attribution/license metadata: source: vibeship-spawner-skills (Apache 2.0).
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/agent-evaluation

### agent-manager-skill

**Focus:** Manage multiple local CLI agents via tmux sessions (start/stop/monitor/assign) with cron-friendly scheduling.

- Source files: 1 including SKILL.md.
- Topics in the skill: When to use; Prerequisites; Common commands; Notes
- Attribution/license metadata: not stated in frontmatter.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/agent-manager-skill

### agent-memory-mcp

**Focus:** A hybrid memory system that provides persistent, searchable knowledge management for AI agents (Architecture, Patterns, Decisions).

- Source files: 1 including SKILL.md.
- Topics in the skill: Prerequisites; Setup; Capabilities (MCP Tools); Dashboard
- Attribution/license metadata: author: Amit Rathiesh.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/agent-memory-mcp

### agent-memory-systems

**Focus:** Memory is the cornerstone of intelligent agents. Without it, every interaction starts from zero. This skill covers the architecture of agent memory: short-term (context window), long-term (vector stores), and the cognitive architectures that organize them. Key insight: Memory isn't just storage - it's retrieval. A million stored facts mean nothing if you can't find the right one. Chunking, embedding, and retrieval strategies determine whether your agent remembers or forgets. The field is fragm

- Source files: 1 including SKILL.md.
- Topics in the skill: Capabilities; Patterns; Anti-Patterns; ⚠️ Sharp Edges
- Attribution/license metadata: source: vibeship-spawner-skills (Apache 2.0).
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/agent-memory-systems

### agent-tool-builder

**Focus:** Tools are how AI agents interact with the world. A well-designed tool is the difference between an agent that works and one that hallucinates, fails silently, or costs 10x more tokens than necessary. This skill covers tool design from schema to error handling. JSON Schema best practices, description writing that actually helps the LLM, validation, and the emerging MCP standard that's becoming the lingua franca for AI tools. Key insight: Tool descriptions are more important than tool implementa

- Source files: 1 including SKILL.md.
- Topics in the skill: Capabilities; Patterns; Anti-Patterns
- Attribution/license metadata: source: vibeship-spawner-skills (Apache 2.0).
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/agent-tool-builder

### agents-autogpt

**Focus:** Autonomous AI agent platform for building and deploying continuous agents. Use when creating visual workflow agents, deploying persistent autonomous agents, or building complex multi-step AI automation systems.

- Source files: 3 including SKILL.md.
- Topics in the skill: When to use AutoGPT; Quick start; Architecture overview; Core concepts; Building agents; Agent execution
- Attribution/license metadata: author: Orchestra Research; license: MIT.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/agents-autogpt

### agents-crewai

**Focus:** Multi-agent orchestration framework for autonomous AI collaboration. Use when building teams of specialized agents working together on complex tasks, when you need role-based agent collaboration with memory, or for production workflows requiring sequential/hierarchical execution. Built without LangChain dependencies for lean, fast execution.

- Source files: 4 including SKILL.md.
- Topics in the skill: When to use CrewAI; Quick start; Core concepts; Process types; Using tools; YAML configuration (recommended)
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/agents-crewai

### agents-langchain

**Focus:** Framework for building LLM-powered applications with agents, chains, and RAG. Supports multiple providers (OpenAI, Anthropic, Google), 500+ integrations, ReAct agents, tool calling, memory management, and vector store retrieval. Use for building chatbots, question-answering systems, autonomous agents, or RAG applications. Best for rapid prototyping and production deployments.

- Source files: 4 including SKILL.md.
- Topics in the skill: When to use LangChain; Quick start; Core concepts; RAG (Retrieval-Augmented Generation); Advanced agent patterns; Common patterns
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/agents-langchain

### agents-llamaindex

**Focus:** Data framework for building LLM applications with RAG. Specializes in document ingestion (300+ connectors), indexing, and querying. Features vector indices, query engines, agents, and multi-modal support. Use for document Q&A, chatbots, knowledge retrieval, or building RAG pipelines. Best for data-centric LLM applications.

- Source files: 4 including SKILL.md.
- Topics in the skill: When to use LlamaIndex; Quick start; Core concepts; Agents with tools; Advanced RAG patterns; Data ingestion patterns
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/agents-llamaindex

### ai-agents-architect

**Focus:** Expert in designing and building autonomous AI agents. Masters tool use, memory systems, planning strategies, and multi-agent orchestration. Use when: build agent, AI agent, autonomous agent, tool use, function calling.

- Source files: 1 including SKILL.md.
- Topics in the skill: Capabilities; Requirements; Patterns; Anti-Patterns; ⚠️ Sharp Edges
- Attribution/license metadata: source: vibeship-spawner-skills (Apache 2.0).
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/ai-agents-architect

### ai-release-hunter

**Focus:** Daily digest of AI releases from Anthropic, Meta, Vercel Labs, OpenAI and Google GitHub repos, the Claude Cowork changelog, the claude.dev blog and Hacker News, deduplicated against a local state file and sent by email. Use when the user asks for a daily AI news digest, to scan AI labs for new releases, or to set up a scheduled release-hunter job.

- Source files: 1 including SKILL.md.
- Topics in the skill: Configuration; Watched sources; What to look for in each repo; Deduplication; Email format; Sending
- Attribution/license metadata: license: MIT; author: Daniel Avila.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/ai-release-hunter

### autonomous-agent-patterns

**Focus:** Design patterns for building autonomous coding agents. Covers tool integration, permission systems, browser automation, and human-in-the-loop workflows. Use when building AI agents, designing tool APIs, implementing permission systems, or creating autonomous coding assistants.

- Source files: 1 including SKILL.md.
- Topics in the skill: When to Use This Skill; 1. Core Agent Architecture; 2. Tool Design Patterns; 3. Permission & Safety Patterns; 4. Browser Automation; 5. Context Management
- Attribution/license metadata: not stated in frontmatter.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/autonomous-agent-patterns

### autonomous-agents

**Focus:** Autonomous agents are AI systems that can independently decompose goals, plan actions, execute tools, and self-correct without constant human guidance. The challenge isn't making them capable - it's making them reliable. Every extra decision multiplies failure probability. This skill covers agent loops (ReAct, Plan-Execute), goal decomposition, reflection patterns, and production reliability. Key insight: compounding error rates kill autonomous agents. A 95% success rate per step drops to 60% b

- Source files: 1 including SKILL.md.
- Topics in the skill: Capabilities; Patterns; Anti-Patterns; ⚠️ Sharp Edges
- Attribution/license metadata: source: vibeship-spawner-skills (Apache 2.0).
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/autonomous-agents

### behavioral-modes

**Focus:** AI operational modes (brainstorm, implement, debug, review, teach, ship, orchestrate). Use to adapt behavior based on task type.

- Source files: 1 including SKILL.md.
- Topics in the skill: Purpose; Available Modes; Mode Detection; Multi-Agent Collaboration Patterns (2025); Combining Modes; Manual Mode Switching
- Attribution/license metadata: not stated in frontmatter.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/behavioral-modes

### claude-code-guide

**Focus:** Master guide for using Claude Code effectively. Includes configuration templates, prompting strategies "Thinking" keywords, debugging techniques, and best practices for interacting with the agent.

- Source files: 1 including SKILL.md.
- Topics in the skill: Purpose; Configuration (`CLAUDE.md`); Advanced Features; Best Practices; Reference
- Attribution/license metadata: not stated in frontmatter.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/claude-code-guide

### computer-use-agents

**Focus:** Build AI agents that interact with computers like humans do - viewing screens, moving cursors, clicking buttons, and typing text. Covers Anthropic's Computer Use, OpenAI's Operator/CUA, and open-source alternatives. Critical focus on sandboxing, security, and handling the unique challenges of vision-based control. Use when: computer use, desktop automation agent, screen control AI, vision-based agent, GUI automation.

- Source files: 1 including SKILL.md.
- Topics in the skill: Patterns; ⚠️ Sharp Edges
- Attribution/license metadata: source: vibeship-spawner-skills (Apache 2.0).
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/computer-use-agents

### context-window-management

**Focus:** Strategies for managing LLM context windows including summarization, trimming, routing, and avoiding context rot Use when: context window, token limit, context management, context engineering, long context.

- Source files: 1 including SKILL.md.
- Topics in the skill: Capabilities; Patterns; Anti-Patterns
- Attribution/license metadata: source: vibeship-spawner-skills (Apache 2.0).
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/context-window-management

### context7-auto-research

**Focus:** Automatically fetch latest library/framework documentation for Claude Code via Context7 API

- Source files: 1 including SKILL.md.
- Topics in the skill: When to Use; Installation; Step-by-Step Guide; Examples; Best Practices; Troubleshooting
- Attribution/license metadata: not stated in frontmatter.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/context7-auto-research

### conversation-memory

**Focus:** Persistent memory systems for LLM conversations including short-term, long-term, and entity-based memory Use when: conversation memory, remember, memory persistence, long-term memory, chat history.

- Source files: 1 including SKILL.md.
- Topics in the skill: Capabilities; Patterns; Anti-Patterns; ⚠️ Sharp Edges
- Attribution/license metadata: source: vibeship-spawner-skills (Apache 2.0).
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/conversation-memory

### crewai

**Focus:** Expert in CrewAI - the leading role-based multi-agent framework used by 60% of Fortune 500 companies. Covers agent design with roles and goals, task definition, crew orchestration, process types (sequential, hierarchical, parallel), memory systems, and flows for complex workflows. Essential for building collaborative AI agent teams. Use when: crewai, multi-agent team, agent roles, crew of agents, role-based agents.

- Source files: 1 including SKILL.md.
- Topics in the skill: Capabilities; Requirements; Patterns; Anti-Patterns; Limitations
- Attribution/license metadata: source: vibeship-spawner-skills (Apache 2.0).
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/crewai

### data-engineer

**Focus:** Build scalable data pipelines, modern data warehouses, and real-time streaming architectures. Implements Apache Spark, dbt, Airflow, and cloud-native data platforms.

- Source files: 1 including SKILL.md.
- Topics in the skill: Use this skill when; Do not use this skill when; Instructions; Safety; Purpose; Capabilities
- Attribution/license metadata: source: community.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/data-engineer

### data-processing-nemo-curator

**Focus:** GPU-accelerated data curation for LLM training. Supports text/image/video/audio. Features fuzzy deduplication (16× faster), quality filtering (30+ heuristics), semantic deduplication, PII redaction, NSFW detection. Scales across GPUs with RAPIDS. Use for preparing high-quality training datasets, cleaning web data, or deduplicating large corpora.

- Source files: 3 including SKILL.md.
- Topics in the skill: When to use NeMo Curator; Quick start; Data curation pipeline; GPU acceleration; Multi-modal curation; Common patterns
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/data-processing-nemo-curator

### data-processing-ray-data

**Focus:** Scalable data processing for ML workloads. Streaming execution across CPU/GPU, supports Parquet/CSV/JSON/images. Integrates with Ray Train, PyTorch, TensorFlow. Scales from single machine to 100s of nodes. Use for batch inference, data preprocessing, multi-modal data loading, or distributed ETL pipelines.

- Source files: 3 including SKILL.md.
- Topics in the skill: When to use Ray Data; Quick start; Reading data; Transformations; GPU-accelerated transforms; Writing data
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/data-processing-ray-data

### data-scientist

**Focus:** Expert data scientist for advanced analytics, machine learning, and statistical modeling. Handles complex data analysis, predictive modeling, and business intelligence.

- Source files: 1 including SKILL.md.
- Topics in the skill: Use this skill when; Do not use this skill when; Instructions; Purpose; Capabilities; Behavioral Traits
- Attribution/license metadata: source: community.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/data-scientist

### datadog-cli

**Focus:** Datadog CLI for searching logs, querying metrics, tracing requests, and managing dashboards. Use this when debugging production issues or working with Datadog observability.

- Source files: 7 including SKILL.md.
- Topics in the skill: Required Reading; Setup; Commands Overview; Quick Examples; Global Flags; Time Formats
- Attribution/license metadata: not stated in frontmatter.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/datadog-cli

### deep-research

**Focus:** Run autonomous research tasks that plan, search, read, and synthesize information into comprehensive reports.

- Source files: 1 including SKILL.md.
- Topics in the skill: When to Use This Skill; Requirements; Setup; Usage; Output Formats; Cost & Time
- Attribution/license metadata: source: "https://github.com/sanjay3290/ai-skills/tree/main/skills/deep-research".
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/deep-research

### deep-research-notebooklm

**Focus:** Deep research skill powered by NotebookLM MCP. Conducts structured multi-source research (market analysis, competitive intel, trend analysis, prospect research) using Google NotebookLM as the research engine, then delivers formatted briefs and optional studio artifacts (slides, audio podcasts, videos, infographics, reports, mind maps).

- Source files: 2 including SKILL.md.
- Topics in the skill: Prerequisites; Research Workflow; Notes; Additional Resources
- Attribution/license metadata: not stated in frontmatter.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/deep-research-notebooklm

### dispatching-parallel-agents

**Focus:** Use when facing 2+ independent tasks that can be worked on without shared state or sequential dependencies

- Source files: 1 including SKILL.md.
- Topics in the skill: When to Use; The Pattern; Agent Prompt Structure; Common Mistakes; When NOT to Use; Real Example from Session
- Attribution/license metadata: not stated in frontmatter.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/dispatching-parallel-agents

### distributed-training-accelerate

**Focus:** Simplest distributed training API. 4 lines to add distributed support to any PyTorch script. Unified API for DeepSpeed/FSDP/Megatron/DDP. Automatic device placement, mixed precision (FP16/BF16/FP8). Interactive config, single launch command. HuggingFace ecosystem standard.

- Source files: 4 including SKILL.md.
- Topics in the skill: Quick start; Common workflows; When to use vs alternatives; Common issues; Advanced topics; Hardware requirements
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/distributed-training-accelerate

### distributed-training-deepspeed

**Focus:** Expert guidance for distributed training with DeepSpeed - ZeRO optimization stages, pipeline parallelism, FP16/BF16/FP8, 1-bit Adam, sparse attention

- Source files: 10 including SKILL.md.
- Topics in the skill: When to Use This Skill; Quick Reference; Reference Files; Working with This Skill; Notes; Updating
- Attribution/license metadata: author: Orchestra Research; license: MIT.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/distributed-training-deepspeed

### distributed-training-megatron-core

**Focus:** Trains large language models (2B-462B parameters) using NVIDIA Megatron-Core with advanced parallelism strategies. Use when training models >1B parameters, need maximum GPU efficiency (47% MFU on H100), or require tensor/pipeline/sequence/context/expert parallelism. Production-ready framework used for Nemotron, LLaMA, DeepSeek.

- Source files: 5 including SKILL.md.
- Topics in the skill: Quick start; Common workflows; When to use vs alternatives; Common issues; Advanced topics; Hardware requirements
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/distributed-training-megatron-core

### distributed-training-pytorch-fsdp

**Focus:** Expert guidance for Fully Sharded Data Parallel training with PyTorch FSDP - parameter sharding, mixed precision, CPU offloading, FSDP2

- Source files: 3 including SKILL.md.
- Topics in the skill: When to Use This Skill; Quick Reference; Reference Files; Working with This Skill; Notes; Updating
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/distributed-training-pytorch-fsdp

### distributed-training-pytorch-lightning

**Focus:** High-level PyTorch framework with Trainer class, automatic distributed training (DDP/FSDP/DeepSpeed), callbacks system, and minimal boilerplate. Scales from laptop to supercomputer with same code. Use when you want clean training loops with built-in best practices.

- Source files: 4 including SKILL.md.
- Topics in the skill: Quick start; Common workflows; When to use vs alternatives; Common issues; Advanced topics; Hardware requirements
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/distributed-training-pytorch-lightning

### distributed-training-ray-train

**Focus:** Distributed training orchestration across clusters. Scales PyTorch/TensorFlow/HuggingFace from laptop to 1000s of nodes. Built-in hyperparameter tuning with Ray Tune, fault tolerance, elastic scaling. Use when training massive models across multiple machines or running distributed hyperparameter sweeps.

- Source files: 2 including SKILL.md.
- Topics in the skill: Quick start; Common workflows; When to use vs alternatives; Common issues; Advanced topics; Hardware requirements
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/distributed-training-ray-train

### emerging-techniques-knowledge-distillation

**Focus:** Compress large language models using knowledge distillation from teacher to student models. Use when deploying smaller models with retained performance, transferring GPT-4 capabilities to open-source models, or reducing inference costs. Covers temperature scaling, soft targets, reverse KLD, logit distillation, and MiniLLM training strategies.

- Source files: 2 including SKILL.md.
- Topics in the skill: When to Use This Skill; Installation; Quick Start; Core Concepts; Training Strategies; Production Deployment
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/emerging-techniques-knowledge-distillation

### emerging-techniques-long-context

**Focus:** Extend context windows of transformer models using RoPE, YaRN, ALiBi, and position interpolation techniques. Use when processing long documents (32k-128k+ tokens), extending pre-trained models beyond original context limits, or implementing efficient positional encodings. Covers rotary embeddings, attention biases, interpolation methods, and extrapolation strategies for LLMs.

- Source files: 4 including SKILL.md.
- Topics in the skill: When to Use This Skill; Installation; Quick Start; Core Concepts; Method Comparison; Implementation Patterns
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/emerging-techniques-long-context

### emerging-techniques-model-merging

**Focus:** Merge multiple fine-tuned models using mergekit to combine capabilities without retraining. Use when creating specialized models by blending domain-specific expertise (math + coding + chat), improving performance beyond single models, or experimenting rapidly with model variants. Covers SLERP, TIES-Merging, DARE, Task Arithmetic, linear merging, and production deployment strategies.

- Source files: 4 including SKILL.md.
- Topics in the skill: When to Use This Skill; Installation; Quick Start; Core Concepts; Merge Methods Guide; Advanced Patterns
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/emerging-techniques-model-merging

### emerging-techniques-model-pruning

**Focus:** Reduce LLM size and accelerate inference using pruning techniques like Wanda and SparseGPT. Use when compressing models without retraining, achieving 50% sparsity with minimal accuracy loss, or enabling faster inference on hardware accelerators. Covers unstructured pruning, structured pruning, N:M sparsity, magnitude pruning, and one-shot methods.

- Source files: 2 including SKILL.md.
- Topics in the skill: When to Use This Skill; Installation; Quick Start; Core Concepts; Pruning Strategies; Production Deployment
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/emerging-techniques-model-pruning

### emerging-techniques-moe-training

**Focus:** Train Mixture of Experts (MoE) models using DeepSpeed or HuggingFace. Use when training large-scale models with limited compute (5× cost reduction vs dense models), implementing sparse architectures like Mixtral 8x7B or DeepSeek-V3, or scaling model capacity without proportional compute increase. Covers MoE architectures, routing mechanisms, load balancing, expert parallelism, and inference optimization.

- Source files: 4 including SKILL.md.
- Topics in the skill: When to Use This Skill; Installation; Quick Start; Core Concepts; Training Configuration; Advanced Patterns
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/emerging-techniques-moe-training

### emerging-techniques-speculative-decoding

**Focus:** Accelerate LLM inference using speculative decoding, Medusa multiple heads, and lookahead decoding techniques. Use when optimizing inference speed (1.5-3.6× speedup), reducing latency for real-time applications, or deploying models with limited compute. Covers draft models, tree-based attention, Jacobi iteration, parallel token generation, and production deployment strategies.

- Source files: 3 including SKILL.md.
- Topics in the skill: When to Use This Skill; Installation; Quick Start; Core Concepts; Method Comparison; Advanced Patterns
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/emerging-techniques-speculative-decoding

### evaluation-bigcode-evaluation-harness

**Focus:** Evaluates code generation models across HumanEval, MBPP, MultiPL-E, and 15+ benchmarks with pass@k metrics. Use when benchmarking code models, comparing coding abilities, testing multi-language support, or measuring code generation quality. Industry standard from BigCode Project used by HuggingFace leaderboards.

- Source files: 4 including SKILL.md.
- Topics in the skill: Quick Start; Common Workflows; When to Use vs Alternatives; Supported Benchmarks; Common Issues; Command Reference
- Attribution/license metadata: author: Orchestra Research; license: MIT.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/evaluation-bigcode-evaluation-harness

### evaluation-lm-evaluation-harness

**Focus:** Evaluates LLMs across 60+ academic benchmarks (MMLU, HumanEval, GSM8K, TruthfulQA, HellaSwag). Use when benchmarking model quality, comparing models, reporting academic results, or tracking training progress. Industry standard used by EleutherAI, HuggingFace, and major labs. Supports HuggingFace, vLLM, APIs.

- Source files: 5 including SKILL.md.
- Topics in the skill: Quick start; Common workflows; When to use vs alternatives; Common issues; Advanced topics; Hardware requirements
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/evaluation-lm-evaluation-harness

### evaluation-nemo-evaluator

**Focus:** Evaluates LLMs across 100+ benchmarks from 18+ harnesses (MMLU, HumanEval, GSM8K, safety, VLM) with multi-backend execution. Use when needing scalable evaluation on local Docker, Slurm HPC, or cloud platforms. NVIDIA's enterprise-grade platform with container-first architecture for reproducible benchmarking.

- Source files: 5 including SKILL.md.
- Topics in the skill: Quick Start; Common Workflows; When to Use vs Alternatives; Supported Harnesses and Tasks; Common Issues; CLI Reference
- Attribution/license metadata: author: Orchestra Research; license: MIT.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/evaluation-nemo-evaluator

### fine-tuning-axolotl

**Focus:** Expert guidance for fine-tuning LLMs with Axolotl - YAML configs, 100+ models, LoRA/QLoRA, DPO/KTO/ORPO/GRPO, multimodal support

- Source files: 5 including SKILL.md.
- Topics in the skill: When to Use This Skill; Quick Reference; Reference Files; Working with This Skill; Notes; Updating
- Attribution/license metadata: author: Orchestra Research; license: MIT.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/fine-tuning-axolotl

### fine-tuning-llama-factory

**Focus:** Expert guidance for fine-tuning LLMs with LLaMA-Factory - WebUI no-code, 100+ models, 2/3/4/5/6/8-bit QLoRA, multimodal support

- Source files: 6 including SKILL.md.
- Topics in the skill: When to Use This Skill; Quick Reference; Reference Files; Working with This Skill; Notes; Updating
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/fine-tuning-llama-factory

### fine-tuning-peft

**Focus:** Parameter-efficient fine-tuning for LLMs using LoRA, QLoRA, and 25+ methods. Use when fine-tuning large models (7B-70B) with limited GPU memory, when you need to train <1% of parameters with minimal accuracy loss, or for multi-adapter serving. HuggingFace's official library integrated with transformers ecosystem.

- Source files: 3 including SKILL.md.
- Topics in the skill: When to use PEFT; Quick start; LoRA parameter selection; Loading and merging adapters; PEFT methods comparison; Integration patterns
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/fine-tuning-peft

### fine-tuning-unsloth

**Focus:** Expert guidance for fast fine-tuning with Unsloth - 2-5x faster training, 50-80% less memory, LoRA/QLoRA optimization

- Source files: 5 including SKILL.md.
- Topics in the skill: When to Use This Skill; Quick Reference; Reference Files; Working with This Skill; Notes; Updating
- Attribution/license metadata: author: Orchestra Research; license: MIT.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/fine-tuning-unsloth

### gemini

**Focus:** Use when the user asks to run Gemini CLI for code review, plan review, or big context (>200k) processing. Ideal for comprehensive analysis requiring large context windows. Uses Gemini 3 Pro by default for state-of-the-art reasoning and coding.

- Source files: 2 including SKILL.md.
- Topics in the skill: When to Use Gemini; ⚠️ Critical: Background/Non-Interactive Mode Warning; Running a Task; Common Use Cases; Following Up; Error Handling
- Attribution/license metadata: not stated in frontmatter.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/gemini

### gemini-api-agent-platform

**Focus:** Guides the usage of the Gemini API on Agent Platform with the Google Gen AI SDK for enterprise AI applications. Covers SDK usage (Python, JS/TS, Go, Java, C#), capabilities like Live API, tools, multimedia generation, caching, and batch prediction.

- Source files: 10 including SKILL.md.
- Topics in the skill: Core Directives; SDKs; Authentication & Configuration; Models; Quick Start; API spec & Documentation (source of truth)
- Attribution/license metadata: source: google/skills (Apache 2.0).
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/gemini-api-agent-platform

### gepetto

**Focus:** Creates detailed, sectionized implementation plans through research, stakeholder interviews, and multi-LLM review. Use when planning features that need thorough pre-implementation analysis.

- Source files: 7 including SKILL.md.
- Topics in the skill: CRITICAL: First Actions; Logging Format; Workflow
- Attribution/license metadata: not stated in frontmatter.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/gepetto

### inference-serving-llama-cpp

**Focus:** Runs LLM inference on CPU, Apple Silicon, and consumer GPUs without NVIDIA hardware. Use for edge deployment, M1/M2/M3 Macs, AMD/Intel GPUs, or when CUDA is unavailable. Supports GGUF quantization (1.5-8 bit) for reduced memory and 4-10× speedup vs PyTorch on CPU.

- Source files: 4 including SKILL.md.
- Topics in the skill: When to use llama.cpp; Quick start; Quantization formats; Hardware acceleration; Common patterns; Performance benchmarks
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/inference-serving-llama-cpp

### inference-serving-sglang

**Focus:** Fast structured generation and serving for LLMs with RadixAttention prefix caching. Use for JSON/regex outputs, constrained decoding, agentic workflows with tool calls, or when you need 5× faster inference than vLLM with prefix sharing. Powers 300,000+ GPUs at xAI, AMD, NVIDIA, and LinkedIn.

- Source files: 4 including SKILL.md.
- Topics in the skill: When to use SGLang; Quick start; RadixAttention (Key Innovation); Structured generation patterns; Agent workflows with function calling; Performance benchmarks
- Attribution/license metadata: author: Orchestra Research; license: MIT.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/inference-serving-sglang

### inference-serving-tensorrt-llm

**Focus:** Optimizes LLM inference with NVIDIA TensorRT for maximum throughput and lowest latency. Use for production deployment on NVIDIA GPUs (A100/H100), when you need 10-100x faster inference than PyTorch, or for serving models with quantization (FP8/INT4), in-flight batching, and multi-GPU scaling.

- Source files: 4 including SKILL.md.
- Topics in the skill: When to use TensorRT-LLM; Quick start; Key features; Common patterns; Performance benchmarks; Supported models
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/inference-serving-tensorrt-llm

### inference-serving-vllm

**Focus:** Serves LLMs with high throughput using vLLM's PagedAttention and continuous batching. Use when deploying production LLM APIs, optimizing inference latency/throughput, or serving models with limited GPU memory. Supports OpenAI-compatible endpoints, quantization (GPTQ/AWQ/FP8), and tensor parallelism.

- Source files: 5 including SKILL.md.
- Topics in the skill: Quick start; Common workflows; When to use vs alternatives; Common issues; Advanced topics; Hardware requirements
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/inference-serving-vllm

### infrastructure-lambda-labs

**Focus:** Reserved and on-demand GPU cloud instances for ML training and inference. Use when you need dedicated GPU instances with simple SSH access, persistent filesystems, or high-performance multi-node clusters for large-scale training.

- Source files: 3 including SKILL.md.
- Topics in the skill: When to use Lambda Labs; Quick start; GPU instances; Lambda Stack; Python API; CLI with curl
- Attribution/license metadata: author: Orchestra Research; license: MIT.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/infrastructure-lambda-labs

### infrastructure-modal

**Focus:** Serverless GPU cloud platform for running ML workloads. Use when you need on-demand GPU access without infrastructure management, deploying ML models as APIs, or running batch jobs with automatic scaling.

- Source files: 3 including SKILL.md.
- Topics in the skill: When to use Modal; Quick start; Core concepts; GPU configuration; Container images; Persistent storage
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/infrastructure-modal

### infrastructure-skypilot

**Focus:** Multi-cloud orchestration for ML workloads with automatic cost optimization. Use when you need to run training or batch jobs across multiple clouds, leverage spot instances with auto-recovery, or optimize GPU costs across providers.

- Source files: 3 including SKILL.md.
- Topics in the skill: When to use SkyPilot; Quick start; Core concepts; GPU configuration; Cluster management; Distributed training
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/infrastructure-skypilot

### jira

**Focus:** Use when the user mentions Jira issues (e.g., "PROJ-123"), asks about tickets, wants to create/view/update issues, check sprint status, or manage their Jira workflow. Triggers on keywords like "jira", "issue", "ticket", "sprint", "backlog", or issue key patterns.

- Source files: 4 including SKILL.md.
- Topics in the skill: Backend Detection; Quick Reference (CLI); Quick Reference (MCP); Triggers; Issue Key Detection; Workflow
- Attribution/license metadata: not stated in frontmatter.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/jira

### langfuse

**Focus:** Expert in Langfuse - the open-source LLM observability platform. Covers tracing, prompt management, evaluation, datasets, and integration with LangChain, LlamaIndex, and OpenAI. Essential for debugging, monitoring, and improving LLM applications in production. Use when: langfuse, llm observability, llm tracing, prompt management, llm evaluation.

- Source files: 1 including SKILL.md.
- Topics in the skill: Capabilities; Requirements; Patterns; Anti-Patterns; Limitations
- Attribution/license metadata: source: vibeship-spawner-skills (Apache 2.0).
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/langfuse

### langgraph

**Focus:** Expert in LangGraph - the production-grade framework for building stateful, multi-actor AI applications. Covers graph construction, state management, cycles and branches, persistence with checkpointers, human-in-the-loop patterns, and the ReAct agent pattern. Used in production at LinkedIn, Uber, and 400+ companies. This is LangChain's recommended approach for building agents. Use when: langgraph, langchain agent, stateful agent, agent graph, react agent.

- Source files: 1 including SKILL.md.
- Topics in the skill: Capabilities; Requirements; Patterns; Anti-Patterns; Limitations
- Attribution/license metadata: source: vibeship-spawner-skills (Apache 2.0).
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/langgraph

### llm-app-patterns

**Focus:** Production-ready patterns for building LLM applications. Covers RAG pipelines, agent architectures, prompt IDEs, and LLMOps monitoring. Use when designing AI applications, implementing RAG, building agents, or setting up LLM observability.

- Source files: 1 including SKILL.md.
- Topics in the skill: When to Use This Skill; 1. RAG Pipeline Architecture; 2. Agent Architectures; 3. Prompt IDE Patterns; 4. LLMOps & Observability; 5. Production Patterns
- Attribution/license metadata: not stated in frontmatter.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/llm-app-patterns

### llm-evaluation

**Focus:** Master comprehensive evaluation strategies for LLM applications, from automated metrics to human evaluation and A/B testing.

- Source files: 1 including SKILL.md.
- Topics in the skill: Do not use this skill when; Instructions; Use this skill when; Core Evaluation Types; Quick Start; Automated Metrics Implementation
- Attribution/license metadata: source: community.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/llm-evaluation

### llm-ops

**Focus:** LLM Operations -- RAG, embeddings, vector databases, fine-tuning, prompt engineering avancado, custos de LLM, evals de qualidade e arquiteturas de IA para producao.

- Source files: 1 including SKILL.md.
- Topics in the skill: When to Use This Skill; Do Not Use This Skill When; How It Works; Arquitetura Rag Completa; Pipeline De Indexacao; Pipeline De Query Com Rag
- Attribution/license metadata: source: community; author: renat.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/llm-ops

### loki-mode

**Focus:** Multi-agent autonomous startup system for Claude Code. Triggers on "Loki Mode". Orchestrates 100+ specialized agents across engineering, QA, DevOps, security, data/ML, business operations, marketing, HR, and customer success. Takes PRD to fully deployed, revenue-generating product with zero human intervention. Features Task tool for subagent dispatch, parallel code review with 3 specialized reviewers, severity-based issue triage, distributed task queue with dead letter handling, automatic deployment to cloud providers, A/B testing, customer feedback loops, incident response, circuit breakers, and self-healing. Handles rate limits via distributed state checkpoints and auto-resume with exponential backoff. Requires --dangerously-skip-permissions flag.

- Source files: 1104 including SKILL.md.
- Topics in the skill: Quick Reference; Prerequisites; Core Autonomy Rules; RARV Cycle (Every Iteration); Model Selection Strategy; Tool Orchestration & Efficiency
- Attribution/license metadata: not stated in frontmatter.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/loki-mode

### mechanistic-interpretability-nnsight

**Focus:** Provides guidance for interpreting and manipulating neural network internals using nnsight with optional NDIF remote execution. Use when needing to run interpretability experiments on massive models (70B+) without local GPU resources, or when working with any PyTorch architecture.

- Source files: 4 including SKILL.md.
- Topics in the skill: Key Value Proposition; When to Use nnsight; Installation; Core Concepts; Workflow 1: Activation Analysis; Workflow 2: Activation Patching
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/mechanistic-interpretability-nnsight

### mechanistic-interpretability-pyvene

**Focus:** Provides guidance for performing causal interventions on PyTorch models using pyvene's declarative intervention framework. Use when conducting causal tracing, activation patching, interchange intervention training, or testing causal hypotheses about model behavior.

- Source files: 4 including SKILL.md.
- Topics in the skill: When to Use pyvene; Installation; Core Concepts; Workflow 1: Causal Tracing (ROME-style); Workflow 2: Activation Patching for Circuit Analysis; Workflow 3: Interchange Intervention Training (IIT)
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/mechanistic-interpretability-pyvene

### mechanistic-interpretability-saelens

**Focus:** Provides guidance for training and analyzing Sparse Autoencoders (SAEs) using SAELens to decompose neural network activations into interpretable features. Use when discovering interpretable features, analyzing superposition, or studying monosemantic representations in language models.

- Source files: 4 including SKILL.md.
- Topics in the skill: The Problem: Polysemanticity & Superposition; When to Use SAELens; Installation; Core Concepts; Workflow 1: Loading and Analyzing Pre-trained SAEs; Workflow 2: Training a Custom SAE
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/mechanistic-interpretability-saelens

### mechanistic-interpretability-transformer-lens

**Focus:** Provides guidance for mechanistic interpretability research using TransformerLens to inspect and manipulate transformer internals via HookPoints and activation caching. Use when reverse-engineering model algorithms, studying attention patterns, or performing activation patching experiments.

- Source files: 4 including SKILL.md.
- Topics in the skill: When to Use TransformerLens; Installation; Core Concepts; Workflow 1: Activation Patching (Causal Tracing); Workflow 2: Circuit Analysis (Indirect Object Identification); Workflow 3: Induction Head Detection
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/mechanistic-interpretability-transformer-lens

### ml-engineer

**Focus:** Build production ML systems with PyTorch 2.x, TensorFlow, and modern ML frameworks. Implements model serving, feature engineering, A/B testing, and monitoring.

- Source files: 1 including SKILL.md.
- Topics in the skill: Use this skill when; Do not use this skill when; Instructions; Purpose; Capabilities; Behavioral Traits
- Attribution/license metadata: source: community.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/ml-engineer

### ml-paper-writing

**Focus:** Write publication-ready ML/AI papers for NeurIPS, ICML, ICLR, ACL, AAAI, COLM. Use when drafting papers from research repos, structuring arguments, verifying citations, or preparing camera-ready submissions. Includes LaTeX templates, reviewer guidelines, and citation verification workflows.

- Source files: 51 including SKILL.md.
- Topics in the skill: Core Philosophy: Collaborative Writing; ⚠️ CRITICAL: Never Hallucinate Citations; Workflow 0: Starting from a Research Repository; When to Use This Skill; Balancing Proactivity and Collaboration; The Narrative Principle
- Attribution/license metadata: author: Orchestra Research; license: MIT.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/ml-paper-writing

### mlops-mlflow

**Focus:** Track ML experiments, manage model registry with versioning, deploy models to production, and reproduce experiments with MLflow - framework-agnostic ML lifecycle platform

- Source files: 4 including SKILL.md.
- Topics in the skill: When to Use This Skill; Installation; Quick Start; Core Concepts; Autologging; Model Registry
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/mlops-mlflow

### mlops-tensorboard

**Focus:** Visualize training metrics, debug models with histograms, compare experiments, visualize model graphs, and profile performance with TensorBoard - Google's ML visualization toolkit

- Source files: 4 including SKILL.md.
- Topics in the skill: When to Use This Skill; Installation; Quick Start; Core Concepts; Advanced Features; Integration Examples
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/mlops-tensorboard

### mlops-weights-and-biases

**Focus:** Track ML experiments with automatic logging, visualize training in real-time, optimize hyperparameters with sweeps, and manage model registry with W&B - collaborative MLOps platform

- Source files: 4 including SKILL.md.
- Topics in the skill: When to Use This Skill; Installation; Quick Start; Core Concepts; Hyperparameter Sweeps; Artifacts
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/mlops-weights-and-biases

### model-architecture-litgpt

**Focus:** Implements and trains LLMs using Lightning AI's LitGPT with 20+ pretrained architectures (Llama, Gemma, Phi, Qwen, Mistral). Use when need clean model implementations, educational understanding of architectures, or production fine-tuning with LoRA/QLoRA. Single-file implementations, no abstraction layers.

- Source files: 5 including SKILL.md.
- Topics in the skill: Quick start; Common workflows; When to use vs alternatives; Common issues; Advanced topics; Hardware requirements
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/model-architecture-litgpt

### model-architecture-mamba

**Focus:** State-space model with O(n) complexity vs Transformers' O(n²). 5× faster inference, million-token sequences, no KV cache. Selective SSM with hardware-aware design. Mamba-1 (d_state=16) and Mamba-2 (d_state=128, multi-head). Models 130M-2.8B on HuggingFace.

- Source files: 4 including SKILL.md.
- Topics in the skill: Quick start; Common workflows; When to use vs alternatives; Common issues; Advanced topics; Hardware requirements
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/model-architecture-mamba

### model-architecture-nanogpt

**Focus:** Educational GPT implementation in ~300 lines. Reproduces GPT-2 (124M) on OpenWebText. Clean, hackable code for learning transformers. By Andrej Karpathy. Perfect for understanding GPT architecture from scratch. Train on Shakespeare (CPU) or OpenWebText (multi-GPU).

- Source files: 4 including SKILL.md.
- Topics in the skill: Quick start; Common workflows; When to use vs alternatives; Common issues; Advanced topics; Hardware requirements
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/model-architecture-nanogpt

### model-architecture-rwkv

**Focus:** RNN+Transformer hybrid with O(n) inference. Linear time, infinite context, no KV cache. Train like GPT (parallel), infer like RNN (sequential). Linux Foundation AI project. Production at Windows, Office, NeMo. RWKV-7 (March 2025). Models up to 14B parameters.

- Source files: 4 including SKILL.md.
- Topics in the skill: Quick start; Common workflows; When to use vs alternatives; Common issues; Advanced topics; Hardware requirements
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/model-architecture-rwkv

### model-architecture-torchtitan

**Focus:** Provides PyTorch-native distributed LLM pretraining using torchtitan with 4D parallelism (FSDP2, TP, PP, CP). Use when pretraining Llama 3.1, DeepSeek V3, or custom models at scale from 8 to 512+ GPUs with Float8, torch.compile, and distributed checkpointing.

- Source files: 5 including SKILL.md.
- Topics in the skill: Quick start; Common workflows; When to use vs alternatives; Common issues; Supported models; Performance benchmarks (H100)
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/model-architecture-torchtitan

### multimodal-audiocraft

**Focus:** PyTorch library for audio generation including text-to-music (MusicGen) and text-to-sound (AudioGen). Use when you need to generate music from text descriptions, create sound effects, or perform melody-conditioned music generation.

- Source files: 3 including SKILL.md.
- Topics in the skill: When to use AudioCraft; Quick start; Core concepts; MusicGen usage; MusicGen-Style usage; AudioGen usage
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/multimodal-audiocraft

### multimodal-blip-2

**Focus:** Vision-language pre-training framework bridging frozen image encoders and LLMs. Use when you need image captioning, visual question answering, image-text retrieval, or multimodal chat with state-of-the-art zero-shot performance.

- Source files: 3 including SKILL.md.
- Topics in the skill: When to use BLIP-2; Quick start; Core concepts; Advanced usage; Common workflows; Output format
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/multimodal-blip-2

### multimodal-clip

**Focus:** OpenAI's model connecting vision and language. Enables zero-shot image classification, image-text matching, and cross-modal retrieval. Trained on 400M image-text pairs. Use for image search, content moderation, or vision-language tasks without fine-tuning. Best for general-purpose image understanding.

- Source files: 2 including SKILL.md.
- Topics in the skill: When to use CLIP; Quick start; Available models; Image-text similarity; Semantic image search; Content moderation
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/multimodal-clip

### multimodal-llava

**Focus:** Large Language and Vision Assistant. Enables visual instruction tuning and image-based conversations. Combines CLIP vision encoder with Vicuna/LLaMA language models. Supports multi-turn image chat, visual question answering, and instruction following. Use for vision-language chatbots or image understanding tasks. Best for conversational image analysis.

- Source files: 2 including SKILL.md.
- Topics in the skill: When to use LLaVA; Quick start; Available models; CLI usage; Web UI (Gradio); Multi-turn conversations
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/multimodal-llava

### multimodal-segment-anything

**Focus:** Foundation model for image segmentation with zero-shot transfer. Use when you need to segment any object in images using points, boxes, or masks as prompts, or automatically generate all object masks in an image.

- Source files: 3 including SKILL.md.
- Topics in the skill: When to use SAM; Quick start; Core concepts; Interactive segmentation; Automatic mask generation; Batched inference
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/multimodal-segment-anything

### multimodal-stable-diffusion

**Focus:** State-of-the-art text-to-image generation with Stable Diffusion models via HuggingFace Diffusers. Use when generating images from text prompts, performing image-to-image translation, inpainting, or building custom diffusion pipelines.

- Source files: 3 including SKILL.md.
- Topics in the skill: When to use Stable Diffusion; Quick start; Architecture overview; Core concepts; Generation parameters; Image-to-image
- Attribution/license metadata: author: Orchestra Research; license: MIT.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/multimodal-stable-diffusion

### multimodal-whisper

**Focus:** OpenAI's general-purpose speech recognition model. Supports 99 languages, transcription, translation to English, and language identification. Six model sizes from tiny (39M params) to large (1550M params). Use for speech-to-text, podcast transcription, or multilingual audio processing. Best for robust, multilingual ASR.

- Source files: 2 including SKILL.md.
- Topics in the skill: When to use Whisper; Quick start; Model sizes; Transcription options; Command line usage; Batch processing
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/multimodal-whisper

### observability-langsmith

**Focus:** LLM observability platform for tracing, evaluation, and monitoring. Use when debugging LLM applications, evaluating model outputs against datasets, monitoring production systems, or building systematic testing pipelines for AI applications.

- Source files: 3 including SKILL.md.
- Topics in the skill: When to use LangSmith; Quick start; Core concepts; Client API; Datasets and evaluation; Advanced tracing
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/observability-langsmith

### observability-phoenix

**Focus:** Open-source AI observability platform for LLM tracing, evaluation, and monitoring. Use when debugging LLM applications with detailed traces, running evaluations on datasets, or monitoring production AI systems with real-time insights.

- Source files: 3 including SKILL.md.
- Topics in the skill: When to use Phoenix; Quick start; Core concepts; Framework instrumentation; Evaluation framework; Datasets and experiments
- Attribution/license metadata: author: Orchestra Research; license: MIT.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/observability-phoenix

### openai-docs

**Focus:** Use when the user asks how to build with OpenAI products or APIs and needs up-to-date official documentation with citations (for example: Codex, Responses API, Chat Completions, Apps SDK, Agents SDK, Realtime, model capabilities or limits); prioritize OpenAI docs MCP tools and restrict any fallback browsing to official OpenAI domains.

- Source files: 5 including SKILL.md.
- Topics in the skill: Quick start; OpenAI product snapshots; If MCP server is missing; Workflow; Quality rules; Tooling notes
- Attribution/license metadata: author: openai.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/openai-docs

### optimization-awq

**Focus:** Activation-aware weight quantization for 4-bit LLM compression with 3x speedup and minimal accuracy loss. Use when deploying large models (7B-70B) on limited GPU memory, when you need faster inference than GPTQ with better accuracy preservation, or for instruction-tuned and multimodal models. MLSys 2024 Best Paper Award winner.

- Source files: 3 including SKILL.md.
- Topics in the skill: When to use AWQ; Quick start; AWQ vs GPTQ vs bitsandbytes; Kernel backends; HuggingFace Transformers integration; vLLM integration
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/optimization-awq

### optimization-bitsandbytes

**Focus:** Quantizes LLMs to 8-bit or 4-bit for 50-75% memory reduction with minimal accuracy loss. Use when GPU memory is limited, need to fit larger models, or want faster inference. Supports INT8, NF4, FP4 formats, QLoRA training, and 8-bit optimizers. Works with HuggingFace Transformers.

- Source files: 4 including SKILL.md.
- Topics in the skill: Quick start; Common workflows; When to use vs alternatives; Common issues; Advanced topics; Hardware requirements
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/optimization-bitsandbytes

### optimization-flash-attention

**Focus:** Optimizes transformer attention with Flash Attention for 2-4x speedup and 10-20x memory reduction. Use when training/running transformers with long sequences (>512 tokens), encountering GPU memory issues with attention, or need faster inference. Supports PyTorch native SDPA, flash-attn library, H100 FP8, and sliding window attention.

- Source files: 3 including SKILL.md.
- Topics in the skill: Quick start; Common workflows; When to use vs alternatives; Common issues; Advanced topics; Hardware requirements
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/optimization-flash-attention

### optimization-gguf

**Focus:** GGUF format and llama.cpp quantization for efficient CPU/GPU inference. Use when deploying models on consumer hardware, Apple Silicon, or when needing flexible quantization from 2-8 bit without GPU requirements.

- Source files: 3 including SKILL.md.
- Topics in the skill: When to use GGUF; Quick start; Quantization types; Conversion workflows; Python usage; Server mode
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/optimization-gguf

### optimization-gptq

**Focus:** Post-training 4-bit quantization for LLMs with minimal accuracy loss. Use for deploying large models (70B, 405B) on consumer GPUs, when you need 4× memory reduction with <2% perplexity degradation, or for faster inference (3-4× speedup) vs FP16. Integrates with transformers and PEFT for QLoRA fine-tuning.

- Source files: 4 including SKILL.md.
- Topics in the skill: When to use GPTQ; Quick start; Group-wise quantization; Quantization configurations; Kernel backends; Integration with transformers
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/optimization-gptq

### optimization-hqq

**Focus:** Half-Quadratic Quantization for LLMs without calibration data. Use when quantizing models to 4/3/2-bit precision without needing calibration datasets, for fast quantization workflows, or when deploying with vLLM or HuggingFace Transformers.

- Source files: 3 including SKILL.md.
- Topics in the skill: When to use HQQ; Quick start; Core concepts; HuggingFace integration; vLLM integration; PEFT/LoRA fine-tuning
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/optimization-hqq

### parallel-agents

**Focus:** Multi-agent orchestration patterns. Use when multiple independent tasks can run with different domain expertise or when comprehensive analysis requires multiple perspectives.

- Source files: 1 including SKILL.md.
- Topics in the skill: When to Use Orchestration; Native Agent Invocation; Orchestration Patterns; Available Agents; Claude Code Built-in Agents; Synthesis Protocol
- Attribution/license metadata: not stated in frontmatter.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/parallel-agents

### perplexity

**Focus:** Web search and research using Perplexity AI. Use when user says "search", "find", "look up", "ask", "research", or "what's the latest" for generic queries. NOT for library/framework docs (use Context7) or workspace questions.

- Source files: 2 including SKILL.md.
- Topics in the skill: Quick Reference; Perplexity Search; Perplexity Ask; Prohibited Tool; Tool Selection Chain; Examples
- Attribution/license metadata: not stated in frontmatter.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/perplexity

### post-training-grpo-rl-training

**Focus:** Expert guidance for GRPO/RL fine-tuning with TRL for reasoning and task-specific model training

- Source files: 4 including SKILL.md.
- Topics in the skill: When to Use This Skill; Core Concepts; Implementation Workflow; Critical Training Insights; Advanced Patterns; Deployment and Inference
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/post-training-grpo-rl-training

### post-training-miles

**Focus:** Provides guidance for enterprise-grade RL training using miles, a production-ready fork of slime. Use when training large MoE models with FP8/INT4, needing train-inference alignment, or requiring speculative RL for maximum throughput.

- Source files: 3 including SKILL.md.
- Topics in the skill: When to Use miles; Key Features; Installation; Quick Start; Workflow 1: Large MoE Training; Workflow 2: Speculative RL Training
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/post-training-miles

### post-training-openrlhf

**Focus:** High-performance RLHF framework with Ray+vLLM acceleration. Use for PPO, GRPO, RLOO, DPO training of large models (7B-70B+). Built on Ray, vLLM, ZeRO-3. 2× faster than DeepSpeedChat with distributed architecture and GPU resource sharing.

- Source files: 5 including SKILL.md.
- Topics in the skill: Quick start; Common workflows; When to use vs alternatives; Common issues; Advanced topics; Hardware requirements
- Attribution/license metadata: author: Orchestra Research; license: MIT.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/post-training-openrlhf

### post-training-simpo

**Focus:** Simple Preference Optimization for LLM alignment. Reference-free alternative to DPO with better performance (+6.4 points on AlpacaEval 2.0). No reference model needed, more efficient than DPO. Use for preference alignment when want simpler, faster training than DPO/PPO.

- Source files: 4 including SKILL.md.
- Topics in the skill: Quick start; Common workflows; When to use vs alternatives; Common issues; Advanced topics; Hardware requirements
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/post-training-simpo

### post-training-slime

**Focus:** Provides guidance for LLM post-training with RL using slime, a Megatron+SGLang framework. Use when training GLM models, implementing custom data generation workflows, or needing tight Megatron-LM integration for RL scaling.

- Source files: 3 including SKILL.md.
- Topics in the skill: When to Use slime; Key Features; Architecture Overview; Installation; Quick Start: GRPO Training; Workflow 1: Standard GRPO Training
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/post-training-slime

### post-training-torchforge

**Focus:** Provides guidance for PyTorch-native agentic RL using torchforge, Meta's library separating infra from algorithms. Use when you want clean RL abstractions, easy algorithm experimentation, or scalable training with Monarch and TorchTitan.

- Source files: 3 including SKILL.md.
- Topics in the skill: When to Use torchforge; Key Features; Architecture Overview; Installation; Quick Start; Workflow 1: GRPO Training for Math Reasoning
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/post-training-torchforge

### post-training-trl-fine-tuning

**Focus:** Fine-tune LLMs using reinforcement learning with TRL - SFT for instruction tuning, DPO for preference alignment, PPO/GRPO for reward optimization, and reward model training. Use when need RLHF, align model with preferences, or train from human feedback. Works with HuggingFace Transformers.

- Source files: 5 including SKILL.md.
- Topics in the skill: Quick start; Common workflows; When to use vs alternatives; Common issues; Advanced topics; Hardware requirements
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/post-training-trl-fine-tuning

### post-training-verl

**Focus:** Provides guidance for training LLMs with reinforcement learning using verl (Volcano Engine RL). Use when implementing RLHF, GRPO, PPO, or other RL algorithms for LLM post-training at scale with flexible infrastructure backends.

- Source files: 3 including SKILL.md.
- Topics in the skill: When to Use verl; Key Features; Installation; Quick Start: GRPO Training; Core Architecture; Workflow 1: Math Reasoning with GRPO
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/post-training-verl

### prompt-caching

**Focus:** Caching strategies for LLM prompts including Anthropic prompt caching, response caching, and CAG (Cache Augmented Generation) Use when: prompt caching, cache prompt, response cache, cag, cache augmented.

- Source files: 1 including SKILL.md.
- Topics in the skill: Capabilities; Patterns; Anti-Patterns; ⚠️ Sharp Edges
- Attribution/license metadata: source: vibeship-spawner-skills (Apache 2.0).
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/prompt-caching

### prompt-engineer

**Focus:** Expert in designing effective prompts for LLM-powered applications. Masters prompt structure, context management, output formatting, and prompt evaluation. Use when: prompt engineering, system prompt, few-shot, chain of thought, prompt design.

- Source files: 1 including SKILL.md.
- Topics in the skill: Capabilities; Requirements; Patterns; Anti-Patterns; ⚠️ Sharp Edges
- Attribution/license metadata: source: vibeship-spawner-skills (Apache 2.0).
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/prompt-engineer

### prompt-engineering

**Focus:** Expert guide on prompt engineering patterns, best practices, and optimization techniques. Use when user wants to improve prompts, learn prompting strategies, or debug agent behavior.

- Source files: 1 including SKILL.md.
- Topics in the skill: Core Capabilities; Key Patterns; Best Practices; Common Pitfalls
- Attribution/license metadata: not stated in frontmatter.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/prompt-engineering

### prompt-engineering-dspy

**Focus:** Build complex AI systems with declarative programming, optimize prompts automatically, create modular RAG systems and agents with DSPy - Stanford NLP's framework for systematic LM programming

- Source files: 4 including SKILL.md.
- Topics in the skill: When to Use This Skill; Installation; Quick Start; Core Concepts; LM Provider Configuration; Common Patterns
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/prompt-engineering-dspy

### prompt-engineering-guidance

**Focus:** Control LLM output with regex and grammars, guarantee valid JSON/XML/code generation, enforce structured formats, and build multi-step workflows with Guidance - Microsoft Research's constrained generation framework

- Source files: 4 including SKILL.md.
- Topics in the skill: When to Use This Skill; Installation; Quick Start; Core Concepts; Backend Configuration; Common Patterns
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/prompt-engineering-guidance

### prompt-engineering-instructor

**Focus:** Extract structured data from LLM responses with Pydantic validation, retry failed extractions automatically, parse complex JSON with type safety, and stream partial results with Instructor - battle-tested structured output library

- Source files: 4 including SKILL.md.
- Topics in the skill: When to Use This Skill; Installation; Quick Start; Core Concepts; Provider Configuration; Common Patterns
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/prompt-engineering-instructor

### prompt-engineering-outlines

**Focus:** Guarantee valid JSON/XML/code structure during generation, use Pydantic models for type-safe outputs, support local models (Transformers, vLLM), and maximize inference speed with Outlines - dottxt.ai's structured generation library

- Source files: 4 including SKILL.md.
- Topics in the skill: When to Use This Skill; Installation; Quick Start; Core Concepts; Common Patterns; Backend Configuration
- Attribution/license metadata: author: Orchestra Research; license: MIT.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/prompt-engineering-outlines

### prompt-engineering-patterns

**Focus:** Master advanced prompt engineering techniques to maximize LLM performance, reliability, and controllability.

- Source files: 9 including SKILL.md.
- Topics in the skill: Do not use this skill when; Instructions; Use this skill when; Core Capabilities; Quick Start; Key Patterns
- Attribution/license metadata: source: community.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/prompt-engineering-patterns

### prompt-library

**Focus:** Curated collection of high-quality prompts for various use cases. Includes role-based prompts, task-specific templates, and prompt refinement techniques. Use when user needs prompt templates, role-play prompts, or ready-to-use prompt examples for coding, writing, analysis, or creative tasks.

- Source files: 1 including SKILL.md.
- Topics in the skill: When to Use This Skill; Prompt Categories; Prompt Engineering Techniques; Prompt Improvement Checklist
- Attribution/license metadata: not stated in frontmatter.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/prompt-library

### pydantic-ai

**Focus:** Build production-ready AI agents with PydanticAI — type-safe tool use, structured outputs, dependency injection, and multi-model support.

- Source files: 1 including SKILL.md.
- Topics in the skill: When to Use This Skill; How It Works; Examples; Best Practices; Security & Safety Notes; Common Pitfalls
- Attribution/license metadata: source: community; author: suhaibjanjua.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/pydantic-ai

### qa-test-planner

**Focus:** Generate comprehensive test plans, manual test cases, regression test suites, and bug reports for QA engineers. Includes Figma MCP integration for design validation.

- Source files: 8 including SKILL.md.
- Topics in the skill: Quick Start; Quick Reference; How It Works; Commands; Core Deliverables; Anti-Patterns
- Attribution/license metadata: not stated in frontmatter.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/qa-test-planner

### rag-chroma

**Focus:** Open-source embedding database for AI applications. Store embeddings and metadata, perform vector and full-text search, filter by metadata. Simple 4-function API. Scales from notebooks to production clusters. Use for semantic search, RAG applications, or document retrieval. Best for local development and open-source projects.

- Source files: 2 including SKILL.md.
- Topics in the skill: When to use Chroma; Quick start; Core operations; Persistent storage; Embedding functions; Metadata filtering
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/rag-chroma

### rag-engineer

**Focus:** Expert in building Retrieval-Augmented Generation systems. Masters embedding models, vector databases, chunking strategies, and retrieval optimization for LLM applications. Use when: building RAG, vector search, embeddings, semantic search, document retrieval.

- Source files: 1 including SKILL.md.
- Topics in the skill: Capabilities; Requirements; Patterns; Anti-Patterns; ⚠️ Sharp Edges
- Attribution/license metadata: source: vibeship-spawner-skills (Apache 2.0).
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/rag-engineer

### rag-faiss

**Focus:** Facebook's library for efficient similarity search and clustering of dense vectors. Supports billions of vectors, GPU acceleration, and various index types (Flat, IVF, HNSW). Use for fast k-NN search, large-scale vector retrieval, or when you need pure similarity search without metadata. Best for high-performance applications.

- Source files: 2 including SKILL.md.
- Topics in the skill: When to use FAISS; Quick start; Index types; Save and load; GPU acceleration; LangChain integration
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/rag-faiss

### rag-implementation

**Focus:** Retrieval-Augmented Generation patterns including chunking, embeddings, vector stores, and retrieval optimization Use when: rag, retrieval augmented, vector search, embeddings, semantic search.

- Source files: 1 including SKILL.md.
- Topics in the skill: Capabilities; Patterns; Anti-Patterns; ⚠️ Sharp Edges
- Attribution/license metadata: source: vibeship-spawner-skills (Apache 2.0).
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/rag-implementation

### rag-milvus

**Focus:** Builds and evaluates persistent document retrieval with Milvus and Milvus Lite. Use when implementing semantic search, metadata-filtered RAG, repeatable ingestion, or moving a local retrieval experiment to a server.

- Source files: 1 including SKILL.md.
- Topics in the skill: Choose the scope; Workflow 1: Establish a local retrieval baseline; Workflow 2: Adapt ingestion and evaluate retrieval; Workflow 3: Move to an existing server; Troubleshooting; Completion report
- Attribution/license metadata: license: MIT; author: Cheney Zhang.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/rag-milvus

### rag-pinecone

**Focus:** Managed vector database for production AI applications. Fully managed, auto-scaling, with hybrid search (dense + sparse), metadata filtering, and namespaces. Low latency (<100ms p95). Use for production RAG, recommendation systems, or semantic search at scale. Best for serverless, managed infrastructure.

- Source files: 2 including SKILL.md.
- Topics in the skill: When to use Pinecone; Quick start; Core operations; Namespaces; Hybrid search (dense + sparse); LangChain integration
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/rag-pinecone

### rag-qdrant

**Focus:** High-performance vector similarity search engine for RAG and semantic search. Use when building production RAG systems requiring fast nearest neighbor search, hybrid search with filtering, or scalable vector storage with Rust-powered performance.

- Source files: 3 including SKILL.md.
- Topics in the skill: When to use Qdrant; Quick start; Core concepts; Search operations; RAG integration; Multi-vector support
- Attribution/license metadata: author: Orchestra Research; license: MIT.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/rag-qdrant

### rag-sentence-transformers

**Focus:** Framework for state-of-the-art sentence, text, and image embeddings. Provides 5000+ pre-trained models for semantic similarity, clustering, and retrieval. Supports multilingual, domain-specific, and multimodal models. Use for generating embeddings for RAG, semantic search, or similarity tasks. Best for production embedding generation.

- Source files: 2 including SKILL.md.
- Topics in the skill: When to use Sentence Transformers; Quick start; Popular models; Semantic search; Similarity computation; Batch encoding
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/rag-sentence-transformers

### research-engineer

**Focus:** An uncompromising Academic Research Engineer. Operates with absolute scientific rigor, objective criticism, and zero flair. Focuses on theoretical correctness, formal verification, and optimal implementation across any required technology.

- Source files: 1 including SKILL.md.
- Topics in the skill: Core Operational Protocols; Research Methodology; Decision Support System; Implementation Standards; Examples
- Attribution/license metadata: not stated in frontmatter.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/research-engineer

### safety-alignment-constitutional-ai

**Focus:** Anthropic's method for training harmless AI through self-improvement. Two-phase approach - supervised learning with self-critique/revision, then RLAIF (RL from AI Feedback). Use for safety alignment, reducing harmful outputs without human labels. Powers Claude's safety system.

- Source files: 1 including SKILL.md.
- Topics in the skill: Quick start; Common workflows; When to use vs alternatives; Common issues; Advanced topics; Hardware requirements
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/safety-alignment-constitutional-ai

### safety-alignment-llamaguard

**Focus:** Meta's 7-8B specialized moderation model for LLM input/output filtering. 6 safety categories - violence/hate, sexual content, weapons, substances, self-harm, criminal planning. 94-95% accuracy. Deploy with vLLM, HuggingFace, Sagemaker. Integrates with NeMo Guardrails.

- Source files: 1 including SKILL.md.
- Topics in the skill: Quick start; Common workflows; When to use vs alternatives; Common issues; Advanced topics; Hardware requirements
- Attribution/license metadata: author: Orchestra Research; license: MIT.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/safety-alignment-llamaguard

### safety-alignment-nemo-guardrails

**Focus:** NVIDIA's runtime safety framework for LLM applications. Features jailbreak detection, input/output validation, fact-checking, hallucination detection, PII filtering, toxicity detection. Uses Colang 2.0 DSL for programmable rails. Production-ready, runs on T4 GPU.

- Source files: 1 including SKILL.md.
- Topics in the skill: Quick start; Common workflows; When to use vs alternatives; Common issues; Advanced topics; Hardware requirements
- Attribution/license metadata: author: Orchestra Research; license: MIT.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/safety-alignment-nemo-guardrails

### subagent-driven-development

**Focus:** Use when executing implementation plans with independent tasks in the current session

- Source files: 4 including SKILL.md.
- Topics in the skill: When to Use; The Process; Prompt Templates; Example Workflow; Advantages; Red Flags
- Attribution/license metadata: not stated in frontmatter.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/subagent-driven-development

### tokenization-huggingface-tokenizers

**Focus:** Fast tokenizers optimized for research and production. Rust-based implementation tokenizes 1GB in <20 seconds. Supports BPE, WordPiece, and Unigram algorithms. Train custom vocabularies, track alignments, handle padding/truncation. Integrates seamlessly with transformers. Use when you need high-performance tokenization or custom tokenizer training.

- Source files: 5 including SKILL.md.
- Topics in the skill: When to use HuggingFace Tokenizers; Quick start; Tokenization algorithms; Tokenization pipeline; Alignment tracking; Integration with transformers
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/tokenization-huggingface-tokenizers

### tokenization-sentencepiece

**Focus:** Language-independent tokenizer treating text as raw Unicode. Supports BPE and Unigram algorithms. Fast (50k sentences/sec), lightweight (6MB memory), deterministic vocabulary. Used by T5, ALBERT, XLNet, mBART. Train on raw text without pre-tokenization. Use when you need multilingual support, CJK languages, or reproducible tokenization.

- Source files: 3 including SKILL.md.
- Topics in the skill: When to use SentencePiece; Quick start; Language-independent design; Tokenization algorithms; Training configuration; Encoding options
- Attribution/license metadata: license: MIT; author: Orchestra Research.
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/tokenization-sentencepiece

### voice-agents

**Focus:** Voice agents represent the frontier of AI interaction - humans speaking naturally with AI systems. The challenge isn't just speech recognition and synthesis, it's achieving natural conversation flow with sub-800ms latency while handling interruptions, background noise, and emotional nuance. This skill covers two architectures: speech-to-speech (OpenAI Realtime API, lowest latency, most natural) and pipeline (STT→LLM→TTS, more control, easier to debug). Key insight: latency is the constraint. Hu

- Source files: 1 including SKILL.md.
- Topics in the skill: Capabilities; Patterns; Anti-Patterns; ⚠️ Sharp Edges
- Attribution/license metadata: source: vibeship-spawner-skills (Apache 2.0).
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/voice-agents

### voice-ai-development

**Focus:** Expert in building voice AI applications - from real-time voice agents to voice-enabled apps. Covers OpenAI Realtime API, Vapi for voice agents, Deepgram for transcription, ElevenLabs for synthesis, LiveKit for real-time infrastructure, and WebRTC fundamentals. Knows how to build low-latency, production-ready voice experiences. Use when: voice ai, voice agent, speech to text, text to speech, realtime voice.

- Source files: 1 including SKILL.md.
- Topics in the skill: Capabilities; Requirements; Patterns; Anti-Patterns; Limitations
- Attribution/license metadata: source: vibeship-spawner-skills (Apache 2.0).
- Catalog page: https://www.aitmpl.com/component/skills/ai-research/voice-ai-development

## Additional provenance and completeness findings

The catalog is a snapshot, not necessarily a complete copy of each original upstream project. In particular, the catalog copy of `deep-research` refers to `scripts/research.py`, but that file is not present in its catalog skill folder. The complete upstream deep-research folder is provided separately as `ai-research-upstream-supplements/deep-research` from commit `c84255839a1bfaa06d681aa528f9b50d70002afb`, including the script, requirements, setup example, README and upstream SKILL.md. It is a separate version, not a replacement for the exact catalog copy. Using the script requires a Gemini API key and may incur usage charges. Other skills may refer to tools or references not included in their catalog copies. Obtain missing dependencies from trusted upstream sources after checking their terms.

Related upstream license texts are supplied separately in `ai-research-upstream-licenses/`: Orchestra Research (MIT, copyright 2025 Claude AI Research Skills Contributors); Google Skills (Apache 2.0); sanjay3290/ai-skills (Apache 2.0); and zilliztech/milvus-skill (Apache 2.0). The catalog copy of `rag-milvus` declares MIT even though the related upstream project uses Apache 2.0; verify its provenance before reuse. These notices do not settle licensing of all third-party references or dependencies.

Seventeen skills describe their source as vibeship-spawner-skills under Apache 2.0. The upstream README and repository metadata claim Apache 2.0 but the repository does not supply a license file; a published package record reports MIT. Treat the grant as unclear until verified with the rights holder. The Google-derived skill is modified from its upstream version.

The catalog SkillSpector scan labels the following entries CRITICAL in the catalog snapshot: `fine-tuning-axolotl`, `fine-tuning-unsloth`, `infrastructure-lambda-labs`, `loki-mode`, `ml-paper-writing`, `rag-qdrant`, `safety-alignment-llamaguard`, `safety-alignment-nemo-guardrails`. A scan label is not proof of maliciousness; consult each linked report and review code and requested permissions before enabling any skill.

License source URLs:
- `ai-research-upstream-licenses/Orchestra-Research-LICENSE.txt`: https://raw.githubusercontent.com/Orchestra-Research/AI-Research-SKILLs/773a52944ba4747a18bd4ae9ade53fff041adcbc/LICENSE
- `ai-research-upstream-licenses/Google-Skills-LICENSE.txt`: https://raw.githubusercontent.com/google/skills/42b28e212973529d8c17ce73c2044c1455d0966f/LICENSE
- `ai-research-upstream-licenses/Deep-Research-ai-skills-LICENSE.txt`: https://raw.githubusercontent.com/sanjay3290/ai-skills/c84255839a1bfaa06d681aa528f9b50d70002afb/LICENSE
- `ai-research-upstream-licenses/Milvus-Skill-LICENSE.txt`: https://raw.githubusercontent.com/zilliztech/milvus-skill/main/LICENSE
- Vibeship license statement: https://github.com/vibeforge1111/vibeship-spawner-skills/blob/70b2e1062fc6a38fce854226c27097a87732cb5f/README.md


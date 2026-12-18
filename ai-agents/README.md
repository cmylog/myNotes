---
tags:
  - ai-agents
  - computer-use
  - beginner
source: "How an AI model uses a computer (three-part YouTube series)"
created: 2026-12-10
status: in-progress
---

# AI Agents

Study notes on how an AI agent actually operates a computer: what the model can and cannot do, the machine it drives, how it reads a screen or an application's structure, and the cloud virtual machines that run it.

The point of the series is that a language model only reads and writes text. Everything that looks like clicking, typing, or scrolling is a program the agent's author wrote, reacting to a structured request from the model. Once you see that split, the behaviour of these agents — including why they are slow, expensive, and sometimes go in circles — becomes explainable rather than mysterious.

## Notes

1. [01 — How an AI Model Uses a Computer](01%20-%20How%20an%20AI%20Model%20Uses%20a%20Computer.md): tool calls, the agent loop, the virtual display machine, input injection, what a screenshot really costs, grounding, batching, and prompt caching.
2. [02 — How AI Agents Read the Desktop](02%20-%20How%20AI%20Agents%20Read%20the%20Desktop%20-%20The%20Accessibility%20Tree.md): why a screenshot loses information, screen readers and the accessibility API, the tree of nodes, the Linux accessibility bus, macOS and Windows equivalents, filtering for tokens, snapshots, and where the tree fails.
3. [03 — How an AI Agent's Cloud Computer Works](03%20-%20How%20an%20AI%20Agent%27s%20Cloud%20Computer%20Works.md): containers versus virtual machines, the control API, snapshots and lazy memory restore, templates, secrets, copy-on-write disks, and the machine's life cycle.
4. [04 — AI Harness](04%20-%20AI%20Harness%20-%20An%20In-Depth%20Explanation.md): what a harness is, why the same model behaves differently inside it, and the five parts — context, memory, tools, verification, permissions — plus the ReAct loop.
5. [05 — DeepSeek Harness](05%20-%20DeepSeek%20Harness%20-%20Agentic%20AI%20Crash%20Course.md): a hands-on walkthrough — install, API keys, workspace, access levels and modes, `agents.md`, the spec vault, skills, deterministic checks, permissions and guards, sub agents, and running local models through Ollama.
6. [06 — MCP Crash Course](06%20-%20MCP%20Crash%20Course%20-%20Everything%20You%20Need%20to%20Know.md): what MCP is and why it exists, host/client/server, what a tool really is, transports and scopes, a server read line by line, connecting remote servers, RAG-style retrieval, and the first malicious MCP package.
7. [07 — Local AI: Getting Started with Local Models](07%20-%20Local%20AI%20-%20Getting%20Started%20with%20Local%20Models.md): when local AI makes sense, hardware and memory limits, installing a local model runner, choosing models, quantization, mixture of experts, context length, reasoning models, offloading experts, and running local agents and transcription.
8. [08 — Master 96% of Codex: 18 Core Concepts](08%20-%20Master%2096%25%20of%20Codex%20-%2018%20Core%20Concepts.md): Codex as an agent harness — projects, `AGENTS.md`, the agent loop, local and cloud environments, worktrees, models, permissions, skills, plugins, browser use, subagents, scheduled tasks, and voice mode.
9. [09 — MCP Explained Simply: What It Is and Why It Exists](09%20-%20MCP%20Explained%20Simply%20-%20What%20It%20Is%20and%20Why%20It%20Exists.md): why APIs built for human programmers are not enough for models, dynamic tool discovery, stateful context across steps, keeping credentials inside the server, swapping models without rewriting integrations, host/client/server architecture, server sources and aggregators, and where MCP is used.

## Source

- A three-part YouTube series on how agents use a computer, a standalone talk on AI harnesses, a hands-on crash course in one harness, a crash course on MCP, a beginner course on local AI, a talk on 18 core Codex concepts, and a conceptual explanation of MCP. Written from the transcripts you provided, following each video's teaching order. Sponsor segments were left out; demonstrations, benchmarks, and measurements are the speakers' reported results.
- Part 2 covers desktop applications on Linux, comparing macOS and Windows; browser-internal page reading and phones are out of scope there. Part 3 covers Linux machines only. Note 05 documents an early release candidate, and notes 07 and 08 describe specific hardware and app versions, so screens, settings, model names, and prices will have moved.

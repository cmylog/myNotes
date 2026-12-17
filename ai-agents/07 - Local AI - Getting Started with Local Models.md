---
tags:
  - local-ai
  - models
  - hardware
  - harness
  - beginner
source: "Local AI Full Course for Beginners - Get started with Local AI Models (video transcript supplied by the reader)"
created: 2026-12-13
status: evergreen
part: 7
---

# 07 — Local AI: Getting Started with Local Models

## Main idea

Running AI **locally** means the model runs on your own hardware instead of on a company's servers. There is no subscription and no per-token bill; you have already paid for the computer. The chat feels much like Claude or ChatGPT, except nothing leaves the machine.

That single change has consequences in both directions:

| You gain | You give up |
| --- | --- |
| **Privacy** — prompts and data never leave your system | **Speed** — a laptop is slower than a data centre |
| **Offline operation** | **Capability** — the best local model is not the best hosted model |
| **No token costs** | **Hardware** — memory is the binding constraint |
| **Full choice of model and settings** | **Your time** — setup and tuning take testing |

The honest conclusion, stated at both ends of the talk: **the future is hybrid.** Use local models for private data, repeatable work, long background jobs, and offline situations. Use hosted models for complex planning, frontier reasoning, and anything always-on in production.

The other half of the talk is not about models at all. A model alone cannot edit files or browse; you need a **harness**. The chat window is the *minimum* harness, and it has one fatal limitation: **it does not loop — you are the loop.** An agent harness closes that loop for you.

## 1. When local AI is the right choice

### The data arguments

Local processing means **no prompts and no data are sent to another company**. Everything runs on your machine, and it can run entirely **offline**. Four related reasons:

- **Privacy** — the data never leaves.
- **Data gravity** — when the dataset is very large, moving it to an API may be impractical, so processing has to happen where the data already sits.
- **Ownership** — it is hard to say exactly what happens to data sent to a hosted model; locally, the answer is "nothing".
- **Sovereignty** — you may be **legally required** to process data in a particular location, which rules out a foreign API.

### The cost argument

You do not pay for tokens. Run a thousand transcriptions or ten thousand embeddings and the marginal cost is electricity. You also get **an unlimited choice of models and settings**, so you can build exactly the system you need rather than the one a vendor offers.

### The honest costs

| Challenge | What it means |
| --- | --- |
| **Hardware** | Any computer can start, but not every computer can run a given model. You must know what fits |
| **Setup effort** | Getting it right takes testing; after that it runs around the clock |
| **Contention** | Several local agents running at once **compete for the same compute** |

That last point is the one people forget. A hosted API scales by adding servers; your laptop does not. Three local agents are three processes sharing one GPU.

### The split that actually works

| Local is a good fit for | Hosted is a good fit for |
| --- | --- |
| Anything involving private data | Complex reasoning and planning |
| Long-running tasks you can leave running | Frontier-model capability |
| Repeated, easily delegated work | Always-on production features |
| Offline work | Many agents running in parallel |

And it is **not all-or-nothing**: some work locally, some in the cloud, in the same project.

> A useful default: connect to an API while you are getting an AI feature working, and move to a dedicated local system once the token bill is large enough to justify the hardware.

## 2. The hardware in the walkthrough

The machine used is an **HP ZBook Ultra G3A**, provided in partnership with HP. (The video is sponsored, so treat the endorsement as an endorsement; the specifications below are the useful part.)

| Part | Specification |
| --- | --- |
| **CPU** | AMD Ryzen AI Max Plus 945, **32 threads** |
| **GPU** | AMD Radeon 8065S |
| **Memory** | **192 GB unified**, up to **160 GB allocatable to VRAM** |

The interesting number is the last one. Normally a graphics card has a fixed pool of **VRAM** — the memory on the card itself — and 16–24 GB is typical. **Unified memory** means one pool shared by the CPU and GPU, and this machine can hand 160 GB of it to the GPU.

That is what makes very large models possible on a laptop. It is also, as section 8 explains, not free.

## 3. Installing a local model runner

The walkthrough uses **`llama.app`**, which the video calls simply "Llama" — a desktop app that manages local models for you. On Windows and macOS the install steps are essentially the same: download, install, launch.

At the end you have a window listing models, which is the whole interface:

```mermaid
flowchart LR
    A[Download model<br/>GGUF file] --> B[List in the app]
    B --> C[Press play<br/>load into memory]
    C --> D[Chat in a browser tab]
    D --> E[Press stop<br/>free the memory]
```

**Only keep loaded what you need.** Pressing play loads the *entire* model into memory, so a model left running is memory you cannot use for anything else.

### The first model: small on purpose

For a first run the video picks a deliberately tiny model: **Qwen 3.5 0.8B GGUF**, "0.8 B" meaning **0.8 billion parameters**. It downloads fast, runs on almost any hardware, and gives you something to experiment with while you work out what your machine can really handle.

> A small correction: the transcript describes this model as "from Anthropic". Qwen is Alibaba's model family, so that appears to be a slip — but it changes nothing about the exercise.

Practical notes from the first download:

- The download sometimes **errors out when it completes**; pressing retry fixes it.
- The model's detail panel shows its **full name**, **context length**, **size** (here **734 MB**), and a few options.
- **Stop a model when you are done with it** — you will otherwise be unable to load another.

### What you see while it runs

Chat opens in a browser tab, with a dropdown to choose the model. Ask something simple — "what is the best programming language for data science?" — and three live numbers appear:

| Number | What it tells you |
| --- | --- |
| **Total tokens** | How much has been generated |
| **Elapsed time** | How long it has been running |
| **Tokens per second** | The speed of generation — the number to benchmark |

Faster is not automatically better: "sometimes something a little slower but with better results beats something very fast that gives bad ones."

### Watching memory do its job

Open **Task Manager → Performance → GPU**. With a model active, GPU memory use is high; press stop and it drops immediately. That is the clearest possible demonstration of what "loading a model" means: it is *memory*, not magic.

### Context costs memory too

Change the context length to a larger option and the same 734 MB model becomes **13 GB**. The weights did not change; the space reserved for the conversation did.

> **The mental model:** memory = model weights + room for context. Both come out of the same pool.

## 4. Choosing the right model for your hardware

The goal is to "push the limits of your system without requiring too much from it" — the largest model that still leaves headroom.

### The shortcut: a hardware calculator

**Hugging Face's hardware calculator** (`huggingface.co`) lets you:

1. specify your equipment — or pick from community hardware profiles if yours is not listed;
2. choose a model size class;
3. filter the resulting list.

The filters that matter early on:

| Filter | Why |
| --- | --- |
| **llama** | Shows models compatible with your runner's format |
| **text generation** | Most agentic coding lives here; other classes include image-to-text |
| **most downloads** | Useful for finding proven models |

### Reading a model listing with suspicion

Two cautions from the walkthrough, both practical:

- A model with a handful of downloads — **500**, say — may simply be **trending**, not good.
- Sorting by downloads has the opposite failure: a genuinely excellent **new** model has not had time to accumulate likes, so it can sit below older, weaker ones.

Then read the **model card description**, which usually states the intended use. The example given: a model described as carrying forward "strong conversational capabilities" with "improved multi-turn tool use, instruction following, and input grounding for fast local voice or device assistance" is telling you what it was built for.

### The example model, decoded

The walkthrough opens **Qwen 3.8/next GGUF** — described as the open-weight release for Qwen 4. What matters is how to read the page:

| Field | Value | Meaning |
| --- | --- | --- |
| **Format** | `GGUF` | The format the local runner needs |
| **Parameters** | **177 billion** | The size of the model |
| **Quantization** | **Q4_K_M** | How each parameter is stored |
| **Architecture** | Sparse **MoE** | Only part of the model runs per token |
| **Active parameters** | **6 billion** | What is actually used per token |
| **Extra** | **N-gram embedding** | A lookup table kept on disk |

## 5. Quantization: how a 177B model fits on a laptop

A **parameter** is a number inside the model. Storing 177 billion of them at full precision would be enormous — so models are **quantized**: each parameter is stored with fewer bits.

**Q4** means **4 bits per parameter**. That is the whole idea:

| Quantization | Bits per parameter | Effect |
| --- | --- | --- |
| **Q4** | 4 | Smaller file, slightly less precise |
| **Q5** | 5 | Better fidelity, larger file |
| **Q8** | 8 | Closer to original, much larger |

The empirical finding the video reports: **a strong model at a lower bit size beats a weaker model at full precision.** That is why 4-bit is the default choice for local work.

The suffix is a recipe, not a single number:

- **K** = **k-quant**, the family of quantization methods;
- **M** = **medium**; S, M, L, and XL variants give **certain parts of the model extra bits**, where precision matters most.

So `Q4_K_M` reads as: 4 bits per parameter, k-quant method, medium allocation of extra precision.

## 6. Mixture of experts, and the disk-based trick

### Dense versus sparse

A **dense** model uses **every parameter for every token**. That is simple and predictable, and it means more parameters always cost more compute.

A **mixture of experts (MoE)** model is different:

```mermaid
flowchart TD
    T[Token arrives] --> D[Dense part<br/>always used]
    D --> R[Router]
    R --> E1[Expert 1]
    R --> E2[Expert 2]
    R --> E3[Expert 3]
    R -.->|not selected| E4[Expert 4 ... N]
```

- a **dense portion** is used for every token;
- a **router** picks a small number of **experts** for that token;
- the rest sit idle.

The example given: **30 billion parameters total, 3 billion active per token**. The consequence is the line worth remembering:

> **A mixture of experts lets you build a larger brain while the per-token cost stays roughly the same.**

This is why a 177B model can report only **6B active**.

### N-gram embeddings on disk

The second trick in that model is an **N-gram embedding table** — an experimental part of the Qwen 4 architecture. It stores a lookup table **on disk instead of in active memory**, which makes the *running* model smaller.

The video's example: a model of this kind running in **64 GB** of memory.

> **Why this matters for you:** the number on the download page is not the number you need in RAM. Architecture decides how much of the file must be resident.

## 7. Context length: the setting people get wrong

**Context** is everything the model can see at once: the conversation so far, the files it has read, and its own output. **Context length** is the ceiling on that.

Local runners offer fixed choices (4K, 8K, 32K, 64K, 128K, 256K…), and here is how to choose:

1. **It must fit in memory** together with the model weights.
2. **Leave headroom.** Do not plan to use 100% of memory — "you don't want to use 100% of your memory."

### Token arithmetic that makes the choices concrete

A **token** is the unit models read and bill in, roughly **three-quarters of a word**.

| Input | Rough tokens |
| --- | --- |
| 1,000 words | ~750 |
| A **1,000-line code file** | **~7,000** (measured with OpenAI's tokenizer) |

So for agentic coding:

| Context setting | What it buys |
| --- | --- |
| **4K** | Clearly not enough |
| **8K** | About one 1,000-line file — barely anything |
| **32–64K** | Fine for small, repeatable tasks |
| **128K+** | Where real agentic coding becomes possible |

### More is not always better

For comparison: a hosted frontier model offers **1 million** tokens of context. The presenter still **caps his own use at 300,000** — enough for how he works, without paying for space he never fills. The principle is general: **enough context, not the maximum**.

## 8. How a local model actually runs

Once loaded, the model sits in memory and **every token passes through it**.

| Memory | Where it is | Speed |
| --- | --- | --- |
| **VRAM** | On the graphics card | Fast — this is what you want |
| **RAM** | System memory | Much slower |

The ideal is to fit the **entire model in VRAM**. Most people are limited by how much VRAM their card has, and this is the single most important hardware fact for local AI.

### Tokens per second, and what determines it

**Tokens per second** is the speed measure, and it is set by:

- **the size of the model**, and
- **the memory speed of the graphics card**.

The crucial distinction:

> Memory speed changes **how fast** you get an answer. It does not change **how good** the answer is.

That is why a slow model can still be the right choice — and why the practical target is a model that **fits in VRAM**, because only then is it pleasant to use interactively.

### Unified memory: the big lever, and its price

**Unified memory** means one pool shared by CPU and GPU. On the machine in the video, that is **192 GB**, of which up to **160 GB** can be allocated to the GPU.

| Strength | Trade-off |
| --- | --- |
| Very large models can live in memory the GPU uses | A **dedicated GPU's memory is faster** than unified memory |
| Unlocks models a consumer card could never hold | You pay for that in tokens per second |
| Avoids falling back to slow system RAM | Only helps when the model would not fit a dedicated card anyway |

So the rule is conditional:

- model **fits** a dedicated GPU → the dedicated GPU is fastest;
- model **does not fit** → unified memory is the difference between "runs slowly" and "does not run".

## 9. Getting a specific quantization: the CLI route

The desktop app is convenient but does not let you choose which quantization of a model to download. The workaround is the **CLI** that ships with the runner (`llama.cpp`). It offers two entry points:

| Option | Use |
| --- | --- |
| Terminal inference | Run the model directly in the terminal |
| Web UI | The same browser chat as before |

Pasting the CLI command downloads the chosen quantization. In the walkthrough he pulls **Q4** and **Q6**, notes that with the N-gram table on disk he could go as high as **Q8**, and settles on a middle option for the demonstration.

### Reading the Unsloth variants

Models republished by **Unsloth** carry a `UD` prefix, for **Unsloth Dynamic** — a different quantization recipe. So `UD-Q4_K_XL` means: Unsloth's dynamic method, 4 bits, k-quant, extra-large allocation of precision to sensitive parts.

### Loading a large model

Starting the big model, GPU memory climbs to **100% and slightly beyond**, then settles with a little room to spare — **with a 256K context**.

The test question — dense versus mixture of experts — produced a long, structured answer covering:

- one feed-forward network per layer versus a router choosing experts;
- a comparison table;
- the arithmetic;
- **offloading** (moving model state out of VRAM into system RAM or SSD);
- what gets offloaded (weights, or inactive experts);
- the N-gram table proposing several next tokens.

Reported result: **15 minutes, ~20,000 tokens**, and a thorough answer. The judgement drawn from it: a model producing that depth "could likely do some large running tasks for agentic coding".

## 10. Reasoning models, and why more thinking is not always better

The next model, **MiniMax M2.7**, is a **reasoning model** — it thinks before answering. Its model card claims strong real-world programming (log analysis, bug troubleshooting, refactoring, code security, machine learning), system-level reasoning such as verifying root causes in databases, SRE-level decisions, and production incident recovery **under three minutes**. It is described as measuring close to a leading hosted coding model and "nearly on par" with a frontier model.

Measured on the laptop: it **maxed out the dedicated GPU memory**, ran at **24.46 tokens per second**, and generated **2,000 tokens**.

### The reasoning dial

Many reasoning models expose a **reasoning level**, but behaviour varies:

- some **respect** it;
- some **ignore** it while still showing the control.

And higher is not automatically better:

> Like people, models **overthink**. Overthinking produces over-engineered solutions and readings of your request you never intended.

So: **the default is usually right**, and "ultra high" is a deliberate choice for hard problems, not a default setting.

## 11. Offloading experts: the trick that rescues small machines

Because only a fraction of an MoE model's parameters are active, you can **split it across memory tiers**:

| Part of the model | Where it lives | Speed |
| --- | --- | --- |
| **Dense portion** (used every token) | **VRAM** | Fast |
| **Experts** (used occasionally) | **System RAM** | Slower, but only when used |

The result is the best of a bad situation: full VRAM speed for the part that always runs, system-RAM speed only for the occasional expert.

> Note: this trick is **pointless with unified memory**, where there is only one pool anyway.

The demonstration is the useful part: **GPT OSS 20B** — 20 billion parameters, **3.6 billion active** — ran on an **RTX 3070 with 16 GB of RAM**, which is roughly the bare minimum for that model. VRAM was maxed, system RAM was maxed for the experts, and it produced **20–25 tokens per second**. For that hardware, that is respectable.

## 12. Which jobs go where: a worked set of examples

| Task | Local or hosted? | Reasoning |
| --- | --- | --- |
| **Transcribe 1,000 videos** | **Local** | High volume, not urgent, works perfectly offline |
| **Plan a new feature** | **Hosted** | Complex, in-depth planning wants a frontier model |
| **Walk through your app clicking things** | **Local** | Clear steps; not something you wait on |
| **Review a client's code or data** | **Local** | Privacy is the deciding factor |
| **Work with no internet** | **Local** | Only option |
| **Summarise logs every night** | **Local** | Repeatable, unwatched |
| **Build RAG embeddings** | **Local** | Lots of data processing, no need for a high-end model |
| **A chatbot on your production site** | **Hosted** | People are waiting; it must be always on |
| **Agent swarms, large refactors** | **Hosted** | Many parallel agents need scalable compute |
| **Penetration testing your app** | **Specialised local** | Hosted models often refuse security work; local models do not |

Two of those deserve emphasis.

**"Whenever I see a repeated routine, my first thought is: this could be a good fit for a local model."** Repetition is the signal — it means the quality bar is known and the volume is high.

**The security case is subtle.** A frontier hosted model may find more vulnerabilities, but hosted models tend to **lean away from security work** at all. A specialised local model sidesteps the refusals. That is a capability argument, not a privacy one.

## 13. The harness: the part that turns a model into an agent

The model does the reasoning: it takes context in and produces a response. The **harness** is what surrounds it and provides **capabilities** — editing files, searching the web — plus the loop that uses them.

The chat UI used so far is "the bare minimum version of a harness": you can chat, perhaps attach a file, and that is about it.

### The fatal limitation of a chat window

> A chat interface **does not execute in a loop**. You ask, it answers, and **you** are the loop — you type the next request.

An agent harness automates that:

```mermaid
flowchart TD
    A[Reason<br/>model produces a response] --> B{Tool call?}
    B -->|yes| C[Evaluate and execute]
    C --> D[Feed the result back]
    D --> A
    B -->|no| E{Done, or blocked?}
    E -->|done| F[Stop]
    E -->|blocked| F
```

That cycle is the **agent loop**, and it is the same shape as the ReAct loop in the earlier harness notes. It continues until the model decides the work is finished or something prevents progress.

### Choosing a harness for local models

Two options:

| Option | Trade-off |
| --- | --- |
| A harness you already use (Claude Code, Codex) | Familiar, but tends to tie you to that vendor's ecosystem |
| A **provider-agnostic** harness | Works with hosted APIs *and* local models in one place |

The walkthrough takes the second route and installs **DeepSeek Harness** — the subject of note 05 — then adds the local model as a **custom provider**:

| Setting | Value |
| --- | --- |
| Provider type | **Custom model API** |
| Name | e.g. `Llama` |
| Base URL | the runner's top-level URL — **not** the `/models` path |
| API format | **OpenAI chat completions** |
| API key | a placeholder is fine |
| Model ID | the model's ID from the runner |
| Display name | whatever you like |
| Context window | the model's maximum |

Two details that trip people up:

- **Use the top-level URL.** The `/models` path lists models in a browser, but the harness appends its own path — so the base URL must be the root.
- **Access is per model.** Add each local model you want as its own entry, with its own context window.

He adds **MiniMax M2.7** for real work and **Qwen 3.5 0.8B** for quick tests, with the accurate prediction that the tiny model "will struggle within a harness".

> The transcript renders this model's name inconsistently — "Mixtral" in one place, "MiniMax" elsewhere. It is the same large model used earlier; MiniMax M2.7 is the consistent reading.

## 14. Two layers of settings

With a harness in front of a local runner there are now **two places** to configure things:

| Layer | Examples |
| --- | --- |
| **Runner** (the local app) | Which quantization, how much context, GPU offload |
| **Harness** | Auto-compaction, workspace, tools, permissions |

**Auto-compaction** is a harness feature: when the conversation nears the context limit, it summarises what came before so work can continue — the mechanism described in note 04.

This is a general principle for local AI: **the model is one layer, and the harness is another.** Changing the harness can change your results as much as changing the model.

## 15. Watching a small model fail, then a big one succeed

The test task, inside a workspace: *"Give me a high-level overview of the project's goals. Simplify the README to be much more concise and clear."*

### With the 0.8B model

The **trajectory** panel — a harness feature worth knowing — shows **every step**. What it reveals:

- the model attempted a **web search** instead of reading the file;
- web search is a tool that has to be **enabled separately**, so it errored;
- the model *could* read the README; it simply **chose the wrong tool**.

> That is the shape of small-model failure in agentic work: not ignorance, but **bad tool selection**. Fixing it is partly prompting, partly model choice.

### With the large model

Same workspace, new session, correct model selected. Points worth noting:

- **The first run is slow** — the model has to be loaded at the start, so the initial request takes longer than later ones.
- The trajectory shows **context injections**: it reads the README, reads a `CLAUDE.md`, has a thinking step ("the user wants me to simplify the root readme.md"), then reads another `CLAUDE.md` from a mobile folder.
- Result: the README cut from **246 lines to 60**, covering what the app does, quick start, the tech stack, database and dev scripts, and the student API — plus a summary of edits across the primary README and the desktop and mobile ones.

### Two speed observations

**~20 tokens per second is workable but slow if you are waiting.** "Perfect for background tasks" — not for a back-and-forth session. For interactive use, pick a model with a higher rate.

**Tokens per second can fall sharply as context grows.** The reason given: MiniMax M2.7 is a **full attention** model, and that architecture slows as context lengthens. Possible mitigations include reducing the **precision of the context**, at some cost in quality.

That is a good general lesson: benchmark a model with the context you will actually use, not with a short prompt.

## 16. Multimodal: images as input

Adding another model entry, this time with **images** enabled, allows a new kind of task. The demonstration:

1. attach a **JPEG of JSON data**;
2. ask: *"Please convert this to JSON and give me a table of the models."*
3. the model writes `llama-models.json`, parses and validates **eight models**, and prints a summary table.

Two things make this more than a party trick: the model ran at a **much higher tokens per second** than the big reasoning model, and the output was **structured data**, not prose — which is exactly the sort of repetitive extraction work a local model is good at.

## 17. A real workflow: local agents as software testers

This is the most substantial example in the talk, and the one with the most transferable method.

### What the local agent did

A local agent drove a real page on the presenter's site:

- click **Complete** → confirm it is marked complete;
- progress through;
- make a payment;
- close the payment window;
- reopen it;
- apply a coupon code;
- complete the payment.

This is a **prose test**: instructions written in **English**, which the agent **interprets**. It looks for specific expected results, but it also notices things nobody scripted.

> The discovered value: prose tests found issues that **scripting would have missed**, because a script checks exact buttons and exact inputs, while an agent checks intent.

The recommendation is explicitly **not** to replace scripting — rather to **add** prose tests alongside scripted ones, precisely because they are not tied to exact selectors or output strings.

### The architecture: hosted supervisor, local workers

Rather than driving a local agent by hand, the presenter used a **hosted frontier model as orchestrator** that delegates test execution to local agents:

```mermaid
flowchart TD
    H[Hosted model<br/>supervisor] -->|instructions| L1[Local agent<br/>drives browser]
    H -->|instructions| L2[Local agent<br/>drives browser]
    L1 -->|report + video| H
    L2 -->|report + video| H
    H --> R[Improve the instructions]
    R --> L1
```

The prompt states the division of labour precisely:

> Run a prose test on prod by delegating the browsing to my local model. **You are the supervisor, not the driver.** The local model decides every browser action. You build the plumbing, run it, and judge the result.
>
> … the local model is already loaded, so no need to load or unload anything.
>
> Afterwards, verify and **work only in your scratchpad — no repo edits, no commits. Prod is read only.**

That last sentence is the permission layer from notes 04–06, applied: the agent may browse production, and may write to its own scratch area, but may not change the repository.

Why this arrangement? **Cheap local models run fast and in quantity**, so you can afford many tests; the expensive hosted model is used only to write instructions and judge results. In his words, it is "like using the hosted model as an orchestrator to train a bunch of testing employees".

### Why the video output matters

The agent records **`walkthrough.mp4`** of what it did. That changes how you review:

- you do not have to trust a text summary;
- you can **see** the behaviour;
- when an agent builds something, you can require a video of the feature working instead of checking it yourself.

### Iterating on instructions

The first run **ran into issues**. The loop was:

1. run the test;
2. read where it failed;
3. ask the hosted model how to improve the **instructions** to the local agent;
4. repeat.

Crucially, "**not all of the issues are the sub agent's fault**" — sometimes the suggestion was to fix a genuine problem in the app.

Once stable, the patterns can be saved as **instruction files or skills**, so you do not re-explain them every time. That is the cost-for-token trade: **pay once to set it up, save tokens forever after.**

The same pattern generalises: the presenter also drives **Codex workers from Claude** — Claude writes the issue cards, Codex implements them.

### When to run these tests

| Trigger | Why |
| --- | --- |
| **Before a commit or deploy** | Catch a regression synchronously |
| **On feature changes** | Run the tests for the affected area |
| **Key end-to-end paths** | Payments, authentication — the things that must never break |
| **Recurring (daily/weekly)** | Verify behaviour without a human remembering |

Not every test on every deploy: the set can grow expensive and slow, so keep a critical subset always-on and run the rest selectively.

## 18. A second real workflow: local transcription at scale

The final example is a pipeline rather than a session.

**The task:** turn video files into text. The output serves two purposes — **captions** attached to the videos, and, more interestingly, **RAG** over the content.

**The tool:** **Whisper**, running locally.

**The scale:** over **a thousand videos** processed, so the site knows what every lesson contains.

**The pipeline:**

```mermaid
flowchart LR
    U[New upload] --> F[Flagged: needs processing]
    F --> W[Local worker]
    W --> T[Transcribe with Whisper]
    T --> Up[Upload transcript]
    Up --> Done[Available for search + captions]
    C[Content changes] --> F
```

Content that changes is **re-flagged**, so the retrieval index never drifts out of date.

**What it enables:** site search returns transcript matches (searching "DSH" surfaces the phrase from a video), and a chat agent can answer "where can I learn about DSH?" with the recommended video **and the timestamp** — 2 minutes 14 seconds — into the lesson.

That is the local-AI argument in miniature: a thousand transcriptions would be an unpleasant API bill and a privacy question; locally it is a background job.

## 19. Summary

- **Local AI trades capability and speed for privacy, cost, and control.** It is not a replacement for hosted models; it is a second tool.
- **Classify the work**: private, repetitive, long-running, offline → local. Complex planning, frontier reasoning, always-on production → hosted.
- **Memory is the binding constraint.** The model and its context both live in memory, and fitting the model **in VRAM** is what makes it pleasant to use.
- **Memory speed changes speed, not quality.** A slow model can still give the best answer on your machine.
- **Read model pages properly**: format (GGUF), parameter count, **quantization** (Q4_K_M), **active** parameters for MoE, and any architecture trick like an on-disk N-gram table.
- **Quantization is the enabler**: 4 bits per parameter is why a 177B model runs locally at all, and a strong model at 4 bits beats a weak model at full precision.
- **MoE changes the economics**: a bigger brain at a similar per-token cost, and experts can be **offloaded** to system RAM while the dense part stays in VRAM.
- **Context: enough, not maximum.** ~750 tokens per 1,000 words, ~7,000 tokens for a 1,000-line file, and leave headroom.
- **The harness is half the system.** A chat window does not loop; an agent harness does. With a local runner you get **two layers of settings**.
- **Fallback is fine.** If you use both, a provider-agnostic harness lets hosted and local models share one workflow.
- **Best patterns**: prose tests that interpret English instructions, a hosted supervisor delegating to cheap local workers, video as evidence, and Whisper transcription feeding RAG.

## Review questions

1. What does "running AI locally" change about where your prompts go?
2. Give the four data-related reasons local processing matters.
3. What is data gravity, and why does it push work toward local processing?
4. Name the three costs of local AI, and explain the contention one.
5. Sort these between local and hosted: nightly log summaries, feature planning, client code review, production chatbot, offline work, agent swarms.
6. What does the speaker mean by saying the future is hybrid?
7. What is VRAM, and why does it dominate the hardware conversation?
8. What is unified memory, and what does it make possible that a consumer graphics card cannot do?
9. What is the trade-off of unified memory, and when does it not matter?
10. Why does pressing "play" on a model matter for everything else you want to run?
11. What three live numbers does the chat show, and what is each for?
12. Why can a slow model be a better choice than a fast one?
13. A 734 MB model becomes 13 GB when you raise context. What changed, and what did not?
14. What does the Hugging Face hardware calculator do, and which two filters matter first?
15. Why is download count a misleading signal in both directions?
16. Decode `Q4_K_M`. What does each part mean?
17. Why does a lower-bit quantization usually beat a smaller model at higher precision?
18. What does a parameter actually store, and what does quantizing it give up?
19. Explain a mixture-of-experts model in three sentences, using the 30B/3B example.
20. Why is the per-token cost of an MoE model lower than its parameter count suggests?
21. What is an N-gram embedding table, where does it live, and why does that matter for memory?
22. Why is the download size not the memory requirement?
23. Give the token rule of thumb for words, and the measured figure for a 1,000-line code file.
24. What context length does agentic coding need, and why is 8K not enough?
25. Why does the speaker cap a 1-million-token hosted model at 300,000?
26. What two things consume memory when a model runs?
27. What determines tokens per second, and what does it *not* determine?
28. Why is fitting the whole model in VRAM the practical goal?
29. What does "offloading" mean, and which part of an MoE model goes where?
30. Why is offloading pointless with unified memory?
31. What hardware ran a 20B model at 20–25 tokens per second, and how?
32. What is a reasoning model, and why is "ultra high" reasoning not always best?
33. What is overthinking, and what does it produce?
34. Why is a chat window "the bare minimum harness"?
35. What exactly does a chat window fail to do, and what is the fix called?
36. Describe the agent loop and its two exit conditions.
37. Why does a provider-agnostic harness matter more with local models than with hosted ones?
38. Why must the base URL be the root rather than the `/models` path?
39. Which two layers of settings exist once a harness runs a local model, and give an example from each.
40. What is auto-compaction, and why is it a harness feature rather than a model one?
41. What did the 0.8B model do wrong, and what does that reveal about small models in agentic work?
42. Why is the first request to a freshly loaded model slower?
43. Why did tokens per second fall during the long run, and what might mitigate it?
44. What can a local model do with an image that is more than a novelty?
45. What is a prose test, and why does it find things scripting misses?
46. Why is a prose test not a replacement for scripted tests?
47. Describe the supervisor/worker architecture, and say who does what.
48. Why is "prod is read only" in the prompt an example of a permission layer?
49. What is gained by recording video of the test rather than reporting text?
50. Why is "not all issues are the sub agent's fault" an important debugging principle?
51. When should these tests run, and why not all of them every time?
52. What did Whisper enable, at what scale, and what two things consume the transcripts?
53. How did the pipeline keep the retrieval index from going stale?

## Glossary

| Term | Meaning here |
| --- | --- |
| **Active parameters** | The subset of an MoE model's parameters used for each token |
| **Agent loop** | Reason → act → observe → repeat, until done or blocked |
| **Context** | Everything the model can see at once: conversation, files, its own output |
| **Context length** | The ceiling on how much the model can hold at once |
| **Dense model** | A model that uses every parameter for every token |
| **GGUF** | The file format local runners use for quantized models |
| **Harness** | Software around the model that adds tools and the loop; a chat UI is the minimal case |
| **MoE** | Mixture of experts: a router sends each token to a few experts rather than the whole model |
| **N-gram embedding** | A lookup table kept on disk instead of in active memory, shrinking the resident model |
| **Offloading** | Moving part of the model out of VRAM into system RAM or disk |
| **Parameter** | A number inside the model; the count is a rough measure of its size |
| **Prose test** | A test written in English for an agent to interpret, rather than a script with exact selectors |
| **Quantization** | Storing each parameter with fewer bits (e.g. 4) to shrink the model |
| **RAG** | Retrieval augmented generation: answer from fetched content instead of guessing |
| **RAM** | System memory; slower than VRAM |
| **Reasoning model** | A model that produces deliberation before its answer; the visible part may or may not be configurable |
| **Router** | The part of an MoE model that chooses which experts handle a token |
| **Token** | The unit models read and bill in; roughly three-quarters of a word |
| **Tokens per second** | Generation speed; set by model size and memory speed |
| **Unified memory** | One memory pool shared by CPU and GPU, allowing very large GPU allocations |
| **VRAM** | Memory on the graphics card; the fast place to run a model |
| **Whisper** | OpenAI's speech-to-text model, usable locally for transcription |

## Related notes

- [04 — AI Harness: An In-Depth Explanation](04%20-%20AI%20Harness%20-%20An%20In-Depth%20Explanation.md) — why a chat window is the minimum harness, and what the agent loop adds.
- [05 — DeepSeek Harness: Agentic AI Crash Course](05%20-%20DeepSeek%20Harness%20-%20Agentic%20AI%20Crash%20Course.md) — the harness used here to run local models, and its Ollama setup in particular.
- [06 — MCP Crash Course](06%20-%20MCP%20Crash%20Course%20-%20Everything%20You%20Need%20to%20Know.md) — how the tools a local agent needs (browser, files, search) are exposed to it.
- [01 — How an AI Model Uses a Computer](01%20-%20How%20an%20AI%20Model%20Uses%20a%20Computer.md) — the tool-call loop a local agent runs, and why its speed and context budgets matter.

## Source

- Video: *Local AI Full Course for Beginners - Get started with Local AI Models*, transcript supplied by the reader. The teaching order is followed above; the closing subscribe request and resource links are omitted.
- The video is produced in partnership with a laptop manufacturer, and the hardware endorsement is the speaker's. Specifications, timings, token rates, and model-card claims are reported as stated, not independently verified.
- Two transcript slips are noted where they occur: Qwen attributed to Anthropic, and MiniMax M2.7 rendered as "Mixtral". Model names and versions in this space change quickly.

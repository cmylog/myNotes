---
tags:
  - ai-agents
  - codex
  - tooling
  - workflow
  - beginner
source: "Master 96% of Codex in under 35 minutes (video transcript supplied by the reader)"
created: 2026-12-16
status: evergreen
part: 8
---

# 08 — Master 96% of Codex: 18 Core Concepts

## Main idea

Codex is not just a chat window that answers questions. It is an **agent harness**: software wrapped around a language model that gives the model a workspace, files, tools, memory, rules, permissions, and a loop for taking action. The model supplies the reasoning; the harness supplies the hands and the environment.

This note organises the 18 concepts from the talk into four groups:

1. **Foundations** — projects, `AGENTS.md`, the agent loop, and `/goal`.
2. **Environments** — local versus cloud, worktrees, and the `.codex` folder.
3. **Control and customisation** — models, effort, permissions, skills, `.agents`, and plugins.
4. **Tools and scale** — the browser, sites, subagents, scheduled tasks, and voice mode.

The "96%" in the title is a shorthand for the core set: learn these ideas and most day-to-day Codex work becomes understandable. The exact interface, model names, prices, and limits will change. The concepts are the durable part.

> **A note on names and numbers.** The recording describes a snapshot of Codex with model names such as GPT-6 Astra and 5.6 Terra, plus specific prices and limits. Treat those as examples of how the pricing model works, not as permanent facts. Always check the current app for the real numbers.

## The 18 concepts at a glance

| # | Concept | Question it answers | Part |
|---|---|---|---|
| 1 | Projects | How does Codex remember my work and my context? | Foundations |
| 2 | `AGENTS.md` | What rules should Codex follow every time? | Foundations |
| 3 | Agent loop | How does Codex actually get work done? | Foundations |
| 4 | `/goal` | How do I give Codex a mission instead of a single instruction? | Foundations |
| 5 | Local vs cloud | Where do the files and the work actually live? | Environments |
| 6 | Worktrees | How can I experiment without disturbing the main project? | Environments |
| 7 | `.codex` | Where do Codex settings and app data live? | Environments |
| 8 | Models | Which model should I use, and what does it cost? | Control |
| 9 | Effort | How hard should the model think about this task? | Control |
| 10 | Permissions | How much freedom should Codex have? | Control |
| 11 | Skills | How do I teach Codex a repeatable workflow? | Control |
| 12 | `.agents` | Where are skills stored, and how portable are they? | Control |
| 13 | Plugins | How does Codex connect to my other apps? | Control |
| 14 | Browser | How can Codex use websites and logged-in accounts? | Tools |
| 15 | Sites | How do I publish something Codex built? | Tools |
| 16 | Subagents | How can Codex split work across several workers? | Tools |
| 17 | Scheduled tasks | How can Codex work on a schedule without me? | Tools |
| 18 | Voice mode | How can I run all of this by talking? | Tools |

## Part 1 — Foundations

### 1. Projects

#### The problem a project solves

A normal chat with a language model starts fresh. You ask a question, get an answer, and the next conversation may know nothing about you, your business, your code, or what you were doing last week. You end up re-explaining the same background over and over.

A **project** in Codex solves that by tying the conversation to a real folder on your computer. The project is not a mysterious database inside the app. It is a **collection of folders and files**. When Codex works inside that project, it can read those files, follow the rules in them, and build up knowledge about the work.

In the talk, the main example is a project called **Herk 2**, described as a personal "AI operating system". That project contains rules about the owner, credentials and configuration, notes about active projects, YouTube content, and much more. Because all of that lives in one project, a new chat can ask, "What have we been working on this month?" and receive a real summary instead of a generic answer.

The summary in the demonstration covered themes such as:

- improving the Herk 2 system and an AI operating system
- YouTube content and strategy
- testing AI models and building demos
- apps and product experiments
- websites and branding
- business operations

The point is not that the model has a magical memory. The point is that the **project supplies the context**: files, previous chats, and the rules that tell Codex where to look.

#### Why this feels like a co-founder

Once a project contains enough of your work, the interaction changes. You are no longer asking a stranger a one-off question; you are working with something that knows the vocabulary of your business, the state of your projects, and the way you like things done. The speaker describes this as the difference between "an AI chatbot" and "a co-founder" or "a personal assistant."

That framing is useful, but keep it grounded: the assistant is only as good as the files and context you give it. A project with messy, outdated, or missing information will produce confident but poorly informed work.

#### Practical habits

- **One project per meaningful area of work.** A business, a product, a client, or a large body of content can each be a project. Avoid dumping unrelated work into one giant folder.
- **Keep the important context in files.** Rules, decisions, project status, style guides, and reference material should live in the project rather than only in your head.
- **Use chats for tasks; use the project for continuity.** A chat is a conversation. The project is the durable environment around it.
- **Check what Codex can see.** If a file is outside the project folder, do not assume it is part of the context.

#### Common mistake

Treating a project as "just a chat folder" and never organising it. The project becomes valuable when its files are deliberate: a rules file, a status file, reference documents, and the actual work. Random files create noise and make the agent slower and less accurate.

### 2. `AGENTS.md`

#### What the file is

`AGENTS.md` is a plain **Markdown** file. The `.md` extension simply means Markdown: text with lightweight formatting such as headings, lists, and bold words. It is not code and does not require a special editor.

The file sits in the project and contains the **rules for that project**. Codex reads it before it reads your message. The rough sequence is:

```text
You send a message
        │
        ▼
Codex reads AGENTS.md
        │
        ▼
Codex reads your message
        │
        ▼
Codex responds and starts working
```

Because the rules are loaded first, they shape everything that follows. The speaker calls this "the ground rules for the project."

Each project can have its own `AGENTS.md`. A project about video editing can have different rules from a project about trading or client work. The file is scoped to the folder it lives in, not to every project on the computer.

#### What goes inside

A useful `AGENTS.md` answers questions such as:

- **Who is the agent here?** What role should it play?
- **What is the main goal?** For example: "Help me spend less time on operations so I can focus on making videos."
- **How should we work together?** Communication style, level of detail, when to ask before acting.
- **What safety rules apply?** What may it touch on the desktop, what must it never do, what needs approval.
- **Where is everything?** A routing map from topics to folders and files.

A simplified, illustrative structure:

```markdown
# Who you are

You are the assistant for this project. Your job is to help me ship work
without taking over decisions that belong to me.

# Core operating rules

- Prefer small, reversible steps.
- Explain what you are about to change before changing it.
- Do not invent facts; say when something is unknown.
- Keep responses short unless I ask for depth.

# Safety

- Never delete files outside this project without asking.
- Ask before spending money or sending anything to another person.
- Do not expose secrets in logs or chat.

# Routing map

- Business notes: `wiki/business/`
- Brand and voice: `wiki/voice/`
- Active projects: `projects/`
- Course material: `wiki/courses/`
- Archived work: `archive/`
```

This is an example, not a template copied from the recording. The principle is what matters: put the information Codex should know **every single time** into the file.

#### The routing map

The routing section is especially important for a large project. A project can contain hundreds or thousands of files. Without a map, the agent has to search blindly. With a routing map, it knows that business questions belong in the wiki, brand voice lives in one folder, active projects live in another, and old work is archived.

Think of it as the table of contents for a building: it does not contain the rooms, but it tells you which floor to visit. The map reduces wasted searching and makes answers more consistent.

#### What not to put in `AGENTS.md`

- **Secrets.** API keys, passwords, and private tokens should not be pasted into a rules file that may be read, copied, or committed.
- **A giant dump of every document.** The file is for durable rules and navigation, not for storing the entire knowledge base. Link to the documents instead.
- **One-off instructions.** "Rename this file tomorrow" belongs in the chat, not in permanent project rules.
- **Contradictory rules.** If one line says "always ask" and another says "never ask," the agent has to guess. Keep the rules coherent.

#### Migrating from Claude Code

If a project was built with Claude Code, it may already have a `CLAUDE.md` file and a `.claude` folder. The concepts are similar:

- copy `CLAUDE.md` to `AGENTS.md` (or ask Codex to do it),
- copy skills and settings into the `.agents` structure,
- ask Codex to inspect the project and "make it Codex-ready."

The important idea is that the project's knowledge should live in **local files** that any agent harness can read, rather than being locked inside one vendor's product. That makes the setup portable.

> **Filename note:** the conventional name is `AGENTS.md` in capitals. Some systems are case-sensitive; using the conventional spelling avoids confusion.

### 3. The agent loop

#### Harness and loop

Tools such as Codex, Claude Code, and other coding agents are called **agent harnesses**. A harness wraps a model with tools and a control loop. The **agent loop** is the repeated cycle of:

1. **Think and reason** about the request.
2. **Choose a tool or action** — read a file, run a command, search the web, call an API.
3. **Observe the result.**
4. **Decide what to do next.**
5. Repeat until the task is done, then **respond**.

A single answer may hide many loops. In the interface, a message might say "worked for 25 seconds." Expanding that message shows the reasoning and the commands that ran during those seconds.

#### A concrete example

The speaker asks Codex to summarise what was worked on in the past month. Behind the scenes, the agent might:

1. read `memory.md`, a file of remembered context,
2. look through previous chats,
3. inspect project notes and task lists,
4. run commands to gather dates and file names,
5. combine the findings into a summary.

The user sees the summary. The loop is where the work happened.

In another example, the user asks for three funny comments from the most recent YouTube video. The agent:

1. reasons that it needs the latest upload,
2. finds the relevant tool or command for YouTube,
3. fetches the video data and comments,
4. selects three comments,
5. returns them.

The visible steps are a teaching tool. Watching which files and commands the agent reaches for tells you how it understands the project and where its context is thin.

#### Why the loop matters

- **It explains latency.** A long "thinking" period usually means multiple tool calls, not that the model is stuck.
- **It explains errors.** If the agent read the wrong file, the mistake happened in an early loop step and propagated.
- **It suggests better instructions.** If the agent keeps searching the wrong folder, add a routing line to `AGENTS.md`.
- **It shows where permissions apply.** Every tool call in the loop is a point where the harness can ask for approval or block an action.

The loop is also why an agent can recover from some failures: if one approach fails, it can observe the error and try another. That persistence becomes much more visible with `/goal`.

### 4. `/goal`

#### What a goal is

A normal message asks for a result now. A **goal** tells the agent to keep pursuing an objective until it is achieved. In Codex, `/goal` sets a goal that the agent continues to work toward, rather than stopping after one attempt.

The behaviour is intentionally persistent. If the agent hits a roadblock, it can try a different route, retry, or gather more information. The user is not required to babysit every step.

#### Objective versus subjective goals

Goals work best when "done" is easy to recognise.

**Objective goal:**

> Work until you have pulled in 257 sources, then write the report.

There is a clear finish line: 257 sources and a report. The agent can check its own progress.

**Subjective goal:**

> Keep going until you are fully satisfied that this is good.

This can still work, but "satisfied" is a judgement. The agent decides when it feels done, which may not match your standard. The more objective the goal, the more reliable the stopping condition.

A useful pattern is to combine both:

> Produce a report from at least 257 sources. Before finishing, verify every factual claim against a source, and take screenshots of the final layout to confirm it renders correctly.

Now there is a measurable target plus a verification step.

#### The motion-graphics example

In the talk, the goal was used to create motion graphics for a YouTube video about the 18 Codex concepts. The request described:

- one intro scene,
- 18 cards, one per concept,
- a consistent visual style,
- a finished set of animations.

The agent worked through the task and reported that it had finished and **visually checked** the result by taking screenshots. That last part matters: the goal included verification, not just generation. The output was not accepted merely because files existed; the agent looked at what it had made.

#### The "give a goal and get out of the way" principle

Modern models are good at sustained work. Micromanaging every step can prevent them from using their strengths: planning, trying alternatives, and checking their own output. When the task is not extremely risky, a clear goal plus room to work often produces better results than a stream of small instructions.

That is a principle, not a licence to remove all supervision. For work involving money, private data, destructive file operations, or public posting, keep approvals and verification in place. "Get out of the way" applies to low-risk creative and research work, not to irreversible actions.

#### Common mistakes with goals

- **Vague finish lines.** "Make it good" gives the agent no way to know when to stop.
- **No verification step.** The agent may declare success without checking the result.
- **Conflicting constraints.** "Make it fast, exhaustive, and under two minutes" may force the agent to guess which constraint matters most.
- **Unbounded scope.** A goal that can expand forever will consume time and usage. Set boundaries.

## Part 2 — Environments

### 5. Local versus cloud

#### What "local" means

**Local** means the files and processes exist only on the machine you are using right now — your laptop or desktop. They are not automatically available to anyone else.

A simple analogy: a Word document saved only on your laptop is local. If you forget to email it to yourself, you cannot open it on another computer. A Google Doc is in the cloud: it lives on a server and is reachable from anywhere with the right account.

In the demonstration, the project files are local, even though a sync service such as OneDrive may copy them to cloud storage at times. The working copy and the agent's file access are still on the local machine.

#### Localhost

When Codex builds a small website or preview, it may serve it at an address like:

```text
http://127.0.0.1:8008
```

- **127.0.0.1** is the loopback address: "this same computer."
- **8008** is the **port**, a numbered door on that computer.

A **localhost** address is not a public website. If you send that URL to a friend, their browser looks for a server on *their* machine, where nothing is running. This is why "look what I built" posts that contain only localhost links are not actually shareable.

#### Local versus cloud sessions

Codex can run a session locally or in a cloud sandbox.

| Aspect | Local | Cloud |
|---|---|---|
| Where files live | On your machine | In a remote sandbox |
| File access | Can edit files, downloads, desktop, and other local folders within the permissions you grant | Works with the files available in the sandbox |
| Model and permission controls | Available in the session | The interface may hide some controls because the environment is managed remotely |
| Availability from other devices | Possible through remote access while the machine is on | Designed to be reachable remotely |
| Best for | Work that needs your real files and desktop | Work that should run independently of your computer |

The speaker says they rarely use cloud sessions because a local session with the machine left on feels cloud-like, especially with remote access from a phone. That is a personal workflow, not a rule. Cloud sessions are useful when you want work to continue without depending on your local machine.

#### Remote access

The ChatGPT mobile app can connect to local Codex sessions through a **remote** view. While the computer is on, the phone can:

- see existing Codex chats,
- send a message into a chat,
- ask the agent to find a local file and email it,
- continue work while away from the desk.

This blurs the line between local and cloud: the work is still local, but control is remote. The limitation is obvious — if the machine is off or offline, remote access to those local files stops.

### 6. Worktrees

#### The idea

A **worktree** is a separate working directory attached to the same Git repository. It lets you check out a different branch in a different folder, so you can work on two versions at once without switching back and forth.

The talk describes it more simply: Codex can create a **copy of the project to work in parallel**. If you want to try a risky change, experiment with a new onboarding flow, or test an idea without disturbing the main branch, you do it in a worktree. If the experiment works, you merge it back. If it fails, the main project was never touched.

#### Why teams use them

Imagine several developers sharing a `main` branch. One developer wants to redesign the onboarding flow, which will take days and may break things. Working directly on `main` would block or confuse everyone else. A worktree gives that developer an isolated checkout where they can commit freely; the changes reach `main` only when they are ready.

A useful analogy is a drafting table versus the master blueprint. You can experiment on a copy of the drawing without erasing the approved original.

#### When you need one

- You are changing software and want to isolate an experiment.
- You want to compare two approaches side by side.
- You are working with a team and must not disturb the shared branch.
- Codex suggests one because a task looks risky or long-running.

For pure knowledge work — writing, research, planning — worktrees rarely matter. The speaker says they hardly use them outside software work. But the interface may show a `master` branch or other worktrees, and Codex may create one automatically, so it is worth recognising the term.

#### Common misunderstanding

A worktree is not a full duplicate of the repository's history. It is a linked checkout that shares the same Git repository. The practical effect for the user is similar — an isolated place to work — but the storage and merge behaviour are Git concepts, not a manual copy-paste.

### 7. `.codex`

#### Two scopes

The `.codex` folder holds Codex settings and application data. It can exist in two places:

1. **Project scope** — inside a particular project, affecting only that project.
2. **User or global scope** — under your user account, affecting Codex everywhere.

This distinction between **project scope** and **user scope** is one of the most useful ideas in the whole list. A setting that only makes sense for one repository should not leak into every other project, and a personal preference should not have to be repeated in every project.

#### What it can contain

- **`config.toml`** — local configuration in TOML format, a readable key-value configuration language.
- **agents** — agent definitions or related configuration.
- **workflows** — reusable procedures.
- **memories** — remembered context.
- **sessions** — session data.
- **automations** — scheduled or automatic behaviour.

The exact contents depend on the version and on which features are enabled. The important point is that `.codex` is where local settings and app data live, not a folder you must curate daily.

#### How to think about it

| Scope | Lives | Applies to | Example use |
|---|---|---|---|
| Project | Inside the project folder | That project only | A workflow specific to one codebase |
| User / global | Under your user account | Every Codex session | A personal preference or global automation |

If something behaves differently only in one project, check the project `.codex`. If it follows you everywhere, check the global one.

#### When in doubt, ask Codex

Codex can search its own documentation and explain where a setting belongs. A practical question is:

> "Should this setting live in the project `.codex` or the global one? Show me the file and the change."

That is often faster and safer than guessing, especially because the folder's contents and format can change between versions.

## Part 3 — Control and customisation

### 8. Models

#### Choosing a model

When you start a chat, you choose a model. You can also switch models between messages: send one message with a strong model, switch to a cheaper one for follow-up work, and switch back if needed.

Different models have different strengths, speeds, and prices. In the recording, the lineup is described roughly as:

- **GPT-6 Astra** — the strongest and most expensive.
- **5.6 Soul** — cheaper than Astra but more expensive than Terra.
- **5.6 Terra** — the cheapest of the three mentioned.

These names are a snapshot. The durable lesson is that model choice is a **trade-off**, not a status symbol. Use the smallest model that reliably does the job.

#### API pricing versus subscription usage

Two different billing ideas appear in the talk, and mixing them up causes confusion.

**API pricing** applies when a program calls the model directly. It is billed per **token**, usually quoted per one million tokens. In the example:

| Model | Input price per 1M tokens | Output price per 1M tokens |
|---|---:|---:|
| Astra | $10 | $50 |
| Lower-tier models | Less | Less |

**Subscription usage** applies when you use Codex through a plan. You pay a monthly amount, and the plan gives you a usage allowance. The allowance is consumed faster by stronger models and higher effort. If you exceed the weekly limit, you may need to buy extra credits.

The speaker illustrates the value gap: a $200-per-month plan could provide far more than $200 worth of inference at API rates if the full weekly allowance is used. That is the economics of a subscription: the provider bundles usage rather than charging per call. The exact numbers are illustrative and will change.

#### What a token is

A **token** is the unit models read and bill in. A rough rule of thumb:

- about **4 characters** per token,
- or about **three quarters of a word**.

Punctuation can be its own token. A sentence is not split neatly on spaces; the tokenizer breaks text into pieces that are efficient for the model.

An **input token** is anything fed into the model: your prompt, a document it reads, a PDF, file contents, previous conversation. An **output token** is anything the model produces: the answer, and also its reasoning or internal work that is billed as output.

Output tokens usually cost more than input tokens because generating text is more computationally expensive than reading it. This is why long reasoning sessions and long answers can consume a budget quickly.

#### Practical model strategy

- Use a strong model for planning, difficult debugging, or high-stakes decisions.
- Use a cheaper model for routine summaries, simple edits, formatting, and research collection.
- Switch mid-conversation instead of restarting when the task changes.
- Watch the usage indicator if you are on a limited plan.
- Do not assume the most expensive model is always necessary. For writing an email, a cheaper model is usually enough.

### 9. Effort

#### What effort controls

Within a model, there is often an **effort** setting. It controls how much work the model spends on a response. Typical levels range from low through medium and high to extra high, with some interfaces offering an "ultra" level that may require broader permissions because it can act more autonomously.

Higher effort generally means:

- more reasoning and planning,
- better handling of complex or ambiguous tasks,
- more tokens consumed,
- higher cost and slower responses.

Lower effort means faster, cheaper answers that may be sufficient for simple work.

#### Why benchmarks show different results for the same model

When a new model is published, benchmark charts sometimes label the same model at different effort levels. One bar might be "low," another "medium," another "high." That is not a mistake: the model is being tested under different amounts of thinking. A model at high effort can outperform the same model at low effort, at a higher cost.

#### Matching effort to the task

Using maximum effort for everything is wasteful, like hiring a team of architects to write a shopping list.

- **Low or medium** — routine writing, formatting, simple lookups, short summaries.
- **High** — multi-step coding, careful research, debugging, planning.
- **Extra high or ultra** — difficult problems where the extra reasoning is worth the cost, and where the task is safe enough for more autonomy.

The speaker's own habit for general knowledge work is a mid-tier model at medium effort, reserving the strongest settings for work that genuinely needs them.

#### Fast mode

**Fast mode** makes the model respond faster — described as roughly 1.5× speed — but consumes more usage. It is useful when latency matters, such as a live conversation or a quick iteration loop. It is not free; the extra speed is paid for in allowance.

### 10. Permissions

#### The three broad modes

Permissions decide how much Codex may do without asking. The talk describes three practical levels:

1. **Full access** — often called "YOLO mode." Codex does not stop for routine permission questions. It can act autonomously. This is fast and convenient, but risky.
2. **Ask for approval** — Codex asks before editing external files and before using the internet. This is the most controlled mode.
3. **Approve for me** — Codex proceeds on ordinary actions but asks when it detects something unsafe, such as deletions or certain API calls.

The exact labels and behaviour vary by version. The underlying trade-off is always the same: **autonomy versus control**.

#### Why start with approval

If you are new to agents, "ask for approval" is a useful training mode. You see each action the agent wants to take:

- which command it wants to run,
- which file it wants to edit,
- when it wants to open a browser or use the network.

That teaches you what the agent loop looks like in practice. After you understand the patterns, you can loosen permissions for low-risk projects.

#### Granular control

For finer rules, Codex can be asked to configure restrictions in the `.codex` settings. Examples:

- never run a particular destructive command,
- block access to a folder,
- require approval for a specific API,
- prevent publishing or spending money.

These are guardrails, not absolute guarantees. A rule written in a configuration file is safer than a polite request in a prompt, but you should still verify critical protections and avoid giving an agent credentials it does not need.

#### A sensible default

Use the least freedom that lets the task succeed. A writing task does not need permission to delete files. A research task may need internet access but not access to your entire home directory. Permission scope should follow the task.

### 11. Skills

#### The recipe analogy

A **skill** is a reusable workflow: a recipe that teaches Codex how to do something the same way every time.

The analogy in the talk is chocolate-chip pancakes. The first time, you follow a recipe and get a good result. If the pancakes burn, you adjust the recipe — "cook 30 seconds less on each side" — and try again. The recipe improves, and the next batch is better. A skill works the same way: you do a task once, capture the steps, run it again, and refine the instructions based on what went wrong.

#### What skills solve

Without a skill, every request starts from scratch. You explain the format, the tone, the steps, and the exceptions again. With a skill, the instructions are stored once and invoked by name.

Examples from the talk:

- a YouTube description skill,
- a timestamps skill,
- a LinkedIn post skill,
- an X article skill,
- an "X article from video" skill,
- a formatting skill for X articles.

Together, these skills turned a raw video file into a description, timestamps, a LinkedIn post, and a formatted X article with a thumbnail, title, and screenshots. Each step used a skill that had been taught and refined.

#### Invoking a skill

There are two common ways:

1. **Natural language** — "Use the YouTube description skill for this video."
2. **Slash command** — a short command such as `/audit` or `/3d-brain` that runs a named skill.

Natural language is convenient when you do not remember the exact name. Slash commands are faster and more precise for skills you use often.

#### Anatomy of a skill

A skill is usually a Markdown file, often named `SKILL.md`, with two parts:

1. **Metadata** — at minimum a name and a description of when to use it. The agent reads this to decide whether the skill is relevant.
2. **Instructions** — the actual procedure: rules, steps, examples, and references.

A short example:

```markdown
---
name: youtube-description
description: Write a short description for a YouTube video from an outline.
---

# YouTube description

- Keep it to two to four sentences.
- Write in paragraph form.
- No bullet points.
- No em dashes.

## Process

1. Read the video outline.
2. Identify the core topic.
3. Write one short paragraph that explains what the viewer will learn.
```

A skill can be this short. Others are much longer, with detailed criteria and many steps.

#### Skills can reference other material

A skill can point to:

- another skill,
- an agent definition,
- a Python script,
- a style guide or context file.

For example, an X article skill might reference a voice guide and a formatting guide. This keeps the main instructions readable while still giving the agent the detailed rules it needs.

#### Skills versus `AGENTS.md`

They solve different problems:

| File | Purpose | Loaded when |
|---|---|---|
| `AGENTS.md` | Permanent rules and routing for the project | Before every message |
| A skill | A specific repeatable procedure | When the task matches the skill |

`AGENTS.md` says "here is how we work here." A skill says "here is how to perform this particular job."

#### Improving a skill

The feedback loop is the point. After a run, say what was good and what was not, then ask Codex to update the skill. Over time the skill encodes your preferences and stops making the same mistakes. A skill that is never revised is just a saved prompt; a skill that is revised becomes a reliable process.

### 12. `.agents`

#### What the folder holds

`.agents` is the folder where agent-related assets live, most importantly **skills**. It is similar in spirit to `.codex`, but it stores different things:

- `.codex` — settings, configuration, sessions, memories, automations.
- `.agents` — skills and related agent assets.

A typical layout:

```text
.agents/
└── skills/
    ├── youtube-description/
    │   └── SKILL.md
    ├── x-article/
    │   └── SKILL.md
    └── audit/
        └── SKILL.md
```

#### Project versus global skills

Like `.codex`, `.agents` can be scoped:

- **Project-level** — skills that only make sense for one project.
- **User/global-level** — skills available in every project.

A company-specific formatting skill belongs in the project. A personal writing style that you use everywhere belongs in the global folder.

#### Why this structure is portable

Skills are just Markdown files in folders. That means they are not locked to one vendor's product. If you move from Claude Code to Codex, or use another harness later, the files can often be copied or adapted. The talk describes migrating from Claude Code by copying `CLAUDE.md` to `AGENTS.md` and moving skills and settings into `.agents`.

The broader principle: **own your context in local files**. Prompts and workflows stored in a portable folder are an asset you keep; workflows trapped in a single app's interface are harder to move.

#### Skills can be nested and composed

A skill can reference other skills, agents, scripts, or context files. That allows a small library of focused skills to combine into a larger workflow. For example:

```text
video-to-x-article
  ├── uses youtube-description
  ├── uses timestamps
  ├── uses x-article-format
  └── references voice-guide.md
```

This is easier to maintain than one enormous prompt that tries to do everything.

### 13. Plugins

#### What a plugin is

A **plugin** connects Codex to another app or service. Instead of manually wiring an API, you install the plugin and sign in once. The plugin handles the connection.

The plugin library in the demonstration includes tools such as:

- Alpaca (trading),
- Gmail,
- ClickUp,
- Clay,
- Google Drive,
- GitHub,
- Canva,
- LinkedIn,
- and many more.

They are grouped into categories such as creativity, developer tools, business and operations, data analytics, and communication. The library keeps growing.

#### Why plugins are easier than raw APIs

Connecting a service manually usually means:

1. creating an API key,
2. storing it in an environment file,
3. writing or configuring the request,
4. handling authentication errors,
5. managing scopes and permissions.

A plugin reduces that to a sign-in flow. For common services, that is a large time saving, especially for non-developers.

#### When there is no plugin

If a service has no plugin, you can still connect through an API key in a `.env` file, or through another integration mechanism such as an MCP server. The plugin is a convenience layer, not the only path.

#### Plugins versus skills

- A **plugin** gives Codex access to an external service.
- A **skill** teaches Codex a procedure.

A YouTube plugin might let Codex read your channel data. A YouTube description skill tells it how to write the description. You often need both: access plus know-how.

## Part 4 — Tools and scale

### 14. Browser

#### What it is

Codex includes a **browser** that the agent can control. This is not just a preview window; the agent can navigate, click, type, and read pages. It is useful when a service has no plugin or API, or when the task genuinely requires using a website.

#### Saved logins

When you log into a site inside the Codex browser, the session can be saved. That means the agent can later act inside your account without asking you to log in again.

In the demonstration, the browser is used to open a community platform (referred to as "school.com" in the transcript, most likely the Skool community platform). Because the account is already logged in, Codex can help manage communities, pull reports, or make posts.

This is powerful and sensitive. A saved login is a credential. Only use it for accounts and actions you are comfortable delegating, and review what the agent is about to do before it posts or changes anything important.

#### When to use the browser

- There is no plugin or API for the service.
- The task depends on a visual interface.
- You need to read a page that is not available through an API.
- You want the agent to perform a workflow in a web app.

#### The Canva example

In the talk, Codex opens Canva, uses the drawing tools, and creates a picture based on a photo of the speaker. The result is described as surprisingly good. The example is playful, but it demonstrates two capabilities:

1. **Vision** — the agent can interpret an image.
2. **Browser control** — the agent can use a visual tool, not just read text.

#### Caution

Browser control plus saved logins is one of the highest-risk combinations in an agent setup. A mistake can post publicly, send a message, change account settings, or expose private information. Use approval modes and verify before irreversible actions.

### 15. Sites

#### Publishing from Codex

A **site** is a way to put something on the public internet without leaving the Codex app. Earlier, a generated page might exist only at a localhost address. A site publishes it to the cloud so other people can open it.

In the demonstration, the Sites area shows two kinds of access:

- **Public** — anyone with the URL can open it.
- **Private** — only someone logged into the owner's account can open it.

A public site can be shared with a team or the world. A private site is closer to a personal dashboard or staging area.

#### What else sites provide

- **Analytics** — see how the site is being used.
- **Custom domains** — connect your own domain instead of using a provider URL.
- **Database** — store user data, permissions, settings, customer records, or other application data.

For simple projects, this can replace a separate hosting service such as Vercel or Squarespace. The appeal is convenience: the same agent that built the page can publish it and attach a database.

#### How to create one

You can ask in natural language:

> "Turn that page into a site and make it public."

Or use a slash command such as `/site` if the interface provides one. The agent then handles the publishing workflow.

#### Limits

A site builder inside an agent is convenient for small projects, prototypes, internal tools, and simple public pages. It is not automatically a replacement for a full production platform. Consider:

- who can access the site,
- whether the data store is appropriate for sensitive information,
- backups and ownership,
- custom domain configuration,
- the provider's limits and pricing.

The convenience is real; the responsibility for what gets published is still yours.

### 16. Subagents

#### The problem

The main model in a session may be the strongest and most expensive one. Some work — searching many sources, reading long documents, testing several approaches — does not need the most expensive brain. Doing all of it in the main session wastes budget and serialises work that could happen in parallel.

#### What a subagent is

A **subagent** is a separate agent session spawned by the main agent. It gets a task, runs its own agent loop, and reports results back. The main agent coordinates; the subagents do the legwork.

The talk describes delegating research to several agents at once:

- one searches X,
- one searches YouTube,
- one reads the user's own comments,
- others gather related material.

The main session specifies that the subagents should use a cheaper model, such as 5.6 Terra, while the main conversation continues with the stronger model.

#### What it looks like

The interface shows each subagent as a separate coloured item. You can open one and watch its loop: the commands it runs, the pages it reads, the data it pulls. When all subagents finish, the main session collects their reports and produces a combined answer.

This is useful for:

- parallel research,
- gathering multiple perspectives,
- testing several solutions at once,
- splitting a large task into independent parts,
- saving cost by using cheaper models for routine work.

#### Why delegation works

Strong models are good at deciding what can be split apart. A research question such as "What is happening in AI this week?" naturally breaks into independent searches. Each subagent can focus on one source, and the main agent merges the findings.

The trade-off is coordination. Subagents may return overlapping or contradictory information, and the main agent must judge what to trust. For tasks that are tightly coupled, parallel workers can create more confusion than speed.

#### Practical advice

- Give each subagent a clear, bounded task.
- Tell the main agent which model the subagents should use if cost matters.
- Ask for sources or evidence in the reports.
- Review the merged answer rather than assuming the subagents were correct.

### 17. Scheduled tasks

#### What a scheduled task is

A **scheduled task** runs a prompt automatically at a chosen time or interval. It is not a separate kind of agent; it injects a prompt into a Codex session and lets the normal agent loop run.

Because it uses the same project, files, skills, model, and permissions, a scheduled task can do real work:

- send a reminder,
- produce a recurring report,
- check a source for updates,
- run a maintenance workflow,
- start a full work session.

#### Setting one up

In the interface, the scheduled section lets you configure:

- **Where it runs** — locally or in the cloud.
- **Which project** — for example, a work project or a personal project.
- **Which chat** — a new chat, a new chat for that task, or an existing thread.
- **When** — hourly, daily, weekly, or a custom schedule.
- **What to do** — the prompt or instructions.

You can fill this in manually or ask Codex to create the schedule for you.

#### The trading example

The speaker describes seven or eight scheduled tasks running in a trading project. They check the market, communicate with each other, and make trades with $10,000 of real money. A small clock icon next to the thread indicates that scheduled tasks are attached.

This is an impressive demonstration of autonomy, and also a serious warning. Real money, real trades, and autonomous execution are exactly the situation where permissions, guardrails, logging, and human review matter most. A scheduled task that can spend money should be treated like a production system, not a fun automation.

#### Good uses

- a daily summary of project activity,
- a weekly research digest,
- a reminder to review a queue,
- a recurring check that a site or service is healthy,
- a scheduled cleanup that is easy to reverse.

#### Risks

- **Stale context.** The task runs with whatever the project and prompt say at that moment. If the world changes, the task may act on old assumptions.
- **Runaway repetition.** A task that runs every hour and creates work for itself can pile up.
- **Unattended mistakes.** Nobody is watching when the task executes. Approval settings and logging matter.
- **Cost.** Frequent runs consume usage even when there is nothing useful to do.

### 18. Voice mode

#### What it is

**Voice mode** lets you talk to Codex instead of typing. It is not a separate assistant with different abilities; it is another way to control the same sessions, agents, skills, and tools.

You can use voice to:

- start a new thread,
- manage existing threads,
- delegate work to subagents,
- run skills,
- set up scheduled tasks,
- build or publish a site,
- ask for a summary or a status update.

#### The thumbnail example

In the demonstration, the user speaks a request inside the Herk 2 project:

> Start a new thread to make a thumbnail for a YouTube video about 18 Codex concepts. Show me at a desk with a laptop, pointing to the right, with 18 little AI agents. When it is done, send it to the thread that is researching YouTube and X.

The agent:

1. understands the request,
2. starts a new thread,
3. creates a **worktree** chat for the work,
4. sets its own **goal** for the task,
5. writes the prompt for the image work,
6. produces the thumbnail,
7. sends the result to the research thread.

All of that happened from a spoken conversation. The example is a good illustration of how the concepts combine: project context, a goal, a worktree, a subagent-like thread, and communication between threads.

#### Why voice matters

- **Multitasking.** You can talk while walking, cooking, or switching apps.
- **Speed.** Describing a task out loud can be faster than typing a long prompt.
- **Accessibility.** Voice is useful when typing is inconvenient.
- **Remote control.** Through the phone, voice mode can direct work on a machine that is still running at home.

#### Limits

Voice transcription can mishear names, numbers, and technical terms. For precise work — file paths, code, financial amounts, destructive commands — confirm the written result before approving. A spoken instruction is still an instruction; the same permission and verification rules apply.

## How the pieces fit together

A realistic workflow might use most of the concepts in one chain:

1. **Project** — open the folder that contains the work and its context.
2. **`AGENTS.md`** — the agent reads the rules and routing map before doing anything.
3. **Skill** — a repeatable procedure tells it how to produce the desired output.
4. **Model and effort** — choose a strong model for planning, a cheaper one for routine steps.
5. **Goal** — define what "done" means, including verification.
6. **Subagents** — split independent research or testing across workers.
7. **Permissions** — keep approvals on for anything irreversible.
8. **Scheduled task** — run the workflow again on a cadence if it is recurring.
9. **Site or browser** — publish the result or interact with an external service.
10. **Voice** — direct the whole thing while away from the keyboard.

That is the real value of the 18 concepts: they are not isolated features. They are building blocks for a working system.

## Good habits and limits

- **Start with more control, then loosen it.** Use approval modes while learning what the agent does.
- **Write objective goals.** Include a measurable finish line and a verification step.
- **Keep context in files.** Projects and `AGENTS.md` are more reliable than repeating instructions in every chat.
- **Use the cheapest model that works.** Save the strongest model for genuinely difficult work.
- **Treat skills as living documents.** Refine them after each run instead of accepting the same mistakes.
- **Do not put secrets in rules files or prompts.** Use proper credential storage and least-privilege access.
- **Verify before publishing, sending, deleting, or spending.** Browser control and scheduled tasks can act without you watching.
- **Expect the interface to change.** Model names, prices, menus, and limits are moving targets; the concepts are stable.
- **Remember that the agent is not an authority.** It can be confident and wrong. Check important claims and outputs.

## Glossary

| Term | Meaning here |
|---|---|
| **Agent harness** | Software around a model that supplies tools, files, permissions, memory, and the agent loop |
| **Agent loop** | The repeated cycle of reasoning, acting with a tool, observing the result, and deciding what to do next |
| **`AGENTS.md`** | Markdown file of permanent project rules and routing, read before the user's message |
| **`.agents`** | Folder holding agent assets such as skills, scoped to a project or the user |
| **`.codex`** | Folder holding Codex settings and app data, scoped to a project or the user |
| **Cloud sandbox** | A remote environment where an agent session can run independently of your machine |
| **Effort** | A setting for how much reasoning work the model spends on a response |
| **Fast mode** | A speed-focused mode that responds faster but consumes more usage |
| **Input tokens** | Text and data fed into the model |
| **Local** | Existing only on the machine you are using |
| **Localhost** | The loopback address of your own computer, not a public website |
| **Output tokens** | Text and reasoning produced by the model |
| **Plugin** | An integration that connects Codex to an external app or service |
| **Project** | A collection of folders and files that gives Codex persistent context |
| **Scheduled task** | A prompt that runs automatically on a schedule inside a Codex session |
| **Skill** | A reusable Markdown workflow that teaches Codex how to perform a task |
| **Subagent** | A separate agent session spawned by the main agent to do delegated work |
| **Token** | The unit models read and bill in; roughly four characters or three quarters of a word |
| **Voice mode** | Talking to Codex to control sessions, agents, skills, and tools |
| **Worktree** | A separate working directory attached to the same Git repository, used to work in parallel |

## Review questions

1. What is a Codex project, and why does it give better continuity than a fresh chat?
2. What is `AGENTS.md`, and when is it read relative to your message?
3. What kinds of information belong in `AGENTS.md`, and what should be kept out?
4. Why is a routing map useful in a large project?
5. Describe the agent loop in your own words.
6. What can you learn by watching the commands an agent runs during a task?
7. What is the difference between an objective goal and a subjective goal? Give an example of each.
8. Why does adding a verification step improve a goal?
9. What does "local" mean, and why is a localhost URL not shareable?
10. Compare local and cloud sessions. When might each be useful?
11. What is a worktree, and when is it worth using?
12. What is the difference between project-scoped and user-scoped `.codex` settings?
13. Why can the same model have different prices or benchmark results at different effort levels?
14. What is a token? What is the difference between input and output tokens, and why are output tokens usually more expensive?
15. Describe the three broad permission modes and the trade-off between them.
16. What is a skill, and how does it differ from `AGENTS.md`?
17. Where do skills live, and why is storing them as local Markdown files useful?
18. What does a plugin do, and what can you use if a service has no plugin?
19. What can Codex do with its built-in browser, and what are the risks of saved logins?
20. What can you publish with Sites, and what should you check before making a site public?
21. What is a subagent, and why might the main agent use cheaper models for subagents?
22. What is a scheduled task, and why do permissions and logging matter more for it?
23. How does voice mode combine the other concepts? Use the thumbnail example.
24. Pick a real task you do repeatedly. Which of the 18 concepts would you combine to automate it, and what would you keep under human review?

## Source

- Video: *Master 96% of Codex in under 35 minutes*, transcript supplied by the reader. The 18 concepts and their order are followed above; the closing call to action is omitted.
- No public URL was provided with the transcript, so the source is identified by title only.
- The recording describes a specific version of the Codex app. Model names, prices, usage limits, menus, and feature availability are a snapshot and will change. Demonstrations — the Herk 2 project, the motion graphics, the Canva drawing, the trading tasks, and the thumbnail workflow — are the speaker's reported results and were not independently verified.
- Examples marked as illustrative, especially the `AGENTS.md` and skill snippets, are simplified teaching examples rather than files copied from the recording.

## Related notes

- [04 — AI Harness: An In-Depth Explanation](04%20-%20AI%20Harness%20-%20An%20In-Depth%20Explanation.md) — the theory behind projects, tools, permissions, and the agent loop.
- [01 — How an AI Model Uses a Computer](01%20-%20How%20an%20AI%20Model%20Uses%20a%20Computer.md) — what a tool call is and how an agent acts through a computer.
- [02 — How AI Agents Read the Desktop — The Accessibility Tree](02%20-%20How%20AI%20Agents%20Read%20the%20Desktop%20-%20The%20Accessibility%20Tree.md) — how browser and desktop control actually see an interface.
- [03 — How an AI Agent's Cloud Computer Works](03%20-%20How%20an%20AI%20Agent%27s%20Cloud%20Computer%20Works.md) — cloud sandboxes and isolation, which explain the local-versus-cloud distinction.
- [05 — DeepSeek Harness: Agentic AI Crash Course](05%20-%20DeepSeek%20Harness%20-%20Agentic%20AI%20Crash%20Course.md) — another harness, with a detailed look at specs, skills, subagents, and guards.
- [06 — MCP Crash Course](06%20-%20MCP%20Crash%20Course%20-%20Everything%20You%20Need%20to%20Know.md) — the protocol behind many tool and service integrations.
- [07 — Local AI: Getting Started with Local Models](07%20-%20Local%20AI%20-%20Getting%20Started%20with%20Local%20Models.md) — what changes when the model runs on your own machine.

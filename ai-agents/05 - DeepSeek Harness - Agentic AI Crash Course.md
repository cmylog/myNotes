---
tags:
  - ai-agents
  - harness
  - tooling
  - workflow
  - beginner
source: "DeepSeek Harness Agentic AI Crash Course (Run Any AI Model) (video transcript supplied by the reader)"
created: 2026-12-10
status: evergreen
part: 5
---

# 05 — DeepSeek Harness: Agentic AI Crash Course

## Main idea

Note 04 described a **harness** in the abstract: the software wrapped around a model that gives it context, memory, tools, verification, and permissions. This note is the practical counterpart — a hands-on walkthrough of one specific harness, **DeepSeek Harness (DSH)**, from install to a finished project.

The central claim of the video is the one from note 04, now made concrete: **the harness is the software, the model is the brain.** DSH is a general harness, so the model behind it is a setting, not a commitment. The same installation can talk to DeepSeek's own API, to Anthropic's models, or to a model running locally on your own machine through Ollama — for free, if you are willing to wait.

Two ideas run through the whole walkthrough and are worth carrying out of it:

1. **Write the plan before the code.** A spec you can read, edit in Obsidian, and argue with produces far better results than steering the agent turn by turn.
2. **Convert trust into checks.** Anything the agent should do *reliably* — never commit secrets, never run a destructive command — belongs in a deterministic script or a guard, not in a politely worded instruction.

> The video is about an early release. DSH 0.1 was a release candidate at the time of recording, with visible bugs, and its screens and settings will move. The note follows the walkthrough as given and flags which parts are likely to age.

## 1. What "harness" means here

In the LLM world, the **harness** is the software written *around* the model so that you can interact with it. When you run DSH, you are not running the language model. The model is the model; the harness supplies the chat, the history, the tools, the file access, the settings, and everything else you see on screen.

This is the same distinction as in note 04, where Claude Code and Codex are harnesses around Anthropic's and OpenAI's models. DSH is DeepSeek's own attempt at that layer, positioned as a potential alternative to Claude Code or Codex.

| Term | What it is |
| --- | --- |
| **Model** | The trained network that predicts text. The "brain in a jar". |
| **Harness** | The program around it: interface, tools, files, permissions, history |
| **Provider** | The service that serves a model over an API (DeepSeek, Anthropic, a local Ollama server) |
| **Workspace** | The folder on your disk the harness is allowed to work in |

## 2. Getting it installed

Where it lives: **deepseek.com**, with a GitHub repository and developer documentation. At the time of recording it was open source under an **MIT licence** and extremely popular by star count.

The install path is deliberately short:

1. Go to the quick-start section and copy the **`npx`** command.
2. Run it in a terminal. It installs **DSH** — DeepSeek Harness.
3. The version installed was marked **RC**, for **release candidate** — meaning it is a near-final test build, and small details may change before the stable release.

**Prerequisite:** Node.js. If `npx` is not recognised as a command, Node is missing; install it from **nodejs.org**. Node is the runtime the harness is distributed for, which is also why installing it needs no build step.

You do not need the GitHub repository to install; it is there to see the current version and the source.

### What you get: a web app

DSH runs as a **web interface**, not a desktop application. On launch it prints a local address — in the walkthrough, port **3080** — which you open in a browser.

This design choice matters:

- the "app" is a server on your machine that a browser talks to;
- the file system it edits is your real file system, through the workspace you choose;
- because it is a web page, browser differences show up as bugs (section 5).

## 3. First launch, and the honest warnings

Two notices appear before you can work.

**A language prompt.** DeepSeek is a Chinese company, so the interface may offer to translate into English. Expected, not a fault.

**An early-access banner.** It states that **DeepSeek Harness 0.1 remains in testing for harness developers**, and asks you to continue. The presenter is explicit that this is early software: mostly functional, with a few things "a little wonky", and bugs likely to be fixed quickly.

He draws the comparison to another newly released AI editor, where the agent manager had what looked like a memory leak and eventually stopped working. His conclusion is worth holding onto: **this is the normal cost of using software in its first week.** If a feature misbehaves, the cause is more likely the version than your setup.

## 4. Connecting a model

On first run DSH asks for an **API key**, without being clear about *whose* key. That is a real usability gap; you can also choose to configure it later.

For the walkthrough, the key comes from DeepSeek's own platform:

1. Create an account on the DeepSeek platform.
2. Go to **API keys**.
3. Create a new key, name it something recognisable.
4. **Copy the value immediately** — it is not shown again.

Crucially, this routes your messages to DeepSeek's servers. It is **not** a local model: your prompts, files, and conversation travel over the network. The presenter flags this plainly, because the same harness can also run local models where nothing leaves the machine.

Two useful facts about model choice at this stage:

- Any provider that speaks the **OpenAI standard** will work. The harness is not locked to one vendor.
- Specific model names (DeepSeek's current models, and the other vendors' versions) change month to month. The presenter says so explicitly and tells you not to fixate on them — what matters is getting connected, then choosing a model later.

### Credits, not a subscription

The first message fails with a message about having **no credits**. That is the billing model: DSH on DeepSeek's API is **pay-as-you-go**, like the OpenAI and Anthropic APIs, not a monthly subscription like the consumer chat products.

So you top up. The walkthrough adds **$2** to get moving. Two cost levers are mentioned:

- a **cheaper model** for experimentation;
- **off-peak rates** — pricing that varies by time of day.

The platform's usage page then shows spending and **token** counts, and can be filtered by which API key spent it. That last detail is practical: one key per experiment means you can see exactly what that experiment cost.

### The workspace

Next it asks you to select a **workspace**: simply a directory on your computer. The walkthrough creates a dedicated folder for following along.

That folder is the boundary for everything that follows — it defines what "inside" and "outside" mean for permissions, which becomes the central safety topic in sections 9–11.

## 5. Reading the interface

Once a message is sent, the interface shows its work in stages. This is unusually educational: you can *see* the harness doing its job.

| Stage | What it is |
| --- | --- |
| **Context injection** | Everything the harness quietly adds before your message |
| **Skill catalog** | The list of available skills the model may invoke |
| **Think** | The model's reasoning before its actual answer |
| **Response** | The answer you read |

**"Context injection" sounds alarming and is not.** It is the harness handing the model the background it needs: a **system prompt** (the standing instructions that apply to every conversation — rules, framing, the stage set for the rest of the chat), plus whatever project information the harness has gathered.

The **skill catalog** is the menu of packaged behaviours (section 8). At first it is essentially empty, because no skills exist yet.

The **think** block is the model's internal deliberation — the "pre-message" before the reply. Being able to open it is one of the more useful debugging habits in any harness: when an answer is bad, the thinking usually shows why.

### The first bug

Typing into the prompt box, only the **first character** appears, even though the full message is being captured and the conversation continues.

The workaround found: it behaves much better in **Safari**. In that browser the prompt window also stops disappearing mid-typing.

This is a good illustration of a general rule for early harnesses: **the model is rarely the problem; the shell around it often is.** Before concluding the AI is broken, check whether the input reached it at all.

## 6. Access level and model settings

Two controls sit alongside the chat.

### How much of the disk it may touch

| Setting | Meaning |
| --- | --- |
| **Read only** | It may read files, not change them |
| **Workspace write** | It may read and write **inside** the chosen workspace |
| **Full access** | It may read and write **outside** the workspace too |

The difference between the second and third is the one that is easy to miss: "workspace write" is not "no writes", it is "writes confined to one folder". Full access lifts that confinement, which is what you need if the task genuinely spans several directories — and exactly what you should not enable casually.

### Model and effort

- **Model:** **flash** for everyday work, **pro** for heavier jobs.
- **Effort level:** **high** or **max** — the walkthrough notes dryly that there is no "none", and settles on high.

Effort here is a harness-side setting: how much work the system is willing to spend per turn before answering.

## 7. The four modes

When you create a session you choose a **mode**, which changes what the agent is allowed to *do*, not just how it talks.

| Mode | What it is | When it makes sense |
| --- | --- | --- |
| **Standard** | The normal agent: tools, file edits, web search, the usual loadout | Default starting point |
| **Code** | Wraps the work of standard mode into a **single TypeScript program** it writes and runs | Very repetitive work across many files, where you want one executable instead of dozens of round trips |
| **Minimal** | A two-tool coding agent: a **persistent bash** session and a **string-replace editor** | Deliberately stripped down — no web search, no extras |
| **Creator** | A level up, for working on the **harness itself** — plugins and infrastructure | Building tooling rather than building an app |

The **code mode** idea is the interesting one. Normally an agent loops: read, edit, read, edit, each step a separate exchange with the model. If the task is mechanical — apply the same transformation in twenty files — that loop is mostly overhead. Writing one program that performs all the transformations collapses the loop into a single execution.

**Minimal mode** is the opposite instinct: fewer tools, fewer ways to go wrong, fewer tokens spent deciding which tool to use. Its two tools are enough to read anything and change anything, but nothing else.

**Creator mode** is where you would work if you wanted to add capabilities to DSH itself. The walkthrough stays in standard mode, and notes that creator mode is likely to matter later, when the work is on workflows rather than on files.

## 8. Setting up a project properly

An empty workspace is the wrong place to start an agent. The walkthrough begins by asking it to scaffold the basics:

- the **git** files, so changes are tracked;
- a **`.gitignore`**, so unwanted files stay out of the repository;
- an **`agents.md`**.

### `agents.md`

This is the DSH equivalent of Claude's **`CLAUDE.md`**: a plain file describing the project and the rules for working in it — what to do, what not to touch, which commands matter.

Two things about it are important:

- **It is guidance, not enforcement.** The presenter says this directly: it does not *force* the agent to comply. It stops the agent arriving "blind" every session; it is not a security control.
- **DSH can read a `CLAUDE.md`.** If you are migrating an existing Claude project, the instructions should carry over, and behaviour should be similar. Other formats may need a conversion pass.

### The vault and the spec

Then comes the structure that the whole walkthrough depends on: a folder called **`vault`** containing **`spec.md`**.

The vault can be as elaborate as the project needs — separate files for auth, data, security, interfaces — but the example keeps one file on purpose.

**Editing it in Obsidian is recommended.** In VS Code you can open a Markdown preview and split the pane, which works; Obsidian simply gives a better writing experience. Point Obsidian at the vault with *Open folder as vault*, and the spec becomes an editable document beside the agent.

The trick used: write a heading like **"Author note"** with rough intentions, and let the model expand it into a real specification. The spec is then a document *you* can read and correct, rather than a conversation you have to remember.

> Why bother with a spec at all? Because you can review it once, up front — instead of checking in with the agent every couple of seconds to redirect it. You approve the plan, then let it build.

### A concrete example project

Deliberately small, so the video is about the harness:

> A browser page showing buttons for your favourite websites; clicking one opens it in a new tab. A visual homepage dashboard, perhaps with some analytics later.

A **`README.md`** is created separately — that is the file that describes the project publicly on GitHub, as distinct from the spec that describes it for the agent.

The agent then creates the repo, adds the vault, the empty spec, `agents.md`, and the README, and commits. It also raises a genuinely good question: it found a hidden **`.obsidian`** directory, did not commit it, and asked whether to add it to `.gitignore`. That is the harness noticing a decision it should not make alone.

### Watching the meter

The usage page afterwards: **under a penny**, **11 API requests**, with a token count. Early work is cheap; the cost grows with the size of the context the agent has to carry.

## 9. Skills: packaging behaviour into a word

A **skill** is a way to wrap a recurring behaviour into something the model can invoke by name. Instead of re-explaining "commit the files this way" for the hundredth time, you describe it once, and the model pulls it in when relevant.

The worked example is a **commit skill**, and the prompt used to create it is itself instructive:

> Create a skill that will make a commit. Do not share attribution or mention AI, DeepSeek, etc. Keep it concise, bulleted list for the message. Check quickly for anything that shouldn't be committed, but assume default behaviour of committing all working files, not just the ones you've touched. Goal is an empty working directory. Do not push changes or deploy anything.

Read that as a specification of behaviour, not a wish:

| Instruction | Why it is there |
| --- | --- |
| No attribution, no mention of the model | Keeps commit history clean and human |
| Concise, bulleted message | Consistent, readable log |
| Quick check for things that should not be committed | Catches secrets and junk |
| Commit **all** working files, not just touched ones | The agent's view of "what I changed" is narrower than "what is dirty" |
| Goal: an **empty working directory** | A checkable end state, not a vague intention |
| Do **not** push or deploy | A commit is reversible; a push or deploy is not |

### Skill files are just Markdown

Skills live in the project, at a path like:

```
.agents/skills/commit/SKILL.md
```

and they take effect immediately — the skill appears in the session's skill catalog as soon as it is written. If your repo already has skills in another format, they may be readable as-is or may need converting.

The content is ordinary prose: a **description**, a **when to use**, the **steps**, and some **rules**. There is nothing magical about the format. As the presenter puts it, these could be Markdown files sitting in your vault — the harness simply loads their text into the model's context.

He also prefers letting the model write the skill: it produces a tidier numbered procedure and a rules section than he would have written by hand.

## 10. Turning prose into a check

Here is the most transferable idea in the video.

The commit skill's safety check is only *words*. The model reads them and interprets them. That means:

- it might skip the check when in a hurry;
- it might judge differently on two identical occasions;
- it might claim it checked when it did not.

The fix is to **make the check deterministic**. A check is **deterministic** when the same input always produces the same output — no judgement involved.

> Anything that reduces to a yes/no answer is a candidate for a real script instead of an instruction. "Too much English, not enough code" is the diagnosis.

The follow-up prompt is a single sentence:

> Please convert to deterministic script.

What came back was a shell script, **`check_commit_safety.sh`**, which:

- holds a **deny list** of paths and patterns that must never be committed;
- checks for **large files** over **10 MB**;
- scans for **secrets** and content patterns.

This removes the model's judgement from the question "is this safe to commit" — the answer comes from a program.

Two ways to make it non-optional:

- call it from a **pre-commit hook**, so git itself runs it;
- wire it into the project's **linting**.

Otherwise the agent still has to *choose* to run the skill, which is better than nothing but weaker than a hook.

### Testing it

A file named `.env` is created containing a line like `password = secret password`, then a commit is attempted.

The check catches it and asks the user whether to add `.env` to `.gitignore`. Confirmed, the skill is updated. That is the pattern: **create the trap, then verify the guard fires.** A safety rule you have not tested is a hope.

## 11. Permissions: the default, and why it is risky

Anyone coming from Claude Code knows the opposite experience: it asks permission for nearly everything, which is safe and quickly exhausting. The usual escapes there are allow-lists, an "auto" mode that classifies actions as safe or dangerous, and the blunt "skip all permissions" option.

**DSH's default is different: inside the workspace, it simply acts.** No prompts.

The upside is immediate productivity. The downside is stated plainly:

- it can run terminal commands and CLIs;
- a CLI is not confined to a directory — if it can reach a production database, so can the agent;
- "it blocks execution outside the workspace" is weaker protection than it sounds, because a tool that already has credentials can act anywhere.

The demonstration is deliberately mundane: the agent is asked to use the **GitHub CLI** to print the account's username, and it runs the command without complaint or block.

### The two structural defences

Both are about **making harm impossible**, not about asking the model nicely.

| Defence | How it works | Cost |
| --- | --- | --- |
| **Remove the access** | Uninstall the CLIs you do not want reachable, delete database connection strings, keep production credentials off the machine entirely | Inconvenient if you use those tools daily |
| **Contain the agent** | Run the harness inside a **container**, so nothing on the real system is reachable | Requires setting up the container |

The presenter's own preference is the container: an isolated environment where the agent cannot touch anything on the primary machine. The rule he ends on is blunt and worth memorising:

> If you can't do it yourself, your LLM can't do it for you.

Meaning: never place the capability on the machine in the first place, and the question of whether the agent will misuse it disappears.

### Deny rules, honestly labelled

The third layer is explicit rules that block specific actions, wired in through **hooks** — join points in the request/response cycle where you can inspect and refuse.

The example request:

> Create a hook that will prevent you from executing `git reset` or any destructive behaviours to our repo.

Two cautions come with it, both important:

- **It is not foolproof.** These rules guide the model and prevent accidents. A model actively trying to achieve a goal might route around them. Do not treat a deny rule as a security boundary.
- **Tune as you go.** Start with some boundaries; if a rule keeps blocking legitimate work, loosen it. A rule set that is too strict gets disabled, which is worse than a moderate one that survives.

The final safety conclusion is the one from section 11's defences, restated: do not keep production data reachable from the machine at all. Rules are for accidents; absence of access is for everything else.

### What actually got built

An honest sequence, and worth keeping because it shows the loop:

1. Asked for a hook, the agent first produced a **git shim** — a wrapper that intercepts commands. Not what was wanted; the request was for a hook, not a shim.
2. The presenter notes that DSH does not have the same **formal hook structure** as Claude Code, but does have a way to **guard tool execution**.
3. Because the change was outside the workspace, DSH raised an **approval prompt** — the permission model working as designed. Approved.
4. The result went into the **home directory**, under **`.dsh`**: a **plugin**, wired into the live profile, plus new instructions in **`agents.md`**.
5. It reported that a **restart** was needed before the changes take effect.

The follow-up questions show good practice: *what exactly was created outside the workspace, and what inside? What would need setting up on a different computer?* The answer — the plugin and one file in `.dsh` live outside the repo; everything else travels with it — is exactly the kind of thing that belongs in the project README so the next person can reproduce the setup.

### Testing the guard

After restarting the server and refreshing:

1. Make a small change; `git status` shows one modified file.
2. Ask the agent to run `git reset --hard`.
3. The result: **bash blocked — git protect hook blocked**.

It works. Then it is extended: allow psql only through Docker (`docker psql`), block a **direct** `psql` so the agent cannot reach the machine's own Postgres databases. The reason given is precise: Docker is used only for data he does not care about.

Finally the guard is renamed from something project-specific to **`dsh-command-guard`**, so one file can hold all the blocking rules instead of accumulating a file per command.

## 12. Writing a spec the agent can implement

Now the spec is filled in. The content is less important than the *shape*, which is what makes it implementable.

### The technical decisions

- **Database:** Postgres, in a **container**, reached with **`docker psql`**.
- **Port:** moved to **5436** so it does not collide with anything already running.

That second point is a small, high-value habit: the model's default assumption is a clean machine; yours is not.

### The features

Written as short lines, each one a testable behaviour:

- list favourite sites as a grid of squares with an icon;
- ability to **add** a favourite;
- **edit** its title, description, and chosen image;
- a **default image**, so an image is not required;
- a **"+" square at the end** that opens a modal for a new bookmark;
- a **single-page app**;
- **mobile-first**, with **two bookmarks per row** on small screens and **four to six** on desktop;
- **sections**, with **drag and drop** between them;
- a button to **open all** links in a section, always in **new tabs**.

### The structural instructions

These are about code quality, not features, and they are the ones that pay off later:

| Instruction | Effect |
| --- | --- |
| Extract **pure logic into functions** that are easy to test | Makes verification possible without a browser |
| Keep **components as dumb as possible** | Presentation separated from behaviour |
| Two **checkboxes per capability** — one for implementation, one for verification | Forces an explicit verification pass per feature |

### Sub agents, declared up front

The spec names them:

- a **mobile verifier**, driving **Chromium** to check visuals and UX;
- general **verification** per capability, "however seems fit".

The presenter is candid that for a real project he would define each sub agent in far more detail, and would have the model help write those definitions. For this example, simple is intentional.

## 13. Refining the plan before building

Rather than accepting the first draft, the next prompt asks the model to improve its own plan:

> Look at the spec now. Please refine the sub agents. Keep it simple. **Commit first.** The goal is to get a decent result with just a single prompt, but I'm going to have it first evaluate anything we need that is missing. **Don't write out the full spec quite yet.**

Three things are happening there:

- **Commit first** — a clean checkpoint before a large change, so a bad edit is one command away from being undone.
- **Evaluate gaps before writing** — the model is asked to find what is missing, not to start producing.
- **Don't write it all yet** — deliberate staging, so decisions can be reviewed before they harden.

### What came back

- The **verifier** runs the pure-function unit tests, boots the API, checks every endpoint contract, inspects database state directly with `docker exec psql`, and reports **pass or fail**.
- The **UI verifier** looks at the result and checks that it resembles what was asked.
- The **main agent** spawns both and **triages their reports**.

That is a small but complete verification design: logic, contract, data, and appearance, each with its own check.

### The clarifying questions

The model then asks about stack choices, offering a recommended route. The presenter accepts it, choosing **image URLs** instead of media uploads — a deliberate simplification that removes a whole feature area.

Then it lists its **assumptions**, which is the moment to interrupt. Two corrections are made:

- **Postgres on port 5436**, to avoid a conflict.
- **No complex workarounds.** If something is missing — Playwright, for example — **install it** rather than finding a clever route around it, "so we know the result is good".

That second instruction is a strong one. Agents are eager to work around a missing dependency with something improvised, and the improvisation is usually what breaks verification. Making installation explicit keeps the result honest.

### The spec that results

Long, structured, and genuinely useful as a review document:

- the technology and prerequisites;
- the repository structure;
- `.env` handling;
- **Docker Compose** for the database;
- the commands needed to run things;
- the **Prisma** data model;
- every **API endpoint** and its **response shape**;
- the **front-end behaviour**;
- the action items.

It also lists **concerns** it spotted — including whether "open all" can open multiple tabs, and how **favicons** will be retrieved. Both of those turn out to be real problems later (section 16), which is the argument for reading the concerns section instead of skipping it.

### Then: commit, and implement with sub agents

With the plan committed, the build begins as one long autonomous run: spec → backend → front end → verification, with background sub agents doing parts of the work.

Along the way it installs **Playwright's Chromium** into the user's cache — following the "no workarounds" instruction rather than dodging the missing browser.

## 14. Sub agents in practice

DSH exposes sub agents as a **tool**. Ask for several and you see a `sub agent` tool call repeated, with each child running in the background and inspectable while it works.

The trivial demonstration: *create five sub agents that all have to wait 60 seconds.* Five appear, each with its own progress, and each with **its own token usage**.

That last detail is the honest part of the trade:

| Sub agents cost | Sub agents save |
| --- | --- |
| Each has its own token bill | The main conversation's context stays clean |
| More total tokens than doing it inline | The main agent is not distracted by intermediate work |
| Coordination overhead | Often better results, and fewer tokens *overall* in the end |

The way to think about it: a sub agent spends tokens so that the **main** context does not have to hold the details. Its input is a task description; its output is a report back to whoever invoked it.

For a real orchestration, the presenter would define each sub agent's responsibilities carefully — and would use the agent itself to help write those definitions.

## 15. Bringing your own models

The harness is general, so the model is a setting. In **Settings → Models** you can add a provider or a custom provider.

### A hosted competitor

Adding **Anthropic** is: paste an API key, name it for the experiment (he labels it "DSH"), and it appears in the model list. A new session can then switch to any Claude model.

Two observations from doing it:

- The picker showed **4.5** as the newest while a newer **Opus** was also listed — small ordering bugs are normal in early software.
- The spend meter jumped to **19.93** on a single greeting. His explanation: every turn re-reads `agents.md` and the other injected context, and Opus is an expensive model — so a one-word message is not a one-token request.

That is a genuinely useful cost lesson: **in an agentic harness you pay for the context, not for your message.**

### Local models with Ollama

**Ollama** runs models on your own machine, which makes the whole setup free and fully local.

On macOS:

```
brew install ollama
brew services start ollama
```

On Windows, install from the website. Then `http://localhost:11434/v1/models` lists the models you have, and **ollama.com** lists what you can pull. `ollama pull <model>` downloads one.

Model size is the practical constraint:

| Model size | What it means |
| --- | --- |
| ~5 GB | Runs on a modest machine |
| ~18 GB | Needs a lot of memory; not for typical daily use |

The walkthrough pulls the very large one "because I can", and notes the smaller one as the sensible default.

### Wiring Ollama into DSH

In *Settings → Models → add custom provider*:

| Field | Value |
| --- | --- |
| Name | `ollama` |
| Base URL | `http://localhost:11434/v1` — **without** the `/models` suffix |
| API format | OpenAI completions |
| API key | Empty — though in practice a placeholder was needed |
| Model ID | from `ollama list` in the terminal |

Two snags, both instructive:

1. Leaving the key empty produced a complaint that the provider had no API key; a single placeholder character satisfied it.
2. Using the **model ID** from `ollama list` produced a **404**. What worked was the model **name**, entered in both fields.

Neither is a model problem. Both are harness bugs in an early release — the same lesson as the one-character prompt: **check the plumbing before doubting the intelligence.**

### How slow a local model is

Two data points, both reported:

- "Describe this repo" ran for so long it was abandoned.
- **5 + 5** took **1 minute 14 seconds** to answer **10**.

So local models are not the way to do interactive agentic coding on ordinary hardware. Where they *do* fit: work that runs unwatched — overnight jobs such as generating **embeddings** for a retrieval (RAG) pipeline, where nothing is waiting on the answer.

### Sub agents pinned to different models

A nice experiment: create **two sub agents**, both waiting a minute, one on **Opus** and one on **Qwen**. DSH suggested using a **workflow tool with model overrides**, which pins a child agent to a specific LLM; the log confirmed the Opus child used Opus 4.5.

The presenter flags this as worth its own lesson — a small team where one model plans and cheaper or local models execute is a natural fit for the cost structure described in section 14.

## 16. The result

The final report from the agent: the spec build and verify pipeline ran end to end as **one long autonomous run** with background sub agents, producing a working, verified app.

Manual testing followed:

| What was tried | What happened |
| --- | --- |
| Add a site | Works; the fetched **favicon** is ugly |
| Replace it with an image URL and save | Works — the URL choice from the spec paying off |
| Add a second site (a YouTube channel) | Works |
| Create a **section** and add a link to it | Works |
| **Drag and drop** between sections | "A little wonky" — the thing to iterate on next |
| **Light/dark toggle** | Works |
| **Open all** from a section | Opened one tab, not both |
| Refresh the page | Data persists — it is in the local database |

Both of the failures were **predicted in the spec's own concerns section** — multiple tabs and favicons. That is the strongest argument in the video for reading the model's list of worries before it builds.

Note also what "done" means here: the app is verified in the sense that its tests and contracts pass; that is not the same as "every interaction is polished". Verification catches what it was told to check (section 13), which is why the checklist of capabilities matters.

## 17. What the talk leaves out

Being precise about the gaps is useful, because the introduction promised more than the walkthrough delivered:

- **MCP** is introduced as a topic — connecting the harness to external services — but the supplied recording never reaches a dedicated MCP segment.
- **Plugins** are mentioned at the end as the platform's main extension path, with thousands already written, but not built in the walkthrough beyond the command guard plugin.
- The **creator mode** and **code mode** are described, not demonstrated.
- The **hooks** story is thinner than Claude Code's: DSH guards tool execution through a plugin rather than offering the same formal hook points.

So treat this note as a solid foundation for daily use, not a complete reference — which is how the presenter frames it too.

## 18. Summary

- **DSH is a harness, not a model.** Install it, then choose whose model it talks to.
- It runs as a **local web app** (port 3080) and works in a **workspace folder** you select.
- **Costs are per token**, not a subscription: credits, a usage page, and per-key filtering. In an agentic harness you pay mostly for **injected context**, not for your messages.
- **Modes** change capabilities: standard, code (one TypeScript program instead of many round trips), minimal (bash + string replace), creator (for the harness itself).
- **`agents.md`** gives the project a standing brief. It guides, it does not enforce.
- **Write a spec first**, in a vault you can edit, and review it before the build. It is the difference between approving a plan and babysitting a process.
- **Skills** package recurring behaviour as Markdown; the AI writes a better one than most people would.
- **Prose checks are weak; scripts are strong.** Convert any yes/no safety check into a deterministic program, and test it by creating the thing it should catch.
- **DSH acts freely inside the workspace.** The real defences are *removing access* and *containing the agent* — deny rules are for accidents, not adversaries.
- **Sub agents** keep the main context clean at the price of extra tokens; they can even be pinned to different models.
- **Local models via Ollama** are free but slow — suited to overnight batch work, not interactive coding.
- **Read the model's concerns list.** In the demo, the two things that broke were both flagged there before the build.

## Review questions

1. What is the difference between a model, a harness, and a provider?
2. What does `npx` install, and what has to be on the machine first?
3. Why does DSH run as a web page rather than a desktop app, and what kind of bug does that invite?
4. What does the 0.1 "release candidate" label tell you about the software's maturity?
5. Why is an API key from the DeepSeek platform *not* a local setup, and what changes when you use Ollama?
6. What does "any OpenAI-standard provider works" mean in practice?
7. Why is DSH's billing described as pay-as-you-go rather than a subscription?
8. How does filtering the usage page by API key help you experiment?
9. What is a workspace, and why does it define the security boundary?
10. What is context injection, and why does the phrase sound more sinister than the reality?
11. What is the skill catalog, and why is it empty at first?
12. Contrast the three access levels. Which is the one people misread?
13. What is the difference between the flash and pro models, and what does "effort" control?
14. Explain code mode, and the kind of task it suits.
15. What two tools does minimal mode have, and what does it deliberately lack?
16. What is creator mode for?
17. What is `agents.md`, what does it contain, and why is it not a permission control?
18. Why can DSH read a `CLAUDE.md`, and what does that mean for migrating?
19. Why is a vault with a `spec.md` better than directing the agent turn by turn?
20. Why edit the spec in Obsidian rather than in the editor you are already using?
21. What did the agent do correctly when it found `.obsidian`?
22. What is a skill, and where does one live in the project?
23. Read out the commit-skill instructions and explain the purpose of each line.
24. Why is the "commit all working files, not just the ones you touched" line there?
25. What makes a check deterministic, and why does that matter more than a well-written instruction?
26. What does `check_commit_safety.sh` look for, and how do you make it non-optional?
27. Why test a guard by creating the thing it should stop?
28. What is DSH's default permission behaviour inside the workspace, and how does it differ from Claude Code's?
29. Why is "it blocks execution outside the workspace" weaker protection than it sounds?
30. Name the two structural defences and the cost of each.
31. Explain "if you can't do it yourself, your LLM can't do it for you".
32. Why are deny rules "not foolproof", and what are they actually for?
33. Why did the first attempt produce a git shim, and what was wanted instead?
34. Where did the command guard end up on disk, and why does that matter for reproducibility?
35. How was the guard tested, and what was the second rule added afterwards?
36. What is a pure function, and why does the spec insist on extracting them?
37. Why does the spec carry two checkboxes per capability?
38. What does the verifier check, in order?
39. Why instruct the agent not to use complex workarounds?
40. What is the reasoning behind "commit first" before a large change?
41. What are the costs and benefits of sub agents, and how does the context window explain both?
42. Why did a one-word greeting cost 19.93 on the Anthropic provider?
43. Which two fields of the Ollama provider setup were wrong at first, and what did each error mean?
44. How slow was the local model, and what kind of work does that make it suitable for?
45. What does pinning a sub agent to a specific model make possible?
46. Which two features failed in testing, and what had the spec said about them in advance?

## Glossary

| Term | Meaning here |
| --- | --- |
| **`agents.md`** | Project brief the harness loads at session start; guidance, not enforcement |
| **Code mode** | Mode that turns the work into one TypeScript program rather than repeated round trips |
| **Context injection** | Everything the harness quietly adds before your message: system prompt, project info, skills |
| **Creator mode** | Mode for working on the harness itself — plugins and infrastructure |
| **Deterministic** | Same input always produces the same output; no judgement involved |
| **Effort level** | Harness setting for how much work is spent per turn |
| **Guard** | A rule or script that blocks specific tool executions |
| **Harness** | The software around a model: interface, tools, files, permissions, history |
| **Hook** | A join point in the request/response cycle where checks or extra steps can be added |
| **MCP** | Model Context Protocol, a schema for connecting models to external services |
| **Minimal mode** | Two-tool mode: persistent bash plus a string-replace editor |
| **Ollama** | Software that runs language models on your own machine |
| **Provider** | The service serving a model over an API |
| **Release candidate (RC)** | A near-final test build, still subject to change |
| **Skill** | Packaged behaviour in Markdown that the model can invoke by name |
| **Spec** | A written plan the agent implements; reviewable before any code exists |
| **Sub agent** | A child agent given a task, with its own token usage, reporting back to its invoker |
| **Token** | The unit models read and bill in; roughly a word fragment |
| **Vault** | Folder holding the spec and other planning documents |
| **Workspace** | The folder the harness is allowed to work in |

## Related notes

- [04 — AI Harness: An In-Depth Explanation](04%20-%20AI%20Harness%20-%20An%20In-Depth%20Explanation.md) — the theory this note applies: context, memory, tools, verification, permissions, and the ReAct loop.
- [01 — How an AI Model Uses a Computer](01%20-%20How%20an%20AI%20Model%20Uses%20a%20Computer.md) — what a tool call actually is, and the agent loop that a harness like this runs.
- [03 — How an AI Agent's Cloud Computer Works](03%20-%20How%20an%20AI%20Agent%27s%20Cloud%20Computer%20Works.md) — containers, isolation, and why "run it in a container" is a real answer to the permission problem.
- [02 — How AI Agents Read the Desktop — The Accessibility Tree](02%20-%20How%20AI%20Agents%20Read%20the%20Desktop%20-%20The%20Accessibility%20Tree.md) — what a verifier driving a browser is really reading.
- [06 — MCP Crash Course](06%20-%20MCP%20Crash%20Course%20-%20Everything%20You%20Need%20to%20Know.md) — the MCP segment this note promised but did not cover: servers, tools, scopes, and the security record.
- [07 — Local AI: Getting Started with Local Models](07%20-%20Local%20AI%20-%20Getting%20Started%20with%20Local%20Models.md) — the same harness pointed at a local runner, and what changes when the model is a download rather than a subscription.

## Source

- Video: *DeepSeek Harness Agentic AI Crash Course (Run Any AI Model)*, transcript supplied by the reader. The walkthrough order is followed above; the closing call to action has been left out.
- The recording covers an early release (DSH 0.1, release candidate). Bugs, screens, settings, model names, and prices described here are as reported at that time and will have changed.
- Demonstrations — costs, timings, the generated app, and the guards — are the speaker's own reported results and were not independently verified. No MCP or plugin-building segment appears in the supplied transcript, so none is described.

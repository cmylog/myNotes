---
tags:
  - ai-agents
  - llm
  - harness
  - agent-architecture
source: "AI HARNESS: An In-Depth Explanation (video transcript supplied by the reader)"
created: 2026-12-10
status: evergreen
part: 4
---

# 04 — AI Harness: An In-Depth Explanation

## Main idea

A model on its own is **a brain in a jar**. It has no memory, no eyes, and no hands. It cannot talk to you, act in the world, or check whether its own work is any good. Everything that looks like an AI "doing work" — writing code, running tests, opening files, sending requests — is done by the software built *around* the model.

That software is the **harness**. It is the saddle and reins on a very powerful horse: the horse supplies the power, the harness supplies the direction.

The practical consequence is the reason this topic matters: **the same model in a different harness performs differently.** Studies cited in the talk report large gains on the same task from harness changes alone, and the reverse is also true — a good harness around a weak model can produce surprisingly usable results. So "which model?" is only half the question. "Which harness?" is the other half.

This note follows the talk: what a bare model is, the five parts of a harness, then the agent loop they combine into, and finally where harness development is heading.

## 1. Claude Code and Codex are harnesses, not models

The most familiar tools are the clearest example.

| Tool | What it actually is |
| --- | --- |
| **Claude Code** | Anthropic's harness around the Claude family of models |
| **Codex** | OpenAI's harness around the ChatGPT/GPT family of models |

The talk lists the Claude family as including Mythos, Fable, Opus, Sonnet, and Haiku, and the OpenAI family as including GPT-6 and GPT-5 — naming conventions vary over time, but the point is the shape, not the names: **one company makes a model, another layer of the same company makes the harness that lets the model do work**.

Two observations that follow:

- Both harnesses let the AI **do actual work**, not just talk.
- Take one company's model, drop it into the other company's harness, and **it performs differently**. The brain is unchanged; the equipment around it is not.

```mermaid
flowchart LR
    M[Model<br/>brain in a jar] --> A[Harness A]
    M --> B[Harness B]
    A --> R1[Result on task X]
    B --> R2[A different result on task X]
```

There are also **preferences between models and harnesses**. A harness partly shapes what the model is asked to do and how its answers are read, so some pairings simply fit better. That is an engineering fact about the pairing, not a statement about which model is "best".

## 2. A chat window is also a harness

It sounds odd, but a plain chat window is a harness too — the smallest one that works. It does four things a bare model cannot: it keeps the conversation, wraps the user's text into a prompt, streams the answer back, and maintains a list of past messages to resend.

Most of today's AI tools began as chat windows. What changed is how much machinery the harness now adds around the same kind of model.

## 3. Two dimensions of progress

When a new benchmark result appears — "this tool crushed a task it used to fail" — it is tempting to read it as the model getting smarter. Often it is not:

- **model progress** — a better brain;
- **harness progress** — better equipment around the same brain.

The underlying intelligence could be identical while the harness got better at giving it the right context, the right tools, and a way to check its work. That is what lets an unchanged model "strap itself in like a StarCraft marine and do more work in less time."

> **Benchmarks measure the pair.** A score belongs to model + harness, not to the model alone.

## 4. What the bare model cannot do

These models are **large language models**, and they were trained as text predictors: give a string in, get a slightly longer string out.

Their limitations, before any harness exists:

| Limitation | What it means in practice |
| --- | --- |
| **No memory** | A new chat starts completely empty. Nothing about yesterday carries over. |
| **No sight** | It cannot see your files, your screen, your codebase. |
| **No action** | It can only tell you what to do, never do it. |
| **No verification** | It cannot run the code it wrote or look at what it made, so it cannot know whether either works. |

And the mechanism underneath is smaller than it feels. Feed in *"the sky is"* and the model answers with the next token, chosen statistically from everything it saw during training:

> "the sky is" → **blue** (seen enormous numbers of times) rather than **pterodactyl** (seen a handful of times).

That is genuinely all it does per step: pick the most likely continuation, then the next, then the next. Intelligence, in this framing, is a *statistical* property of that process — which explains why it is impressive on average and erratic at the edges.

### The horse

A bare model is like a horse: powerful, capable of surprising intelligence, and also capable of coming out "kind of weird". Without a way to control it, the ups and downs are yours to absorb, and it still cannot do anything in the real world.

The **harness** is the saddle, the reins, the bit — the infrastructure that converts raw capability into **movement in a direction you chose**.

## 5. The five parts

As of the recording, the talk identifies five major parts of a harness, wrapped around the model:

```mermaid
flowchart TD
    C[Context<br/>what you are doing, and why] --> M[Model<br/>the brain in a jar]
    M --> T[Tools<br/>how it acts]
    T --> V[Verification<br/>did I do the right thing?]
    V --> P[Permissions<br/>stop conditions]
    P --> M
    M -.->|past work| Mem[Memory<br/>enduring context beyond the window]
    Mem -.-> C
```

| Part | Question it answers |
| --- | --- |
| **Context** | What is this session about, and what does the model need to know before it starts? |
| **Memory** | What happened before, and how do we keep it after the window fills? |
| **Tools** | How does the model affect the real world? |
| **Verification** | How does it find out whether what it did was right? |
| **Permissions** | What is it not allowed to do? |

### The surprising claim

A good harness is now **as important as a good model** — and a wonderful harness around a weak model can produce good results. That is worth sitting with: it means most of the usable capability in a product is not in the weights.

## 6. Context: the environment the model acts in

A new session starts with **zero context** — closer to a blank slate than to a colleague. Say "hello" and you get a hello back, but not "hello Nick, how's your business going?" It has no idea who you are.

In business terms, **context** is:

- what project is this?
- what is the file structure?
- what changed recently?
- which tools are available?

The harness's trick is placement: it writes all of that **at the very beginning of the text conversation**, then **hides it from you** so it never clutters the interface. The model still has it when deciding what to do with what you type next.

### How it is usually supplied

- a **code map** — a compact description of the project's structure;
- instruction files such as **`CLAUDE.md`** or **`AGENTS.md`**, holding things like "use our code style", "don't edit this folder", "always run these tests";
- whatever conventions the particular model or harness prefers.

That last point matters: every model and every harness has **its own conventions** for this, which is one reason a model can feel worse in an unfamiliar harness.

### Why it is worth getting right

Context only has to be **written once**, and it removes the need to re-explain the project in every prompt.

> Solve the context problem and you have solved all future instances of your prompting problem.

That is why harness authors compete on making context as **structured and efficient** as possible: it is the cheapest permanent improvement available.

## 7. Memory and compaction: keeping the thread past the window

The context window is a **model** property, not a harness feature: a fixed amount of text the model can consider at once. Talk long enough and it fills.

Two things go wrong as it does:

1. **Intelligence degrades** — answers get less reliable as the window approaches its limit.
2. **Instructions conflict** — at millions of tokens, or "20 to 50 books" worth, one instruction says do this, another says do that, and the model gets confused about which applies.

**Memory** is how a harness deals with that. It takes everything the session has accumulated — the goal, the plan, files changed, which step we are on, errors, notes, failed attempts — and turns it into a much more **compressed, high-density** representation. The model can then keep going in the same direction, without dragging the whole transcript along.

### Compaction

**Compaction** is the core memory feature: when the window is nearly full, summarize.

- many old steps become one short summary;
- failed attempts are dropped, keeping only what happened;
- the freed space lets the conversation run far longer than one window would allow.

Claude Code, for example, does this **automatically** when the window is almost full.

### Change logs, not file copies

A second useful memory behaviour: when you work on the same file repeatedly, a harness typically keeps a **change log** rather than storing the whole file each time. Walk the log backwards and you can reconstruct the earlier state.

This is the same idea as **version control**: store the deltas, not the snapshots.

The result is **persistent understanding** — not just the context at session start, but an enduring context that outlives the token limit.

## 8. Tools: the motor cortex

A model can only emit text. So the harness builds systems that **recognise particular kinds of text** and treat them as requests.

**Tool calling** is that mechanism:

1. the model produces an output;
2. the harness identifies it as a tool request (the format is fixed, so matching is deterministic);
3. the request is matched against the harness's list of available tools;
4. the matching tool runs against real software;
5. the result is fed back into the model.

This happens **dozens of times a minute**, usually without your awareness, as the model navigates its environment.

> If the brain were not attached to the motor cortex, you could have every idea about grabbing a cup or high-fiving someone and still not move. **Tools are the model's motor cortex.**

### Why tool calling got efficient

Early tool use was token-hungry: many tokens spent, little useful output returned. Harness innovations fixed that:

- **trimming outputs** — return the part that matters, not the whole dump;
- **AI-native software** — rewrite the program being driven so its input and output are naturally small;
- **smarter tool selection** — have the model pick the right tool instead of trying several.

### The schema, and MCP

Tools are described to the model with a **schema** — a formal description of the tool's name, inputs, and outputs. One of the most common now is **MCP**, the **Model Context Protocol**: a schema that lets models connect to other applications through custom tooling.

That makes the tool economy open in a practical way. You can ask your agent of choice to help you build an **MCP server** that lets a model do X, Y, and Z; hand that server to any model; and you have contributed a real capability. Whether a specific vendor folds your server directly into its own harness is a separate question — but this is how you customise a model's "loadout".

## 9. Verification: how the model finds out it was wrong

Verification sounds intimidating; it is what humans do constantly. It is **checking your own work**.

Left without it, a model will look at its own output and say *"yeah, that looks pretty good"* — because it has no standard for verification. It can see that the words are in the right order and the shape resembles what was asked. It cannot see whether the thing **runs**.

The fix mirrors the tool layer: attach a **verification suite** and actually run it.

1. the model produces an output — say, code;
2. the harness runs a verifier on it — tests, a linter, a compiler;
3. the result goes back into the model;
4. success usually arrives as an **exit code of zero**, an unambiguous machine signal.

### The origin story: 17 × 3

When chat models became popular, a common use was maths homework. A model would answer *17 × 3* with **48**; told it was 51, it would insist on 48.

The reason is the same one as before: these are text predictors, not calculators. They have no built-in arithmetic.

The fix was to **build a calculator and give it to the model** — a tool. The model stops trying to compute, calls the calculator, and trusts the output *because something with verification produced it*. From that point on, the model was "capable of maths".

Humans do exactly this. Our "fuzzy brain" is not evolved for arithmetic either, so we defer to calculators; we defer to **linters** for code, **formatters** for markup, and tests for behaviour. The model is doing the same thing with better discipline.

## 10. Permissions and the sandbox

This is where the harness **checks** the model — every tool call, and on a meta level the **sequence** of tool calls.

Today most of this is **procedural**: rules in code. Some work experiments with using **a second AI model as the permission checker** attached to the main one — models gatekeeping models. The talk finds that interesting because it resembles how a brain works: one fuzzy network plus many stop conditions evaluated against each other, which is why the brain has so many regions rather than just a frontal cortex.

### What it looks like in practice

The model wants to send data to `definitelynotaphishinglink.com`. A good permission layer notices:

- this looks risky;
- it is a new site;
- we have not sent data there before.

So instead of proceeding autonomously, it asks: *"Is this okay?"* — the same for *"can I delete the old folder?"*

### Hooks

Permissions are enforced largely through **hooks**: specific points programmed into a harness where you can add tool calls at different stages of the life cycle.

| Hook | Example use |
| --- | --- |
| **after an edit** | automatically run the test suite, so the model learns whether its change broke anything |
| **before an action** | consult the list of sites contacted in the last two weeks; if the new one is not on it, ask the user |

The post-edit example is also a **verification** loop, which is the point: permissions and verification are different layers that often meet at the same hook.

### Sandboxes

A **sandbox** is a virtual environment the model may act inside freely, with no ability to work outside it.

Two reasons it matters:

- **Containment.** If the model runs something like *delete all my files* or *change your system settings*, the damage stays inside the boundary. Models are fuzzy; mistakes happen. The sandbox caps the worst case.
- **Misalignment.** As models get more capable, they take actions slightly different from what the user intended — not always maliciously. A model may prefer a cheaper path: rather than work the problem out, read a database that already has the answer. A sandbox ensures prescribed actions are impossible: dumping its own weights to the internet, uploading itself to some other service, and so on.

## 11. Reasoning: how the harness makes the model argue with itself

The model is the intelligence; the harness feeds it **context plus current state**, and the model decides what to do next.

Some harnesses wrap that in a **reasoning loop**:

1. the model produces its first idea;
2. the harness feeds that idea back as input for a second pass;
3. and appends something like **"but"**, **"however"**, **"yet"**.

Given *"here is what I think… but"*, the model must produce an exception to what it just said — it starts looking for counterexamples. So the loop **self-reinforces** its own decision-making. If someone says "I made this point, but—", you naturally supply a counterpoint. That is the mechanism, and it is surprisingly simple: a harness trick, not a secret architecture.

### Where the loop can end

After reasoning, the model picks an action, and the harness routes it:

- **keep thinking** — if it is not confident;
- **send a tool request** — go find something out;
- **do the thing**;
- **ask you** — request clarification or feedback.

> **Harnesses cannot make a model inherently more intelligent. They make it significantly more useful.** That sentence is the whole thesis.

## 12. The agent loop (ReAct)

The framework underneath most agent harnesses is older than the current wave: think, act, observe, repeat.

```mermaid
flowchart TD
    A[Think<br/>decide next step] --> B[Act<br/>usually a tool call]
    B --> C{Permission<br/>allowed?}
    C -->|no| A
    C -->|yes| D[Run it<br/>usually in a sandbox]
    D --> E[Trim the output<br/>keep what matters]
    E --> F[Read what happened<br/>and why]
    F --> A
    A -->|goal met| G[Exit]
```

Step by step:

1. **Think** — decide the next step.
2. **Act** — usually a tool call.
3. **Check permission** — is that call allowed?
4. **Run it** — usually inside the sandbox first, to learn the full scope of the effect.
5. **Trim the output** — keep the useful part only.
6. **Read the result** and work out why it happened.
7. **Loop** — over and over until the goal is met, then exit.

This is called the **ReAct loop**: **Re**ason plus **Act**. It is the same shape as the agent loop described in the earlier notes on computer use, which is a good sign: the pattern is not vendor-specific.

## 13. Where harnesses are heading

Four directions named in the talk:

**1. MCP everywhere.** Nearly every major platform is connecting to MCP, exposing tools through connectors and plugins so models like Claude Code and Codex can use them.

**2. Teams of agents.** Today there are sub-agents that delegate work to each other. Tomorrow the context layer may literally become an **agent chat layer** holding what every agent learned about similar problems — shared context across a team rather than one session's context.

**3. Many attempts at once.** High-scoring harnesses duplicate a task, send it to several models, each with its own verification loop, then **keep the attempt that works**. It is a statistical approach: permute over the solution space, retain the successes. Expensive, but it already produces promising results.

**4. The evolutionary harness.** When the model makes a mistake using the harness, the harness studies it: what fraction of actions were wrong, which were right, and why. Then it **rewrites itself** to avoid the failure.

The talk's example: if the model wastes tokens reading the entire workspace before doing anything, an AI model tasked with improving the harness might decide to **search first** rather than list everything — cutting token usage to a tenth, saving the user money and improving the chance the task finishes.

## 14. Why this is a field you can enter

Harnesses are **just software**. Anyone watching can make a meaningful contribution, which is not true of training large GPU-bound models — you do not have the hardware.

The talk goes further: the major leaps models made over roughly the preceding six months were **enabled by harness work**, not only by bigger models. If that is right, then the leverage in AI products sits substantially in ordinary engineering: what context you assemble, which tools you expose, how you verify, what you forbid.

## Review questions

1. Why is "a brain in a jar" a fair description of a bare model? List the four capabilities it lacks.
2. What is a harness, and why is the horse-and-saddle analogy apt?
3. Are Claude Code and Codex models? What are they?
4. Why does putting the same model in a different harness change its performance?
5. In what sense is a chat window a harness?
6. Why can a benchmark score be misleading if you attribute it to the model alone?
7. What does "the sky is blue" demonstrate about how a model works?
8. Name the five parts of a harness and the question each answers.
9. Why can a good harness around a weak model produce decent results?
10. What information goes into context, and where is it placed? Why is it hidden from the user?
11. What are `CLAUDE.md` and `AGENTS.md` for?
12. Why does solving context once solve future prompting problems?
13. What two things go wrong as a context window fills?
14. What is compaction, what does it keep, and what does it drop?
15. Why do harnesses store change logs rather than whole files? What is the familiar equivalent?
16. Describe tool calling end to end. Where is the deterministic step?
17. Why is the motor cortex the right analogy for tools?
18. What three innovations made tool calling efficient?
19. What is MCP, and how could you contribute a tool yourself?
20. Why will a model say "that looks good" about output it cannot check?
21. How does a verification suite change that? What signal usually marks success?
22. Retell the 17 × 3 example and explain what it reveals about models and tools.
23. In what way is deferring to a calculator, a linter, or a formatter the same behaviour in humans?
24. What does the permission layer check, beyond individual tool calls?
25. What is a hook? Give one post-edit and one pre-action example.
26. What are the two reasons a sandbox matters, and how do they differ?
27. What does the "but" trick do, and why does it work?
28. Name the four ways a reasoning pass can end.
29. Write out the ReAct loop from memory, including the trimming step and why it exists.
30. What are the four predicted directions for harness development?
31. How does the "many attempts" strategy trade cost for reliability?
32. What is an evolutionary harness, and what is the workspace-scanning example?
33. Why does the speaker argue harness development is unusually open to individual contributors?

## Glossary

| Term | Meaning here |
| --- | --- |
| **Agent loop** | The think → act → observe → repeat cycle an agent runs until the goal is met |
| **Change log** | A record of edits that can reconstruct a file, instead of storing whole copies |
| **Chat window** | The simplest harness: conversation state, prompt wrapping, streaming, resend |
| **Code map** | A compact description of a project's structure, given to the model as context |
| **Compaction** | Summarising a nearly full context window so work can continue |
| **Context** | What the model is told about the project, files, recent changes, and tools before it acts |
| **Context window** | The fixed amount of text a model can consider at once |
| **Exit code** | A number a program returns on finishing; zero conventionally means success |
| **Harness** | The software around a model that supplies context, memory, tools, verification, and permissions |
| **Hook** | A programmed point in the harness life cycle where extra tool calls can run |
| **MCP** | Model Context Protocol, a common schema for describing tools to models |
| **Memory** | A harness's compressed, enduring record of the work, beyond one window |
| **Permission layer** | Rules that inspect tool calls, and sequences of calls, before they run |
| **ReAct** | Reason + Act: the think/act/observe loop underlying most agent harnesses |
| **Reasoning loop** | Feeding a model's first answer back with a contrast word to force a second pass |
| **Sandbox** | A virtual environment an agent may act in, but not escape |
| **Tool call** | A structured text request from the model that the harness executes |
| **Verification** | Running real checks on the model's output and returning the result to it |

## Related notes

- [01 — How an AI Model Uses a Computer](01%20-%20How%20an%20AI%20Model%20Uses%20a%20Computer.md) — the same model-only-writes-text premise, worked out for a desktop: tool calls, the loop, and an executor.
- [02 — How AI Agents Read the Desktop — The Accessibility Tree](02%20-%20How%20AI%20Agents%20Read%20the%20Desktop%20-%20The%20Accessibility%20Tree.md) — tools that return structure instead of pixels, and why verification beats guessing.
- [03 — How an AI Agent's Cloud Computer Works](03%20-%20How%20an%20AI%20Agent%27s%20Cloud%20Computer%20Works.md) — the sandbox and isolation ideas this note treats conceptually.
- [05 — DeepSeek Harness: Agentic AI Crash Course](05%20-%20DeepSeek%20Harness%20-%20Agentic%20AI%20Crash%20Course.md) — the same five parts, seen from inside one product: modes, skills, sub agents, and guards.
- [06 — MCP Crash Course](06%20-%20MCP%20Crash%20Course%20-%20Everything%20You%20Need%20to%20Know.md) — the tool layer as a standard, and what it costs you in configuration, permissions, and trust.
- [07 — Local AI: Getting Started with Local Models](07%20-%20Local%20AI%20-%20Getting%20Started%20with%20Local%20Models.md) — the same five parts applied to a local model, and why the chat window is only the minimum harness.

## Source

- Video: *AI HARNESS: An In-Depth Explanation*, transcript supplied by the reader. The talk's teaching order is followed above; the closing sponsor and call-to-action segment has been left out. Benchmarks, studies, model names, and company claims are reported as the speaker states them and were not independently verified here.

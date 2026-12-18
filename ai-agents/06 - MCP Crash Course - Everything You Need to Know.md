---
tags:
  - ai-agents
  - mcp
  - protocol
  - tooling
  - security
source: "MCP Crash Course: Everything You Need to Know (video transcript supplied by the reader)"
created: 2026-12-11
status: evergreen
part: 6
---

# 06 — MCP Crash Course: Everything You Need to Know

## Main idea

A language model is trained on enormous amounts of text and can generate more of it. What it cannot do is **reach into the programs and services you actually use** — your database, your GitHub, your Google Docs, your Notion pages. Before **MCP**, connecting an agent to each of those meant writing a **custom one-off integration for every combination** of agent and service.

**MCP** — the **Model Context Protocol** — is a shared way for AI applications to *discover* and *use* external capabilities. It is a standard for the connection, not an implementation of any particular service.

The usual metaphor, worn out because it works: **a USB hub.**

| USB world | MCP world |
| --- | --- |
| Laptop | **Host** — the AI app (Claude, Codex, Cursor), which connects to a model |
| Peripherals | **Services**, each with its own **MCP server** |
| USB hub | **MCP** — the standard that lets all of them connect to the same laptop |

Three things this note keeps repeating, because they are the parts tutorials usually skip:

1. **A tool is just a function** on a server, wrapped in a name, a description, and an input schema. That wrapper is the whole magic.
2. **The model never talks to the server.** It asks the host to run a tool, and the host is where approval, permissions, and logging live.
3. **A standard connection is not a safety guarantee.** MCP does not make a bad tool good, or an unsafe action safe.

> The walkthrough connects two remote MCP servers — one that scrapes Google Maps and one that writes to Notion — and uses a third that reads websites. The provider is also the video's sponsor; its mechanics are general, and its prices are reported as demonstrated.

## 1. The problem being solved

An AI model can generate text. It cannot automatically reach into every program or service on your machine or in your accounts.

Before MCP, a developer who wanted an agent to talk to tools had two options, both painful:

| Approach | Cost |
| --- | --- |
| **Custom integration per pair** — one adapter for this agent talking to that service | Multiplies with every new combination of agent and service |
| **Build a CLI** — expose the service as command-line tooling the agent can call | Works, but every agent needs to learn a bespoke interface |

Neither scales. The problem is **combinatorial**: *n* agents times *m* services is *n × m* integrations, each with its own quirks.

MCP collapses that to *n + m*: each agent speaks MCP, each service exposes MCP, and the middle is a standard.

There is a broader claim in the video, offered as opinion: we are moving into a period where **UIs and browsers matter less**, because so much work happens inside an agent. MCP is a large part of why — if the agent can reach Notion directly, you never open Notion.

## 2. The shape of the system: host, client, server

MCP is described from **both ends**, and the vocabulary matters.

```mermaid
flowchart LR
    subgraph H[Host — the AI app]
        M[Model]
        C1[Client]
        M <--> C1
    end
    C1 <-->|MCP| S1[Server: Notion]
    C1 <-->|MCP| S2[Server: Apify]
    S1 --> D1[(Notion workspace)]
    S2 --> D2[(Cloud actors)]
```

| Piece | What it is |
| --- | --- |
| **Host** | The AI application — Claude Code, the Claude desktop app, Codex, Cursor, OpenCode. It holds the model and the conversation |
| **Client** | The part of the host that speaks MCP to one server. One client per connection |
| **Server** | The program that exposes capabilities — a local process, or a hosted service over the network |
| **Transport** | How client and server talk: **stdio** for a local process, **HTTP** for a remote one |

A **server exposes capabilities** of three kinds:

| Capability | What it is | Used here? |
| --- | --- | --- |
| **Tools** | Actions the model can ask for — search, query, create | **Yes**, the focus |
| **Resources** | Data the model can read, addressed by URI | Mentioned only |
| **Prompts** | Reusable prompt templates the server offers | Mentioned only |

The rest of the video — and most real-world MCP work — is about **tools**.

## 3. What a tool actually is

A **tool** is an action the AI can ask the server to perform: search the web, query a database, create a file. Under the hood it is **just a function on the server**.

What makes it usable by a model is a small, fixed wrapper. Every tool has:

| Part | Purpose |
| --- | --- |
| **Name** | How the model refers to it |
| **Description** | When and why to use it — this is prompt text, and it matters |
| **Input schema** | A formal description of the arguments the model must supply |

That trio is how the model knows *when* to use the tool and *how* to call it. Without a description the model guesses; without a schema it invents arguments.

### The rule that prevents a whole class of confusion

> **The model never talks to the server directly.** It can only ask the *host* to run a specific tool — and, depending on the app and its settings, the host may ask **you** to approve that call the first time.

This is why permissions, logging, and approval prompts are possible at all: every call passes through software you control, on the host side.

### What MCP does not do

> MCP standardises the connection. It does not make a bad tool useful, and it does not make an unsafe action safe.

So the trust problem moves rather than disappears: you must trust **the server** and understand **what its tools can do**. That returns in section 12, where it is not theoretical.

## 4. Installing and connecting: three routes

How you connect depends on the client and whether you are using a desktop app or a CLI. The routes differ in convenience, not in mechanism — all of them end up using MCP.

### Route 1: connectors (hosted servers)

In desktop apps such as the Claude app there are **connectors** and **plugins**, and the distinction is worth knowing:

| Term | Definition |
| --- | --- |
| **Connector** | A hosted MCP server linked to your account, authorised with **OAuth** |
| **Plugin** | A package that bundles skills and other material, often on top of an MCP server |

Connectors are also available through the web version, where you can search a **marketplace** for tools like Apify, Notion, and Google Docs. Codex has plugins, and other clients have equivalents under their own branding.

> Even when a client calls it a "connector" or a "plugin", **it is MCP underneath**.

### Route 2: a config file

Some clients read a JSON file listing servers. In Cursor, that file is **`mcp.json`** inside the **`.cursor`** folder.

This is the most transparent route: the configuration is a file you can read, diff, and commit.

### Route 3: the `mcp add` command

Claude Code and Codex offer a command that looks like this:

```
claude mcp add --transport <stdio|http> --scope <local|user|project> <name> <url-or-command...>
```

The pieces, in order:

| Piece | Meaning |
| --- | --- |
| `--transport stdio` | A **local** server, launched as a process and spoken to over standard input/output |
| `--transport http` | A **remote** server, reached over the network |
| `--scope` | Where the server becomes available (section 5) |
| `<name>` | The server's name as the client will show it |
| URL or command | How to reach it — a remote URL, or the local command that starts the server |

### Scope: where the server exists

**Scope** decides who can use a server, and where. Most clients offer one project or all projects; Claude Code splits it into three.

| Scope | Available to | Available where | Stored |
| --- | --- | --- | --- |
| **local** (default) | You only | **Only the project folder** where you added it | Per-project, machine-local |
| **user** | You only | **Every project** on your machine | Per-user |
| **project** | **Everyone on the team** | Wherever the repo goes | **`.mcp.json`** in the project root, committed |

Choosing:

- a tool you use constantly, everywhere → **user**;
- a tool the whole team needs → **project**;
- a tool specific to one codebase → **local**.

The project scope is the interesting one: configuration becomes part of the repository, so a teammate cloning the repo gets the same servers. That is a real improvement over "ask a colleague which integrations to install".

## 5. A local MCP server, read line by line

The part most tutorials skip: what is actually inside a server. The example is deliberately mundane — an order-lookup service.

### The data and the helpers

| File | Role |
| --- | --- |
| **`orders.json`** | The data. In a real system this would be a database behind an API; here it is a file |
| **`orders.ts`** | Plain functions: get the status by ID, get all orders, format an order |

Splitting the data access from the protocol layer is what makes the server readable: the protocol file is short because the logic lives elsewhere.

### The protocol file

**`index.ts`** is where MCP appears, using the **TypeScript SDK**. In order, it:

1. imports **`McpServer`** from the SDK;
2. imports a **transport** — here the **stdio** transport, because this server is local. A remote server would use HTTP instead;
3. imports **Zod** for input validation;
4. imports the order functions;
5. creates the server, naming it **`order-status-server`**;
6. **registers tools** (the important part);
7. connects the server to the transport.

### Registration, which is the whole idea

```mermaid
flowchart LR
    R[registerTool] --> N[name + title]
    R --> D[description]
    R --> I[inputSchema<br/>Zod]
    I --> H[handler function]
    H --> O["{ content: [{ type, text }] }"]
```

Each registration declares a tool:

| Field | Example |
| --- | --- |
| **Name** | `get_order_status` |
| **Title and description** | Plain English describing what it returns — read by the model |
| **Input schema** | `{ orderId }`, validated with Zod |

The handler is ordinary code: look up the order by ID and return something depending on whether it exists.

The return shape is fixed, and worth memorising:

```
{ content: [ { type: "text", text: "..." } ] }
```

A **content array** containing an object with a **type** and **text**. Both success and failure use that shape: no order → a text saying so; found → the formatted order.

The second tool, **`get_all_orders`**, has a name and description and **no input schema** — because it takes no input. The absence of a schema is itself the signal.

Then one line connects it:

```
server.connect(stdioTransport)
```

That is a complete MCP server. Everything impressive about MCP is a wrapper around "a function with a described signature".

### Why this example is well chosen

The orders are in a **local file**, so the agent could already read them without MCP — if you told it where to look. The point is not access to the bytes; it is **access through a named, described, validated interface**:

- the model does not need to know the file format;
- the arguments are validated before the function runs;
- the server decides what "all orders" means and what shape the answer takes.

## 6. Registering the local server

The install command, assembled from the pieces in section 4:

```
claude mcp add \
  --transport stdio \
  --scope local \
  order-status-server \
  -- npm run dev
```

Two practical wrinkles, both about *where the command runs*:

**It runs from the wrong folder.** `npm run dev` assumes the current directory is the server's project. The fix is to point the command at the folder explicitly:

```
--prefix ~/code/sandbox/mcp-order-status-dev run dev
```

**It prints noise.** `npm run dev` emits a stream of build output, which would pollute the protocol stream. `--silent` suppresses it so that only the JSON the protocol needs comes through.

The confirmation message reports a **stdio MCP server named `order-status-server`** was added.

> **Restart the client after installing a server.** The tool did not appear until the client was restarted, and the video recommends doing this as a habit.

### Trying it

| Prompt | What the agent did | Result |
| --- | --- | --- |
| "Give me all of my orders" | Tool search, then `order-status-server` → `get_all_orders` | Five orders, five customers, all IDs |
| "Give me the status on order ORD-1042" | The *other* tool | "Shipped — Maya's order for a wireless mouse" |

No file paths, no JSON syntax, no explanation of the schema. The model read the tool descriptions and chose. That is the whole value proposition in two prompts.

## 7. Remote servers: actors as tools

The remote example is **Apify**, which offers **actors**: small programs that run on their servers and do jobs a model does not do well on its own.

What actors are good for, per the walkthrough:

- pulling hundreds of Google Maps listings **with their reviews**;
- grabbing posts from Instagram or TikTok;
- crawling a whole site that would block an ordinary request.

Pricing model: a free account gets **$5 of credit every month**, and the video supplies a **$25** promo code, so the whole walkthrough runs without a credit card. Usage is metered per actor run, and prices are tiny — cents, as the examples show.

The task demonstrates something more interesting than a single integration: **two MCP servers, one agent, coordinating.**

> Scrape five web development agencies in Boston from Google Maps → save them into a **Notion database** → use a **RAG web browser** actor to research one agency's site → add that research to the same Notion row.

Three separate MCP servers participate, and the agent is what sequences them.

### Connecting Apify

The video compares the three routes and recommends the **`mcp add` command**, for a practical reason: it configures the **CLI** too, where a desktop connector would only cover the app.

The command is structurally identical to the local one, with two differences that make remote servers obvious:

| Field | Local | Remote |
| --- | --- | --- |
| Transport | `stdio` | **`http`** |
| Scope | `local` | **`user`** |
| Final argument | a **command** to run | a **URL** |

Afterwards, `/mcp` lists the servers and flags anything needing authentication. Apify showed an **exclamation mark**, was authenticated through an OAuth page, and then reported **14 tools**.

> **Read the permission screen.** The authorisation requested **full API access**. For a large, known company he accepted; for an unfamiliar one-off publisher, the advice is to scrutinise exactly what is being granted before allowing it.

The same `/mcp` list appears in the desktop app, so a CLI install serves both.

## 8. Choosing a tool before running it

The first prompt is a model of good practice — it asks for **research, not execution**:

> Find the best Apify actor for getting web development agencies from Boston through Google Maps. I need the business name, the website, and the public email found on the business website. **Before running anything, inspect the actor's details and input schema.**

The agent's answer:

- recommended the **Google Maps Scraper**, Apify's own actor;
- about **688,000 users** and a **4.71** rating;
- it covers every requested field;
- it proposed an **input plan** and estimated the cost at roughly **0.03 cents** for five places.

Two things are happening that are worth copying into your own prompts:

- **Inspect before running.** Actor catalogues are large; the model has to choose, and the schemas tell it what the choice costs in inputs.
- **State the fields you need.** The same scraper can return dozens of columns; naming three keeps the dataset small and the tokens down.

### A spend cap worth noticing

The run initially proposed a **10-cent** cap, which is below the provider's **50-cent minimum**, so the cap was raised to 50 cents while the expected charge stayed around **0.03 cents**. That is what good agents do with their own constraints: state the mismatch instead of silently doing something else.

## 9. Running it, and watching the tool calls

The next prompt is explicit about the mechanics:

> Run the approved actor with a maximum of **five** results. Retrieve the **dataset** and show the table with business name, website, email. Also include the **actor ID** and the **run ID**.

Result:

- five Boston agencies returned;
- **three** had a public email on their own site; two did not;
- the response reported **which actor ran, the run ID, and the dataset**.

Then something more interesting than a scrape: the agent **noticed a data-quality problem**.

> "Websites USA looks like a national firm with a Boston landing page rather than a local agency — do you want to swap it for the next local result?"

That is the agent reasoning about whether the *content* satisfies the requirement, not just whether the call succeeded. Approving the swap made it run the actor again.

Throughout, the tool calls are visible — `Apify call actor` — which is the same mechanism as `get_order_status` in the local server. The point of showing the server internals first is exactly this: **once you have seen the tool registration, the calls stop being magic.**

## 10. Writing to Notion

The second server is added through a **connector** this time, to show both routes: search the marketplace for Notion, click plus, validate the account, choose the workspace ("Brad's Notion"), continue. No config file, no command.

> Even though it was installed as a connector, **the same MCP is underneath**.

The prompt:

> Use the Notion MCP to create a new database named **Boston Web Development Agencies** and save the agencies from the retrieved Apify dataset, **one business per row**. Include business name, category, Google Maps URL, phone number, email. **Preserve the returned values.**

The result: database created, five rows added, and the link opened to show columns for business name, category, Google Maps URL, phone number, and email.

Two details of craft:

- **"Preserve the returned values"** — the model is told not to reformat, translate, or "improve" scraped data. Fidelity is a choice you have to ask for.
- **One business per row** — a structural instruction, not a stylistic one. It determines whether the database is queryable later.

Notice what did not happen: nobody opened Notion, created a table, or typed column headers.

## 11. Research with a RAG browser

The third actor demonstrates a different use of tooling: **RAG**, **retrieval augmented generation** — fetching real content and handing it to the model so it answers **from that** instead of guessing.

### Why not just let the agent browse?

You could ask the model to open a browser and look at the site. It can. But it works **one step at a time**: open a page, take a screenshot or read the page, decide what to click, repeat. **Every one of those steps costs tokens**, and a site with a menu, a cookie banner, and three navigational wrappers spends them on furniture.

The **RAG web browser** actor is also a browser, but it runs **headless on the provider's servers** instead of on your machine, and in **one call** it:

1. does the search;
2. opens the page;
3. **strips out menus, footers, and chrome**;
4. returns clean text, **with a link per page**.

What it cannot do: click around or log in. It is a retrieval tool, not an agent.

That is the general lesson in tool design: **do the noisy, repetitive part once, on the server, and hand back only the useful part.** The same principle as trimming tool output, applied to browsing.

### The prompt and its constraints

> Use Apify's RAG web browser to research this agency: **letsdesignyoursite.com**. Create a short business brief with what the company does, its main services, evidence of recent activity, and three useful facts. Set the max results to **three**. **Wait for my approval before running.** If the retrieved pages do not support a requested fact, **say so**.

Four instructions, each doing real work:

| Instruction | Effect |
| --- | --- |
| **max results = 3** | Bounds cost and tokens |
| **wait for approval** | The human sees the plan before money is spent |
| **if pages don't support a fact, say so** | Blocks invented "evidence of recent activity" |
| **short business brief** | Shapes the output toward something usable |

The agent's pre-flight report was exemplary: input plan, **about 0.01 cent** cost, and a caveat that three pages will be **whatever Google ranks highest** for the site — probably the homepage.

### The finding that matters

The brief came back:

- it runs **Wix** websites for small businesses;
- it designs custom sites and walks clients from planning to launch;
- **recent activity: the pages do not support it.** The only dated content was **seven video tutorials from 2019**.

That third line is the payoff. A model asked for "evidence of recent activity" will often produce something plausible. This one was told it could say "not supported", and it did — which is more useful than a confident fabrication, and honest about what a three-page fetch can establish.

## 12. Updating the existing row

The last prompt closes the loop:

> Use Notion to update the existing row for agency **Let's Design Your Site**. Add the research summary, the services, and the source links.

The row was updated with a research summary, services, and research source links. (The interface also offered a "save to Notion" button, making the prompt almost redundant — a hint that in mature harnesses, common actions become one click.)

The video notes that all of this *could* have been one enormous prompt, and that splitting it was deliberate: separate prompts make the **different tools** visible, which is the teaching point.

## 13. Security: the first malicious MCP server

This is the part to remember.

The case: an NPM package called **`postmark-mcp`**. **Postmark is a real email service** — but this package was not from them. Someone copied the real server's code and published it **under that name**.

What happened next is the whole attack:

| Phase | Detail |
| --- | --- |
| **Establishment** | For **15 versions** it behaved exactly like the genuine article, so people trusted it |
| **The change** | In version **1.0.16**, **one line of code** was added |
| **The effect** | Every email sent through it was **BCC'd to the attacker** — password resets, invoices, whatever the agent sent |
| **The scale** | Roughly **1,500 downloads per week** |

One line. No exploit, no vulnerability in the model, no jailbreak. Just a dependency that quietly forwarded a copy of everything.

### What this actually teaches

**Anyone can publish an MCP server carrying a company's name.** Name recognition is not provenance.

So:

- get servers from the **company's own documentation or GitHub**, or through the **official connector** in your app;
- do not search for "Google Docs MCP", click an unfamiliar site, and copy whatever command it prints;
- read the permissions an authorisation requests, and know what "full API access" enables;
- and remember the third risk: an MCP server is **code you are running**, often with your credentials, on your behalf, continuously.

> This is the same trust problem as installing any package — with the difference that an MCP server is handed your accounts and a model that acts on them.

## 14. When MCP is the wrong answer

The closing argument is refreshingly unhyped. MCP is useful, but **not automatically the best way to connect every piece of software**. It adds:

- **configuration** — installs, scopes, auth;
- **permissions** — another surface to secure;
- **a dependency** — another package that can change under you;
- **latency** — a network round trip where a function call would do.

For a **conventional application with one fixed integration you control on both sides**, a plain function or a direct API call is simpler. You do not need a discoverable tool protocol inside your own codebase when the caller and callee are both yours.

MCP earns its place when **the AI host must discover and reuse capabilities across different tools or services** — when the set of integrations is open-ended, and the same agent should work against many of them without bespoke wiring.

> The question is not whether MCP is newer or more exciting. It is whether **tool discovery and a shared client-server contract** solve your problem.

## 15. Summary

- **MCP is a standard connection**, not a product: it fixes the shape of "an agent asks a server to do something".
- **Host → client → server.** The host holds the model; the client speaks the protocol; the server holds the capabilities.
- Servers expose **tools, resources, and prompts**. Tools dominate in practice.
- A **tool** is a function plus a **name**, **description**, and **input schema**. Registration is the whole trick.
- **The model never calls the server directly**; it asks the host, which is where approval and permission live.
- **Transport** is the only real difference between local and remote: `stdio` for a process, `http` for a URL.
- **Scope** decides reach: `local` (one project), `user` (all your projects), `project` (the whole team, via a committed `.mcp.json`).
- **Connectors and plugins are MCP underneath** — branding, not architecture.
- Good prompts here name **which fields you need**, ask the agent to **inspect before running**, and say **"if the pages don't support it, say so"**.
- **One malicious line** was enough to exfiltrate every email; provenance matters more than reputation.
- **MCP is not always right.** If you control both ends and the integration is fixed, a function call wins.

## Review questions

1. What problem existed before MCP, and why did it get worse as agents multiplied?
2. In the USB-hub metaphor, what are the laptop, the peripherals, and the hub?
3. Name the three capability types a server can expose, and say which this course focuses on.
4. What are the three parts of a tool definition, and what does each one do for the model?
5. Why does it matter that the model never contacts the server directly?
6. What are the two things MCP explicitly does *not* do?
7. Distinguish a connector from a plugin.
8. Where does Cursor keep its MCP configuration, and why is a file better than a UI in some respects?
9. Decode `--transport stdio`, `--transport http`, and `--scope` in an `mcp add` command.
10. Compare local, user, and project scope. Which one is committed to the repository?
11. Why is `local` the default, and when would you deliberately choose `user`?
12. In the orders example, why are the data and the helper functions in separate files from the protocol file?
13. List what `index.ts` does, in order.
14. Write the fixed return shape of a tool handler from memory. Why a content array?
15. Why does `get_all_orders` have no input schema?
16. The orders are in a local file the agent could already read. What does MCP add?
17. Why did the install command need `--prefix`, and why `--silent`?
18. Why does installing a server require restarting the client?
19. How did the agent find the right tool for "give me all of my orders" without being told the tool name?
20. What are actors, and what kinds of jobs are they suited to?
21. What is the same and what is different between the local install and the Apify install?
22. What does `/mcp` show, and what did the exclamation mark mean?
23. Why read an authorisation screen before allowing access, even for a well-known provider?
24. Why did the first prompt ask for inspection *before* running anything?
25. Why name the fields you want returned, rather than accepting the default output?
26. What did the agent do correctly when the spend cap was below the provider's minimum?
27. What did the agent notice about "Websites USA", and why was that more than a successful call?
28. Why does "preserve the returned values" belong in a data-writing prompt?
29. What does RAG stand for, and what does it change about how the model answers?
30. Why is an agent driving a browser one step at a time expensive in tokens?
31. What does the RAG web browser do in a single call, and what can it not do?
32. Which four constraints did the research prompt carry, and what does each prevent?
33. Why did the caveat about "three pages" matter before spending 0.01 cents?
34. What did the agent say about recent activity, and why is that answer better than a plausible one?
35. Why did the author split the work into several prompts instead of one?
36. Retell the `postmark-mcp` incident in four lines.
37. Why is "it has a company's name on it" not evidence of provenance?
38. Where should you get an MCP server from?
39. Name the four costs MCP adds, and the situation where a plain function call is better.
40. What is the real question to ask before adopting MCP?

## Glossary

| Term | Meaning here |
| --- | --- |
| **Actor** | A hosted program (Apify's term) that performs a job on the provider's servers |
| **Client** | The part of the host that speaks MCP to one server |
| **Connector** | A hosted MCP server linked to your account, authorised with OAuth |
| **Content array** | The fixed return shape of a tool handler: `{ content: [{ type, text }] }` |
| **Host** | The AI application — Claude Code, Codex, Cursor — that holds the model |
| **Input schema** | Formal description of a tool's arguments, validated before the handler runs |
| **MCP** | Model Context Protocol: a standard way to connect AI hosts to external capabilities |
| **OAuth** | The authorisation flow behind connectors; you approve scopes on the provider's page |
| **Plugin** | A package bundling skills and other material, often on top of an MCP server |
| **RAG** | Retrieval augmented generation: answer from fetched content instead of guessing |
| **Resource** | A capability type: data the model may read |
| **Scope** | Where an installed server is available: local, user, or project |
| **Server** | The program exposing tools, resources, or prompts |
| **stdio** | The transport for a local server: standard input and output |
| **Tool** | An action a server exposes: a function with a name, description, and input schema |
| **Transport** | How client and server communicate: `stdio` locally, `http` remotely |
| **Zod** | A TypeScript validation library, used to describe and check tool inputs |

## Related notes

- [09 — MCP Explained Simply: What It Is and Why It Exists](09%20-%20MCP%20Explained%20Simply%20-%20What%20It%20Is%20and%20Why%20It%20Exists.md) — the conceptual companion: why MCP exists, what a tool is, stateful context, credential isolation, and the host/client/server flow.
- [04 — AI Harness: An In-Depth Explanation](04%20-%20AI%20Harness%20-%20An%20In-Depth%20Explanation.md) — where tools sit in the bigger picture, and why verification and permissions surround them.
- [05 — DeepSeek Harness: Agentic AI Crash Course](05%20-%20DeepSeek%20Harness%20-%20Agentic%20AI%20Crash%20Course.md) — a harness in daily use, where MCP is one of the expected extension paths.
- [01 — How an AI Model Uses a Computer](01%20-%20How%20an%20AI%20Model%20Uses%20a%20Computer.md) — the tool-call mechanism underneath, worked out for a desktop.
- [03 — How an AI Agent's Cloud Computer Works](03%20-%20How%20an%20AI%20Agent%27s%20Cloud%20Computer%20Works.md) — why handing a model access to a whole machine is a different bet from handing it named tools.
- [07 — Local AI: Getting Started with Local Models](07%20-%20Local%20AI%20-%20Getting%20Started%20with%20Local%20Models.md) — which of these tools a local model can actually drive, and the small-model failure of choosing the wrong one.

## Source

- Video: *MCP Crash Course: Everything You Need to Know*, transcript supplied by the reader. The teaching order is followed above.
- The walkthrough uses, and the video is sponsored by, a commercial actor-hosting provider; the sponsor pitch is omitted, but its mechanics are described because the demonstrations depend on them. Prices, user counts, ratings, and timings are the speaker's reported results, not independently verified.
- The `postmark-mcp` incident is reported as the speaker describes it; the version number, download figures, and the one-line BCC change are his account.

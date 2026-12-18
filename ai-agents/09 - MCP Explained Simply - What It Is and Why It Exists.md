---
tags:
  - ai-agents
  - mcp
  - protocol
  - tooling
  - security
  - beginner
source: "MCP Explained Simply — What It Is and Why It Exists (video transcript supplied by the reader)"
created: 2026-12-18
status: evergreen
part: 9
---

# 09 — MCP Explained Simply: What It Is and Why It Exists

## Main idea

A **large language model (LLM)** — the part of an AI system that reads and writes text — can answer questions from what it was trained on. To be useful in a real business, it also has to reach **live systems**: a database with real orders, a product search index, a payment provider, a team chat. Every one of those systems has its own way of being called.

**MCP** — the **Model Context Protocol** — is a shared standard between the two sides: the AI application on one side, and each tool or data source on the other. It is not a new database, a new API, or a magic capability booster. It is the **adapter layer** that lets one AI application talk to many tools through one consistent language, without writing a fresh integration for every model–tool pair.

The talk builds that argument in a deliberate order:

1. **The problem:** custom integrations multiply out of control.
2. **Why APIs alone are not enough:** APIs were designed for human programmers, not models.
3. **What MCP adds:** discovery, stateful context, credential isolation, model portability, and a standard protocol.
4. **How it is built:** host, client, server, and a six-step request flow.
5. **Who builds the servers:** vendors, community projects, and your own team.

Five ideas are worth holding onto throughout:

| Idea | One-line version |
| --- | --- |
| **Glue, not replacement** | MCP removes custom integration code; it does not replace the APIs underneath. |
| **Discovery** | The model learns which tools exist at runtime instead of endpoints being hardcoded. |
| **Context** | MCP sessions are stateful, so follow-up requests can rely on what came before. |
| **Secrets stay server-side** | The model asks for a tool; the server talks to the API using credentials the model never sees. |
| **A standard port** | One protocol lets many models meet many tools, so swapping a model is a host change, not a rewrite. |

> **A note on the examples.** The talk uses an imaginary e-commerce support chatbot, a Kubernetes pod, an order lookup, and a payment refund to illustrate each point. Those are teaching scenarios, not reports of a real deployed system. Product names that appear — PostgreSQL, Elasticsearch, Stripe, Slack, Kubernetes, Zapier — are examples of the kinds of tools being connected.

---

## 1. The problem: an integration explosion

### A seemingly simple chatbot request

The talk opens with a back-end engineer whose team is asked to build an **AI-powered customer support chatbot** for an e-commerce platform. On the surface it sounds routine. Then the actual requirements arrive:

| Customer says | The chatbot must reach | Kind of system |
| --- | --- | --- |
| "Where is my order?" | PostgreSQL database with about 2 million orders | Relational database |
| "Do you have this in blue?" | Elasticsearch product catalog with about 500,000 products | Search engine |
| "I want a refund." | Stripe payment API to process the refund | Payment service |
| (after a refund) | Slack API to notify the finance team | Team messaging |

Each of these is a real system with its own address, authentication method, error format, and rate limits. **Rate limits** are caps a service places on how often you may call it in a given time window. **Authentication** is how a caller proves it is allowed in — usually with an API key or token.

### The naive plan, and why it falls apart

The engineer starts building custom integration code, connecting the model — say Claude — to PostgreSQL. Then another integration for Elasticsearch. Then an authentication and data-formatting layer for Stripe, then for Slack. That is four integrations for one model, because each system needs its own glue.

Then the manager changes the plan: use GPT-4 for simple quick-response questions because it is faster. Now the same four integrations must be built **again for GPT-4**. Two models times four data sources means **eight custom integrations**. Each one has different authentication, different error formats, and different ways of handling rate limits. The codebase is already a mess.

Two months later the company decides to try Gemini, and everything is rewritten a third time. That is the problem MCP exists to prevent.

### The arithmetic of the mess

The pattern is called **combinatorial growth**: the number of things you must build is not the number of models plus the number of tools, but their product.

| Setup | Models | Tools | Custom integrations (model × tool) |
| --- | ---: | ---: | ---: |
| One model, four tools | 1 | 4 | 4 |
| Add a second model | 2 | 4 | 8 |
| Add a third model | 3 | 4 | 12 |

In general, with *n* models and *m* tools, the naive approach needs **n × m** integrations. Add one tool and every model needs a new integration; add one model and every tool needs a new integration. That is why the work never seems to end.

MCP changes the shape of the problem. Each model connects to a standard protocol, and each tool exposes itself through that same protocol, so the cost becomes roughly *n* host connections plus *m* server adapters instead of their product. This is the same point the companion note makes with the USB-hub metaphor; this note builds it from the integration story.

### A question in the middle of the story

At this point a listener might reasonably ask: **"We already have APIs. Programs have talked to each other through HTTP APIs for years. Why can't an LLM just use an API like any other program?"**

That question is the pivot of the whole talk. The answer is not that APIs are broken. The answer is that APIs were built with a human developer in mind, and an LLM uses information differently. The next section explains why.

---

## 2. APIs were built for human programmers, not models

### Two terms first

- An **API** (Application Programming Interface) is an agreed way for one program to ask another program to do something — for example, "give me the status of this order" or "create a refund."
- **HTTP** is the common protocol of the web. A **REST API** is a style of web API where each resource or action has an address that a program calls over HTTP.

So when someone asks, "Why not just use the API?", they mean: why insert another layer when the model's host program could call the API directly?

### The problem with raw API responses

The talk's example is a call to the **Kubernetes REST API** to get the status of a pod. A **pod** is the smallest deployable unit in Kubernetes — one or more containers running together; a **container** is the packaged application process. The caller asks a simple question: *is the pod running?*

The raw response can be **hundreds of fields of deeply nested JSON**. JSON is the common text format for structured data: objects, arrays, key–value pairs. Most of those fields are irrelevant to the actual question.

For a **human programmer**, this is not a big problem. The programmer reads the documentation, knows which two or three fields answer "is it running?", and writes a parser to pull them out. The clutter is ignored.

For an **LLM**, the clutter is a real difficulty:

- the model has to read all the fields as text, which costs money and attention;
- it has to work out on its own which fields matter for the question;
- the irrelevant fields act as noise, and noise is where models get confused or confidently make things up — **hallucinate**.

The problem is not that LLMs are too weak to parse JSON. The problem is that the response was shaped for a human writing a filter, not for a model answering a question. The interface is the wrong shape.

### What an MCP server does instead

An MCP server for Kubernetes sits in front of the API, does the filtering and summarizing, and hands the model a short, relevant result:

> Pod `my-app` is running. 3 of 3 containers are ready. No restarts. Uptime: 2 hours.

Clean, relevant, no extra fields. The model gets exactly the information needed to answer the user's question.

### MCP is an adapter, not a replacement

This leads to one of the most important clarifications in the talk, repeated several times:

> **MCP does not replace APIs.** It replaces the custom glue code between your AI application and those APIs.

The PostgreSQL database still has its API. Stripe still has its REST API. Kubernetes still has its API. The underlying systems do not change. The MCP server is a **smart adapter** between the model-facing side and the API-facing side. One side speaks the MCP standard; the other side speaks the tool's native API (SQL, REST, a native client, and so on).

```text
Before:  Model / app  ── custom glue ──▶  PostgreSQL API
         Model / app  ── custom glue ──▶  Stripe API
         Model / app  ── custom glue ──▶  Slack API

After:   Model / app  ── MCP ──▶  MCP server  ── native API ──▶  PostgreSQL
                         (one standard)   │
                         MCP ──▶  MCP server  ── native API ──▶  Stripe
                         MCP ──▶  MCP server  ── native API ──▶  Slack
```

### The limit: you cannot exceed the API's rules

A second important clarification follows directly from the first. An MCP server is a **wrapper around an API**. That means two things:

1. **It does not give you more capability than the API allows.** The API is a contract. The creators of Stripe decide what the Stripe API will expose. If a PostgreSQL API only permits reading tables, an MCP server wrapping that API cannot write to them either. It is limited to what the underlying tool permits.
2. **It does not make the tool magically flexible.** MCP standardizes how tools are reached; it does not change what those tools do.

This matters because there is a common misconception that "using MCP" makes the connected tools all-powerful. The realistic view is: MCP makes the tools **easier to connect and easier for the model to choose correctly**; the tools themselves still provide exactly the capabilities their owners chose to expose.

---

## 3. Dynamic discovery: tools, not hardcoded endpoints

### How traditional API integration handles change

With a conventional HTTP integration, the programmer's workflow looks like this:

1. Read the API documentation.
2. Hardcode the endpoint you need in the application.
3. Write a custom parser for the response.
4. If the API adds or changes an endpoint and you want to use it, go back to the code, update the call, and update the parsing.

Even with a good HTTP API, the integration is *fixed* at the moment the code is written. The application knows only the endpoints the programmer explicitly wired in.

### How MCP handles change

MCP adds **dynamic discovery**. When the AI application starts up, it sends a request — in the protocol this is `tools/list` — asking each MCP server: **"What tools do you have?"**

The server replies with a list of tools and their details. The host stores that list and passes the relevant definitions to the model. If a new API is connected or a server adds a new functionality, the application discovers the new tool on the next startup with **no changes to its code**. It can simply use the new capability.

This is a different relationship from hardcoded endpoints. The application does not need to know in advance which tools exist. It learns them at runtime and uses them on demand.

### What a "tool" means in MCP

**Tool** is a technical term here, not just a casual word for "feature." A tool is:

- a **specific function** exposed by an MCP server,
- that a model can choose to call — or, more precisely, ask the server to perform on its behalf,
- described in a **machine-readable** form so the model can see the name, understand what it does, and know what parameters it takes,
- with a **well-defined JSON input and output shape**.

Examples used in the talk:

| Tool | Server for | What it does |
| --- | --- | --- |
| `query_orders` | PostgreSQL | Runs an order query |
| `search_products` | Elasticsearch | Searches the product catalog |
| `create_refund` | Stripe | Creates a refund through the payment API |
| `notify_slack` | Slack | Sends a message to the finance team |

An **input schema** is the formal description of a tool's arguments — what an argument is called, what type it is, and which arguments are required. For example, `query_orders` might require an `orderId`. The model reads that schema and knows how to form a valid call. A **parameter** is one of those arguments.

A model can also decide **when and how** to invoke a tool: not every question needs every tool. Given a list of tool definitions, the model chooses one, supplies the arguments, and can plan a sequence of several calls when one is not enough.

### The restaurant analogy

The talk compares the two approaches to a restaurant:

- **HTTP API = a printed menu.** You read it to learn what is served. If a dish is added or removed, the restaurant must reprint the menu — and every customer who memorized the old menu has outdated information.
- **MCP = a waiter who tells you what is available today.** If the chef adds a new special, the waiter immediately knows about it and can tell you on the spot.

The waiter still has limits: he can only offer what the kitchen can actually make, and you still have to tell him what you want. In the same way, an MCP server lets the model ask what is available and then request an action, but it does not cook dishes that are not in the kitchen (the API).

### An illustrative tool definition

To make "machine-readable description" concrete, here is a small simplified illustration — not copied from any particular server:

```json
{
  "name": "query_orders",
  "description": "Look up one order by its ID and return its status and items.",
  "inputSchema": {
    "type": "object",
    "properties": {
      "orderId": {
        "type": "string",
        "description": "Order identifier, for example ORD-12345"
      }
    },
    "required": ["orderId"]
  }
}
```

Notice what this gives the model: a name to call, a plain-English description of when to use it, and a structured description of the one argument it must supply. The model does not need to read the database schema or know SQL to use `query_orders`; it only needs this wrapper. That is why the wrapper is the important idea.

---

## 4. Stateful context: conversations, not isolated calls

### HTTP is stateless

Traditional HTTP APIs are **stateless**. That means every request is independent: the server does not automatically remember anything from previous requests, and a request does not carry hidden context from the one before it. This was a deliberate design choice for the web, and it works well for ordinary programs.

But it places the burden of continuity on the programmer. If you want to chain three API calls:

1. You make the first call and get a result.
2. You store that result in a variable in your code.
3. You pass the relevant part into the second call.
4. You store that result too, and pass what is needed into the third call.

The application's own code is the memory. Each call had to be designed into the sequence by a human before the program ever ran.

### MCP sessions are stateful

MCP sessions, by contrast, are **stateful at the protocol level**. The application that talks to the MCP server — the host — and the model keep the conversation and prior tool results in context across multiple steps. So instead of repeating the whole situation in every request, the model can make **follow-up requests** that refer to what came before.

This gives two practical abilities:

- **Natural conversation flow.** A user can ask a question, hear the answer, and say "do that" or "it" or "yes, go ahead" without restating the context every time.
- **Multi-step tool use.** The model can propose a chain of tool calls across possibly different tools, and the host executes the steps. The results of earlier steps remain available when the later steps are decided.

### Example 1: the Kubernetes pod

The talk walks through a short exchange:

1. The model asks for the status of the app's pods in a Kubernetes cluster.
2. The tool result comes back: the pod is running, but one of its three containers is not ready.
3. The model decides the next question is whether to restart the pod.
4. The user replies simply: **"Yes, restart it."**

Notice the user never says "restart the pod `my-app` in namespace `production` in this cluster." The previous step already established which pod was being discussed. The model refers to that prior result and the host sends the follow-up tool call with the right target. The "it" has a concrete referent because the session kept the context.

### Example 2: the support chatbot follow-up

This mirrors the opening chatbot example:

1. The user asks, "Where is order 12345?"
2. A tool call fetches the order. The result includes the order status and details.
3. The model replies that the order shipped and gives the expected arrival.
4. The user says, "Can you actually refund it? I don't want this anymore."

Because the host and model still hold the order details from step 2, the model can call the refund tool with the correct amount **without querying the database again**. It can then call the Slack notification tool to alert the finance team — all within one conversation. The order ID, the amount, and the fact that a refund is wanted are all connected by the session's state.

### Why this matters for LLM applications

A conversation with a human assistant is full of references: "that one," "the second option," "do it," "what about tomorrow?" Stateful sessions make it possible for an AI assistant to handle that kind of talk rather than requiring every message to be a self-contained command. The alternative — re-sending all prior context in every request — works, but it is wasteful in **tokens** (the pieces of text models read and are billed for) and easy to get wrong. Carrying context as a protocol feature makes follow-ups the normal case instead of a special project.

> **Practical caution (general advice, not from the walkthrough):** Stateful context is a convenience, not unlimited memory. Very long sessions still fill a model's context window, and stale or irrelevant earlier results can mislead it. When a conversation drifts to a new task, starting a fresh thread is often clearer than adding more to a long one.

---

## 5. Security: where the credentials live

### The API-key problem without MCP

Suppose an application connects the model directly to ten different APIs of ten different tools. Each tool has its own **API key** — a secret string used to authenticate the caller. Without a middle layer, the code that lets the model call those APIs must have access to all ten keys.

That is manageable for a human programmer writing deterministic code. It becomes uncomfortable when an **unpredictable model** is involved. Handing a model direct access to API keys means a prompt mistake, a confused tool call, or an exploited instruction could use those keys in ways you never intended. Enterprises with strict security and compliance requirements treat this as a serious problem.

### How MCP separates the model from the secrets

With MCP, the credentials **live inside the MCP server**, not in the model and not in the prompt:

- API keys,
- tokens,
- connection strings (the text describing how to connect to a database or service),
- internal URLs.

The model never sees any of them.

The flow is:

1. The model decides it needs an action and produces a tool call request, such as "restart the pod in this namespace."
2. The request goes to the MCP server.
3. The server **validates** the request — checks the arguments and the caller's permissions.
4. The server attaches the authentication header or credentials itself.
5. The server calls the underlying API.
6. The result comes back to the host and to the model, without the secret ever appearing in the model's context.

The model's role is to say **what** it wants done, in terms of the tool's defined interface. The server's role is to decide **whether** it is allowed and to perform the authenticated call. That separation is what lets you give a model or agent powerful capabilities without handing it your credentials.

### Why enterprises care

For a company, the appeal is direct:

- secrets are held in one controlled place rather than spread through model prompts or clients;
- the MCP server is a natural point for audit logs, access checks, and rate limiting;
- a compromised or mistaken model response asks for an action through the same validated interface as any other caller.

### What this does *not* solve

The talk is careful to add a caveat: **this is only one layer of security**. MCP servers and AI agents still run somewhere on a network. If an MCP server is reachable from the public internet, it is exposed to whatever can reach it. Keeping the server's own access to the network private, limiting which machines may connect, logging every tool call, and centralizing keys are separate protections you still need.

In other words:

| Layer | Question it answers | Who provides it |
| --- | --- | --- |
| **Credential layer** | Does the model ever see the API key? | MCP server design |
| **Network layer** | Who can reach the MCP server itself? | Your infrastructure |
| **Policy layer** | Which tool calls are allowed at all? | Server rules, permissions, review |

All three matter. MCP's credential separation solves the first; it does not replace the other two.

> The talk includes a sponsor segment about a private-networking service partway through this topic. The advertisement is omitted here; the general security point above — that an MCP server needs network-level protection and call logging of its own — is the relevant takeaway.

---

## 6. Swapping models without rewriting the integrations

### The old way: every model needs its own glue

Without a shared protocol, connecting each model to each tool means writing distinct code for every pairing. Claude needs its own integration code; GPT-4 needs different code; Gemini needs another. That is another reason the integration count explodes: the model is a variable, and changing it invalidates the glue.

### The new way: a middleman that speaks a standard

With MCP, there is a **middleman** between the LLM providers and the tools:

```text
Claude ─┐
GPT-4  ─┼── host application ── MCP ──▶ servers ──▶ tools
Gemini ─┘     (change model here)
```

The model is selected in the **host application**. Switching from one LLM to another is a configuration change in the host — in principle, "changing one line" — while the integrations on the tool side stay exactly the same. You still need the host's MCP client logic to call the MCP servers, but you write that **once**. You do not rewrite a PostgreSQL integration, a Stripe integration, and a Slack integration for each new model.

This makes the system less locked-in. A model is a component you can swap as capabilities, prices, or providers change, rather than a foundation your whole codebase is built around.

> **Keep expectations realistic:** MCP removes the *integration* rewrite when you change models. It does not guarantee that every model uses tools equally well; a weaker model may still choose the wrong tool or fill in the wrong arguments. The protocol makes the model replaceable; testing the replacement is still your job.

### The power-outlet analogy

The talk uses a second analogy after the restaurant menu:

- In different countries, electrical outlets differ. A device needs an adapter for each country's socket. The device and the wall are both fine; the connection standard is what differs.
- **USB-C** is one port that works across many devices. Devices negotiate capabilities automatically when plugged in, and a **USB-C hub** lets multiple peripherals share one connection.

HTTP APIs are like the country-specific sockets: every new pairing can need its own adapter. MCP is like the USB-C port and hub: many tools and many AI applications connect through one standard port. The tools themselves do not change — PostgreSQL is still PostgreSQL, Stripe is still Stripe, Slack is still Slack — but instead of an adapter for each model–tool combination, there is one standard connection.

---

## 7. Why the name: Model Context Protocol

After explaining the motivation, the talk breaks down the acronym, because each word reflects a design decision.

| Word | What it signals | Explanation |
| --- | --- | --- |
| **Protocol** | A shared, agreed language | Just as HTTP is the standard that lets any web browser talk to any website without custom code for Chrome, MCP is a standard that lets any AI application talk to any MCP-enabled tool. The tool does not need a custom integration for each model. |
| **Model** | Built for AI models specifically | MCP is designed for LLMs, not for ordinary web or mobile apps. A normal app calls endpoints a programmer hardcoded. An LLM must first discover what tools exist, understand what they do, and decide which to call and in what order. MCP is organized around that workflow. |
| **Context** | Conversation state is first-class | HTTP is stateless; every request starts from zero. AI conversations are stateful: "refund it" refers to an order mentioned earlier. MCP supports stateful sessions so the host, the model, and prior tool results stay connected across multi-step interactions. |

Put together: **the Model Context Protocol is a protocol designed specifically for AI models that maintains context across multi-step interactions with tools.**

That one sentence is a good thing to be able to say from memory. If you can also explain *why* each word is there — standard like HTTP, discovery for models, context across steps — you understand the concept better than the acronym alone.

---

## 8. Architecture: host, client, and server

### The three components

MCP has three named parts. Starting from the tool side and working backward:

| Component | Where it lives | What it does |
| --- | --- | --- |
| **MCP server** | Alongside the tool — for example, one server for PostgreSQL, one for Elasticsearch, one for Slack | Speaks the MCP protocol on one side and the tool's native language on the other. Exposes **tools** (functions) the model can use. Holds the credentials. |
| **Host** | Your application — the chatbot backend, the desktop app, the coding agent | Runs the model calls and coordinates the work. Contains the MCP client. Decides which server gets which request. |
| **MCP client** | Inside the host, usually as a library | Handles the MCP protocol communication with servers: sends requests, receives responses, tracks sessions. |

### The server side

Take the PostgreSQL example. A PostgreSQL MCP server is a **translator**:

- On one side it speaks **MCP**, the standard language any AI application can use.
- On the other side it speaks **SQL** to the actual database.

It is a wrapper that takes an MCP request such as "call `query_orders` with order ID 12345" and converts it into the native database operation. What tools does it expose? Functions such as:

- `query_orders`
- `get_customer_info`
- `check_inventory`

Every tool in the stack has its own set of functions. The Elasticsearch server exposes its search functions; Stripe exposes payment and refund functions; Slack exposes messaging functions. Each server publishes its own list of tools.

### The host side

The **host** is the application your customers actually interact with — for example, the chatbot backend. It might be written in Node.js, Python, Go, or anything else. Inside that application lives the **MCP client**, a library that handles the protocol details.

One architectural detail is easy to miss:

> **The LLM does not open connections to MCP servers itself.** The host owns the MCP client, makes the model calls, and orchestrates both sides: ask the model, receive its proposed tool call, send that call to the right server, feed the result back to the model.

This is the same principle that makes permissions and logging possible: every request passes through the host and the server, never directly from the model to the tool. The model produces a decision in text; the host and server turn it into action.

```mermaid
flowchart LR
    U[User] --> H[Host application<br/>plus MCP client<br/>plus model]
    H <-->|MCP| SP[Server: PostgreSQL]
    H <-->|MCP| SE[Server: Elasticsearch]
    H <-->|MCP| SS[Server: Stripe]
    H <-->|MCP| SL[Server: Slack]
    SP <--> DB[(PostgreSQL)]
    SE <--> ES[(Elasticsearch)]
    SS <--> ST[Stripe API]
    SL <--> SLC[Slack API]
```

### The six-step request flow

The talk walks through one complete interaction to show how the pieces cooperate.

#### Step 1 — Discovery at startup

When the chatbot starts, its MCP client asks each MCP server: **"What tools do you have?"**

The PostgreSQL server replies with something like `query_orders`, `get_customer_info`, and `check_inventory`, including the description and input schema for each. The Elasticsearch server replies with its search tools. The others do the same.

The host stores that list. The model now knows what tools exist **without any of them being hardcoded in the application's code**.

#### Step 2 — The user asks a question

The customer types: **"Where is order 12345?"**

The host sends the question to the model together with the tool definitions it just discovered. The model has not seen the database; it has seen the list of tools and what they do.

#### Step 3 — The model decides on a tool call

The model reads the question, looks at the available tools, and decides something like:

> To answer this question, I should call `query_orders` with order ID 12345.

An important detail: at this point the model has only **stated an intent**. It has not run anything. It does not have database access and cannot execute SQL itself.

#### Step 4 — The host executes

The host receives the proposed call, identifies the correct server (PostgreSQL), and sends a `tools/call` request to it, including the tool name and arguments.

The PostgreSQL MCP server validates the arguments, runs the actual SQL query using its own credentials and connection, and returns the result.

#### Step 5 — The model answers

The host passes the tool result back to the model. The model now has the data it needs and turns it into a human-friendly answer:

> "Your order shipped yesterday via DHL and should arrive on Thursday."

The customer sees an ordinary sentence; behind it were a tool lookup, a database query, and a second model call.

#### Step 6 — The follow-up stays in context

The customer responds:

> "Can you actually refund it? I don't want this anymore."

Because the host and model still hold the conversation and the earlier tool result, the application already has the order details. The model can decide to call the **Stripe** tool with the correct amount — without querying the order database again — and then call the **Slack** tool to alert the finance team. It all happens in one continuous conversation flow, using state carried across steps.

### The flow at a glance

| Step | Who acts | What happens |
| --- | --- | --- |
| 1 | Host / MCP client | Asks each server for its tool list at startup |
| 2 | Host | Sends user question plus tool definitions to the model |
| 3 | Model | Chooses a tool and arguments; states intent only |
| 4 | Host then server | Sends `tools/call`; server validates, authenticates, calls the API |
| 5 | Host then model | Returns result to model; model writes the final answer |
| 6 | Host, model, servers | Follow-up uses retained context; calls more tools as needed |

---

## 9. Who builds MCP servers, and where do they come from?

A natural next question is: *Do I need to build an MCP server for every tool? Where do they come from?* The talk describes three broad sources in the ecosystem.

| Source | Who builds it | Strengths | Cautions |
| --- | --- | --- | --- |
| **Open-source / reference servers** | Maintainers of open-source projects and community contributors; for example, the reference servers published for common tasks such as file systems, databases, and basic web operations | Good starting point for simple use cases; free to inspect and adapt | Feature coverage may be limited for production; check that the project is current and actively maintained |
| **Vendor / enterprise servers** | The tool company itself — the makers of the product you are connecting | The gold standard: the vendor knows its own API best, keeps the server aligned with API changes, and stands behind it as production-ready | Only exists where the vendor has chosen to provide it |
| **Community servers filling a gap** | Independent developers or groups when no official server exists yet | Useful when there is no alternative; can cover niche tools quickly | Quality and maintenance vary widely; audit before trusting it (see the security discussion in the companion note) |

### A note on the categories

The first and third entries overlap in practice: both involve code not written by the tool's vendor. The useful distinction is **intent and backing**:

- **Reference or official open-source servers** are published as part of a known project — often the creators of the protocol offer reference implementations for common tasks. They show the expected shape of a server and are a reasonable place to start.
- **Unofficial community servers** are written by individuals because the tool has no official server. They solve a real gap, but you are trusting an individual's implementation and maintenance schedule.

### The practical rule

- Prefer the **vendor's own server** when one exists.
- Use **well-maintained reference or open-source servers** for simple cases and learning.
- For **community servers**, check the source, the maintainer, the release history, and the permissions it asks for before connecting it to anything important.

The talk's example of an "enterprise server" is conceptual: if a payment provider such as Stripe builds its own MCP server, that is comparable to Stripe publishing an official SDK. The provider is the expert on its own API and keeps the server up to date, so its server is trustworthy in a way an unofficial reimplementation is not.

---

## 10. One server per tool? Aggregators and custom business logic

### Not necessarily one server per tool

The first instinct is that every tool needs its own MCP server. That is a valid architecture, but not the only one and not always the most efficient.

The talk gives **Zapier** as an example of an **aggregator**: one automation company exposes a single MCP server that offers **more than 5,000 tools** across many services. One server is far more efficient than running 5,000 separate servers. An aggregator wraps many APIs behind one endpoint and one tool list.

### Building your own internal aggregator

The same pattern works for a company's internal systems. Suppose a team uses PostgreSQL, Kubernetes, Prometheus (monitoring), AWS, and Slack internally, and no ready-made MCP servers cover what they need. Instead of installing and running five or six separate servers — one per tool — they can build **one custom MCP server that wraps all of them**.

The benefits are operational:

- **One deployment** to run and monitor.
- **One authentication layer** to maintain.
- **One endpoint** to secure.
- **One server** to manage, rather than spreading attention and resources across many.

### Custom business logic belongs in the server

An MCP server is code you control, so it can carry rules that are more reliable than instructions in a prompt. For example:

- "Only allow pod restarts in non-production environments after 6:00 p.m."
- Rate limits on how many calls a particular tool may receive.
- Audit logging of every tool invocation.
- Access control for which callers may use which tools.

Putting a policy in the MCP server rather than in the model's prompt makes it structural: the server can refuse a request that the model should not make, instead of hoping the model remembers to follow an instruction. That echoes the permissions theme in the companion note — prompts are guidance, server-side checks are enforcement.

> **Trade-off worth knowing (general engineering advice):** Aggregating many tools into one server is convenient, but it also concentrates authority. A single server holding credentials for many systems is a bigger target and a bigger blast radius if compromised. Aggregation suits internal tools under one team's control; for third-party services, preferring the vendor's own server keeps each credential with its owner.

---

## 11. Where this is being used

The talk closes with a snapshot of MCP showing up in production-style setups, especially operations work:

- **DevOps and Kubernetes operations** — MCP servers that perform kubectl-style actions on clusters.
- **Database querying** — servers that let an agent ask questions of databases.
- **Observability** — integrations with monitoring and metrics systems such as Datadog or Prometheus.
- **Code review and issue workflows** — servers that connect to Git hosting or error-tracking tools.

The speaker notes that many of these are **community or internal servers** rather than official vendor products, and that the space is very active. That is an observation about a moment in time; the durable lesson is the category of work: wherever an agent needs to read from or act on an external system through a defined interface, an MCP server is a natural place to put that connection.

---

## Putting it all together

If you remember nothing else, keep this chain:

1. **The problem is n × m glue code.** Every model paired with every tool needs custom integration work with different authentication, error handling, and rate limits.
2. **MCP replaces the glue, not the APIs.** Servers wrap existing APIs; the underlying systems and their limits stay the same.
3. **MCP is shaped for models.** Responses can be cleaned for the model's benefit; tools are described in machine-readable form; `tools/list` lets the application discover capabilities at runtime instead of hardcoding endpoints.
4. **Sessions are stateful.** Follow-up requests like "Yes, restart it" or "Refund it" work because prior context is retained across steps and tools.
5. **Secrets stay inside the server.** The model asks for a tool; the server validates the request and authenticates to the API. The model never sees keys or connection strings.
6. **Changing models is a host change.** One standard protocol sits between many models and many tools, so swapping models need not mean rewriting integrations.
7. **The architecture is host, client, server.** The host runs the application and owns the MCP client; the client speaks the protocol; the server exposes tools and translates to the native API. The model proposes, the host executes.
8. **Servers come from vendors, open source, communities, or your own team.** Prefer official vendor servers; audit community ones; and build aggregators for internal tools when consolidation makes sense.

### MCP in one comparison table

| Without MCP | With MCP |
| --- | --- |
| One integration per model–tool pair | One protocol; add models and tools independently |
| Endpoints hardcoded from documentation | Tools discovered at runtime |
| Each request isolated by default | Stateful sessions carry context across steps |
| Model code must reach API keys | Server holds keys; model never sees them |
| Swapping a model means rewriting glue | Swapping a model is a change in the host |
| Raw API responses can overwhelm a model | Servers can return clean, relevant results |

### Common mistakes to avoid

- **Expecting MCP to add capabilities the API lacks.** It cannot exceed the API's rules.
- **Giving the model raw API credentials "just to get started."** Keep secrets in the server from the beginning.
- **Exposing an MCP server directly to the public internet.** Credential separation is only one layer of security.
- **Hardcoding the tool list.** Discovery is a core benefit; let the host ask at startup.
- **Treating any package with a company's name as official.** Check provenance, maintainers, and permissions.
- **Building a separate server for every tiny tool.** Consider an aggregator for internal tools — while remembering that fewer, larger servers have a larger blast radius.
- **Assuming MCP makes every model good at tool use.** The interface is standard; the model's skill still varies.

---

## Review questions

1. Describe the customer support chatbot scenario and the four systems it needed to reach.
2. Why did adding GPT-4 for fast answers double the integration work? What is the general formula for the number of custom integrations with *n* models and *m* tools?
3. Why is "just use the APIs" not the whole answer to the problem MCP solves?
4. What is an API, and what is HTTP? What does "stateless" mean for HTTP?
5. What does a raw Kubernetes pod-status API response look like, and why is that hard for an LLM to use directly?
6. What does an MCP server return instead, and by what process?
7. Explain the statement "MCP is not a replacement for APIs."
8. Why can an MCP server not offer more capability than the API behind it? What does "APIs are contracts" mean here?
9. What is dynamic discovery, and what request does the application make at startup?
10. Define an MCP tool. What makes a tool understandable to a model?
11. What is an input schema, and what is an example of one from the talk?
12. Retell the restaurant-menu analogy and explain what each side represents.
13. Compare stateless HTTP requests with stateful MCP sessions. What does the programmer have to do in a stateless flow that the protocol handles in MCP?
14. Walk through the Kubernetes pod follow-up: how can "Yes, restart it" be understood without the user naming the pod?
15. Walk through the order-refund follow-up: why does the chatbot not need to query the database again before calling Stripe?
16. Why is giving an LLM direct API keys risky?
17. Where do credentials, tokens, and connection strings live in an MCP setup? What steps does the MCP server perform before calling the API?
18. Why does the talk say credential separation is only one layer of security? What else is needed?
19. How does MCP make changing the LLM easier? What must still be written once?
20. What does the USB-C analogy illustrate? Which part corresponds to the hub?
21. Explain each word of "Model Context Protocol":
    a. Why "protocol"?
    b. Why "model"?
    c. Why "context"?
22. Name the three architectural components of MCP and say where each one lives.
23. How is an MCP server for PostgreSQL like a translator?
24. Who opens connections to MCP servers, and why does that matter?
25. List the six steps of the request flow in order, naming who acts in each.
26. At step 3, what does the LLM actually do — and what does it not do?
27. What are the three sources of MCP servers, and what are the strength and caution of each?
28. When is a community server a reasonable choice? What should you check before using one?
29. Why might a company build its own aggregator MCP server instead of running one server per tool? Name three operational benefits.
30. Give an example of business logic that belongs in an MCP server rather than in a prompt, and explain why.
31. Name three areas where MCP is reported to be used in production-style setups.
32. **Apply it:** pick a small workflow you do repeatedly that uses two or more services (for example, checking a database and posting a summary to chat). Sketch the host, the servers, the tools, and where the credentials would live.

---

## Glossary

| Term | Meaning in this note |
| --- | --- |
| **API** | An agreed interface for one program to ask another to do something |
| **API key** | A secret string used to authenticate a caller to a service |
| **Authentication** | Proving to a service who you are and that you are allowed to call it |
| **Combinatorial growth** | Cost multiplying rather than adding — here, models × tools integrations |
| **Connection string** | Text that describes how to connect to a database or service, often including a secret |
| **Context** | The information available to a model during a conversation, including prior messages and tool results |
| **Credentials** | Secrets that prove identity or grant access: keys, tokens, passwords, connection strings |
| **Host** | The AI application that runs the model, owns the MCP client, and orchestrates tool calls |
| **HTTP** | The protocol of the web; request/response communication, stateless by design |
| **Input schema** | A machine-readable description of the arguments a tool accepts |
| **JSON** | A text format for structured data — objects, arrays, and key–value pairs |
| **LLM** | Large language model: the model that reads and generates text |
| **MCP** | Model Context Protocol: a standard protocol for AI applications to discover and call tools offered by MCP servers |
| **MCP client** | The library inside a host that manages MCP communication with servers |
| **MCP server** | A program that exposes tools over MCP and talks to the underlying tool or API, holding its credentials |
| **Parameter / argument** | An input value passed to a tool when it is called |
| **Pod / container** | Kubernetes units: a container packages an application process; a pod groups one or more containers |
| **Protocol** | An agreed standard language and set of rules for two systems to communicate |
| **Rate limit** | A cap on how many requests a caller may make to a service in a period |
| **REST API** | A common style of HTTP API organized around resources and standard HTTP methods |
| **Stateful** | Retaining information from earlier interactions so follow-ups can depend on them |
| **Stateless** | Treating every request as independent, with no memory of previous requests |
| **Tool** | In MCP, a function exposed by a server with a name, description, and input/output schema that a model can ask the server to invoke |
| **Token** | A piece of text (roughly a short fragment of a word) that models read and are billed in |
| **Transport** | How MCP messages travel — this note's talk focuses on the logical architecture, not specific transports |
| **`tools/list`** | The protocol request a host uses to discover a server's available tools |
| **`tools/call`** | The protocol request a host sends to ask a server to run a specific tool with arguments |
| **Vendor server** | An MCP server built and maintained by the company that owns the underlying tool |

---

## Source

- Talk: *MCP Explained Simply — What It Is and Why It Exists*, transcript supplied by the reader with timestamps. The concepts are followed in the talk's teaching order.
- No public URL was supplied with the transcript, so the source is identified by title only.
- The sponsor segment about a private-networking platform and its AI gateway is omitted. The general security point it illustrates — that an MCP server needs network protection and logging beyond credential isolation — is retained without the product promotion.
- The supporting examples (the e-commerce chatbot, the Kubernetes pod, the order lookup and refund, the restaurant menu, the USB-C comparison, and the aggregator scenario) are the speaker's teaching illustrations. Product capabilities, vendor servers, and production usage are described as reported and were not independently verified.
- The sample JSON tool definition in section 3 is an illustration written for this note, not a file from the talk.

---

## Related notes

- [06 — MCP Crash Course: Everything You Need to Know](06%20-%20MCP%20Crash%20Course%20-%20Everything%20You%20Need%20to%20Know.md) — the hands-on companion: building and connecting real servers, scopes, transports, tools in code, RAG browsing, and the malicious server incident.
- [04 — AI Harness: An In-Depth Explanation](04%20-%20AI%20Harness%20-%20An%20In-Depth%20Explanation.md) — where tools, permissions, and verification fit in the bigger picture of an agent harness.
- [01 — How an AI Model Uses a Computer](01%20-%20How%20an%20AI%20Model%20Uses%20a%20Computer.md) — what a tool call is and how a model acts through a computer.
- [05 — DeepSeek Harness: Agentic AI Crash Course](05%20-%20DeepSeek%20Harness%20-%20Agentic%20AI%20Crash%20Course.md) — a harness in practice, including where MCP sits among its extension paths.
- [07 — Local AI: Getting Started with Local Models](07%20-%20Local%20AI%20-%20Getting%20Started%20with%20Local%20Models.md) — what changes when the model runs on your own machine.
- [08 — Master 96% of Codex: 18 Core Concepts](08%20-%20Master%2096%25%20of%20Codex%20-%2018%20Core%20Concepts.md) — Codex's skill, plugin, and tool ecosystem in practice.

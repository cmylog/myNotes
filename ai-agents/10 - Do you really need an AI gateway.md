---
tags:
  - ai-gateway
  - ai-agents
  - llm
  - system-design
  - reliability
  - caching
  - security
  - beginner
source: "Do you really need an AI gateway? (video transcript supplied by the reader)"
created: 2027-01-01
status: evergreen
---

# Do you really need an AI gateway?

## Main idea

An **AI gateway** is a server that sits between your application and every AI model provider. Instead of each feature talking directly to OpenAI, Anthropic, Google, and so on with its own key, SDK, and retry code, every feature talks to one service. That service checks identity and budget, chooses a model and provider, translates formats when needed, forwards the request, streams the reply back, and records what happened.

The gateway is easy to describe and hard to run safely. It sits in the path of every AI feature, so its cache, its database, its rate limits, its retries, and its health checks all become part of your product's reliability. This note follows one request through a gateway, explains the problems each component solves, and ends with a practical rule for when a team does **not** need one.

A simple way to remember the whole note:

| Question | Short answer |
| --- | --- |
| What is it? | A reverse proxy that understands model requests and responses. |
| Why use one? | One place for keys, budgets, limits, fallbacks, logs, and model choice. |
| Main risk? | It becomes a single point of failure and a place where silent behavior changes hide. |
| When to skip it? | Small team, one provider, few features — use the provider's own controls and one code module. |
| When to adopt it? | Multiple teams/providers, customer data rules, or a need for central budgets, logs, and fallbacks. |

> **A note on examples and claims.** The walkthrough uses an imaginary issue tracker with three AI features. Product names such as LiteLLM, Vercel AI Gateway, Cloudflare AI Gateway, OpenRouter, Redis, and Postgres are used as examples of real categories of tools. Specific outage reports, dates, model names, and benchmark numbers below are recorded as claims made by the source; they were not independently verified for this note.

---

## 1. The problem: three features, three copies of everything

Imagine an issue tracker with three features that call a language model:

1. **Help chat** — answers questions about the product.
2. **Labeling job** — puts a label on every new issue.
3. **Bug agent** — reads the issue, logs, and code, and lets you talk to it while it works.

Without a gateway, each feature has its own provider API key, its own SDK setup, and its own retry logic.

```text
help chat ──────► provider (key A)
labeling job ───► provider (key B)
bug agent ──────► provider (key C)
```

That creates three recurring problems:

- **No cost per feature.** The provider invoice shows one total, so you cannot tell whether the agent or the labeling job is spending the money.
- **Changing a provider means changing every feature.** Adding a second provider means editing code in all three places.
- **Reliability code is duplicated.** Each feature implements retries, timeouts, and limits in its own way.

With a gateway, the picture changes:

```text
help chat ──────┐
labeling job ───┼──► AI gateway ──► provider A / provider B / provider C
bug agent ──────┘
```

Only the gateway holds provider keys and talks to providers. The features hold a **virtual key** — a key created by the gateway for that feature.

---

## 2. What changes in application code

Surprisingly little. OpenAI and Anthropic SDKs already support a custom **base URL** — the address requests are sent to.

1. Point the SDK's base URL at your gateway.
2. Replace the provider key with the gateway key.
3. Leave the rest of the feature code alone.

Coding agents work the same way. Claude Code reads an environment variable called `ANTHROPIC_BASE_URL`; set it and its model requests go through the gateway.

### Gateway versus ordinary reverse proxy

You might think this is just a reverse proxy. A normal reverse proxy such as Nginx decides where to route a request by looking at the **host**, **path**, and **headers**, then forwards the body without reading it.

An AI gateway has to **parse the request body**, because that is where the model name, messages, tools, and maximum response length live. It also has to read the **response body** to see token usage. Parsing both sides is what makes these features possible:

- calculating the cost of a call,
- choosing a model,
- spotting sensitive data in a prompt,
- enforcing token-based limits.

---

## 3. The life of one request

Anchor example: an agent is investigating a bug, and the user types a short follow-up — “Does this also happen on staging?”

The gateway does work in three phases.

### Before the model call

1. Check the key.
2. Check rate limits and budget.
3. Maybe look in a cache.
4. Maybe scan the messages for secrets or sensitive data (a **guardrail**).
5. Choose a model and provider.
6. Translate the request into the chosen provider's format.
7. Start the provider call.

### During the call

8. Forward the response to the user **as it is generated** (**streaming**), not after it is finished.

### After the call

9. Count tokens.
10. Calculate the price.
11. Update the budget.
12. Write a log entry.

The critical fact is that **some decisions happen before the gateway knows what the request will cost**, and the true cost only arrives at the end. Many problems later in this note come from that gap.

---

## 4. Where the gateway gets its facts: Postgres, cache, Redis

A gateway is a normal web service. To avoid one crash taking everything down, you run several copies behind a **load balancer** — a service that spreads requests across the copies. Each request from an agent may land on a different copy.

Before forwarding, a copy needs to know:

- which team the key belongs to,
- which models the team may use,
- how much budget remains,
- what the model costs,
- the provider's API key.

The **single source of truth** for all of this is a database such as Postgres. But asking Postgres on every request adds latency and makes one database the bottleneck for every AI feature. So typical setups put two layers in front of it:

| Layer | What it holds | Why |
| --- | --- | --- |
| In-process memory cache | Data that rarely changes: keys, settings, prices | Avoids a database round trip on every request; kept for a short time, e.g. one minute |
| Shared Redis | Numbers all copies must agree on: rate-limit counters, reservations | Fast shared state across gateway copies |
| Postgres | Authoritative keys, teams, settings, prices, logs | Source of truth |

### The revoke-a-key problem

Suppose a key leaks and you revoke it. The database row changes immediately. But a gateway copy that validated that key ten seconds ago still has it cached. It will keep accepting the key until its cache entry expires.

The **TTL** — time to live — of that cache entry is a trade-off:

- **Short TTL:** revoked keys stop working quickly, but the database sees more queries.
- **Long TTL:** leaked keys keep working longer, but the gateway survives a short database outage because it still remembers recently used keys.

Another option is to publish a message whenever a key is revoked, so every copy removes the entry instantly. But messages can be lost, so you still need a TTL as a safety bound.

### What went wrong at OpenRouter

The source describes a February 2026 incident at OpenRouter, a large hosted gateway:

1. It used an external cache to look up API keys.
2. The cache lost connections and returned errors; roughly a fifth of requests began failing.
3. After a few minutes the cache recovered — but it was **empty**.
4. Every request now needed a database lookup at the same moment. The database was sized for occasional cache misses, not for all traffic.
5. Queries timed out, and more than 80% of requests failed even though the cache was back.

This is a **thundering herd** or **cache stampede**: many requests miss the cache simultaneously and overwhelm the database behind it.

There was a second problem. Those timeouts were returned as **401 Unauthorized** with a message that the user was not found. Customers wasted time debugging perfectly valid keys.

### The two fixes

1. **Request coalescing:** when many requests need the same key, only one runs the database query; the rest wait for its result. Also cap how many such queries run at once across all keys.
2. **Correct status code:** if the gateway cannot verify a key because the database is unreachable, return **503 Service Unavailable** so the client knows to retry later. A **401** means “your key is wrong” and clients usually do not retry.

### Fail open or fail closed?

When a dependency such as Redis goes down, you must choose a policy:

- **Fail closed:** reject requests when the dependency is unavailable.
- **Fail open:** allow requests without the normal check for a while.

There is no universal answer; it depends on what the dependency protects.

| Dependency missing | Sensible behavior | Why |
| --- | --- | --- |
| Redis rate-limit counters | Usually fail open briefly, with a small per-copy in-memory limit | Otherwise all AI features go down because Redis blinked. The local limit stops one looping agent from spending everything. |
| Key unknown / cannot be verified | Fail closed | You cannot establish who is calling. |
| Data-residency or compliance rule | Fail closed | Sending customer data to a disallowed location is worse than an outage. |

---

## 5. Identity: virtual keys, hashing, and provider keys

The first real check is the key. The key the agent sends was created by the gateway, so it is a **virtual key** — the model provider has never seen it.

### Gateway keys are hashed

The gateway does not store the virtual key itself. It stores a hash, such as SHA-256. On each request it takes the key from the header, hashes it, and looks up that hash.

Why hashing is enough here: if the table leaks, attackers cannot use the hashes to send requests. This is the same reason password databases store hashes.

One important difference: passwords are short and often guessable, so they need a slow, salted password hash. A virtual key is a long random string that cannot be guessed, so a fast hash like SHA-256 is acceptable.

### Provider keys are encrypted, not hashed

The gateway must actually send the provider key, so it cannot store only a hash. Provider keys are stored **encrypted**, and the key that decrypts them comes from elsewhere — an environment variable or a secret manager.

This concentrates risk: before, each service had one provider key; now one system has all of them. That is a reason to protect the gateway's database and secrets carefully (see the LiteLLM incident in section 16).

The benefit is finer control: every service, environment, and coworker can have a separate virtual key. If one leaks, revoke that one without rotating the provider key everywhere.

---

## 6. Budgets, prices, and why enforcement races

### The gateway does not know the final cost in advance

Price depends on tokens.

- **Input tokens:** the gateway can run a tokenizer and count them. But each provider has its own tokenizer and adds tokens of its own, such as tool definitions. So the count is only an estimate.
- **Output tokens:** nothing exists to count yet. The gateway only knows the maximum it asked for.
- **Actual usage:** arrives at the end of the response in a `usage` object containing input tokens, output tokens, and how many input tokens were already cached at the provider (cached input is cheaper).
- **Reasoning tokens:** if a model reasons before answering, those tokens usually count as output. You pay for them even if the user never sees them.

The gateway multiplies these counts by a **price table** it maintains itself, because providers do not include prices in responses. In LiteLLM, for example, prices live in a JSON file.

### The silent price-table bug

If a provider changes prices or introduces different pricing for long prompts, someone must update that file. If nobody does:

- the dashboard shows the wrong cost,
- no error is raised.

The source cites a report from a consultancy whose gateway recorded only 61% of the real cost of calls because its prices were outdated. A practical check: once a month, compare the gateway's total with the provider invoice. If they disagree, inspect the price table.

### The budget race condition

Suppose an agent team has a $10 daily budget and only 10 cents remain. An agent starts investigating a big bug and sends **20 requests in parallel**, each expected to cost about 30 cents.

What happens?

- Request 1 arrives: 10 cents left, allowed.
- Request 2 arrives: request 1 is still running and its cost is unknown, so the gateway still sees 10 cents left, allowed.
- The same happens for all 20 requests.

None are rejected. This is a **race condition**: the check and the update are separate, non-atomic steps, and the response can take minutes. Costs are added only after responses finish, by which time the budget is already exceeded.

This is not unique to one product. The source notes that Vercel's documentation says a request crossing the limit can still finish and exceed the budget, and that Envoy's AI gateway also charges tokens after the response completes.

### Reservations

A stricter mechanism is a **reservation**: block money in advance.

1. Before the call, estimate input tokens and combine with the maximum output to calculate the highest possible price.
2. Subtract that amount from the budget.
3. After the response, add back the unused portion.

The check and subtraction must be **one atomic operation** in shared Redis. Otherwise two gateway copies can read the same remaining budget and both allow their requests. Also, if every copy keeps its own counter in memory, three copies give you three times the intended limit.

Trade-off: if the maximum output is 30,000 tokens but typical responses are a few hundred, reservations are too large and reject requests that would have fit. Mitigations:

- set a realistic maximum output per feature,
- give every reservation an expiry, so a crashed gateway copy does not hold money forever.

### Rate limits

Each key can have several limits:

| Limit | How it works | Catch |
| --- | --- | --- |
| Requests per minute | Redis counter incremented per request; over limit returns **429 Too Many Requests** | Accurate, because the gateway knows a request arrived |
| Tokens per minute | Same idea | Same end-of-response problem as budget: token count is known only at the end |
| Concurrent requests per key | Only N requests may be in flight at once | Useful for agents; extra requests are rejected or made to wait |

Two window styles for counters:

- **Fixed window:** one counter per minute. Someone can spend the full limit in the last second of one minute and again in the first second of the next, getting twice the intended rate.
- **Sliding window:** always look at the last 60 seconds. That burst cannot happen.

A **concurrency limit** helps tie budgets and spending together. With a limit of three, only three of the twenty parallel agent requests start; the rest wait or are rejected. By the time the others start, the first results have been charged. The overspend might still happen, but it becomes small rather than several times the budget.

### What budgets can and cannot do

A gateway budget is good for:

- dividing money between teams,
- noticing early that something is wrong.

It is not a hard stop. You also need:

- a **hard spend limit at the provider**, where the money is actually charged,
- a **per-session limit for agents**, because an agent stuck in a loop keeps sending valid requests with a valid key. One team-wide budget would only stop it after the whole team's money is gone.

---

## 7. Translating between provider formats

An agent might be written with the Anthropic SDK, while the gateway sends the request to an OpenAI or Google model. The APIs look similar but differ in details.

### Ordinary differences the gateway must map

| Concept | Anthropic Messages API | OpenAI Chat Completions API |
| --- | --- | --- |
| System prompt | Separate `system` field next to messages | First message with role `system` |
| Tool-call arguments | JSON object | String containing JSON, so it must be parsed |
| Tool result | A block inside a user message | Separate message with role `tool` |
| Streaming events | Different event names | Different event names |
| Usage fields | Different field names | Different field names |

Mapping these is mostly mechanical and does not lose data.

### Fields that exist in only one API

When one API has a field the other does not know, the gateway has three choices:

1. return an error,
2. drop the field and send the request anyway,
3. try to replace it with something similar.

LiteLLM returns an error by default but has a `drop_params` setting that drops unknown fields.

Anthropic also offers an OpenAI-compatible endpoint. Its documentation marks many fields as **ignored** — for example `seed`, used for more repeatable responses, or repetition penalties. The request succeeds and returns a normal-looking answer, and nothing tells you part of the request was ignored.

### Example: `strict` tool schemas and a silent failure

OpenAI lets you set `strict: true` on a tool definition so arguments always match the schema. Consider a `log_search` tool with a `limit` parameter that must be a number. Because `strict` is on, the calling code might not validate `limit`.

Now the gateway sends the same request to a Claude model through the compatible endpoint. `strict` is ignored. What can go wrong?

- The model reads the schema and usually sends the right arguments.
- Occasionally `limit` arrives as a string or is missing.
- The agent fails inside `log_search`.
- Debugging starts in the agent's code or the model's behavior; the gateway configuration is the last place anyone suspects.

Lessons:

- Always validate every tool-call argument in your own code. Do not trust the API to enforce it.
- If you enable a setting that drops unknown fields, log exactly which fields were dropped.

### What cannot be translated

Some features only one provider understands:

- **Encrypted reasoning state:** a model may reason before a tool call and return that reasoning encrypted; you are expected to send it back on the next request so the model can continue. Another provider cannot decrypt it. If the gateway moves the agent mid-task, the new model must redo the reasoning.
- **Server-side state:** uploaded files, conversations continued by ID, and built-in tools such as web search live inside one provider.

You can still use these features, but each creates **vendor lock-in** even when you use a gateway.

### Use the native format

Because of this, when using a gateway, send requests in the native format of the provider that handles most of your traffic. Many gateways support this. An agent sends Anthropic-format requests; the gateway forwards them to Anthropic unchanged. Translation happens only when a fallback provider is used.

This matters for coding agents. Claude Code adds new headers and fields with new releases. Anthropic publishes guidance for gateway operators describing which parts must be forwarded untouched and what breaks if they are changed. Keeping a gateway in front of a fast-moving coding agent means keeping the gateway updated alongside the agent.

---

## 8. Caching: three different things with one name

When someone says “caching is on in the gateway,” they could mean three different mechanisms. Only one saves the whole call; one can return wrong answers; one is not in the gateway at all.

### 8.1 Response cache

The gateway hashes the provider, model, and complete request body. If that exact key has a stored response, it returns it in milliseconds and you do not pay the model provider.

- Cloudflare's gateway includes the `Authorization` header in the hash, so two applications with different provider keys never receive each other's cached answers.
- It requires an exact match. One different character is a cache miss.

Good fit: the **labeling job**. If it crashes and restarts, it sends the same issues with the same prompt; finished ones come from cache.

Poor fit: the **agent**. Model APIs are stateless — the model remembers nothing between calls — so every request includes the whole conversation, which grows every turn. Every request is different, so the exact-match cache almost never hits.

### 8.2 Semantic cache

For the help chat, exact matching is too strict. “How do I archive a project” and “How can I archive my project” hash differently but need the same answer.

A semantic cache sends text to an **embedding model**, which turns meaning into a vector (a list of numbers). It then searches for the closest stored vector. If similarity exceeds a threshold, it returns the stored answer without calling the model.

The danger: a third user asks “How do I delete a project.” Archiving and deleting share words and topic, so their vectors may be close. The user could receive archiving instructions.

Similarity tells you two texts are about the same topic; it does not tell you they need the same answer. The source mentions a published test over bank help pages where, at a common threshold, one embedding model returned a cached answer for nearly every question and almost all were wrong; the best model was still wrong roughly one question in five. Raising the threshold loses correct matches too, and similar-but-wrong pairs can still pass.

Safe practices if using a semantic cache:

- limit matches to the same customer, same language, same product version;
- add a second check where a small model reads both questions before returning a cached answer;
- keep it off until you have measured how many hits are wrong.

A wrong answer from a semantic cache looks exactly like a correct one and produces no error.

### 8.3 Prompt cache (KV cache, prefix cache)

The most important cache for agents lives at the **model provider**, not in the gateway.

Before generating, a model processes the whole input. For an agent that means the full conversation: logs, files, everything read so far. The provider stores the result of that processing for a few minutes. If the next request **begins with the same tokens**, it reuses the stored result and processes only the new part.

It is not returning an old answer. The model still generates a fresh response; it is faster and cheaper. For several current models, a cached input token costs about one twentieth of a normal input token — roughly 95% less.

#### How it works

As a model reads tokens, it computes **keys and values** for each token. Each new token must look at those numbers for all previous tokens. Keeping them prevents recomputing the same values repeatedly. That is why people call it the **KV cache**.

A token's numbers depend on that token and everything before it, never on what comes after. Consequences:

- Add something at the end: earlier numbers remain valid.
- Change one word at the beginning: every token after it must be recomputed.

So the cache only helps from the start up to the first difference. This is why the general name is **prefix caching**, and why request order matters.

Anthropic orders a request as: tools, system prompt, messages. If you put the current time in the system prompt, everything after it changes every request and you pay full price for all of it. Put stable content first and changing content last.

#### The gateway can break the cache

If a gateway injects an ID into the system prompt or reorders tools, everything after that misses the cache. There is no error. The clue is in `usage`: the cached-token count is zero.

Two provider-specific questions:

1. Must caching be enabled explicitly?
2. What does writing to the cache cost?

Examples from the source:

- Anthropic: add `cache_control` to enable; writing a token into cache costs 25% more than a normal input token.
- Gemini 4 models: automatic; at the time of the talk, writes had no extra charge. The source says that changes in mid-January, when writes will also cost 25% more. Default cache lifetime is at least five minutes.

For an agent, cache writes are worth it: each token is written once and read many times. But if every prompt starts with the current time, you write cache entries constantly and never read them — paying 25% extra for nothing.

How to find this in your own app: inspect gateway logs for requests with many cache-write tokens but almost no cached tokens. Fix the prompt start, or turn off cache writes for that feature.

#### Cache belongs to one model, one provider, often one account

The same Claude model may be offered by Anthropic, Amazon, and Google. If a gateway load-balances requests between them, the first request caches at Anthropic and the second at Amazon — where the conversation is not cached, so the provider processes everything again. Ordinary load balancing makes multi-turn conversations more expensive.

The gateway therefore needs **session affinity** or **sticky sessions**: remember which provider serves a conversation and send its next request there.

How does the gateway know two HTTP requests are the same conversation?

- **Best:** your application creates a conversation ID and sends it in a header. Claude Code already does this.
- **Fallback:** Vercel's gateway hashes the first system message, first user message, and tools. Because every turn of a conversation has the same beginning, the hash stays stable.

The gateway stores a small entry called a **pin** saying which provider served that conversation. The pin expires a little earlier than the provider's cache.

Problem with hashing: a script that starts every run with the same message makes separate runs look like one conversation. Sending an explicit ID is more reliable.

#### Matching caches to the three features

| Feature | Cache to use | Notes |
| --- | --- | --- |
| Labeling job | Response cache | Same input may safely reuse the same output |
| Help chat | Prompt cache | Put stable instructions and product docs at the beginning, shared by all users; leave semantic cache off for now |
| Bug agent | Prompt cache | Needs it most; send a session ID and keep changing content away from the beginning |

For the agent's follow-up “Does this also happen on staging?”, that sentence is the only new part. Everything before it may be 80,000 tokens of logs and code the provider has already processed.

---

## 9. Choosing a model

### Why a small decision model rates difficulty

The follow-up above is easy for the agent: it repeats the same search for a different environment.

Can the gateway rate difficulty with rules based on text length? No. “Fix the race condition in the scheduler” is also short but hard.

So Vercel's Auto Routing (public beta in the source) uses a small **decision model**. You write `vercel/auto` instead of a model name. For a new conversation, the decision model rates difficulty across four tiers, from **light** to **frontier**, and the gateway selects a model that is good enough while considering price.

Why not use an ordinary language model to rate?

An ordinary language model generates text one token at a time, running its neural network for each token. The gateway needs no text — just one choice among four. A **decision model** works more like a classifier: read the input once and return a probability for each option. It is fast because it generates nothing token by token.

The source mentions an open model in this category, **MOBIUS-1 Flash**, claimed to make one decision in about 70 ms and check dozens of yes/no questions about one text in a single pass. You could ask a normal model for one token with probabilities, but a decision model is trained for this task. Calibration matters: when it says 90% sure, it should be right about 90% of the time, which lets the gateway decide how to handle low confidence.

### What the decision model reads

Only the last message is not enough. Suppose the agent just proposed rewriting the scheduler's locking and waits for approval; the user replies “go ahead.” Judging only those two words makes the request look trivial, while the approved work is hard.

So the decision model also receives the recent part of the conversation, as much as fits, to rate the work being approved. But older messages are omitted, so its estimate is based on part of the conversation and can still be wrong.

### Turning probabilities into a choice

1. Remove models that cannot serve the request: conversation too long, or team not allowed to use them.
2. Rank the rest by capability (benchmarks) and price.
3. For easy requests, a very capable model adds little, so prefer cheaper.
4. The likelier the request is hard, the less price matters.
5. Deadline: 1.5 seconds. If no rating arrives, stop waiting and use a default such as “standard.”

You pay for the rating even when it changes nothing. Still, giving every extra pre-call step a deadline and a defined fallback result is a pattern worth reusing in your own services.

### Why downgrading mid-conversation can cost more

The agent's conversation is on Gemini 4 Neon with 80,000 tokens cached. The follow-up is rated easy. Gemini Helium is cheaper — input, cached input, and output all cost half of Neon. Sending this turn to Helium should cost half, right?

Actually it costs about **seven times more**:

- On Neon, the turn costs around 1.7 cents.
- On Helium, it costs around 12.3 cents.

Why? The 80,000 tokens are cached on Neon but not on Helium. Helium processes them as fresh input. On Neon you pay the cached-input price, one twentieth of fresh. Helium's fresh price is half of Neon's fresh price — still ten times the Neon cached price per token. Output is cheaper on Helium, but the reply is only about 300 tokens, so it barely changes the total.

The lesson: when comparing models, do not compare headline prices. Compare **the cached-token price on the current model** with **the fresh-token price on the target model**.

However, after that first turn Helium has the conversation cached and is half the price per turn. If you stay long enough, switching makes sense. In the example, break-even is about 13 turns; if Gemini cache writes become more expensive, break-even takes longer. With long responses, break-even is faster because output dominates and output savings start immediately.

The real risk is a router that re-decides every message. If the next request is hard and the router moves back to Neon after its cache expired, you pay full price again. A per-message router can make a long conversation more expensive than simply staying on the expensive model.

### The rule makes sense now

Vercel's documentation says that while a conversation is active, the rating may move a request to a **more capable** model but never to a less capable one. The explanation:

- While the cache is warm, the router keeps the conversation on its current model even if the request is easy enough for a cheaper one.
- It moves to a more capable model only when the rating says the current model is probably too weak; paying to rebuild the conversation cache is then worth it.
- If the conversation is very long, the decision model is not consulted at all, because reprocessing everything costs more than a better model gains.
- When a tool result returns, it also stays on the same model.
- If the cache expired because nobody typed for a while, the router may choose any model, even cheaper, because every model must process the conversation from scratch anyway.

So a router saves money on the **first choice** of a conversation and after a **long break**, not in between.

### Cloudflare's cost-based router

Instead of a fixed rule, Cloudflare's router calculates the cost for each model:

- for the model that already has the conversation cached, use its cached price;
- for every other model, include the full cost of writing everything again.

The longer the conversation, the less likely it switches.

Example from the source: agent on Claude Opus 5.6, where 1 million cached tokens cost 20 cents; move to Claude Haiku 5.5, where at that length 1 million fresh tokens cost about 12 cents including cache-write cost. Here switching is cheaper from the first turn, because fresh Haiku is cheaper than cached Opus. A fixed no-downgrade rule would keep the conversation on Opus, while a cost-calculating router finds this case. Caveat: above 100,000 prompt tokens, Haiku's price is five times higher, so if the conversation grows past that, the same move becomes more expensive for the first few turns.

### Quality and benchmark caveats

Cost is not the only measure. If the cheaper model misses the bug's root cause and you need three more turns, you saved nothing.

What the source says about comparisons:

- It found no Vercel comparison on router quality.
- Cloudflare tested its router on typical office tasks (email, calendars) against Claude Opus 5.5: the router cost about one third as much but solved fewer tasks, around 87% instead of 97%.
- Against cheaper single models, the router is not always better. In OpenRouter's own results, one single model had a slightly higher score and slightly lower cost than its router.

A router also hides which model produced a response; with a fixed model, when a user reports a strange answer, you know exactly where to debug.

Recommendations:

- **Labeling job:** difficulty is known because the task never changes. Test a few models on 100 of your own issues and use the cheapest good enough.
- **Agent:** choose the model once when the conversation starts, while there is no cache. If you cannot predict difficulty, take the more capable model.
- **Side tasks** such as summarizing a log file: start a new short request to a cheap model; it does not disturb the main conversation's cache.
- **Router:** sensible for short, independent requests with very different difficulty, such as a company-wide general chat. Log the model that served each request.

---

## 10. Provider health, circuit breakers, and errors

Suppose the pinned provider is returning errors or is slow. The gateway needs to know which providers are healthy, and it learns from its own traffic. For each provider it tracks recent failure rate and **time to first token** (how long until the first response token arrives).

If too many requests fail in a short period, it stops sending to that provider for, say, 30 seconds. This is a **circuit breaker**. In LiteLLM the pause is called a **cooldown**. After the pause, a few test requests are allowed through — **half-open** — and if they fail again, the provider is paused again.

With multiple gateway copies, keep this health state in Redis so every copy does not have to discover the outage independently.

### Not every error should trip the breaker

| Error | Meaning | What to do |
| --- | --- | --- |
| **400** | Your request is invalid | Do not retry; another provider will reject it the same way. It says nothing about provider health. |
| **429** with `Retry-After` | Rate limited | If the wait is short (e.g. 2 seconds), waiting is cheaper than rebuilding an 80,000-token cache elsewhere. If it is long (e.g. a minute), use the next provider. |
| **5xx** or timeout | Provider-side problem | Count it toward provider health and consider fallback/retry. |

If a gateway does not separate these, one application sending invalid requests can trigger a cooldown that removes a healthy provider for everyone.

Also, if a model has only one provider and you put that provider on cooldown, there is no provider left: requests to that model fail because of a few errors. The source cites a company that rejected around 39% of requests. One cause was a **one-hour cooldown** on a model with only one provider; the other cause was a daily token limit configured in the gateway itself.

Rules of thumb: keep cooldowns short, and if a model has only one provider, do not use a cooldown for it at all.

---

## 11. Retries and timeouts

### Retry storms

Retries often happen at several layers at once:

- OpenAI/Anthropic SDKs retry twice by default = 3 attempts each.
- The gateway also makes 3 attempts.
- A job queue runs a failed job up to 3 times.

If every request is failing because a provider is overloaded, one follow-up turns into:

```text
3 job runs × 3 SDK attempts × 3 gateway attempts = 27 requests
```

The provider receives 27 requests exactly when it is already overloaded. This is a **retry storm**, and retries can keep a provider down longer than it would have been.

Fix: choose **one layer** to own retries and disable them elsewhere. With a gateway, the gateway is the right layer because it can also try a different provider.

- SDKs: set max retries to 0, or 1 to handle a lost connection to the gateway.
- Job queue: retry if a worker crashed, but not when the gateway has already exhausted attempts.
- Gateway: wait longer between attempts plus a random delay so retries do not arrive together. This is **exponential backoff with jitter**.

### Timeouts must nest correctly

Both SDKs wait up to 10 minutes by default — far too long for a user waiting on a chat response. Suppose you set your service timeout to 30 seconds, but the gateway can spend 40 seconds across its attempts. The service times out first and retries while the gateway is still working on the old request. If the old request is not cancelled, you pay for both.

Rule: the service timeout should be longer than the gateway's total time for all attempts. If the gateway can take 40 seconds, the service should allow more than 40.

---

## 12. Streaming, broken streams, and cancellation

When the provider generates a response token by token, the gateway forwards each chunk as it arrives using **Server-Sent Events (SSE)** inside one HTTP response.

HTTP sends the status code **before** the body. The gateway must choose a status before generation starts. That is why OpenRouter sends **200** as soon as the provider accepts the request.

So what status do you get if the provider crashes in the middle of a sentence? **200** — it was already sent. A 200 here means only “the response has started.”

### Failure before the first token

The gateway has not delivered content yet, so it can try another provider. The user just sees a slightly slower start.

### Failure after the first token

Part of the answer is already on the user's screen. Retrying on another model would generate a new answer from the beginning and the user would see the first half of the old one followed by the new one. So the gateway sends an error **inside the stream** as one more event.

If the gateway process or network dies, even that does not arrive; the connection just closes.

### How client code should judge completeness

Do not assume “connection closed” means “response complete.” A complete stream includes an event near the end with a **finish reason**, such as done or tool call wanted.

Treat the response as incomplete if:

- there is no finish event,
- or the finish reason is error or maximum length reached.

For help chat: keep the partial text visible, mark it incomplete, and show a retry button.

### Tool-call arguments are dangerous when incomplete

Tool-call arguments also arrive in chunks. Suppose the agent calls a tool that deletes old log files and the stream breaks in the middle of a path.

Incomplete JSON usually fails to parse, so the tool does not run. But many agents use a parser that **repairs incomplete JSON** so they can display arguments early. A shortened path could be a parent folder, and the tool could delete everything inside it.

Never run a tool before receiving the complete call and the finish reason.

### Usage and cancellation

Final token counts arrive in one of the last stream events. With OpenAI Chat Completions, they are only included if an option such as `include_usage` is set. If the stream breaks, the gateway never receives usage and must count tokens it forwarded itself; otherwise that request's cost never appears in the budget.

When the user closes the browser tab, the connection closes browser → your service → gateway → provider. Each hop must cancel the next. If one hop does not, the model keeps generating and you keep paying for tokens nobody reads.

Not every provider stops on cancellation. The source mentions OpenRouter publishing which providers support cancellation — for example, Amazon Bedrock and Google are listed as not supporting it. Test cancellation once with your own setup by cancelling a long response and checking the charge.

### Buffering breaks streaming

If the response appears all at once instead of word by word, something between provider and browser is buffering. Nginx does this by default for proxied responses unless `proxy_buffering` is turned off for those routes.

For normal chat, buffering just makes the response feel slow. For a coding agent with an **idle timeout**, nothing arriving for too long makes the agent cancel the request while the model is still working.

---

## 13. Fallbacks and bring-your-own-key

### Fallback order

1. **Same model at a second provider** — the same model behavior, but the prompt cache starts cold.
2. **Another model** — a much bigger change: different price, format, tool-calling behavior, and loss of previous reasoning. Test it with your own prompts first.

Test the fallback path itself. Code that runs only during an outage may not run for months and must work on the worst possible day. Ways to test:

- send a small share of real traffic through it continuously,
- or disable the first provider in staging once a week.

### Bring your own key (BYOK)

Many gateways let you supply your own provider key. If you use it, your own contract with that provider applies, including how long your data is stored.

In Vercel's gateway, if your key fails, it retries using the gateway's own key by default. This is convenient if your key hit its limit, but the request runs under the gateway's contract with the provider, not your company's.

If that is unacceptable, turn the behavior off. For each feature, document which providers may see its data. If none of the allowed providers is available, the request should fail rather than send customer data to a company the customer never agreed to.

---

## 14. Guardrails

Issue logs sometimes contain access tokens or customer names and email addresses. Because the gateway already parses every request, it can check messages before they leave your network. This is a **guardrail**.

Checks can be:

- patterns such as a regular expression for access tokens,
- small models detecting **prompt injection**, where text tries to give the model new instructions.

For a **request**, the gateway has the complete text, so it can reject it or replace sensitive parts with placeholders before forwarding.

For a **response**, chunked streaming makes this harder. If a password arrives across chunks, the first half looks like random characters and is already sent before the second half arrives.

Options:

| Approach | Result |
| --- | --- |
| Wait for the full response, scan, then send | Cloudflare's gateway does this when response scanning is enabled; documentation says delivery is no longer incremental. Scanning works, streaming is lost; long responses show a loader. |
| Hold back the last N characters (e.g. 100) and rescan as chunks arrive | Keeps streaming with a small delay, but can miss something visible only in the full text. This is a **sliding window**. |
| Scan after the fact and report | User has already seen the content. |

Choose per feature:

- Internal engineering agent: scan requests only, keep streaming.
- Public chat, where a wrong sentence causes real damage: consider losing streaming.

Do not use a guardrail as protection from an agent doing something dangerous. A guardrail only checks text; the same command can be written many ways. Use **least privilege**: give the agent only the permissions it needs. If it should never delete a repository, do not give it a token that can.

---

## 15. Logs

When a response finishes, the gateway writes a log entry in the background so logging does not slow the agent. An entry typically records:

- key, model, provider,
- tokens and price,
- time to first token,
- status.

This is what makes per-feature costs visible. But many gateways also store the full request and response text. In Cloudflare's gateway, the source notes logs are on by default.

For an agent, requests contain code, logs, and customer data. Storing all of it puts sensitive data in a log database, which grows quickly because the agent resends the entire conversation every turn: the first file read is stored again on turn two, turn three, and every turn after.

Suggestion:

- Always store **metadata** — small, needed for cost and debugging.
- Store full text only for a small sample or failed requests, and delete it after a few days.
- Keep logs out of the database holding keys and settings.

---

## 16. MCP through the gateway

The agent also calls tools — searching logs, reading code, updating issues — many behind **MCP servers**. **Model Context Protocol (MCP)** is a standard for exposing tools to models. An agent can ask an MCP server for its tool list and call those tools.

Each MCP server has its own address and credentials, recreating the earlier problem with models. The gateway solution is similar: the agent connects to the gateway as if it were one MCP server. The gateway collects tool lists from every server and returns one list.

### Conflicts and permissions

- If two servers both expose a tool named `search`, prefix tool names with the server name and use the prefix to route calls.
- The gateway knows which key the agent used, so it can filter the tool list to what that agent is allowed to use.
- Check permissions again on every call, because an agent can still invoke a tool by name even if it was never listed.

### Token passthrough is forbidden

The agent holds a gateway token. The gateway must not forward that token to the MCP servers behind it. If all servers accept the same token, any one server can take it and call the others as if it were you.

This pattern is called **token passthrough**, and the MCP documentation forbids it: a server must accept only tokens issued for it. The gateway therefore needs separate credentials per server, or **token exchange** — send the user's token to an authorization server and receive a new one that still represents the user but is valid only for one server.

### Tool lists affect prompt caching

The tool list sits at the very beginning of the request, before the system prompt and messages. Adding or removing a tool mid-conversation changes everything after it and loses the cache for all 80,000 tokens.

Keep the tool list fixed during a conversation; apply changes only to new conversations. If a tool must be withdrawn immediately, leave it in the list but reject calls to it.

---

## 17. The gateway is a single point of failure

All AI features now depend on one service. If it is down, help chat, labeling, and the agent are down even when every model provider is healthy. The OpenRouter cache incident is one example. The source walks through several more, each with a different cause.

### Case 1: a migration blocked by a lock queue

A hosted gateway called LLM Gateway deployed a small migration adding columns to a customer-settings table. In Postgres that normally takes under a second — but the migration needs an **exclusive lock**, so nobody else can read or write the table during that moment.

Some request-log queries had been running for about seven hours and also used that table. The migration waited for them. When one query waits for an exclusive lock in Postgres, every new query on that table waits behind it in the same **lock queue**.

Result: nobody could read settings, the dashboard was down about 48 minutes, but some model requests still worked — those whose key and settings were still in cache. Everything needing the database failed.

What was missing:

- no **statement timeout** for log queries, so they could run for hours;
- no **lock timeout** for the migration, so it could wait indefinitely;
- logs and settings were coupled in one query instead of separated;
- the uptime check never touched the database, so it stayed green.

Lessons: set timeouts, separate unrelated data, and make health checks meaningful.

### Health checks and synthetic monitoring

A shallow health check that only asks “is the process running?” passes in almost every failure scenario above. The company that rejected 39% of requests did send a real model request in its health check — but to a different model than the failing one, so it also passed.

Better:

- Send a small request every minute through the **same path** users take, for **each model** you depend on. This is **synthetic monitoring**.
- Do not let the load balancer use that same test: if one provider has an issue, the load balancer could remove every gateway copy even though the gateway is fine.
- Alert on the share of failed real requests, separately per model, because real traffic reaches cases a synthetic request does not.

### Case 2: silent model behavior drift

The same company had a model scoring incoming texts; every text above a threshold went to a human. The share sent to humans dropped from about 10% to 3%. No errors, no code changes.

The provider had placed a new model version behind the same name. It was not bad and sorted texts in nearly the same order, but its scores were slightly lower, so fewer crossed the threshold.

This is visible only if you measure **results**, not just errors. Keep a small set of requests with known-good results, send them through the gateway daily, and compare outputs. These are the same **evals** used when choosing a model.

Also: when a provider offers a model name with a version or date, use it instead of an alias. If you must use an alias in the gateway, such as `bug-agent`, then changing the model behind the alias is a deployment: it needs review and rollback.

### Case 3: supply-chain attack on LiteLLM

The source describes an October 2026 supply-chain attack on LiteLLM, a Python package:

- Attackers stole access tokens from three engineers and used the project's normal release process.
- A malicious version was online for about two hours; anyone installing the latest version during that window got the malware, including through official Docker images.
- It did not matter whether your code imported the package: the malware placed a file in the installed-packages folder that Python runs at startup.
- It collected cloud credentials and SSH keys, and if it found the gateway database, read tables containing provider keys.

Protections:

- **Pin versions with hashes**, including dependencies, so nothing changes until you choose.
- Avoid tags like `latest`; a container pulling while the bad version is live gets the malware.
- Wait a few days before installing a new version unless it fixes a security issue. A one-day wait would have avoided this two-hour window.
- Use **egress rules**: allow the gateway to connect only to its providers and its own database; block the rest, so malware cannot send keys out.
- Keep a list of every stored key and how to rotate each one; in an incident like this you must rotate all of them the same day.

### The bypass switch

Keep a way to call the provider directly without the gateway, at least for features that must always work:

- store a separate provider key in your secret manager,
- have a feature flag that changes the base URL back to the provider.

This is easy only if you use the native format and the provider's own model names: then only the address and key change. Remember that bypassing the gateway means no budget, no central log, and no request guardrail. Use it only for data the provider is allowed to see, and turn SDK retries back on. Even with a hosted gateway, keep this switch and test it occasionally.

---

## 18. Latency and operating cost

An extra network hop and request parsing add latency. For an agent, each turn may be hundreds of kilobytes of JSON. The gateway also checks the key and limits and may run a guardrail or decision model.

Without those extra models and in the same region, the source estimates **one to a few tens of milliseconds** added. The model itself usually takes a few hundred milliseconds to first token, so users generally do not notice unless the gateway is overloaded.

### Read vendor benchmarks carefully

- LiteLLM tested four gateways and its own new version was fastest.
- Another vendor tested five and its own gateway was at the top alongside one other.
- In one case a gateway did fine in a first test but began failing at 300 parallel users in a second because settings were not tuned.
- Benchmarks use different machines, settings, parallelism, and often a mock server that responds after a fixed time.

These numbers say little about your traffic. Run your own benchmark: send the same prompts directly to the provider and through the gateway, with streaming and all checks enabled. Compare **time to first token** at the median (**p50**) and at the 99th percentile (**p99**).

The larger cost is human: someone must run, update, and be on call for the gateway.

---

## 19. So does your team need one?

### Team A: five engineers, two AI features, one provider

**Recommendation: no gateway.**

The features a gateway would provide already exist without it:

- separate service keys: create them in the provider console;
- budgets: set spend limits in the provider console;
- retries: the SDKs already retry;
- prompt caching: works directly, as long as you do not keep changing the beginning of prompts.

Do this instead: put all model calls in **one module**. In that module, log tokens and estimated cost for each call. If a gateway is needed later, change only that module.

### Team B: six teams, around forty services, three providers, coding agents, data-residency rules

**Recommendation: yes, and self-hosted inside the company's cloud account.**

- Nobody can currently say who spends what; forty services would each duplicate budget, retry, and logging code.
- Some customers require data not to leave the company's cloud account. A hosted gateway would be one more company that can see every prompt.

### In between

Start with a **hosted** gateway as soon as you have a second provider or a second team paying from the same account. You get keys, budgets, and fallbacks immediately, without operating a service that holds all your secrets.

Move to **self-hosted** when requirements demand it — data cannot leave your cloud account, or hosting costs more than running your own — not just because self-hosting sounds more flexible.

### Starter checklist

If you set up a gateway now:

1. A separate key for each service and environment, plus a hard limit at the provider.
2. Limit concurrent requests per key.
3. Turn off retries in SDKs; let the gateway retry.
4. Send a session ID with every conversation.
5. Add one fallback: the same model at a second provider, and test it.
6. Store request metadata, not full text.
7. Alert on failed requests.
8. If self-hosting, pin the version.
9. Do not add semantic cache, routing, or response scanning until your own traffic data shows you need them.

---

## 20. Tracing the opening request again

Back to the agent's follow-up: **“Does this also happen on staging?”**

1. The gateway validates the key using a cache entry that may be up to a minute old.
2. It checks a budget that does not include requests still running.
3. It finds the pin/entry saying which model and provider serve this conversation.
4. It keeps the same model and provider, because moving to a cheaper model would cost about seven times more for this turn while the cache is cold there.
5. It sends **200** before the model generates anything.
6. It can calculate the total cost only after the last token arrives.

When something goes wrong in your own setup, walk the path step by step. For each step ask: what did the gateway know at that moment, where did it get that information, and how old was it? That usually reveals the exact failing step — whichever gateway you use.

---

## Review questions

1. What is the difference between a normal reverse proxy and an AI gateway, and why does body parsing matter?
2. Why does a revoked key keep working for a short time after revocation? What does TTL control?
3. Explain the OpenRouter failure in two stages: the cache outage and the recovery. What is a thundering herd?
4. Why is 503 the right response when the key database is unreachable, rather than 401?
5. What is a race condition in budget enforcement? How do reservations reduce it, and what new problem do reservations create?
6. When would you fail open? When must you fail closed?
7. Why are provider keys encrypted while gateway keys are only hashed?
8. Give two silent failures caused by format translation between Anthropic and OpenAI APIs.
9. Compare response cache, semantic cache, and prompt cache: where each lives, what it matches, and which feature benefits from each.
10. Why does changing a word at the start of a prompt invalidate the whole prompt cache, while appending at the end does not?
11. Why can moving a conversation to a cheaper model cost more on the first turn? What two prices must you compare?
12. Why does Vercel's router never move down while the cache is warm? When does it re-decide?
13. What errors should count toward a circuit breaker, and which should not?
14. How can retries at three layers multiply into 27 requests? Which layer should own retries when a gateway is present?
15. Why does a mid-stream failure still arrive under HTTP 200? How should client code detect an incomplete response?
16. What is token passthrough, and why is it dangerous for MCP servers?
17. What is the difference between a shallow health check and synthetic monitoring?
18. Give the decision rule for a small team versus a large company with data-residency requirements.

---

## Sources

- **Do you really need an AI gateway?** — video transcript supplied by the reader. No URL, channel, or publication date was included. Claims about specific incidents, dates, prices, model names, and benchmark figures are recorded as stated in the transcript and have not been independently verified.
- The transcript's own references to documentation and reports (Vercel AI Gateway Auto Routing, Cloudflare AI Gateway, LiteLLM, OpenRouter, MCP specification) are mentioned as topics for further checking.

## Related notes

- [09 — MCP Explained Simply](09%20-%20MCP%20Explained%20Simply%20-%20What%20It%20Is%20and%20Why%20It%20Exists.md) — MCP servers, tool discovery, and credential isolation; section 16 extends it to a gateway.
- Proxy vs Reverse Proxy vs Load Balancer — routing basics behind the “gateway is more than a reverse proxy” point.
- How Cloudflare works — edge behavior and caching ideas that connect to response and prompt caches.
- [02 — Essential System Design Concepts](../system-design/02%20-%20Essential%20System%20Design%20Concepts%20You%20Should%20Know%20-%20System%20Design%20Tutorial.md) — caching, load balancing, and reliability patterns used throughout this note.

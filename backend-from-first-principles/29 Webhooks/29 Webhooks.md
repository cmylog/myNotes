---
tags:
  - backend
  - webhooks
  - security
  - distributed-systems
created: 2026-11-03
status: complete
---

# 29 Webhooks

Part of [Backend from First Principles](../README.md) · Previous: [28 OpenAPI](../28%20OpenAPI/28%20OpenAPI.md) · Next: [30 DevOps for Backend Engineers](../30%20DevOps%20for%20Backend%20Engineers/30%20DevOps%20for%20Backend%20Engineers.md)

A **webhook** is an HTTP `POST` request that another service sends to *your* server when something happens on its side. It is a "reverse API call": instead of you asking "did it happen yet?", the other service tells you. The idea is simple, but doing it safely and reliably involves several problems:

- signatures
- replay attacks
- duplicate deliveries
- out-of-order events
- retries
- server-side request forgery
- the outbox pattern on the sending side

## Contents

- [1. A new direction: server calls server](#1-a-new-direction-server-calls-server)
- [2. Example: how do we know a payment succeeded?](#2-example-how-do-we-know-a-payment-succeeded)
- [3. First idea: poll the provider](#3-first-idea-poll-the-provider)
- [4. Flip the direction: webhooks](#4-flip-the-direction-webhooks)
- [5. History: Jeff Lindsay and PubSubHubbub](#5-history-jeff-lindsay-and-pubsubhubbub)
- [6. Vocabulary](#6-vocabulary)
- [7. Demo: receiving a GitHub webhook](#7-demo-receiving-a-github-webhook)
- [8. Anatomy of a delivery](#8-anatomy-of-a-delivery)
- [9. How the provider decides "delivered"](#9-how-the-provider-decides-delivered)
- [10. Registration: one URL per provider](#10-registration-one-url-per-provider)
- [11. Handshakes](#11-handshakes)
- [12. Local development: tunnels](#12-local-development-tunnels)
- [13. The big security hole: anyone can POST](#13-the-big-security-hole-anyone-can-post)
- [14. Five ways to prove who sent it](#14-five-ways-to-prove-who-sent-it)
- [15. HMAC signatures](#15-hmac-signatures)
- [16. What gets signed differs by provider](#16-what-gets-signed-differs-by-provider)
- [17. Verify the raw bytes, then parse](#17-verify-the-raw-bytes-then-parse)
- [18. Replay attacks and timestamps](#18-replay-attacks-and-timestamps)
- [19. Constant-time comparison](#19-constant-time-comparison)
- [20. The provider's problem: server-side request forgery](#20-the-providers-problem-server-side-request-forgery)
- [21. At-least-once delivery: expect duplicates](#21-at-least-once-delivery-expect-duplicates)
- [22. Idempotency: delivery IDs in the same transaction](#22-idempotency-delivery-ids-in-the-same-transaction)
- [23. Events arrive out of order](#23-events-arrive-out-of-order)
- [24. Retry schedules differ by provider](#24-retry-schedules-differ-by-provider)
- [25. Bursts and the thin receiver](#25-bursts-and-the-thin-receiver)
- [26. Becoming the provider: the naive version](#26-becoming-the-provider-the-naive-version)
- [27. The transactional outbox](#27-the-transactional-outbox)
- [28. The dispatcher](#28-the-dispatcher)
- [29. Exponential backoff, jitter and Retry-After](#29-exponential-backoff-jitter-and-retry-after)
- [30. Giving up, per-endpoint queues, and the demo](#30-giving-up-per-endpoint-queues-and-the-demo)
- [31. When webhooks are the right tool](#31-when-webhooks-are-the-right-tool)
- [32. Misuse: syncing a provider's data](#32-misuse-syncing-a-providers-data)
- [33. A better sync: event log plus a webhook nudge](#33-a-better-sync-event-log-plus-a-webhook-nudge)

---

## 1. A new direction: server calls server

Until now, every lesson assumed the **client starts the conversation** and the server answers. Even in [real-time backends](../25%20Real-Time%20Backends/25%20Real-Time%20Backends.md) (long polling, SSE, WebSockets), the client first opened a connection, and only then could the server push data over it. The client always starts.

This lesson covers a different kind of communication: **service-to-service**, usually between **two backends**:

- One backend needs to learn about something that happened inside another backend.
- There is **no browser** in between and **no human** involved.

---

## 2. Example: how do we know a payment succeeded?

Say the task board app sells a paid plan. Payments go through a **payment provider** such as **Stripe**.

When a payment succeeds, the success happens **in Stripe's system, not ours**. We only find out if Stripe sends us some signal, and only after that signal should we **unlock the plan** for the user.

**Who should receive that signal? Not the browser.**

1. **Reliability.** The browser runs on the *user's* network and machine. The network can fail, the user can close the tab, or the computer can crash. A signal sent to the browser can simply be lost.
2. **Security.** Code running on the client can be modified. We can't trust a client to say "the payment went through" for something this important.

So the signal must reach **our server**. Our system must be the source of truth.

---

## 3. First idea: poll the provider

The brute-force answer, like [polling in lesson 25](../25%20Real-Time%20Backends/25%20Real-Time%20Backends.md#2-the-intuitive-answer-polling):

- After sending the payment, our server starts a **poller**: every second it calls Stripe to ask "what's the status of this payment?"
- While the status is pending, it keeps asking.
- Once Stripe decides (succeeded or failed), the next poll returns that result. We update our database and tell the frontend.

**Problems:**

1. **Delay.** On average you wait half the polling interval: 0.5 s when polling every second.
2. **Waste.** Every poll that returns "still pending" is a wasted request.
3. **Load on the provider.** If 10,000 merchants each poll every second, the provider gets **10,000 requests per second** of mostly useless traffic. To protect itself, it will **rate-limit** merchants aggressively. If you're forced down to one poll every 60 s, the average delay becomes **30 s**.

---

## 4. Flip the direction: webhooks

Instead of us asking repeatedly, **the provider tells us** when the event happens.

A **webhook** is nothing fancy: a **plain HTTP `POST` request** from the provider to us. It isn't sent to a random place:

1. We expose an endpoint, for example `https://api.example.com/hooks/stripe`.
2. We give that URL to the provider.
3. When an event happens, the provider `POST`s the event data to that URL.

It is like a **reverse API call**. Normally we call the provider's API when *we* need something. Here, the provider calls *our* API to tell us about an event.

---

## 5. History: Jeff Lindsay and PubSubHubbub

- **2007:** **Jeff Lindsay** argued that the web needed something like the **Unix pipe**, which sends one program's output into another program. A service should be able to **push output to another service** when an event happens. He called these **webhooks**: **user-defined callbacks over HTTP `POST`**. The pipe comparison fits because it is like redirecting standard output in a terminal.
- **Two years later (2009):** engineers at **Google** built a protocol on the same idea for blog feeds, called **PubSubHubbub**. Instead of feed readers constantly polling a blog, a hub pushes new posts to subscribers.

---

## 6. Vocabulary

Every provider words its docs a little differently, so these are the general terms:

| Term | Meaning |
|---|---|
| **Provider / sender** | The system where the event happens (Stripe, GitHub) |
| **Consumer / receiver** | Us, the system being notified |
| **Endpoint** | The URL on our side that the provider `POST`s to |
| **Event** | Something predefined that happened: "payment succeeded", "task moved" |
| **Delivery** | **One attempt** to send an event to the endpoint |
| **Subscription** | Our registration with the provider: "this is my URL, and these are the event types I want" |

> [!warning] One event, many deliveries
> A single event can be **delivered more than once**. Always write webhook code assuming duplicates (see [section 21](#21-at-least-once-delivery-expect-duplicates)).

---

## 7. Demo: receiving a GitHub webhook

> [!example] Demo (shown in the lesson)
> **The receiver code** is a small Go program with three packages:
> - **`main`** sets up one route: `POST /hooks/github`.
> - **`inbox`** is the handler. It reads the whole body, checks the signature (using the `verify` package), stores the **delivery ID**, and responds.
> - **`verify`** does the signature check.
>
> That is the typical structure of a webhook handler: **read → verify → record → respond**.
>
> **Running it:**
> - The receiver runs on a Linux machine with **no public address**, listening on port **8081**.
> - A **tunnel** gives it a public HTTPS hostname (see [section 12](#12-local-development-tunnels)).
> - In the GitHub repository's settings, a webhook is added with that URL, content type JSON, a **secret**, and only the **push** event.
>
> **What happened:**
> - GitHub immediately sent a **ping** to the new webhook.
> - After a commit was pushed, the receiver logged one `POST`. It showed the event name header, a delivery ID, a signature, and the receiver's response: **`202`**.
> - GitHub keeps its own record: the repository's **Recent Deliveries** page showed the same headers, payload and response code.

---

## 8. Anatomy of a delivery

What the receiver actually got from GitHub:

| Part | Example | Purpose |
|---|---|---|
| Method + URL | `POST /hooks/github` | Sent to the URL we registered |
| `Content-Type` | `application/json` | The body is JSON |
| `X-GitHub-Event` | `push` | Which **event type** this is |
| `X-GitHub-Delivery` | a unique ID | The **delivery ID** |
| `X-Hub-Signature-256` | `sha256=…` | The **signature** (section 15) |
| Body | JSON | The full event data |

---

## 9. How the provider decides "delivered"

Like any HTTP client, the provider looks at the **status code**:

- **Any 2xx** (`200`, `202`, …) counts as **success**. Which exact 2xx code you use rarely matters.
- **Anything else** (3xx, 4xx, 5xx) counts as **failure**.

It also looks at **time**. Each provider gives you a short **deadline** to respond, or the attempt counts as failed:

| Provider | Deadline (as given in the lesson) |
|---|---|
| GitHub | 10 seconds |
| Shopify | 5 seconds |
| Slack | 3 seconds |
| Microsoft Graph (e.g. Outlook APIs) | 3 seconds |

Always check your provider's docs for its deadline. On failure, providers **retry** according to their own schedule (section 24).

---

## 10. Registration: one URL per provider

A webhook registration form usually asks for:

- a **URL**
- a **secret**
- a list of **event types**

**Advice: give each provider its own URL and handler.** A real backend usually integrates several providers, for example GitHub and Stripe:

- ✅ `/hooks/github`, `/hooks/stripe`
- ❌ one shared `/hooks/callback`

The reason: each provider has its own **headers**, **signature scheme** and **retry behaviour**, and the handler must account for all of them. Separate endpoints keep that logic separate and clear.

---

## 11. Handshakes

Some providers add a **handshake** before sending real events. They first send a special request to the new URL and wait for a specific answer:

| Provider | Handshake |
|---|---|
| **Microsoft Graph** | Sends a validation token; you must return it as **plain text** |
| **Discord** | Sends a **PING**; you must answer with a **PONG** |
| **Amazon SNS** | Sends a **subscription confirmation** message with a URL that you must visit to confirm |

**Why?** A webhook system calls *whatever URL is registered*. Without a handshake, an attacker could:

1. register a **victim's** URL with a big provider (AWS, Stripe, GitHub)
2. subscribe to every event type
3. let the provider flood the victim with traffic, a form of **DDoS** (distributed denial-of-service) attack

The handshake proves that the URL's owner actually **agreed** to receive events.

---

## 12. Local development: tunnels

A webhook is an **inbound** request: it comes from the internet *to* you. While developing locally, that is a problem:

- Your laptop is usually behind a **home router**, which doesn't forward unexpected incoming requests to your devices.
- `localhost` means nothing to a server on the internet. It needs a public domain name or IP address.

The fix is a **tunnel**: a program that gives a local, unexposed port a **temporary public HTTPS URL** and securely forwards requests to it. Examples are **ngrok** and **Cloudflare Tunnel**. You register the tunnel URL with the provider and test your handler locally.

---

## 13. The big security hole: anyone can POST

Your webhook endpoint is a **public URL** that accepts a `POST` and then does something important, such as **unlocking a paid plan**. And webhook URLs are easy to guess: `/webhooks`, `/hooks`, `/callback`.

So an attacker could simply send:

```json
{ "type": "payment.succeeded", "user_id": "42" }
```

and get a free plan.

**HTTPS doesn't fix this.** HTTPS (see [lesson 05](../05%20HTTP%20for%20Backend%20Engineers/05%20HTTP%20for%20Backend%20Engineers.md#14-ssl-tls-and-https)) stops people from **reading or changing bytes in transit**. It says nothing about **who wrote** the request. We need proof that the event really came from our provider.

---

## 14. Five ways to prove who sent it

| # | Method | How it works | Weakness / notes |
|---|---|---|---|
| 1 | **Secret token in the URL** | Like basic auth: `…/hooks/x?token=abc` | **Weakest.** URLs end up in logs (local files, CloudWatch, Elasticsearch…), so the token leaks into every log system. |
| 2 | **IP allowlist** | Providers (GitHub, Stripe, Polar…) publish the IPs they send from. Your firewall allows only those. | Better, but **not enough on its own**. |
| 3 | **Mutual TLS (mTLS)** | The provider presents a **client certificate** when connecting, and your server verifies it | Strong, but more setup |
| 4 | **HMAC signature** with a shared secret | The provider signs the request with a secret only you and it know | **The most common.** The lesson estimates roughly **65–80%** of providers use it. |
| 5 | **Public-key signature** | The provider signs with its **private key**; you verify with its **public key** | Used by **Discord** |

The rest of the lesson uses **method 4**.

---

## 15. HMAC signatures

**HMAC** = **Hash-based Message Authentication Code**.

First, recall **hashing** from the [security lesson](../20%20Backend%20Security/20%20Backend%20Security.md#10-storing-passwords):

- A hash function takes any bytes and produces a **fixed-length fingerprint**.
- Change a single byte of the input and the fingerprint changes completely.

An HMAC mixes a **secret key** into that hash. Only someone with the key can produce the right fingerprint.

**The flow:**

1. **When you register,** the provider and you share a **secret**.
2. **When it sends,** the provider computes `HMAC-SHA256(secret, body)` and puts the result in a header.
3. **When you receive,** you compute the same HMAC over the **body you received**, with **your copy of the secret**.
4. **You compare.** If the two match, the request came from someone who knows the secret (the provider), and the body wasn't changed.

```
provider:  sig = HMAC_SHA256(secret, body)   →   header: X-Hub-Signature-256: sha256=<sig>
receiver:  expected = HMAC_SHA256(secret, raw_body)
           accept only if constant_time_equal(expected, sig)
```

> [!example] Shown in the lesson: Stripe's Go SDK
> The SDK's webhook file parses the `Stripe-Signature` header, which looks like `t=<unix timestamp>,v1=<signature>`. There may be **more than one `v1`** value (for example while a secret is being rotated). It compares signatures with `hmac.Equal`.

---

## 16. What gets signed differs by provider

*What* goes into the HMAC differs between providers, so always read the provider's docs:

| Scheme | String that is signed | Why |
|---|---|---|
| **GitHub** | the body only | Simple |
| **Stripe** | `timestamp.body` | The timestamp protects against **replays** (section 18) |
| **Standard Webhooks** spec | `delivery_id.timestamp.body` | The **ID** is protected too |
| **Twilio** | the **full endpoint URL** + all form fields **sorted**, using **SHA-1** | Also proves the exact URL matches |

---

## 17. Verify the raw bytes, then parse

The signature covers the **exact bytes** that were sent. Here is a common way to break it:

1. You use Node.js + Express with `express.json()`. The body is **parsed into an object** before your handler sees it.
2. You **re-encode** the object to a string and compute the HMAC over that.
3. The provider wrote compact JSON with **no spaces**. Your encoder adds a space after each colon, or orders keys differently.
4. The bytes differ, the HMAC differs, and **every delivery fails verification**.

**Rule: read the body as raw bytes → verify those bytes → only then parse.** Never parse and re-encode before verifying.

> [!example] Demo of failure modes (shown in the lesson)
> 1. The receiver verifies the raw bytes and responds **`202`**.
> 2. The secret is changed on GitHub's side and the delivery is redelivered. The signatures no longer match, so the receiver answers **`401 Unauthorized`**, and GitHub records the `401`.
> 3. The secret is fixed, but the receiver is changed to **parse JSON, re-encode, then verify**. Verification **fails again**.

---

## 18. Replay attacks and timestamps

HMAC proves **who** sent a request, but not **when**.

**A replay attack:**

1. An attacker somehow captures one real delivery, with its headers, body and **valid signature**. For example, via a man-in-the-middle position or a leaked log.
2. An hour later they send it again, maybe **1,000 times**.
3. The signature is genuine, so every copy **passes verification**.

**The fix: sign a timestamp.**

- Stripe puts the time of the attempt **inside the signed string** (`t=…`). Changing it would break the signature.
- Stripe's library **rejects anything older than five minutes**.

A replay is then only possible within a short window. Deduplicating by delivery ID (section 22) closes that window too.

---

## 19. Constant-time comparison

Don't compare the signatures with the ordinary `==`.

**Why:**

- A normal string comparison **stops at the first byte that differs**, so a guess that matches more leading bytes takes slightly longer to reject.
- Over many attempts (thousands or millions), an attacker can **measure** those tiny differences.
- That lets them recover the correct signature **byte by byte**. This is a **timing attack** (compare the timing attacks in [lesson 08](../08%20Authentication%20and%20Authorization/08%20Authentication%20and%20Authorization.md#7-security-details-error-messages-and-timing-attacks)).

Use a **constant-time comparison**, which takes the same time no matter where the inputs differ:

| Language | Function |
|---|---|
| Go | `hmac.Equal` |
| Node.js | `crypto.timingSafeEqual` |
| Python | `hmac.compare_digest` |

---

## 20. The provider's problem: server-side request forgery

This threat is on the **provider's** side. You face it yourself once you *send* webhooks (section 26).

The provider calls **whatever URL the customer typed in**, from **inside its own network**. An attacker could register something like:

```
http://169.254.169.254/...      ← the cloud metadata service on most clouds (illustrative)
http://admin.internal/...       ← an internal admin service
```

The **metadata service** hands out things like **credentials** and internal hostnames to machines inside the cloud network. The provider's webhook dispatcher then dutifully `POST`s to it. This attack is called **server-side request forgery (SSRF)**: tricking a server into making requests on the attacker's behalf.

**Checking the URL at registration isn't enough.** The attacker can:

- make the domain resolve to a **public** IP during registration, then switch it to a **private** IP later (a technique known as DNS rebinding), or
- have the public address **redirect** to a private one.

**The right defences:**

1. **Resolve the hostname yourself** each time you send, and reject addresses in a fixed list of **private ranges** (loopback, link-local, private networks).
2. **Never follow redirects.** Normally HTTP clients follow `301`/`302`, but for webhooks that is dangerous. This is also why only **2xx counts as success** and a 3xx counts as failure.
3. **Send webhooks from a separate network** through an **egress proxy**: one controlled exit point for outgoing traffic. Stripe open-sourced theirs, called **Smokescreen**.

---

## 21. At-least-once delivery: expect duplicates

Even with valid signatures, there is another problem:

1. The provider `POST`s an event.
2. Your handler does its work, such as writing database rows, and returns `200`.
3. The `200` **gets lost**: the connection drops, a load balancer restarts, and so on. This is common in cloud systems.
4. To the provider, the delivery **failed**, so it **retries** with the same payload, seconds or minutes later, in an unpredictable order.

That is why provider docs promise **at-least-once delivery**:

- ✅ the event will reach you **at least once**; it won't be lost
- ⚠️ it may arrive **more than once**
- ❌ it is **never guaranteed exactly once**, because the acknowledgement itself can be lost

(This is the same idea as acknowledgements in [task queues](../14%20Task%20Queues%20and%20Background%20Jobs/14%20Task%20Queues%20and%20Background%20Jobs.md#5-acknowledgements-and-visibility-timeout) and delivery guarantees in [lesson 25](../25%20Real-Time%20Backends/25%20Real-Time%20Backends.md#16-delivery-guarantees-and-catching-up).)

---

## 22. Idempotency: delivery IDs in the same transaction

The receiver must be safe to call **many times with the same event**: the side effects must happen **only once**. The tool for this is the **delivery ID** (or event ID). It stays **the same across all retries** of one event:

| Provider | Where the ID lives |
|---|---|
| GitHub | `X-GitHub-Delivery` header |
| Stripe | the event `id` in the body (e.g. `evt_…`) |
| Standard Webhooks | `webhook-id` header |

**The pattern:**

1. Keep a table of **processed webhooks** with a **unique constraint** on the delivery ID, so there can never be two rows with the same ID.
2. **Insert the ID in the same database transaction as the actual work.**

**Why the same transaction?** Consider both orders without it:

| Order | Crash or failure in between | Result |
|---|---|---|
| Do the work → then store the ID | The container is OOM-killed after the work | The retry finds no ID and **does the work again** (e.g. a double credit) |
| Store the ID → then do the work | The work fails | The retry finds the ID and **skips the work**, so it never happens |

In one transaction, **either both happen or neither does**.

```sql
-- illustrative
BEGIN;
INSERT INTO processed_webhooks (delivery_id) VALUES ($1);   -- fails on duplicate
UPDATE subscriptions SET plan = 'pro' WHERE user_id = $2;
COMMIT;
```

This property is **idempotency**: making the same request many times has the same effect as making it once (see [lesson 11](../11%20REST%20API%20Design/11%20REST%20API%20Design.md#5-idempotency-and-http-methods)).

---

## 23. Events arrive out of order

Retries also break **ordering**. A case written up in **2017** by an engineer then working on Stripe's API:

1. An object is **created**, then **deleted**, so the provider emits two events.
2. Delivery of `created` fails once (you were mid-deploy) and is retried **five minutes later**.
3. Delivery of `deleted` is sent a second later and **succeeds**.
4. You receive **`deleted` first, then `created`**.
5. If you take events at face value, you end up with a row for an object that **no longer exists**.

Stripe's docs state it plainly: **events are not delivered in order**. Sorting by timestamp doesn't help either: event timestamps are in **whole seconds**, so events created within the same second share one.

**Solutions:**

1. **Treat the event as a signal, not as data.** On receipt, **fetch the current state** of the object from the provider's API and act on that. Order no longer matters, at the cost of **one extra API call**.
2. **Version or `updated_at` checks.** Store a version on your copy and apply an event **only if it is newer**, inside one transaction.
3. **Buffer** events per object until all earlier ones have arrived. This is unpredictable, because you can't know how long to wait.

Some providers sell **strict ordering** as a (paid) feature.

---

## 24. Retry schedules differ by provider

When a delivery fails (non-2xx, timeout, no response), providers retry, but each on its own schedule. Check the docs before integrating.

| Provider | Retry behaviour (as described in the lesson) |
|---|---|
| **Stripe** | Exponential backoff for **up to three days**. If it still fails, it **disables the endpoint** and emails you. |
| **Svix** | Immediately, then 5 s, 5 min, 30 min, 2 h, 5 h, 10 h, … |
| Shopify, Slack, Polar | Each has its own schedule |
| **GitHub** | **No automatic retries.** If you were down, that delivery is gone unless you click **Redeliver** or write a script that uses GitHub's API to list failed deliveries and redeliver them. |

**Svix** is a popular **webhooks-as-a-service** company. Building a solid webhook system (security, retries, edge cases) is a lot of work, so many companies hand the sending side to Svix through its APIs or embeddable UI.

---

## 25. Bursts and the thin receiver

Put the pieces together:

- You have **3–10 seconds** to respond.
- Every missed deadline becomes a **retry**, which adds to your normal user traffic.
- **Bursts** are common. Two examples:
  - a billing provider renews every subscription on the **1st of the month**
  - a marketing tool emails **half a million** people and sends a delivery receipt for each one

If your handler does everything inline (verify, update three tables, call other APIs, then respond), it will miss deadlines under load. Each miss causes a retry, which means more load, which causes more misses.

**The thin receiver** does only a fixed, small set of steps:

1. Read the raw body.
2. Verify the signature.
3. **Store the delivery** in a table (with the unique delivery ID).
4. Respond **2xx immediately**.
5. Stop.

A **background worker** reads the stored deliveries, ideally through a [task queue](../14%20Task%20Queues%20and%20Background%20Jobs/14%20Task%20Queues%20and%20Background%20Jobs.md), and does the real work asynchronously.

```
provider ──POST──► receiver: verify → INSERT delivery → 202
                                         │
                                         ▼
                                   queue / table ──► worker: process idempotently
```

---

## 26. Becoming the provider: the naive version

Now flip roles: **we** send webhooks.

On the task board, each move produces a `task.moved` event with:

- a sequence number
- the task
- who moved it
- when it moved

A customer wants to be told **programmatically** when a task reaches **done**, for example to post in a chat channel. So:

1. They give us a **URL**.
2. We give them a **secret**, just as Stripe and GitHub gave us one.

**Naive implementation:** in the move handler, after saving the move, call `http.Post(customerURL, …)`.

**Three problems:**

1. **Their latency becomes ours.** If the customer's endpoint is slow or down, our move handler waits for it, and our own frontend waits too.
2. **Saved, then crash, so the event is lost.** The move commits, then our container is redeployed before the `POST` is sent. The move happened, but the customer is never told.
3. **POST first, then crash, so the event is false.** We send the webhook first, then the database write fails or we crash. We told the customer something that **never happened**.

---

## 27. The transactional outbox

The fix is the **outbox pattern**. An **outbox** is an ordinary table in the **same database** as the rest of your data:

1. The move handler opens a **transaction**.
2. It **updates the task**.
3. In the **same transaction** it **inserts the event** into the `outbox` table.
4. It **commits**. Both writes happen, or neither does.
5. A separate **dispatcher** (a background worker) reads outbox rows and makes the delivery attempts **asynchronously**.

```sql
-- illustrative
BEGIN;
UPDATE tasks  SET status = 'done' WHERE id = $1;
INSERT INTO outbox (event_type, payload) VALUES ('task.moved', $2);
COMMIT;
```

This is the same idea as a database's **write-ahead log**: record your **intention** somewhere durable first, then let another process carry it out. The move handler stays as fast as before, because it never waits on a customer's URL.

**Tables in the demo app:**

| Table | Holds |
|---|---|
| `endpoints` | Customer URL + secret |
| `outbox` | One row per event, written inside the move transaction |
| `deliveries` | **One row per attempt** |

---

## 28. The dispatcher

For each outbox row, the dispatcher:

1. **Checks the URL (the SSRF guard)**: resolves the hostname and refuses private or loopback addresses (section 20).
2. **Signs** `id.timestamp.body` in the **Standard Webhooks** format, using that endpoint's secret.
3. **`POST`s with a timeout.** The demo uses **10 seconds**. There is no hard rule; it depends on what you promise customers, but 10 s is a common choice.
4. **Records the attempt** in `deliveries`: status code, the **first 2 KB** of the response, and the time.
5. **On 2xx:** marks the event **delivered**, with no more retries.
6. **Otherwise:** computes the **next retry time** with exponential backoff and jitter (next section).

---

## 29. Exponential backoff, jitter and Retry-After

**Exponential backoff** (also in [lesson 14](../14%20Task%20Queues%20and%20Background%20Jobs/14%20Task%20Queues%20and%20Background%20Jobs.md#2-example-sending-a-verification-email) and [lesson 16](../16%20Error%20Handling%20and%20Fault-Tolerant%20Systems/16%20Error%20Handling%20and%20Fault-Tolerant%20Systems.md#4-responding-to-errors)): instead of retrying at a fixed interval, **increase the wait each time**. For example: 5 s → 5 min → 15 min → 1 h.

**Jitter** adds a **random amount** to each wait, so 5 min becomes, say, **5 min 42 s**.

- Without jitter, 1,000 failed deliveries scheduled for "5 minutes" all fire at the same instant, hitting the recovering endpoint all at once.
- With jitter they spread out: 5:01, 5:35, 5:42, …

**`Retry-After`:** if the receiver's response includes a `Retry-After` header ("I'm having trouble, try again in an hour"), respect it instead of your own schedule.

```go
// illustrative
func nextDelay(attempt int) time.Duration {
    base := 5 * time.Second * time.Duration(1<<attempt)        // 5s, 10s, 20s, 40s…
    if base > 6*time.Hour { base = 6 * time.Hour }               // cap
    jitter := time.Duration(rand.Int63n(int64(base / 5)))        // up to +20%
    return base + jitter
}
```

---

## 30. Giving up, per-endpoint queues, and the demo

More rules in the demo dispatcher:

- **After the last attempt,** the event is marked **exhausted**.
- **After 10 consecutive failures,** the **endpoint is disabled** and the owner gets an **email**.
- **One queue per endpoint.** A dead or slow customer URL then can't stall deliveries to other customers.
- **The SSRF check runs on every send**, not just at registration. A URL that resolved to a public IP at sign-up but now points somewhere private is still blocked.

> [!example] Demo (shown in the lesson)
> - A task is moved, and the **outbox row exists** before anything is sent.
> - The customer endpoint returns **`500`**, so the first attempt fails. The `deliveries` table already shows the **next attempt time**, and the delays **grow** with each attempt (backoff plus jitter).
> - The customer endpoint is fixed. The next attempt gets **`200`**, the event is marked **delivered**, and retries stop.
> - **Testing the guard:**
>   - Registering the task board's **own admin route on the loopback address** is **refused**, with the reason shown.
>   - A hostname that **resolves to a private address** is refused the same way.

---

## 31. When webhooks are the right tool

At heart, a webhook is a **notification**: "this exact thing happened, and here is its data."

Good uses:

- When X happens, **post to a chat channel**.
- When X happens, **start a CI/CD pipeline** (e.g. GitHub Actions).
- When a payment succeeds, **unlock the plan**.

---

## 32. Misuse: syncing a provider's data

A common misuse is treating webhooks as a **data-sync mechanism**: keeping a full copy of a provider's data in your own database by applying each event.

**The creator's example: Clerk.** Clerk is a popular hosted **authentication and authorisation** provider. It handles:

- email and password sign-in
- "Sign in with Google/GitHub" and other OAuth providers
- sign-up, login and password-reset emails
- session lists and "forget this device"

These are features almost every app needs and would otherwise rebuild. You use Clerk's SDKs in the frontend and backend (compare [lesson 20](../20%20Backend%20Security/20%20Backend%20Security.md#9-authentication-consider-an-auth-provider)).

**Why people copy Clerk's data:**

- All users, organisations, roles and permissions **live in Clerk's database**.
- Calling Clerk's API for every check or user list adds network latency. The creator's example: **500–600 ms** instead of **50–60 ms** from your own database in the same region.
- So teams keep local `users`, `organizations` and `roles` tables and keep them **in sync using webhooks**:
  - Clerk offers events like `user.created`, `user.updated`, `user.deleted`, plus the same for organisations and roles.
  - You write one endpoint per entity and insert, update or delete rows as events arrive.

**The problem:**

- Keeping a local copy isn't wrong.
- Building the copy **directly from webhook payloads** means your copy is only correct if you handle **every** edge case perfectly: missed deadlines, retries, duplicates, **out-of-order events** (sections 21–24).
- Get one wrong and your copy silently drifts.

---

## 33. A better sync: event log plus a webhook nudge

Providers like this usually expose an **ordered event log**, through an API (e.g. a `/events` endpoint) or their dashboard.

- That log is **ordered**, because it is written inside the provider's own infrastructure, often in the same transaction as the change itself.
- Ordering problems only appear once events travel over separate network calls.

**Strategy 1: poll the log (when slight staleness is fine).**

1. Every few minutes, a background worker fetches new events from the provider's events API.
2. It applies them in order: insert, update or delete in your copy.
3. It saves the **last processed event ID**, so the next run continues from there instead of starting over.

This suits data where being, say, 5 minutes out of date is acceptable.

**Strategy 2: webhook as a nudge, log as the truth.**

1. Subscribe to a webhook that fires whenever the provider **adds an entry to its event log**.
2. When the webhook arrives, ignore its payload as data and treat it only as a **signal** to start the sync worker immediately.
3. The worker reads the log **from the last stored event ID onward** and applies each event in order.

For example:

1. A user changes their name in the frontend through Clerk's SDK. Your backend isn't involved.
2. Clerk updates the name and appends an event to its log.
3. Clerk sends you a webhook.
4. Your worker fetches the new events, finds the name change, and updates your local row.

Within milliseconds to seconds, your copy matches the provider. The order is correct because it comes from the log, and duplicates don't matter because you track the last event ID. Webhooks are being used as **notifications**, which is what they are for.

---

## Key takeaways

- A webhook is a plain HTTP `POST` from a provider to a URL you registered: a reverse API call that replaces wasteful, rate-limited polling.
- Critical signals (like "payment succeeded") must go to **your server**, never only to the browser.
- The provider treats **2xx within its deadline** (3–10 s) as success. Everything else is a failure and may be retried.
- Use **one endpoint per provider**. Handshakes prove that the URL's owner agreed to receive events. Use **tunnels** for local testing.
- HTTPS doesn't authenticate the sender. Verify an **HMAC signature** over the **raw bytes** before parsing, using **constant-time comparison**.
- A **signed timestamp** limits replay attacks.
- As a sender, defend against **SSRF**: resolve and check the address on every send, never follow redirects, and send through an egress proxy.
- Delivery is **at-least-once and unordered**. Make receivers **idempotent** (delivery ID with a unique constraint, in the same transaction as the work), and handle ordering by refetching state or checking versions.
- Keep receivers **thin**: verify, store, respond 2xx, and do the work in a background worker.
- When sending, use a **transactional outbox** plus a dispatcher with timeouts, backoff and jitter, `Retry-After`, attempt logs, endpoint disabling and per-endpoint queues.
- Webhooks are **notifications**. To mirror a provider's data, read its **ordered event log** and use webhooks only as a nudge.

---

## Review questions

1. How does webhook communication differ from the client-initiated patterns in earlier lessons, including SSE and WebSockets?
2. Give two reasons a payment-success signal must not be delivered only to the browser.
3. What three problems does polling a payment provider cause? Why does rate limiting make the delay worse?
4. Define provider, consumer, endpoint, event, delivery and subscription.
5. What four steps did the demo's GitHub webhook handler perform?
6. Name the GitHub headers that carry the event type, delivery ID and signature.
7. How does a provider decide whether a delivery succeeded? Give two example deadlines.
8. Why should `/hooks/github` and `/hooks/stripe` be separate endpoints?
9. What is a webhook handshake? Give one example, and explain the attack it prevents.
10. Why can't a provider reach `localhost:8080` on your laptop, and what tool fixes this during development?
11. Why doesn't HTTPS stop someone from faking a webhook?
12. List the five ways of authenticating webhooks, and say what's wrong with putting a token in the URL.
13. Explain step by step how an HMAC-SHA256 signature is created and checked.
14. What does GitHub sign? What does Stripe sign? What does Standard Webhooks sign?
15. Why does parsing JSON with `express.json()` and re-encoding it break signature checks? What is the correct order?
16. In the failure demo, which status code did the receiver return for a bad signature?
17. What is a replay attack, and how does a signed timestamp limit it?
18. Why is `==` dangerous for comparing signatures? Name the safe function in Go, Node.js and Python.
19. What is SSRF in the context of a webhook provider? Why isn't checking the URL at registration enough?
20. List three defences against SSRF for a webhook sender.
21. Explain why webhook delivery is at-least-once rather than exactly-once.
22. Why must the delivery-ID insert happen in the same transaction as the work? Describe both failure orders.
23. Describe the created/deleted ordering problem. Why doesn't sorting by timestamp fix it?
24. Give three ways to cope with out-of-order events.
25. How do Stripe's and GitHub's retry behaviours differ? What is Svix?
26. What does a "thin receiver" do, and why does it matter during bursts?
27. List the three problems with calling `http.Post` directly inside the move handler.
28. What is the transactional outbox, and how is it like a write-ahead log?
29. What does the dispatcher store for each delivery attempt?
30. Explain exponential backoff and jitter. Why add jitter?
31. Why use one queue per customer endpoint, and why run the SSRF check on every send?
32. Why is syncing Clerk data directly from webhook payloads fragile?
33. Describe the "webhook as a nudge, event log as the truth" sync strategy.

---

## Source

- [29. Webhooks: how the server calls you](https://www.youtube.com/watch?v=eWM0CVReP04&list=PLui3EUkuMTPgZcV0QhQrOcwMPcBCcd_Q1)
- **How this note was written:** from the video's auto-generated transcript, following its teaching order. The transcript ends normally.
- **Names and terms corrected:**
  - "X GitHub event / delivery" → `X-GitHub-Event` / `X-GitHub-Delivery`
  - "a space after every column" → after every **colon**
  - "field" Retry-After → the `Retry-After` **header**
  - "event ID" for Stripe → the event's `id` field
- **Clarifications and corrections:**
  - In mTLS it is the provider that presents a client certificate, and your server verifies it.
  - Section 20 is filled out:
    - the metadata-service address `169.254.169.254` is a typical example (the transcript only says "this IP address")
    - the "public at registration, private later" trick is usually called DNS rebinding
  - Constant-time functions take the same time no matter *where* the inputs differ. They may still reveal the inputs' *length*, which is fine for fixed-length HMACs.
  - A sentence about the provider rate-limiting merchants is garbled in the transcript. Its meaning (aggressive rate limiting) is clear from context.
  - In the event-log example the transcript switches from Clerk to "Stripe" partway through. I kept the example consistent as Clerk.
  - The lesson refers to a write-ahead log "from the databases video". [Note 12](../12%20Databases%20with%20Postgres/12%20Databases%20with%20Postgres.md) doesn't cover write-ahead logs, so I explained the idea inline in section 27.
  - In section 22, I combined the thin receiver (store the delivery) and the worker (do the work idempotently). The lesson presents them separately. In practice the unique delivery ID is enforced where the deliveries are stored, and the worker applies the side effects in a transaction.
- **Unverified:**
  - the share of providers using HMAC ("65–80%")
  - each provider's exact deadlines and retry schedules (as stated in the lesson; providers change these)
  - whether Clerk offers an ordered events API in exactly the form described (Stripe does, with `GET /v1/events`)
  - the 2017 ordering write-up's author, whom I didn't name
- **Illustrative vs observed:**
  - These are my illustrative examples:
    - the fake JSON body, the SQL and Go snippets, the signature pseudocode and the flow diagrams
    - the URLs `api.example.com` and `admin.internal`
    - the "+20%" jitter cap
  - These are described as shown in the lesson:
    - the GitHub receiver demo (port 8081, ping, `202`, Recent Deliveries)
    - the failure-mode demo (`202` → `401` → failure after parse-and-re-encode)
    - Stripe's Go SDK code
    - the outbox/dispatcher demo (`500` → growing delays → `200` → delivered; loopback and private addresses refused)
- **Creator's opinions:** the Clerk syncing story and its latency numbers are from the creator's own experience. The "10 seconds is standard" timeout is their stated choice.

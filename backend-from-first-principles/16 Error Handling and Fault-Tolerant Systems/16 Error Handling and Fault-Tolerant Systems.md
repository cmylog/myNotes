---
tags:
  - backend
  - error-handling
  - reliability
created: 2026-11-03
status: complete
---

# 16 Error Handling and Fault-Tolerant Systems

Part of [Backend from First Principles](../README.md) · Previous: [15 Full-Text Search with Elasticsearch](../15%20Full-Text%20Search%20with%20Elasticsearch/15%20Full-Text%20Search%20with%20Elasticsearch.md) · Next: [17 Configuration Management](../17%20Configuration%20Management/17%20Configuration%20Management.md)

This lesson is about a **mindset**, not a tool or framework. Errors are a normal part of running a backend: database queries fail, external APIs time out, users send bad data, and business logic hits edge cases nobody imagined. The question isn't **whether** errors happen, but **how you detect, contain and handle them** when they do.

A **fault-tolerant** system keeps working (perhaps in a reduced way) even when some of its parts fail.

## Contents

1. [Types of errors](#1-types-of-errors)
2. [Prevention: catch errors before they spread](#2-prevention-catch-errors-before-they-spread)
3. [Monitoring and observability](#3-monitoring-and-observability)
4. [Responding to errors](#4-responding-to-errors)
5. [Global error handling: the final safety net](#5-global-error-handling-the-final-safety-net)
6. [Security in error handling](#6-security-in-error-handling)

---

## 1. Types of errors

### 1.1 Logic errors

**Logic errors** are, in the creator's experience, the **most dangerous** kind. The code runs without crashing, but **does the wrong thing**.

**Example:** an e-commerce store accidentally applies a discount **twice**, giving customers **negative shipping costs**. Nothing crashes, but the business **loses money on every order**. Unless you're monitoring for it or users report it, this can go unnoticed for **weeks or months**.

Common causes:

| Cause | Example |
| --- | --- |
| **Misunderstood requirements** | A point from a meeting with a client or product manager was noted down wrongly, implemented, and shipped without enough testing. |
| **Incorrectly implemented algorithms** | A complex discount system based on users' behaviour and purchase history has one small miscalculation. |
| **Unconsidered edge cases** | A user does something nobody expected in a payment or discount flow. |

In payments, money or security, logic errors can **corrupt data** and produce **wrong business results** for a long time without being detected.

### 1.2 Database errors

Most backends depend heavily on their database, so database errors can **bring the whole system down**.

| Kind | What happens |
| --- | --- |
| **Connection errors** | The app can't talk to the database: the network is down, the database server is overloaded, or the **connection pool** is exhausted. The backend returns 500s and the frontend shows empty screens. |
| **Constraint violations** | An operation breaks a database rule (see [lesson 12](../12%20Databases%20with%20Postgres/12%20Databases%20with%20Postgres.md#10-designing-the-schema-of-a-project-management-app)). |
| **Query errors** | Malformed SQL, such as a typo in a table name (`SELECT * FROM custmers` → "table does not exist"), or a query so complex it **times out**. |
| **Deadlocks** | Two or more operations are **each waiting for the other** to release something, forming a circle where none can continue. |

**Connection pool:** a set of database connections the backend keeps **open** and reuses, so it doesn't pay the cost of setting up a new TCP connection (handshake and so on) for every request. If all of them are in use, new requests must wait or fail.

**Constraint violation examples:**

- **Unique constraint:** creating a user with an email that already exists.
- **Foreign key:** an `orders` table has a non-nullable `customer_id` that references `customers`. Inserting an order with a `customer_id` that doesn't exist fails.

If you don't handle these properly, the raw database error **bubbles up** and the frontend receives a **500 Internal Server Error** instead of a useful message.

- Many constraint violations come from a **weak validation layer**: strengthen validation on both frontend and backend (see [lesson 09](../09%20Validations%20and%20Transformations/09%20Validations%20and%20Transformations.md)).
- Some **can't be avoided** by validation. Only the database knows whether an email is already taken. For those, focus on **formatting a user-friendly error**, e.g. "This email already exists, try a different one."

### 1.3 External service errors

Modern SaaS apps depend on many outside services: **payment processors**, **email providers**, **object storage** like S3, **Redis**, and **authentication providers** like **Auth0** or **Clerk**. Each one is a **point of failure you don't control**. You can't avoid them (rebuilding them yourself isn't practical), so you must **expect them to fail** and plan for it.

| Problem | Details |
| --- | --- |
| **Network issues** | You reach these services over the internet (HTTP, TCP, WebSockets…), and the internet isn't perfect: **connection timeouts**, **DNS failures**, **network partitions** (parts of a network temporarily unable to reach each other). |
| **Authentication errors** | The service rejects your requests because of bad credentials, **expired tokens** or **insufficient permissions**. Using an external auth provider doesn't make you secure by itself: your own backend can still leak sensitive user information, e.g. in logs. |
| **Rate limiting** | Services like OpenAI or Resend cap how many requests you can send in a time window, to stop abuse. A traffic spike, or a logic bug that calls their API far too often, gets you blocked with **`429 Too Many Requests`**. |
| **Service outages** | From unexpected incidents or planned maintenance. When a major cloud provider (GCP, an AWS service…) goes down, many of its customers go down with it. |

**Handling rate limits: exponential backoff.** When you start getting 429s, wait (say 1 minute) and try again; if it still fails, **double** the wait (2, then 4 minutes…), and keep going until requests succeed (see [lesson 14](../14%20Task%20Queues%20and%20Background%20Jobs/14%20Task%20Queues%20and%20Background%20Jobs.md#2-example-sending-a-verification-email)).

**Handling outages: fallbacks.** Handle failures **gracefully** without breaking key features like payments or order processing. Example: if Redis goes down, fall back to an **in-memory cache** or a **second Redis node**.

### 1.4 Input validation errors

These come from users (consumers of your API) sending data that doesn't meet your rules. The **validation layer** at the entry point is your **first line of defence** against bad or malicious input.

| Kind | Checks |
| --- | --- |
| **Format** | Is this a valid email, phone number or date? For custom data, be clear about the exact format you expect, and accept only that. |
| **Range** | Is a number too large or too small? Is a string too long or short? Does an array have at least 3 items, or more than 100? |
| **Required fields** | Is every mandatory field present? |

Usually returned as **`400 Bad Request`**. These are the **easiest** errors to anticipate and handle, because you know your data requirements in advance. So make your validation layer **robust**, whatever you're building.

### 1.5 Configuration errors

Configuration errors can stop your app from starting, or make production **behave unexpectedly**. They typically appear when moving between **development**, **staging** and **production**.

**Example:** during development you add `OPENAI_API_KEY` to your `.env` file. The pull request is merged and deployed, but you **forgot** to add the variable to production's configuration (e.g. a parameter store). Two outcomes are possible:

| Setup | What happens | Verdict |
| --- | --- | --- |
| The app **validates all required configuration at startup** | The new deployment **fails to start**. With **blue-green deployment** (the old version keeps running until the new one starts successfully), users are unaffected. | **Best case.** |
| No startup check | The app starts. Later, when a user hits an endpoint that calls OpenAI, the code looks for the key, can't find it, and the user gets a **500**. It **fails at runtime**. | **Worst case.** |

**Rule:** validate every **required** (non-optional) configuration value, whether it comes from environment variables or a remote store, **before the server starts**. If anything is missing or invalid, stop with a clear message. (Configuration is covered in [lesson 17](../17%20Configuration%20Management/17%20Configuration%20Management.md).)

---

## 2. Prevention: catch errors before they spread

The key idea of this lesson:

> **The best error handling starts before errors happen.**

Finding errors **the moment they appear**, before they cause real damage, is the best strategy for any system: frontend, backend or infrastructure.

### Health checks

A **health check** continuously verifies that a system is working.

- **Basic HTTP health check:** expose an endpoint such as `/health` or `/status`. What matters is the **status code**: `200` means the server is running; a 4xx or 5xx means something is wrong. An external monitoring tool keeps calling it.
- But "it's running" isn't enough. You must also check that services are **actually doing their job**:

| Check | What it verifies |
| --- | --- |
| **Database** | Can we **connect**? Is **query performance** normal (a query that took 500 ms now takes 4–5 seconds is a warning)? Is **data integrity** intact? Run a **representative query** and track its timing over time. |
| **Payment processor** | Run periodic **test transactions**. If one succeeded 5 minutes ago, real ones should work too. |
| **Email service** | Send **test messages** to internal addresses to confirm delivery. |
| **Authentication service** | Generate **test tokens** and validate them against the provider's validation endpoint. |
| **Core functionality** | Configuration loaded correctly (stop with a meaningful message if not), essential **caches** populated, internal data structures **consistent**. |

Together these are called **proactive error detection**: being prepared for the worst cases ahead of time, with ways to prevent them and to fix them when they do happen.

---

## 3. Monitoring and observability

**Monitoring and observability** get a full lesson later ([lesson 18](../18%20Logging%2C%20Monitoring%20and%20Observability/18%20Logging%2C%20Monitoring%20and%20Observability.md)). In short, monitoring should **detect errors quickly** while they happen, and give **enough context** to debug them.

Key points:

- **Don't track only error rates.** Also track **performance metrics**. Degrading performance is often an **early warning** that something is about to fail, so watching it can help you avoid failures.
- **Cover every source of errors:** HTTP errors, database errors, external service failures, business logic errors.
- **Performance metrics:** response times, resource usage, throughput (requests handled per unit of time).
- **Business metrics:** e.g. a sudden **drop in successful transactions** on an e-commerce backend can reveal a technical problem **even when error rates look normal**. Also track things like successful logins.
- **Logging:** use **structured logs**, such as **JSON logs**, which are easy to parse and to enrich with metadata. Log aggregation tools like **Grafana Loki** can collect them, let you search them, store them, and show error rates on visual dashboards.

---

## 4. Responding to errors

These are philosophies that have served the creator well.

### 4.1 Immediate error response

How you react the moment an error happens decides whether it stays **minor** or becomes a **major failure**. It depends on the error type and context.

| Error type | Strategy | Example |
| --- | --- | --- |
| **Recoverable** | **Retries** with **exponential backoff** | An email provider like Resend fails; sending can wait. Also network errors, temporarily unavailable resources, or an exhausted database connection pool. |
| **Non-recoverable** | **Containment** and **graceful degradation** | Switch to **cached data**, **disable non-essential features**, offer **alternative functionality** or a fallback, and limit how far the damage spreads. |

**Graceful degradation** means the system keeps offering a **reduced but working** service rather than failing completely.

**Caution:** retry logic must **not overwhelm a system that's already struggling**. Aggressive retries can add more stress to an overloaded service.

### 4.2 Error recovery strategies

The right approach depends on the error and on how **critical** the affected functionality is.

**Automatic recovery** handles many errors without humans:

- automatically **restarting** a service that has stopped responding (this works most of the time),
- **cleaning up** corrupted caches,
- **switching to backup systems**.

Design these carefully, as they can sometimes **make things worse**. Use trial and error: deliberately push systems toward their error thresholds ahead of time and see what works for each service.

**Manual recovery** is needed when a situation calls for **human judgement**. For these:

- **Document** the process, so every team member and new hire knows what to do in an incident.
- **Test** it, so you know it works and can be done **quickly** under stress.

**Data recovery:** above all, **don't corrupt your data**. Code and services can be redeployed, but **data** (users, transactions, orders) is the one truly valuable thing you hold. Data integrity should be a top priority:

- take **backups** at key moments, and be able to **restore** from them,
- **replay transaction logs**,
- use specialised **recovery tools**.

### 4.3 Propagation control

Not every error should be handled the moment it occurs. Sometimes it should **propagate** (be passed upward) to a higher level that has **more context**. A **stack trace** is the record of the chain of function calls that led to an error.

- In languages with **exceptions** (JavaScript, Python…), you use `try`/`catch`. Catch **low-level** exceptions, **wrap** them with extra context, and **re-throw** them upward.
- At the higher level, with more business context, you can **log** the right details, send a **meaningful error** to the frontend, or trigger a **recovery strategy**.
- Keep this bubbling **under your control**. Otherwise errors can spread to other services or crash your main process.

### 4.4 Error boundaries

An **error boundary** is a point where an error is **stopped** from spreading further. Between services, boundaries stop a failure in one service from breaking others:

- run services in **separate processes**,
- use **timeouts** to protect service-to-service calls,
- use **message queues** such as **RabbitMQ** for **asynchronous** communication, so a bug in one service doesn't take down another.

---

## 5. Global error handling: the final safety net

**Global error handling** is the creator's favourite mechanism. It takes effort when you first set up a backend, but after that you only make small tweaks, and it pays off immediately.

### The usual backend layers

(From [lesson 10](../10%20Controllers%2C%20Services%2C%20Repositories%2C%20Middlewares%20and%20Request%20Context/10%20Controllers%2C%20Services%2C%20Repositories%2C%20Middlewares%20and%20Request%20Context.md).)

```
Request ─► Router ─► Handler ─► Service ─► Repository ─► Database
                      │           │            │
              validation errors  business    database errors
                                 errors
          ◄────────── errors bubble up ──────────
Global error-handling middleware ─► one well-formed HTTP error response
```

- **Router:** decides which handler takes the request.
- **Handler:** extracts data from the request, **deserializes**, **validates**, binds it, then calls a service.
- **Service:** **orchestrates** one or more repository methods. Example: "get a user and their posts" calls `getUserById` and then `getPostsByUser`.
- **Repository:** the "leaf" functions, each doing **one** database operation.

### How it works

1. Wherever an error happens, **don't** turn it into an HTTP response on the spot. **Bubble it up**:
   - In exception-based languages (JavaScript, Python), **throw** it.
   - In Go, **return** the error from repository → service → handler.
2. Use **custom error types**, which every language supports, so each layer can describe what went wrong: validation errors from handlers, internal/business errors from services, database errors from repositories.
3. A **global error-handling middleware** catches everything. As a middleware it sees every incoming request and outgoing response.
4. It inspects the error type and returns the appropriate **HTTP error response**, typically with a status code, a message, and, for form errors, an array of field-level errors.

### Example: a book-management platform

Think of something like Goodreads, simplified.

| Situation | Where it fails | The handler's response (as described in the lesson) |
| --- | --- | --- |
| `POST /books` with a name of 700 characters, but the limit is 500 | **Handler** (validation) | **400 Bad Request** with the field errors, so the user can fix them |
| `POST /books` with a name that already exists | **Repository**: database **unique constraint violation** | **400** with the message "Book already exists" |
| `GET /books/123`, but no book 123 exists (a broken or malicious link) | **Repository**: the driver reports **"no rows"** for the `SELECT` | **404 Not Found**: "Book with ID 123 does not exist" |
| `POST /books` with an `authorId` that doesn't exist | **Repository**: **foreign key violation** | **404**: the author doesn't exist |
| Anything not recognised | Anywhere | **500**, with a **generic** message (section 6) |

(Many relational database drivers return a specific "no rows" error when a `SELECT` matches nothing; the middleware can translate that into a 404.)

### Why it's worth it

1. **More robust.** Without a central handler, every repository method must remember to turn, say, a unique violation into a friendly 400. Forget once, and the error falls through to the default: a **500 "something went wrong"** instead of "book already exists". With one final gateway, no case is accidentally missed.
2. **Less duplication.** Otherwise every place that runs SQL would need the same checks ("is this a unique violation? a foreign key violation? no rows?"). That repetition bloats code and invites bugs.

---

## 6. Security in error handling

### 6.1 Don't leak internal details

Be very careful about **what error details leave your backend**. Leaking information can compromise your **platform** or your **users**, and harming users is arguably worse, because it damages trust in your business.

**Danger:** a database error message often contains **table names, index names or constraint names**. If the global handler just copies the raw message into the response, attackers learn your schema and can craft **more advanced attacks** (e.g. targeted SQL injection; see [lesson 20](../20%20Backend%20Security/20%20Backend%20Security.md)).

So:

- **Control every message** you send. Understand what kind of error it is and write a message **meant for users**.
- In the **default** case (500), you've already ruled out validation errors, constraint errors, business errors and so on. You don't know what happened, and the raw message probably contains internals. Respond with something generic like **"Something went wrong"** or **"Internal server error"**.

### 6.2 Don't reveal whether an account exists

Authentication is one of the **most targeted** parts of any app. Consider a login endpoint that checks the email, then the password:

| Naive messages ✗ | Safe message ✓ |
| --- | --- |
| "No user with this email exists" / "Your password is incorrect" | **"Invalid email or password"** in both cases |

**The attack the naive version enables:**

1. The attacker tries many emails with any password. Most return "no user with this email".
2. When one returns "password is incorrect", they now **know that account exists**.
3. They then try common passwords against that email until one works.

Just from overly detailed error messages, an attacker can break into real users' accounts. (See also [lesson 08](../08%20Authentication%20and%20Authorization/08%20Authentication%20and%20Authorization.md#7-security-details-error-messages-and-timing-attacks).)

For guidance on authentication and many other workflows, see the **OWASP Cheat Sheet Series**, which lists what to do and not do, and why.

### 6.3 Keep sensitive data out of logs

Don't log **emails, passwords, API keys, credit card numbers** or similar data.

- Logs feel private, limited to your own servers, but companies with real traffic produce **hundreds of GB of logs a day** and send them to multiple **external services** for storage, analysis and observability.
- In many major data breaches, it's the **logs** that leak. If they contain sensitive data, it ends up with attackers.
- When an error happens (e.g. an authentication error), log the **user's ID** instead of their email, plus a **correlation ID** (an identifier attached to one request as it passes through your system), so you still have enough context to debug.

---

## Key takeaways

- Errors **will** happen. A fault-tolerant **mindset** prepares for them.
- Types: **logic** (most dangerous, silent), **database** (connection, constraint, query, deadlock), **external service** (network, auth, rate limit, outage), **input validation** (easiest to handle), **configuration**.
- **Validate required config at startup** so a bad deploy fails safely instead of failing users at runtime.
- **The best error handling starts before errors happen:** health checks that verify real work, not just "is it up".
- Monitor **performance** and **business metrics**, not just error rates. Use **structured logs**.
- **Recoverable** errors → retries with backoff (without overloading stressed systems). **Non-recoverable** → containment and **graceful degradation**.
- Protect **data** above all. Document and test manual recovery.
- **Bubble errors up** with context to a **global error-handling middleware** that maps each error type to the right HTTP response. This makes handling more robust and removes duplication.
- **Never leak internals** in error messages, use **generic login errors**, and **keep sensitive data out of logs**.

## Review questions

1. Why are logic errors considered the most dangerous? Give an example and three common causes.
2. What is a connection pool, and what happens when it runs out?
3. Give an example of a unique constraint violation and a foreign key violation. Which can validation prevent, and which can't it prevent?
4. What is a deadlock?
5. List four ways an external service can fail. How do you handle a 429 response?
6. Name three kinds of input validation and the status code usually returned.
7. Describe the two outcomes of a missing environment variable in production. Why is crashing at startup the better one?
8. What does "the best error handling starts before errors happen" mean in practice?
9. Why isn't a basic `/health` endpoint enough? Give health checks for a database, a payment processor and an email service.
10. Why should you monitor performance and business metrics as well as error rates?
11. How should you respond to recoverable vs non-recoverable errors? What is graceful degradation?
12. What's the risk of aggressive retries?
13. When should recovery be manual, and what should you prepare in advance?
14. What are error propagation and error boundaries? Name three ways to create boundaries between services.
15. Walk through how a global error-handling middleware handles: a too-long book name, a duplicate book name, a missing book ID, and an unknown error.
16. Give two advantages of global error handling.
17. Why should the default 500 response have a generic message?
18. Why should a login endpoint say "Invalid email or password" instead of more specific messages? Describe the attack.
19. Why is logging user emails or credit card numbers dangerous, and what should you log instead?

---

## Source

- [16. Error Handling and Building Fault Tolerant Systems](https://www.youtube.com/watch?v=8NaM_9aKS24&list=PLui3EUkuMTPgZcV0QhQrOcwMPcBCcd_Q1). Written from the video's auto-generated transcript, following its teaching order. The lesson has no code; the diagram and the misspelled table name in the query-error example are my illustrations.
- **Corrected names:** Auth0, Clerk, Resend, OpenAI, RabbitMQ, Grafana Loki (transcribed as "Grafana or Loki"), OWASP Cheat Sheet Series, blue-green deployment.
- **The creator's choices, where other conventions exist:**
  - The lesson returns **400** for a duplicate book name and **404** for a non-existent `authorId`. Many APIs use **409 Conflict** for duplicates, and **400** or **422 Unprocessable Content** for an invalid reference in a request body.
  - "Logic errors are the most dangerous" and "global error handling is my favourite" are the creator's experience-based opinions.
- **Illustrative examples, not real incidents:** the double-discount example, the 500-character book-name limit, and the 500 ms → 4–5 s query slowdown.

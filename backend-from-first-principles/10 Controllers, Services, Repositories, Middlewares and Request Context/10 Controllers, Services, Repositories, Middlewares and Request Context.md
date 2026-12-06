---
tags:
  - backend
  - architecture
  - middleware
created: 2026-11-03
status: complete
---

# 10 Controllers, Services, Repositories, Middlewares and Request Context

Part of [Backend from First Principles](../README.md) · Previous: [09 Validations and Transformations](../09%20Validations%20and%20Transformations/09%20Validations%20and%20Transformations.md) · Next: [11 REST API Design](../11%20REST%20API%20Design/11%20REST%20API%20Design.md)

This lesson covers three closely related topics together, because each one only makes sense alongside the others:

1. **Handlers/controllers, services, and repositories**: how the code that handles a request is split into layers.
2. **Middlewares**: reusable functions that run "in the middle" of a request's journey.
3. **Request context**: shared storage that lives only for one request.

## Contents

1. [The request life cycle inside the server](#1-the-request-life-cycle-inside-the-server)
2. [Handlers / controllers](#2-handlers--controllers)
3. [Services](#3-services)
4. [Repositories](#4-repositories)
5. [Back in the controller: sending the response](#5-back-in-the-controller-sending-the-response)
6. [Middlewares](#6-middlewares)
7. [Common middlewares](#7-common-middlewares)
8. [Middleware order](#8-middleware-order)
9. [Request context](#9-request-context)

---

## 1. The request life cycle inside the server

Earlier lessons followed the request **outside** the server: from the client, over the network, to the server and back ([lesson 03](../03%20What%20Is%20a%20Backend/03%20What%20Is%20a%20Backend.md), [lesson 05](../05%20HTTP%20for%20Backend%20Engineers/05%20HTTP%20for%20Backend%20Engineers.md)). This lesson follows it **inside** the server.

Everything that happens from the moment a request arrives until the response is sent is called the **request life cycle**.

```
Client ──HTTP request──► OS forwards it to the port the server listens on (e.g. 3000)
                              │
                              ▼
                        Entry point of the server
                              │
                              ▼
                        Routing  (e.g. GET /users, GET /users/123 …)
                              │
                              ▼
                        Handler / Controller
                              │
                              ▼
                        Service
                              │
                              ▼
                        Repository ──► Database
                              │
                              ▼ (results flow back up)
Client ◄──HTTP response── Handler / Controller
```

1. **Entry point:** the operating system forwards the HTTP request to the **port** your server is **listening** on (3000, 4000…).
2. **Routing:** the routing logic ([lesson 06](../06%20Routing/06%20Routing.md)) maps the request to a **handler**, the function defined to handle that API.
3. The handler, service, and repository layers then process it.

### Why three layers instead of one big handler?

You **could** put everything in one handler; nothing forces you to split it up. Splitting is a **design pattern** that makes the codebase:

- more **scalable** (easier to grow),
- more **maintainable**,
- easier to **add features** to,
- easier to **debug**.

| Layer | One-line job |
| --- | --- |
| **Handler / controller** | Deals with **HTTP**: input data formats in, output data formats out |
| **Service** | Does the **actual processing**: the business logic |
| **Repository** | Does the **database** calls |

---

## 2. Handlers / controllers

### The request and response objects

In almost every server framework (Go, Node.js, Python…), each handler automatically receives two objects from the language runtime or framework. You don't create them yourself:

| Object | Used to |
| --- | --- |
| **Request** | Read values from the HTTP request: body, query params, headers… |
| **Response** | Send the response: set the status code, headers, body… |

```js
// Illustrative (Express-style)
function getBooks(req, res) {
  // read from req, send with res
}
```

By the time the handler runs, we already know **which API** is being called (routing chose this handler). Now we need the request's **data**.

### Step 1: Extract and bind the data

The handler's first job is to **take the data out of the request object**, depending on the request type:

| Method | Where the data usually is |
| --- | --- |
| `GET` | **Query parameters** |
| `POST`, `PUT`, `PATCH` | **Request body** |
| `DELETE` | Request body (or path parameters) |

The body arrived as **JSON**, a serialized format ([lesson 07](../07%20Serialization%20and%20Deserialization/07%20Serialization%20and%20Deserialization.md)). So the handler must **deserialize** it into the language's **native format**:

| Language | Native format |
| --- | --- |
| Go | a **struct** |
| Python | a **dictionary** or a **class** |
| Rust | a **struct** |
| JavaScript | an object |

Many frameworks call this step **binding**: "binding the request body to a native type".

- **Node.js note:** you often don't do this in the handler. A middleware placed earlier, such as `express.json()` / `body-parser`, already turns JSON into JavaScript objects for every request. In Go or Python you usually do it explicitly in the handler.
- **Other languages:** JavaScript has first-class support for JSON (JSON was inspired by JavaScript objects). Other languages need more manual work.

**If binding fails** (e.g. malformed JSON) → respond **`400 Bad Request`** and **stop** the request there.

### Step 2: Validate and transform

Covered in detail in [lesson 09](../09%20Validations%20and%20Transformations/09%20Validations%20and%20Transformations.md). Once the data is in a native format, the handler:

- **validates** it: all required fields present, correct formats and types, nothing malicious or missing. Validate **everything** from the client (path params, body, query params…) and be as specific as possible.
- **transforms** it (optional) to make it convenient for the layers below.

#### Example: setting defaults

`GET /books?sort=name` or `GET /books?sort=date` sorts books by name or by creation date.

- **Good practice (the creator's advice):** make **query parameters optional** wherever possible. (More on API design in [lesson 11](../11%20REST%20API%20Design/11%20REST%20API%20Design.md).)
- If the client sends just `GET /books` (no `sort`), validation passes because `sort` is optional.
- The **transformation** step then **sets a default**, e.g. `sort = "date"`.

**Why bother?** Otherwise the service layer would need its own `if sort is missing … else …` branch. Setting defaults up front makes the code more **readable** and gives it **one predictable path**.

### Step 3: Call the service

The controller now has clean, validated, transformed data. It calls the **service** method, passing that data plus anything else the service needs, e.g. **authentication information** like the user ID and permissions.

---

## 3. Services

### What a service is

The service layer is where the **actual processing** happens. Ideally it has **nothing to do with HTTP**.

> **Test:** if you look at a service method, you **shouldn't be able to tell** it's used by an API. It's just a function: data in → processing → data out.

A service should **not** worry about:

- status codes,
- the format of incoming request data,
- validation.

Those are the controller's job. That's where the **line of responsibility** is drawn.

### What a service does

- Calls **repository** methods when it needs the database (reading or saving data).
- **Orchestrates**: calls **several** repository methods, **merges** their results, picks the needed fields.
- Calls **external APIs**, sends **emails** and **notifications**, etc.

Not every service touches the database:

```js
// Illustrative: a service that only sends an email
async function sendWelcomeEmail(email) {
  await emailClient.send(email, "Welcome!")
  return { success: true }
}
```

---

## 4. Repositories

The repository (or **database layer**, depending on your team's terms) has **one responsibility**:

> Take the data it's given (data to insert, or filter/sort options) → **build the database query** → run it → **return the result**.

In the books example, the `sort` value travels: **handler → service → repository**, and the repository uses it to build the query.

### One method, one kind of data

Each repository method should do **one thing** and return **one kind of data**.

```js
// ❌ Avoid: one method that changes behavior based on an optional parameter
getBooks(id?)            // returns ONE book if id is given, ALL books otherwise

// ✅ Prefer: separate, single-purpose methods
getAllBooks(sort)        // always returns a list
getBookById(id)          // always returns one book
```

Combining results from several repository methods is the **service's** job.

| | Service | Repository |
| --- | --- | --- |
| Scope | Can do **many** things | Does **one** thing |
| Calls | Several repository methods, external APIs, email… | The database only |
| Example | "Fetch the user and their books, merge them, send a notification" | "Fetch all books sorted by date" |

---

## 5. Back in the controller: sending the response

The repository returns data to the service, which returns it to the controller. Summary of what the controller did:

1. **Bound** the request data (deserialized it into native types).
2. **Validated and transformed** it.
3. **Called the service**, which did the real processing.
4. **Sends the response** to the client.

The controller truly **controls the flow of data**: from client to server and back. Based on whether the service succeeded, it chooses the right **status code** and message:

| Outcome | Status codes |
| --- | --- |
| Success | `200 OK`, `201 Created`, `204 No Content` (e.g. for `DELETE`, by REST convention, with an empty body) |
| Client's fault | `400`-range |
| Server's fault | `500`-range |

In the books example: the controller responds **`200`** with an **array of books**.

---

## 6. Middlewares

### Where they fit

Between the entry point and the final response, there are **boundaries** between steps. **Middlewares** are functions that run at those boundaries:

```
Request
  │
  ▼
[ middleware ] → [ middleware ] → Routing → [ middleware ] → Handler → Service → Repository
                                                                │
                                                                ▼
Response ◄──────────────────────────────────── [ middleware (e.g. error handler) ]
```

They're called **middle**wares because they execute **in the middle**: between routing, handlers, and sending the response.

- Middlewares are **optional**: use them as your requirements need.
- There can be any number of them, before or after routing, before or after the handler.

### What a middleware receives

Like a handler, a middleware gets the **request** and **response** objects, **plus** a third thing:

| Parameter | Purpose |
| --- | --- |
| `req` | Read (or modify) request values |
| `res` | Modify the response, or **send a response directly** |
| `next` | A **function** that passes execution to the **next step** |

```js
// Illustrative (Express-style)
function logger(req, res, next) {
  console.log(req.method, req.path)
  next()                     // hand over to the next middleware / router / handler
}
```

**`next()`** doesn't always lead to "the next middleware". The next step might be the **router** or a **handler**. It passes execution to **whatever the next processing step is**.

### Two key capabilities

1. A middleware can **read and modify** the request.
2. A middleware can **send a response itself and stop**. The request then never reaches routing or the handler, which saves server resources.

### Why use middlewares?

For the same reason we use **functions**: to **avoid repeating code**.

- A large backend gets thousands or millions of requests and may have **hundreds or thousands of endpoints**, each with its own handler.
- Many operations must happen for **every** request: security checks, logging, authentication, parsing data, compression…
- Without middleware you'd repeat that logic in every handler. Even calling a shared helper from every handler is still **duplication**.
- Middlewares take over these **common operations** in one place, and can **reject requests early**, before they reach the handlers.

A function is a good fit for a middleware when:

1. it must run for **many or all requests**, **and**
2. it needs the **request and/or response objects**.

---

## 7. Common middlewares

### 7.1 Security middlewares

#### CORS

Recap from [lesson 05](../05%20HTTP%20for%20Backend%20Engineers/05%20HTTP%20for%20Backend%20Engineers.md#7-cors-and-the-options-method): browsers stop a web app from using responses from a **different origin** unless that server sends the right headers. If your frontend is on `example.com`, it can only use resources from other origins that allow it.

The CORS middleware:

1. Reads the request's **origin** (provided by the runtime).
2. If it's an **allowed origin**, e.g. your own frontend's domain → **adds** the `Access-Control-Allow-*` **response headers**.
3. Otherwise → adds **no** headers, so the **browser blocks** the response.
4. Calls `next()`.

Why a middleware? It runs for **every API call** and needs **both** the request (to read the origin) and the response (to set headers). That's exactly the middleware profile.

#### Security headers

Adds headers like **Content-Security-Policy** to every response, then calls `next()`.

#### Authentication

```
Read token (JWT, session ID…) from the request (header, cookie…)
        │
   Valid?  ── no ──► respond 401 Unauthorized immediately, STOP
        │ yes
Extract user ID, role, permissions → store them in the REQUEST CONTEXT
        │
      next()
```

See [lesson 08](../08%20Authentication%20and%20Authorization/08%20Authentication%20and%20Authorization.md). Doing this in a middleware means every protected route gets the same check without duplicating code.

#### Rate limiting

Stops one client from sending **too many requests** in a short time.

- You choose the **thresholds**: e.g. no more than **30 requests in 2 seconds** from one **IP address** (or 500, or whatever fits).
- Over the limit → respond **`429 Too Many Requests`**.
- Under the limit → `next()`.

### 7.2 Logging and monitoring

For every request, log details such as the **path** (`/users`), **method** (`GET`), **query parameters**, and **body**, to the terminal or a log file. This helps with **debugging**, **reporting**, and **auditing**.

### 7.3 Global error handling

The creator considers this essential in **every** backend.

- An error can happen **anywhere**: in a handler, a service, or any middleware.
- The global error handler **catches** it, wherever it came from.
- It decides whether it's a **client error** (→ `400`-range) or a **server error** (→ `500`-range). You can add fields to your own error types to mark which is which.
- It sends a **consistently structured** error response, usually with:
  - a **message**,
  - a **code** or ID (so the frontend can show a friendly message),
  - the **status**.

```json
{ "code": "BOOK_NOT_FOUND", "message": "Book not found", "status": 404 }
```

(Illustrative format.)

**It must be the last middleware.** The request flows **one way**. If the error handler sat in the middle, an error thrown later (e.g. in a handler) would never reach it.

### 7.4 Compression

Large responses (e.g. JSON with thousands of fields) can be **compressed** (e.g. with gzip) before sending. Modern browsers **decompress** automatically. Compressed in transit, normal again on the client.

### 7.5 Data parsing (and validation)

**Serialization/deserialization** (binding) and even **validation and transformation** can also be moved into middleware, so handlers don't repeat them. Whether you do this depends on your codebase and team conventions.

---

## 8. Middleware order

**Order matters.** Each middleware calls `next()` to hand over to the following one, so the order you register them is the order the request is processed in.

A typical order:

```
1. CORS                 ← reject disallowed origins as early as possible
2. Logging
3. (Security headers, rate limiting…)
4. Authentication
5. Routing → Handler → Service → Repository
6. Global error handler ← always LAST
```

- **CORS first:** if a request comes from an origin that shouldn't access your server, find out **early** and stop.
- **Error handler last:** so it can catch errors from everything before it.

Think carefully about the order for your own application. It affects both **behavior** and **security**.

---

## 9. Request context

### What it is

A **request context** is **storage (state) scoped to a single request**. It's usually a set of **key–value pairs** attached to that request.

- Every request from every client gets **its own** context.
- It's **readable and writable** by all the middlewares and handlers that request passes through.
- It disappears when the request finishes.

Every major framework or language (Node.js, Go, Python…) provides some implementation. The details differ, but the **concept is the same**.

```
Request #1 ──► [CORS] → [Logger] → [Auth] → [Permissions] → [Handler] → [Error handler]
                  ▲         ▲         ▲            ▲              ▲              ▲
                  └─────────┴─────────┴──── context #1 (key–value store) ───────┘
```

### Why use it?

To share data across middleware and handler **boundaries** **without passing it explicitly** from function to function. That keeps the components **loosely coupled**: they don't need to know about each other directly.

### Use case 1: user info from authentication

1. The **authentication middleware** verifies the token and finds the **user ID**, **role** (user, admin, sales…), and **permissions** (read, write…).
2. It stores these in the request context.
3. Later, a handler for `POST /books` needs to save the book with its owner's `user_id`. It reads the user ID **from the context**, **not** from the request body.

**Why not take the user ID from the client?** A **malicious** client could send **someone else's** user ID and act on their behalf. The user ID must come from **verified authentication**. The same context data is used for **permission checks** (RBAC) further down.

### Use case 2: request IDs for tracing

1. An early middleware generates a unique ID (e.g. a **UUID**) and stores it in the context.
2. Every log line for this request includes that ID.
3. When calling other services (e.g. in a **microservice** architecture), the ID is passed along in a header such as `X-Request-ID`.
4. When debugging, you can **trace** one request across logs and services: where it started and everything it touched.

### Use case 3: cancellation signals and deadlines

The context can carry **cancellation / abort signals** and **deadlines** to downstream work and external services, so your server doesn't **hang forever** waiting on something.

---

## Key takeaways

- The **request life cycle** inside the server: entry point → (middlewares) → routing → (middlewares) → **handler → service → repository** → response.
- **Handler/controller** = HTTP concerns: **bind** (deserialize) input, **validate/transform**, call the service, choose the **status code**, send the response.
- **Service** = business logic, **HTTP-free**; orchestrates repositories, external APIs, emails.
- **Repository** = database only, **one method → one kind of data**.
- **Middleware** = reusable function with `req`, `res`, `next`; can modify the request or **end it early**. Used for CORS, security headers, auth, rate limiting, logging, compression, parsing, and global error handling.
- **Order matters**: CORS early, error handler **last**.
- **Request context** = per-request key–value state shared across middlewares and handlers: user info from auth, request IDs, cancellation and deadlines. Take the **user ID from the context**, never from the client.

## Review questions

1. What is the request life cycle? List its steps inside the server.
2. Why split code into handlers, services, and repositories if it isn't required?
3. Which two objects does every handler receive, and what is each used for?
4. What does "binding" mean? What status code is returned if it fails?
5. Why don't Node.js handlers usually deserialize JSON themselves?
6. Why make query parameters optional, and how does transformation help with defaults?
7. How can you tell a well-designed service method apart from a handler?
8. Why should a repository method return only one kind of data? Give a good and a bad example.
9. Which layer chooses the HTTP status code?
10. What three parameters does a middleware receive? What does `next()` do?
11. Give the two conditions that make a piece of logic a good candidate for middleware.
12. Describe what the CORS, authentication, and rate-limiting middlewares each do, including when they stop a request early.
13. Why must the global error-handling middleware be last?
14. What is a request context, and what does "request-scoped" mean?
15. Why must the handler take the user ID from the request context instead of from the request body?
16. How does a request ID stored in the context help with debugging microservices?

---

## Source

- [10. What are controllers, services, repositories, middlewares and request context?](https://www.youtube.com/watch?v=hyc-7w3pee8&list=PLui3EUkuMTPgZcV0QhQrOcwMPcBCcd_Q1). Written from the video's auto-generated transcript, following its teaching order. The lesson was presented with diagrams, not live demos.
- Code snippets (Express-style handlers and middleware, `sendWelcomeEmail`, the repository method names, the error JSON) are illustrative, not from the lesson. "Json do body parer" in the transcript is written as Express's `express.json()` / `body-parser`. The rate-limit threshold (30 requests in 2 seconds) and the `X-Request-ID` header are the lesson's examples. "Make query parameters optional" and "every backend should have a global error handler" are the creator's recommendations.

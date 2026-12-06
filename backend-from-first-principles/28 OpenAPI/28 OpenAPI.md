---
tags:
  - backend
  - openapi
  - api-design
  - documentation
created: 2026-11-03
status: complete
---

# 28 OpenAPI

Part of [Backend from First Principles](../README.md) · Previous: [27 The Twelve-Factor App](../27%20The%20Twelve-Factor%20App/27%20The%20Twelve-Factor%20App.md) · Next: [29 Webhooks](../29%20Webhooks/29%20Webhooks.md)

Inside one codebase, the compiler checks that each function call matches the function's signature. An HTTP call to another program gets no such check. **OpenAPI** is a standard way to write down an HTTP API's "signature" in a machine-readable file. That one file can then produce documentation, client code, server interfaces, mock servers and contract tests, all from a single source of truth.

## Contents

- [1. The problem: one API, three copies of the truth](#1-the-problem-one-api-three-copies-of-the-truth)
- [2. Why this only happens across the network](#2-why-this-only-happens-across-the-network)
- [3. The idea: give the remote call a signature](#3-the-idea-give-the-remote-call-a-signature)
- [4. Origins: "we code faster than we document"](#4-origins-we-code-faster-than-we-document)
- [5. What one file can do for you](#5-what-one-file-can-do-for-you)
- [6. The official definition, phrase by phrase](#6-the-official-definition-phrase-by-phrase)
- [7. Four names that get mixed up: OAS, OAD, OAI, Swagger](#7-four-names-that-get-mixed-up-oas-oad-oai-swagger)
- [8. JSON or YAML](#8-json-or-yaml)
- [9. History: from Swagger to OpenAPI 3.2](#9-history-from-swagger-to-openapi-32)
- [10. The smallest valid description](#10-the-smallest-valid-description)
- [11. The root fields](#11-the-root-fields)
- [12. Servers](#12-servers)
- [13. Paths and path items](#13-paths-and-path-items)
- [14. Operations](#14-operations)
- [15. Inputs 1: parameters](#15-inputs-1-parameters)
- [16. Inputs 2: the request body](#16-inputs-2-the-request-body)
- [17. Outputs: responses](#17-outputs-responses)
- [18. The schema object](#18-the-schema-object)
- [19. Code-first vs design-first](#19-code-first-vs-design-first)
- [20. Code-first in practice](#20-code-first-in-practice)
- [21. Design-first stage 1: lint the file](#21-design-first-stage-1-lint-the-file)
- [22. Stage 2: a mock server](#22-stage-2-a-mock-server)
- [23. Stage 3: a typed client](#23-stage-3-a-typed-client)
- [24. Stage 4: server interfaces](#24-stage-4-server-interfaces)
- [25. Stage 5: documentation UIs](#25-stage-5-documentation-uis)
- [26. Proving the server matches the file](#26-proving-the-server-matches-the-file)
- [27. The whole pipeline, and OpenAPI as an industry standard](#27-the-whole-pipeline-and-openapi-as-an-industry-standard)

---

## 1. The problem: one API, three copies of the truth

The running example is the **task board** app from [lesson 25](../25%20Real-Time%20Backends/25%20Real-Time%20Backends.md). Its route table has about six routes. One of them is `POST /api/move`:

- It takes a JSON body with three fields: `task_id`, `to` (the column to move the task to) and `actor` (who moved it).
- Depending on what happens in the service or repository layer, it answers with different [status codes](../05%20HTTP%20for%20Backend%20Engineers/05%20HTTP%20for%20Backend%20Engineers.md#8-status-codes):
  - `200` on success
  - `400` or `404` for client mistakes (bad input, unknown task)
  - `500` or `502` when something breaks on the server side

The React frontend "knows" all of this. It knows the URL, the three body fields, and that a `404` means "this task doesn't exist". But **where does this knowledge actually live?** In three places:

1. **The backend handler.** It reads the body, so the knowledge is in its code.
2. **The frontend call.** The `fetch` or Axios call that sends the request has the same knowledge built in. The backend is the *handling* point; the frontend is the *calling* point.
3. **A written document**, if an engineer wrote up the API's fields, rules and expected responses (a wiki page, a Markdown file, and so on).

That is three copies of one truth, and nothing keeps them in sync.

**How they drift apart (a story):**

1. A colleague renames the body field `to` to `column`, because it reads better.
2. They update the backend handler.
3. They update the frontend too. They have to: the backend validates the body, so the old field name would now be rejected.
4. They forget the document. Nothing *forces* them to update it. It is only there for reading.
5. A few sprints later, a new engineer needs the same endpoint on another page. They have never touched it, so they open the document (which claims to be the reference) instead of the backend code.
6. They send `to` instead of `column`, and get a validation error from the backend.

The root cause is having **several sources of truth** for one endpoint.

---

## 2. Why this only happens across the network

This kind of drift only happens when a call crosses a **network hop**, leaving the boundary of a single program.

Inside one codebase, a function has a **signature**: the names and types of its arguments and its return type. Suppose you have a Go function used in twenty places, and someone:

- renames a field of a struct the function takes, or
- changes a parameter from `string` to `int`.

Every call site that no longer matches fails **at compile time**. You find the break while developing, before anything runs.

An HTTP call has no such signature. The client builds some JSON, sends it, and hopes. A renamed field or changed type is only discovered **at runtime**, when a real request fails, unless you add the tooling described in this lesson.

> [!example] Compile-time vs runtime (illustrative)
> - Local call: `MoveTask(taskID, column)`. If the signature changes, `go build` fails immediately.
> - Remote call: `fetch("/api/move", { body: JSON.stringify({ task_id, to }) })`. If the server now wants `column`, nothing complains until the request returns `400`.

---

## 3. The idea: give the remote call a signature

The goal is to give remote calls the same protection that local calls already have, by **freezing the API's signature** in one central place. That place records:

- which **routes** exist
- for each route, the **query parameters**, **path parameters** and **headers** it expects
- the **request body** fields, down to each field's data type
- every kind of **response** the endpoint can return, with each response's shape

This is not a text or Markdown document. It is a **structured, machine-readable** file, so programs can read it and enforce the contract. The standard for writing such a file is **OpenAPI**.

An **OpenAPI description** is just a file, written in **JSON or YAML** (both are fully supported). It lists every endpoint and, for each one, describes its **inputs, outputs and behaviour**.

---

## 4. Origins: "we code faster than we document"

In **2010**, a small startup called **Wordnik** (an online dictionary company) had a public API and a team of around six engineers. Its customers wanted:

- client libraries (SDKs) in many languages: Python, PHP, JavaScript and others
- documentation for each of those languages

Keeping all that up to date by hand was not realistic. **Tony Tam**, who started the specification, summed up the motivation: *we code faster than we can document.*

His idea:

- The **server should describe itself** in a JSON file.
- Separate programs then read that file for different jobs. For example:
  - one program renders it as friendly, good-looking **documentation**
  - another program **generates client libraries** in PHP, Python, JavaScript, Go, Rust or any other language

This works because the file only *describes* the backend. It doesn't care what language anything is written in. Each generator can produce code that feels natural in its own language. The only requirement is a promise that **the description is true** about the backend.

The file uses a structured format (JSON, later also YAML) rather than plain prose so that any software can **parse, search, transform and validate** it. A plain-text document would make all of that hard.

---

## 5. What one file can do for you

From a single OpenAPI file you can get:

1. **Documentation.**
   - It can be read-only: engineers read how each endpoint behaves and integrate it in their own language.
   - Most tools make it **interactive** (for example **Swagger UI** and **Scalar**). You can fill in a sample body, paste your token, actually send the request and see the response.
2. **Client libraries.** A generator reads the file and gives you ready-made functions for every endpoint. You don't write request code or document each property yourself; you just call the functions.
3. **Server-side code.** Generators can produce interfaces or other **boilerplate** (repetitive setup code) for the server. Otherwise you would type it out, maintain it, and keep it from drifting yourself.
4. **Automatic request validation.** Some libraries use the file to validate incoming query parameters, path parameters and bodies, so you don't write that [validation](../09%20Validations%20and%20Transformations/09%20Validations%20and%20Transformations.md) code twice.

The creator calls this one of the most productive things you can add to a codebase. It helps backend, frontend and infrastructure work alike.

---

## 6. The official definition, phrase by phrase

The specification describes itself roughly like this: a standard, **language-agnostic** interface to HTTP APIs that lets **both humans and computers** discover and understand what a service can do **without access to source code, documentation, or network traffic inspection**.

There are three ideas in that sentence:

| Phrase | Meaning |
|---|---|
| **Language-agnostic** | The file doesn't care whether the server is written in Go, Node.js, Python, Java or PHP. It describes behaviour, requirements and outputs, not implementation. |
| **Humans and computers** | Humans get readable, interactive docs from it. Programs parse the same file to generate code and validation without a human in the loop. |
| **Without source code, docs or traffic inspection** | You don't need to read the handler code, trust a possibly stale wiki page, or open the browser's network tab to watch real requests. The one file is enough. |

---

## 7. Four names that get mixed up: OAS, OAD, OAI, Swagger

| Name | What it is |
|---|---|
| **OpenAPI Specification (OAS)** | The **set of rules**: which fields may exist in the file and what they mean. |
| **OpenAPI Description (OAD)** | **Your file**, which must obey the OAS rules. Usually named `openapi.json` or `openapi.yaml`. This is the actual, physical thing. |
| **OpenAPI Initiative (OAI)** | The **organisation** that publishes and maintains the specification. It is part of the **Linux Foundation**, one of the largest open-source foundations. |
| **Swagger** | The **old name** of the specification. Today it is the name of a family of **tools**, most famously the interactive docs UI. |

So when people say:

- "the **Swagger file**", they mean the OpenAPI description (`openapi.json` or `openapi.yaml`)
- "**Swagger UI**", they mean the tool that renders that file as interactive docs

---

## 8. JSON or YAML

The file is one big JSON-style object, and you can write it in either **JSON** or **YAML**:

- Both formats are interchangeable and have exactly the same features.
- Which one you use depends on your tools, and most tools accept both.
- **Most people write YAML**, partly because **YAML allows comments** and JSON does not. YAML (version 1.2) is essentially a superset of JSON.

The same tiny object in both formats (illustrative):

```json
{
  "openapi": "3.1.1",
  "info": { "title": "Task Board API", "version": "1.0.0" },
  "paths": {}
}
```

```yaml
openapi: 3.1.1
info:
  title: Task Board API   # comments are allowed in YAML
  version: 1.0.0
paths: {}
```

---

## 9. History: from Swagger to OpenAPI 3.2

| When | What happened |
|---|---|
| **2010** | Wordnik builds a JSON description of its own API, plus a web page that turns that JSON into a UI. A designer on the team names it **Swagger**. |
| **2011** | **Swagger 1.0** is released as open source. |
| **2014** | **Swagger 2.0** is released, and adoption starts to grow. |
| **2015** | **SmartBear**, a tools company, acquires Swagger. The specification is then donated to the **Linux Foundation**, forming the OpenAPI Initiative. Founding members include **Google, Microsoft, IBM, PayPal** and other large companies. |
| **January 2016** | The specification is renamed **OpenAPI** with no change to its content, so **Swagger 2.0 and OpenAPI 2.0 are the same thing**. |
| **Today** | The latest version is **3.2.0**. |

**Which version to write:** even though 3.2 exists, people still mostly write **3.1**. Most tools (doc renderers, client generators, type generators for frontends) still only support 3.1, and many tools only work with particular versions. That is also why each file must declare which version of the spec it follows.

---

## 10. The smallest valid description

The rest of the lesson builds a real description for the task board, one object at a time. The smallest description you can write has three fields:

```yaml
openapi: 3.1.1          # which version of the SPECIFICATION this file follows
info:
  title: Task Board API
  version: 1.0.0        # the version of YOUR API
paths: {}               # no endpoints yet
```

- `openapi` gives the specification version. It matters because tools exist for many different spec versions and are still in use.
- `info` holds a `title` and a `version`.
- `paths` lists every endpoint the server offers. It is empty here because none have been added yet.

**Two different "versions" (easy to confuse):**

| Field | Version of what? | Example |
|---|---|---|
| `openapi` | The OpenAPI **specification** the file follows | `3.1.1` |
| `info.version` | **Your API**, which you control (compare [route versioning](../06%20Routing/06%20Routing.md#7-route-versioning-and-deprecation)) | `1.0.0` |

---

## 11. The root fields

| Field | Required? | Purpose |
|---|---|---|
| `openapi` | Yes | Spec version |
| `info` | Yes | Title, API version, and optional extras such as contact details and description |
| `paths`, `components`, `webhooks` | **At least one of the three** (in 3.1) | Endpoints, reusable pieces, and incoming webhook descriptions |
| `servers` | No | Where the API lives (its base URLs) |
| `security` | No | Authentication requirements that apply to all endpoints |
| `tags` | No | Named groups used to organise endpoints in docs |

> [!info] Two root fields not explained in detail
> - **`components`** is a shared library of reusable pieces (schemas, parameters, responses, security schemes). Other parts of the file point to them with `$ref`, for example `$ref: '#/components/schemas/Event'`, so a shape is written once and reused everywhere.
> - **Security** has its own section in the spec. It describes the kind of authentication the client must use (for example a bearer token, an API key, cookies or OAuth). Compare [sessions, JWTs and cookies](../08%20Authentication%20and%20Authorization/08%20Authentication%20and%20Authorization.md#3-three-building-blocks-sessions-jwts-cookies).

---

## 12. Servers

`servers` is a **list**, because the same backend can be hosted in several places: your laptop, staging and production.

```yaml
servers:
  - url: http://localhost:8080
    description: Local development
  # - url: https://staging.example.com
  # - url: https://api.example.com
```

The task board runs locally, so its server is `http://localhost:8080`. Once the **base URL** is written here, each endpoint only needs its path (`/api/board`), not the full address. That is the convenience.

---

## 13. Paths and path items

`paths` is a **map** (key → value):

- Each **key** is an endpoint path and **must start with `/`**.
- Each **value** is a **path item**: everything you can do at that address, with **one entry per HTTP method**.

```yaml
paths:
  /api/board:
    get: { ... }      # read the board
  /api/move:
    post: { ... }     # move a task
```

Any [HTTP method](../05%20HTTP%20for%20Backend%20Engineers/05%20HTTP%20for%20Backend%20Engineers.md#6-http-methods) can appear: `get`, `post`, `put`, `patch`, `delete`, and also `head`, `options` and so on.

**Dynamic segments.** To fetch one entity by ID, the usual style is a [path parameter](../06%20Routing/06%20Routing.md#4-dynamic-routes-and-path-parameters) rather than a query parameter: `/api/tasks/1`, `/api/tasks/2`, or `/api/tasks/<uuid>`. You can't list every ID in advance, so the changing part is written in **curly braces**:

```yaml
paths:
  /api/tasks/{taskId}:
    get: { ... }
```

---

## 14. Operations

Each method under a path item is an **operation**. Its main fields:

| Field | Purpose |
|---|---|
| `summary` | A one-line description |
| `description` | A longer explanation; supports **Markdown** (tables, lists, formatting) |
| `tags` | Groups operations in the rendered docs, e.g. all task endpoints together |
| `operationId` | A **unique name** for the operation |
| `parameters`, `requestBody`, `responses` | Inputs and outputs (next sections) |

**Why `operationId` matters:**

- Code generators turn each operation into a **real function** in the generated client.
- So write it **like a function name**, for example `getBoard` or `moveTask`.
- Your frontend then calls `getBoard()` without ever writing the request code itself.
- It must be **unique across the whole file**.

```yaml
/api/board:
  get:
    operationId: getBoard
    summary: Get the full board
    description: Returns every column and its tasks, **ordered by position**.
    tags: [board]
```

---

## 15. Inputs 1: parameters

There are two kinds of input: **parameters** and the **request body**.

A **parameter** can live in four places. The field that says where is called **`in`**:

| `in` | Where it lives | Example |
|---|---|---|
| `path` | Part of the URL path | `/api/tasks/{taskId}` |
| `query` | The query string | `/api/poll?since=42` |
| `header` | An HTTP header | `Last-Event-ID: 42` |
| `cookie` | A cookie | `session=abc` |

Each parameter has:

- `name`
- `in`: its location
- `required`: whether it must be present
- `schema`: the type and rules for its value

**Path parameters are always required** (`required: true`). A URL with its path parameter missing would be a different URL altogether.

**Example from the task board.** The polling endpoint takes a query parameter `since`, an integer meaning "the last sequence number the client has received". The same value can also arrive in a **header**: the [SSE](../25%20Real-Time%20Backends/25%20Real-Time%20Backends.md#5-server-sent-events-sse) events endpoint reads `Last-Event-ID`, which the browser sends by itself when it reconnects to the stream.

```yaml
# illustrative
/api/poll:
  get:
    operationId: pollEvents
    parameters:
      - name: since
        in: query
        required: false
        description: The last sequence number the client has received.
        schema:
          type: integer
          minimum: 0
```

---

## 16. Inputs 2: the request body

For `POST`, `PUT` and `PATCH` requests, the payload is described under **`requestBody`** using **`content`**.

`content` is a **map from media type to body shape**. A **media type** is the label sent in the `Content-Type` header. Common ones:

| Media type | Typical use |
|---|---|
| `application/json` | Normal API data (by far the most common) |
| `multipart/form-data` | File uploads (see [object storage](../23%20Object%20Storage%20Part%201/23%20Object%20Storage%20Part%201.md)) |
| `application/x-www-form-urlencoded` | Classic HTML form submissions; less common in single-page apps but still valid |

Under each media type you write a **schema**.

The task board's `move` endpoint accepts `application/json`, sent over the network as a [serialized](../07%20Serialization%20and%20Deserialization/07%20Serialization%20and%20Deserialization.md) JSON string, with three fields:

- `task_id` and `to` are **required**: leave either out and the backend returns an error.
- `actor` is **optional**: if you leave it out, the backend sets it to `"guest"`.

The point is that **the file states the backend's behaviour**, so nobody needs to read the backend code to learn these rules.

```yaml
# illustrative reconstruction, not the exact file from the lesson
/api/move:
  post:
    operationId: moveTask
    summary: Move a task to another column
    requestBody:
      required: true
      content:
        application/json:
          schema:
            type: object
            required: [task_id, to]
            properties:
              task_id:
                type: string
              to:
                type: string
                enum: [todo, doing, done]
              actor:
                type: string
                default: guest
                description: Who made the move. Defaults to "guest" if omitted.
```

---

## 17. Outputs: responses

Each response is keyed by its **status code**. Recall the families from [lesson 05](../05%20HTTP%20for%20Backend%20Engineers/05%20HTTP%20for%20Backend%20Engineers.md#8-status-codes):

| Range | Meaning |
|---|---|
| 2xx | Success |
| 3xx | Redirect |
| 4xx | Client error |
| 5xx | Server error |

Rules:

- Write the status code **in quotes**, e.g. `"200"`. In YAML a bare `200` would be read as a number, but keys must be strings.
- Each response **must** have a `description`.
- It usually also has `content` (media type plus schema), described the same way as a request body, but for the response body.

The `move` operation lists **four** possible responses:

| Code | Meaning in this app | Body |
|---|---|---|
| `200` | The move worked | The resulting **event** |
| `400` | Invalid input | An error object, not an event |
| `404` | No task with that ID | An error object |
| `502` | The move was saved, but publishing it to the message bus failed | An error object |

```yaml
# illustrative
responses:
  "200":
    description: Task moved
    content:
      application/json:
        schema:
          $ref: '#/components/schemas/Event'
  "400":
    description: Invalid body
    content:
      application/json:
        schema:
          $ref: '#/components/schemas/Error'
  "404":
    description: Task not found
  "502":
    description: Move saved, but the event could not be published
```

---

## 18. The schema object

The **schema object** describes the actual data: the part client developers use most. Since 3.1 it follows **JSON Schema**.

**`type`** can be: `string`, `number`, `integer`, `boolean`, `array`, `object` or `null`.

Extra rules depend on the type:

| Type | Useful keywords |
|---|---|
| `string` | `minLength`, `maxLength`, `pattern` (a regular expression the string must match), `enum` (a fixed list of allowed values, e.g. `active`, `inactive`, `deleted`) |
| `number` / `integer` | `minimum`, `maximum` |
| `array` | `items`: the schema for each element, which can be any type, including another array or object |
| `object` | `properties`: string keys, each with its own schema; `required`: which keys must be present |

Because schemas can **nest** inside each other (an object of arrays of objects, and so on), you can describe almost any data structure.

```yaml
# illustrative
Event:
  type: object
  required: [seq, task_id, to]
  properties:
    seq:     { type: integer, minimum: 1 }
    task_id: { type: string }
    to:      { type: string, enum: [todo, doing, done] }
    actor:   { type: string }
    tags:
      type: array
      items: { type: string, maxLength: 20 }
```

> [!tip] What you really need to know
> The spec has many more features. In daily work, the creator says you mostly need three things per endpoint:
> 1. the **path and method**
> 2. the **inputs**: path, query and header parameters and the body
> 3. the **responses**: status codes and their schemas

---

## 19. Code-first vs design-first

If the file is the **contract** between server and client, which comes first, the file or the code?

| | **Code-first** | **Design-first** (contract-first) |
|---|---|---|
| Order | Write handlers and services first; generate the file afterwards | Write the OpenAPI file first; then the server, client, mocks and tests |
| How the file is made | From annotations, comments above handlers, or the types themselves | By hand, or with a schema library |
| Source of truth | The **code**; the file is a by-product | The **contract** |

**History:** the Swagger team began code-first, because they already had a server and wanted the file derived from it. Over time they concluded that **contract-first makes more sense**; a 2013 talk shown in the lesson argues this.

**The creator's experience (opinion):**

- On existing projects, code-first is natural: you add OpenAPI on top of an existing server for interactive docs or client generation.
- On new projects, they nearly always go **contract-first**, because:
  - once the contract is agreed, **frontend and backend can be built in parallel**, so nobody waits for the backend to be finished
  - it suits working with **AI agents**: settle the contract with the agent first, then run one agent on the server and another on the client, without either blocking the other

---

## 20. Code-first in practice

**Example 1: Tasker** (a Go app from the creator's *Production Grade Go from Scratch* playlist). Its pipeline:

1. **Zod schemas** describe the data shapes. Zod is a TypeScript library for defining and validating data shapes in code.
2. A **ts-rest contract** attaches those schemas to paths, methods and status codes.
3. A **generator function** turns the contract into `openapi.json`.
4. The **Go server serves that file**, for interactive docs and other uses.

Nobody writes `openapi.json` by hand. This is also why the lesson skips most of the spec's details: libraries like ts-rest let you write plain TypeScript objects (JSON Schema or the shorter Zod style). You only need to think about path, inputs and responses.

This is a **different flavour of code-first** from the comment-based kind:

| Comment-based | Schema-in-code (ts-rest + Zod) |
|---|---|
| Comments above handlers are parsed to build the file | Real code objects are converted to the file |
| Comments drift easily and the compiler ignores them | Code is checked by tools, so it is easier to maintain and harder to bypass |

The creator prefers the schema-in-code style.

**Example 2: FastAPI (Python).** FastAPI reads the handler code itself (type hints and the parameter and model declarations), then generates and serves `openapi.json` automatically, with no separate comments.

---

## 21. Design-first stage 1: lint the file

The task board from lesson 25 has no OpenAPI description yet. It is small and new, with few endpoints, which is the ideal time to adopt design-first and make it a habit.

A design-first pipeline has several stages. The first is a **linter**: a program that checks a file against rules, just as ESLint checks JavaScript or golangci-lint checks Go (see [lesson 26](../26%20Testing%20for%20Backend%20Engineers/26%20Testing%20for%20Backend%20Engineers.md#30-linters-formatters-type-checkers-and-static-analysis)).

The tool used is **Spectral**. It has OpenAPI rules built in and flags problems such as:

- a missing description
- an operation without an `operationId`
- a response without a schema

> [!example] Demo (shown in the lesson)
> Spectral ran on the task board file and reported three problems:
> - the `info` object had no `contact`
> - two operations had no `description`
>
> After those were fixed, the second run passed.

A typical command looks like `spectral lint openapi.yaml` (illustrative).

---

## 22. Stage 2: a mock server

A **mock server** reads the spec and starts a **fake server** that answers every documented request, **before the real backend exists**. It replies with the **examples** you wrote in the file.

**Why this helps:** if the frontend and backend are separate teams, the frontend team can build against the mock while the backend team writes the real handlers.

The tool is **Prism**.

> [!example] Demo (shown in the lesson)
> - With only the spec file, calling the board endpoint returned the board **example** from the file.
> - Calling `move` accepted a body matching the schema in the file.

---

## 23. Stage 3: a typed client

For a JavaScript or TypeScript frontend, two tools work together:

- **openapi-typescript** turns the spec into **TypeScript types**. Those types know every path, every field, and each field's type and constraints.
- **openapi-fetch** is a small client that uses those types to make the real API calls.

The result: if you **misspell a field or pass the wrong type**, the **TypeScript compiler catches it** while you develop. The network call now has a "signature" (section 3).

```ts
// illustrative
import createClient from "openapi-fetch";
import type { paths } from "./api-types"; // generated by openapi-typescript

const api = createClient<paths>({ baseUrl: "http://localhost:8080" });

const { data, error } = await api.POST("/api/move", {
  body: { task_id: "t1", to: "done" },  // { taskId: ... } would be a compile error
});
```

---

## 24. Stage 4: server interfaces

On the server, **oapi-codegen** reads the spec and generates **Go interfaces**. Your handler type must **satisfy** (implement) that interface. Other languages get their own equivalents.

What this gives you:

- The contract is now **enforced on the server** too.
- If someone changes the file and regenerates, but doesn't update the handler, the **build fails** at the handler.

```go
// simplified sketch of the idea, not oapi-codegen's exact output
type ServerInterface interface {
    GetBoard(w http.ResponseWriter, r *http.Request)
    MoveTask(w http.ResponseWriter, r *http.Request)
}

// compile-time check: Handler must implement every operation
var _ ServerInterface = (*Handler)(nil)
```

> [!example] Demo (shown in the lesson)
> The generator wrote an interface from the file. After a field was added to the file and the code regenerated, the build **failed at the handler**, because the handler no longer matched the contract.

The file stays the **single source of truth**. The client code, the mock server and the server interface all derive from it.

---

## 25. Stage 5: documentation UIs

The same file can be rendered by different documentation tools:

| Tool | Notes |
|---|---|
| **Swagger UI** | The traditional interactive docs, with a **"Try it out"** button that sends real requests |
| **Redoc** | Another layout of the same file, mainly for reading |
| **Scalar** | Interactive docs and an API-testing environment. The creator uses it and likes its modern, clean UI. |

---

## 26. Proving the server matches the file

Generated interfaces check the shape of the code, but how do you know the **running server** actually behaves as the file says?

**1. Test the server against the file.** **Schemathesis** reads the spec and:

- generates many requests from the schemas, **both valid and invalid**
- sends them to the **real server**
- checks each response against the contract and **flags any mismatch**

This is a form of property-based testing driven by the spec.

> [!example] Demo (shown in the lesson)
> Schemathesis read the file, generated requests from every schema, and checked every server response against the file.

**2. Compare two versions of the file.** The lesson names this second check but doesn't explain it further. In general, it means diffing the old and new spec (for example in CI) to catch **breaking changes**, such as removing a field or making an optional field required, before they ship. Tools like *oasdiff* do this.

---

## 27. The whole pipeline, and OpenAPI as an industry standard

**The design-first pipeline in one view:**

```
           openapi.yaml  (hand-written, or generated from ts-rest / Zod)
                 │
     ┌───────────┼─────────────┬──────────────┬─────────────┬──────────────┐
   lint        mock         client         server         docs        contract
 (Spectral)  (Prism)   (openapi-typescript (oapi-codegen) (Swagger UI,  tests
                        + openapi-fetch)                  Redoc, Scalar) (Schemathesis)
```

There is **one file**, and everything else is derived from it or checked against it.

**Other uses of the same file:**

- **Validating requests in API gateways**, before they reach your service.
- **Public API descriptions.** Big platforms publish their OpenAPI files so anyone can build clients against them. The lesson showed:
  - **GitHub**'s description: about **344,000 lines**
  - **Stripe**'s description: about **171,000 lines**

  Sizes like these are natural for huge, long-lived APIs. When people call OpenAPI "the standard" for describing APIs, this industry-wide adoption is what they mean.
- **AI agents.** A recent use: when you give an AI agent tools to call, an OpenAPI description can supply each tool's name, inputs and outputs. The `operationId`, `description` and schemas map naturally onto a tool definition.

**Summary:**

- Inside one codebase, the compiler enforces signatures. Across the network, nothing does.
- OpenAPI fills that gap. One file describes:
  - which paths exist
  - each endpoint's inputs and outputs
  - the exact shape and type of every field and sub-field
  - how clients authenticate
- From that file you can generate clients, server interfaces, mocks, tests and docs.

---

## Key takeaways

- The same API knowledge tends to live in three places (handler, client call, document). Copies that nothing enforces will drift.
- Local function calls are checked at compile time. HTTP calls are only checked at runtime, unless you describe them with a contract.
- An **OpenAPI description** is a JSON or YAML file that lists every endpoint with its parameters, request body, responses and schemas.
- **OAS** = the rules, **OAD** = your file, **OAI** = the organisation, **Swagger** = the old name, now a set of tools.
- Minimum file: `openapi`, `info` (title and version), and one of `paths` / `components` / `webhooks`. The spec version and your API's version are different things.
- `operationId` becomes a function name in generated clients, so make it unique and function-like.
- Parameters live `in` path, query, header or cookie. Path parameters are always required. Bodies are described per media type.
- Responses are keyed by quoted status codes, and each needs a description.
- **Code-first** derives the file from code. **Design-first** writes the contract first, which enables parallel frontend and backend work.
- The design-first toolchain: Spectral (lint), Prism (mock), openapi-typescript and openapi-fetch (client), oapi-codegen (server), Swagger UI / Redoc / Scalar (docs), Schemathesis (contract tests).

---

## Review questions

1. In the task board example, what are the three places where knowledge of `POST /api/move` lives?
2. Walk through how renaming `to` to `column` led a new engineer to a validation error.
3. Why does a renamed field break the build for a local function call but not for an HTTP call?
4. What does "giving the remote call a signature" mean?
5. What problem was Wordnik trying to solve in 2010, and what was Tony Tam's one-sentence motivation?
6. Why is the description written in JSON or YAML instead of plain text?
7. List four things you can generate or do from a single OpenAPI file.
8. Explain the three phrases in the spec's definition: "language-agnostic", "humans and computers", and "without source code, documentation, or network traffic inspection".
9. What is the difference between OAS, OAD and OAI?
10. Someone says "send me the Swagger file". What do they want? What is Swagger UI?
11. Why do many people prefer YAML over JSON for OpenAPI files?
12. Are Swagger 2.0 and OpenAPI 2.0 different? Explain.
13. If the latest spec is 3.2, why do most people still write 3.1?
14. What three fields make up the smallest valid description shown in the lesson?
15. What is the difference between `openapi: 3.1.1` and `info.version: 1.0.0`?
16. Why is `servers` a list? What convenience does a base URL give you?
17. What is a path item? How do you write a dynamic segment such as a task ID?
18. Why should `operationId` look like a function name, and what rule must it follow?
19. Name the four values of `in` for a parameter, with one example of each.
20. Why must path parameters always be required?
21. What is a media type? Give three common ones and when each is used.
22. In the move endpoint, which body fields are required, and what happens if `actor` is missing?
23. Why are status codes written in quotes, and what field must every response have?
24. What does the `502` response mean in the task board's move endpoint?
25. Which schema keywords would you use to say "a string between 3 and 50 characters" or "one of `active`, `inactive` or `deleted`"?
26. Compare code-first and design-first. Which does the creator prefer for new projects, and why?
27. How does the ts-rest + Zod approach differ from comment-based code-first?
28. What does a mock server like Prism return, and how does it help a frontend team?
29. How do openapi-typescript and openapi-fetch catch a misspelled field?
30. What happens with oapi-codegen when the spec gains a field but the handler isn't updated?
31. How does Schemathesis check that the running server obeys the contract?
32. Give two uses of an OpenAPI file beyond your own docs and clients.

---

## Source

- [28. OpenAPI: The universal contract between clients and servers](https://www.youtube.com/watch?v=CwKsU84jIWs&list=PLui3EUkuMTPgZcV0QhQrOcwMPcBCcd_Q1)
- Written from the video's auto-generated transcript, following its teaching order. The transcript ends normally, but two points are cut short:
  - the "compare two versions of the file" check is only named
  - the AI-agent use case breaks off mid-sentence

  Section 26's breaking-change explanation and section 27's AI-agent sentence are my completions.
- **Names corrected from the transcript:**
  - "parts" → `paths`
  - "Schema Thesis" → Schemathesis
  - "OAPI Codegen" → oapi-codegen
  - "OpenAPI TypeScript" / "OpenAPI Fetch" → openapi-typescript / openapi-fetch
  - "tsrest" → ts-rest
  - "Golang linter" → a Go linter such as golangci-lint
  - "lastEventID" → the `Last-Event-ID` header
- **Clarifications and corrections:**
  - In OpenAPI 3.1, `paths` is optional as long as `components` or `webhooks` is present (in 3.0, `paths` was required).
  - The 2015 timeline is condensed. SmartBear acquired Swagger in early 2015, and the OpenAPI Initiative was formed under the Linux Foundation later that year. The rename to "OpenAPI Specification" took effect at the start of 2016.
  - Status codes are quoted because YAML would otherwise read them as numbers, while response keys must be strings.
  - YAML 1.2 is *almost* a strict superset of JSON. The difference doesn't matter for OpenAPI files.
  - Using `502 Bad Gateway` for "saved but couldn't publish to the message bus" is the project's own choice. Other APIs might use `500` or treat it as success with a warning.
  - Section 11's callout on `components`, `$ref` and security schemes is a brief addition. The lesson only names these.
- **Unverified:** the line counts for GitHub's (~344,000) and Stripe's (~171,000) descriptions are as shown in the lesson. They depend on which file variant and version you look at.
- **Illustrative vs observed:**
  - All YAML, TypeScript and Go snippets and the pipeline diagram are my illustrative examples. The `move` schema is reconstructed from the lesson's description, not copied from the real file.
  - Described as shown in the lesson:
    - the Spectral run (three problems, then a pass)
    - the Prism mock returning the documented example
    - the oapi-codegen build failure after a field was added
    - the Schemathesis run
    - the GitHub and Stripe files
- **Creator's opinions:** contract-first for new projects (including with parallel AI agents), preferring schema-in-code over comment-based code-first, and preferring Scalar's UI.

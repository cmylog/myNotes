---
tags:
  - backend
  - api-design
  - rest
created: 2026-11-03
status: complete
---

# 11 REST API Design

Part of [Backend from First Principles](../README.md) · Previous: [10 Controllers, Services, Repositories, Middlewares and Request Context](../10%20Controllers%2C%20Services%2C%20Repositories%2C%20Middlewares%20and%20Request%20Context/10%20Controllers%2C%20Services%2C%20Repositories%2C%20Middlewares%20and%20Request%20Context.md) · Next: [12 Databases with Postgres](../12%20Databases%20with%20Postgres/12%20Databases%20with%20Postgres.md)

API design is something backend engineers spend a lot of time on. This lesson focuses on **REST APIs**, one of the most used API styles. (Others exist, such as **RPC** and **GraphQL**.) It covers where REST came from, what the name means, how to structure URLs, idempotency and HTTP methods, and then walks through designing a real API step by step.

## Contents

1. [Why API design still confuses people](#1-why-api-design-still-confuses-people)
2. [History: from the World Wide Web to REST](#2-history-from-the-world-wide-web-to-rest)
3. [What "REST" means](#3-what-rest-means)
4. [URL structure for APIs](#4-url-structure-for-apis)
5. [Idempotency and HTTP methods](#5-idempotency-and-http-methods)
6. [Designing an API: the workflow](#6-designing-an-api-the-workflow)
7. [Demo: organization endpoints](#7-demo-organization-endpoints)
8. [List endpoints: pagination, sorting, filtering](#8-list-endpoints-pagination-sorting-filtering)
9. [Demo: project endpoints and consistency](#9-demo-project-endpoints-and-consistency)
10. [Best practices checklist](#10-best-practices-checklist)

---

## 1. Why API design still confuses people

Even with a common **REST** standard and years of industry experience, beginners still ask questions like:

- Should the URL path segment be **plural or singular** (`/book` or `/books`)?
- To update a resource, should I use **PATCH or PUT**?
- For a **non-CRUD action** (not fetch, create, update, or delete; e.g. "send an email" or "archive"), which method should I use?
- Which **status code** fits which situation?

**Why the confusion?** The standards were created when the web looked very different:

- Back then: **MPAs** (multi-page applications). The server sent a new HTML page for every navigation.
- Today: **SPAs** (single-page applications). The browser downloads the JavaScript once, then does routing **on the client side**. These apps are **client-heavy** and mostly exchange JSON.

**Goal of this lesson:** not to invent new standards, but to **extract clear rules** from the existing ones so you can follow **one consistent style**. Then you don't re-debate these questions every time, and you can focus on **business logic**.

---

## 2. History: from the World Wide Web to REST

### 2.1 Tim Berners-Lee and the World Wide Web (1990)

In **1990**, **Tim Berners-Lee** started the **World Wide Web** project to share knowledge and information with the whole world. Within about a year he created:

1. **URI** (Uniform Resource Identifier): a way to name and locate resources.
2. **HTTP**: the protocol clients and servers use to communicate ([lesson 05](../05%20HTTP%20for%20Backend%20Engineers/05%20HTTP%20for%20Backend%20Engineers.md)).
3. **HTML**: the markup language for building web pages (the "skeleton" of a page).
4. The **first web server**.
5. The **first web browser**.
6. The first **WYSIWYG** ("what you see is what you get") **HTML editor**, built into the browser.

We still use more advanced versions of all of these today.

**The problem:** the web's user base grew **exponentially** in a short time. The original design hadn't planned for that scale, and the project was heading toward **breakdown**. New techniques and standards were needed.

### 2.2 Roy Fielding's constraints (~1993)

**Roy Fielding**, a co-founder of the **Apache HTTP Server** project, became concerned about the web's **scalability**. He proposed a set of **constraints** to make it scale:

| # | Constraint | Meaning |
| --- | --- | --- |
| 1 | **Client–server** | **Separation of concerns**: the client handles the UI and user experience (frontend); the server handles data storage and business logic (backend). Each can evolve independently. |
| 2 | **Uniform interface** | A **standard way** for all components to communicate. Four sub-constraints: **identification of resources**, **manipulation of resources through representations**, **self-descriptive messages**, and **hypermedia as the engine of application state** (HATEOAS). |
| 3 | **Layered system** | The architecture is built from **layers**; each layer only interacts with the layer directly next to it. This makes it possible to add **load balancers** and **proxy servers** without changing the core system (see Proxy vs Reverse Proxy vs Load Balancer). |
| 4 | **Cache** | Server responses must be **labeled** as cacheable or not. Caching reduces server load, improves network efficiency, and gives faster responses. |
| 5 | **Stateless** | Each request carries **all** the information needed to process it; the server stores no client context between requests. So **any server** can handle any request, e.g. several servers behind a load balancer using **round robin** (taking turns). |
| 6 | **Code on demand** *(optional)* | Servers can send **executable code** (like JavaScript) to extend the client. Not heavily used as a REST constraint. |

### 2.3 HTTP/1.1 and REST (2000)

- Fielding worked with Berners-Lee and others to improve the web's scalability and standardize its design. Together they wrote the specification for **HTTP/1.1**.
- In **2000**, after the scalability crisis had passed, Fielding **named and described** the web's architectural style in his **PhD dissertation**: **REST**, **Representational State Transfer**.

The creator recommends reading **Roy Fielding's REST dissertation** (search "Roy Fielding REST paper"). It gives a lot of context about where today's patterns and standards came from.

---

## 3. What "REST" means

**RE**presentational **S**tate **T**ransfer:

### Representational

**Resources** (data or objects) are sent in a specific **representation** (format):

- **JSON**: the most popular today,
- **XML**,
- **HTML**.

The **same resource** can have **different representations** depending on the client.

> **Example:** a `user` resource with `id`, `name`, `createdAt`. Another server requesting it might get a **JSON** representation; a web browser might get an **HTML** page showing the user.

### State

The **current condition or attributes** of a resource.

> **Example:** an Amazon shopping cart's state = the items in it, their quantities, and the total price.

Each resource has a state that can be transferred between client and server.

### Transfer

The **movement** of resource representations between client and server, using standard **HTTP methods** (`GET`, `POST`, `PUT`, `PATCH`, `DELETE`, `OPTIONS`, `HEAD`…).

> **Example:** requesting a web page with `GET` transfers a representation from server to client.

### Putting it together

REST describes an architectural style in which:

1. **Resources** have **representations** (JSON, HTML, XML…).
2. The **state** of resources is **transferred** between client and server.
3. Clients and servers communicate by **exchanging these representations**.
4. The system follows the **constraints** above to be **scalable**.

You don't need to memorize this history. It's context for why things are the way they are.

---

## 4. URL structure for APIs

### A typical website URL

```
https://example.com/books/harry-potter?tab=reviews#ratings
└─┬─┘   └────┬────┘└─────────┬───────┘└────┬────┘└──┬──┘
scheme   authority      path/resource     query   fragment
         (domain)
```

| Part | Meaning |
| --- | --- |
| **Scheme** | `http` or `https` (the secure, encrypted version) |
| **Authority / domain** | `example.com` (may include a subdomain) |
| **Path / resource** | What you're accessing. Each `/` shows a **hierarchical relationship**. |
| **Query parameters** | Key–value pairs after `?`, often used in GET requests for filters and options |
| **Fragment** | After `#`. Scrolls the browser to a **section** of the page. |

### A typical API URL (industry convention)

```
https://api.example.com/v1/books
└─┬─┘   └──────┬──────┘└┬┘└─┬─┘
scheme     subdomain  version resource (plural)
```

These are **common practices**, not strict rules:

1. **Scheme:** `https`.
2. **Subdomain:** APIs usually live on an `api.` subdomain.
3. **Versioning:** a version in the path, e.g. `/v1`, `/v2` (see [lesson 06](../06%20Routing/06%20Routing.md#7-route-versioning-and-deprecation)).
4. **Resource name**, which must be **plural**.

### Rule: resources are always plural

Imagine an API like **Goodreads** (a community site for books, authors, readers, and reviews):

| Purpose | ✅ Correct | ❌ Common mistake |
| --- | --- | --- |
| List all books | `GET /v1/books` | `GET /v1/book` |
| Get one book | `GET /v1/books/123` | `GET /v1/book/123` |

Even when fetching a **single** book, use `books`. The path describes the **collection** (`books`) and then **one item within it** (`123`). That's the hierarchy the `/` expresses:

```
/books        → the collection of book resources
/books/123    → one specific resource inside that collection
```

### Rule: readable URLs and slugs

- Don't put **spaces** or **underscores** in URL paths (IDs, slugs, or any other part).
- Use **lowercase**. URLs travel through many systems (servers, clients, operating systems), and mixed case can cause mismatches.

A **slug** is a human-readable, URL-safe version of a resource property, often its name:

```
"Harry Potter"
  → lowercase            → "harry potter"
  → spaces → hyphens     → "harry-potter"

GET /v1/books/harry-potter
```

---

## 5. Idempotency and HTTP methods

(Also covered in [lesson 05](../05%20HTTP%20for%20Backend%20Engineers/05%20HTTP%20for%20Backend%20Engineers.md#6-http-methods).)

### Idempotency

An operation is **idempotent** if doing it **many times** has the **same effect on the server** as doing it **once**. Calling the API once or a thousand times leaves the server in the same state.

What counts is the **side effect your request causes on the server**, not whether the response might differ because **someone else** changed data in between.

### The five main methods

| Method | Use | Idempotent? |
| --- | --- | --- |
| `GET` | Fetch data | ✅ |
| `PUT` | **Replace** a resource completely | ✅ |
| `PATCH` | **Partially** update a resource | ✅ |
| `DELETE` | Delete a resource | ✅ |
| `POST` | Create a resource, **or any custom action** | ❌ |

(Also: `HEAD` fetches only the headers; `OPTIONS` is used in the CORS preflight flow.)

#### GET: idempotent

Fetching the list of books doesn't change anything on the server, no matter how many times you do it. If another user adds a book meanwhile, your *response* changes, but **your request** caused no side effect.

#### PATCH vs PUT: both idempotent

```
Existing user: { "id": 1, "name": "A", "createdAt": "…" }

PATCH /users/1   { "name": "B" }                               → only name changes
PUT   /users/1   { "id": 1, "name": "B", "createdAt": "…" }    → whole resource replaced
```

- **PATCH**: send only the fields to change.
- **PUT**: send the **entire** resource; the server **replaces** what it has.

**Why idempotent?** Changing the name from `A` → `B` the first time has an effect. The second call changes `B` → `B`, and so does the millionth. The final state is the same.

**PUT vs PATCH in practice:**

- They're often used **interchangeably**, which is mostly fine for **internal** APIs.
- For **public** APIs, **stick to the standard**, so other engineers aren't misled by wrong assumptions.
- The creator rarely uses PUT. In modern JSON-heavy SPAs you usually update **some** fields, so **PATCH** expresses the meaning better. (Full replacement was more common in the MPA era.)

#### DELETE: idempotent

1. First `DELETE /users/1` → the user is deleted (a side effect).
2. Second `DELETE /users/1` → the server finds no such user and returns **`404`**. **No new side effect**: nothing changed on the server.

However many times you call it, only the first call changed anything.

#### POST: not idempotent

`POST /books` with `{ name, description, weight, dimensions… }`:

1. First call → a new book is created.
2. Same call again → **another** new book, with the same data but a **different ID**. (IDs are generated by the database, e.g. UUIDs or serial numbers 1, 2, 3… Book names usually aren't unique, so no error occurs.)
3. A thousand calls → a thousand books.

Each call causes a **new** side effect → **non-idempotent**.

#### POST for custom actions

Some actions don't fit any CRUD method. Example: an API that **sends an email**:

```http
POST /emails/send       (illustrative path)
{ "target": "someone@example.com" }
```

It isn't a fetch, create, update, or delete; it's an **action**. The REST conventions treat **POST as open-ended**: whenever an operation doesn't fit the other methods, use **POST**. These are called **custom actions**.

---

## 6. Designing an API: the workflow

### Why follow standards at all?

If an API ignores standards (e.g. using POST where PUT belongs, or DELETE to fetch data), the only ways for a consumer to learn how it behaves are:

1. **read your source code** (if they even have access), or
2. **trial and error**.

That means lots of room for **errors, confusion, and assumptions**. Following standards means consumers **don't have to guess**. If the standards are mostly followed (say ~80%), integration is faster, with fewer bugs, fewer confusing moments, and fewer sync-up calls. Add documentation and an interactive playground, and there's almost no room for confusion.

### Step 1: Start from the UI designs

Start with the **wireframes / UI designs** (e.g. in **Figma**) and the user stories from the designers and product team.

```
End users → platform (built by frontend engineers) → your API → database
```

The designs show how **end users** will interact with data. That helps you understand how the top level (users) relates to the bottom level (the database), skipping all the layers in between.

### Step 2: Identify resources (the nouns)

From the requirements (designs, conversations with clients and product people), list the **nouns**. These are your **resources**. (It's a simplification, but a good rule of thumb.)

**Example: a project-management SaaS** (like Jira or Linear):

- **projects**
- **users**
- **organizations**
- **tasks**
- **tags**

### Step 3: Design the database schema

Usually the next step. It's covered in [lesson 12](../12%20Databases%20with%20Postgres/12%20Databases%20with%20Postgres.md), so this lesson assumes three tables already exist:

| Table | Holds |
| --- | --- |
| `organizations` | All organizations on the platform |
| `projects` | Projects within an organization |
| `tasks` | Tasks within a project |

### Step 4: List the actions

What will clients need to do with each resource? Start from the **CRUD** template:

- **list** all, **get** one, **create**, **update**, **delete**,
- plus any **custom actions**.

### Step 5: Design the interface (before coding)

Use an **API client** to sketch the endpoints. The demo uses **Insomnia**, a lighter alternative to Postman.

You're designing the **interface**: how consumers will call the API. **Not** the implementation (language, business logic, database code).

---

## 7. Demo: organization endpoints

Demo server: `http://localhost:3000` (in production: `https`, a real domain, and usually `/v1`). Versioning was left out of the demo.

### Organization endpoints at a glance

| Action | Method & route | Body | Success |
| --- | --- | --- | --- |
| List | `GET /organizations` | — | `200` + paginated list |
| Create | `POST /organizations` | `{ name, status, description }` | `201` + new organization |
| Get one | `GET /organizations/:id` | — | `200` + organization |
| Update | `PATCH /organizations/:id` | partial fields | `200` + updated organization |
| Delete | `DELETE /organizations/:id` | — | `204`, empty body |
| Archive (custom) | `POST /organizations/:id/archive` | — | `200` + organization |

Notice two route patterns:

- **Collection routes**: `/organizations` → **list** (GET) and **create** (POST).
- **Single-resource routes**: `/organizations/:id` → **get** (GET), **update** (PATCH), **delete** (DELETE).

The server tells them apart by the **HTTP method** (see [lesson 06](../06%20Routing/06%20Routing.md)).

### List organizations

`GET /organizations`: lowercase, plural. At first, it returned an empty list.

### Create an organization

`POST /organizations` with a JSON body:

```json
{
  "name": "Org 1",
  "status": "active",
  "description": "Some description"
}
```

- The client **doesn't send** `id`, `createdAt`, or `updatedAt`. Those are **handled by the server/database**.
- Response: **`201 Created`** with the **newly created entity**, including the server-generated `id` and `createdAt`.

After this, listing organizations returned the new one with **`200 OK`**. (`201` = something was created; `200` = generic success.)

### Update an organization

`PATCH /organizations/:id` (the ID goes in a **dynamic path parameter**):

```json
{ "status": "active" }
```

Response: **`200 OK`** with the **updated** organization. (It changed `status` from `archived` to `active`.)

### Get one organization

`GET /organizations/:id` → **`200`** with that organization.

### Delete an organization

`DELETE /organizations/:id` → **`204 No Content`**, **empty body**. The deletion succeeded (2xx), and there's nothing left to return. This is the usual practice for DELETE.

Afterwards:

- `GET /organizations/:id` for the deleted organization → **`404`** with "Organization not found".
- `GET /organizations` → the remaining organizations, **no error**.

### Rule: 404 is for specific resources, not lists

- **404** = the client asked for a **specific resource** (by ID) that doesn't exist.
- A **list** endpoint with **no results** (e.g. a filter matches nothing, like `?status=random`) returns **`200`** with an **empty array**:

```json
{ "data": [], "total": 0, "page": 1, "totalPages": 0 }
```

Never return 404 just because a list is empty.

### Custom action: archive an organization

You might think "archive" = `PATCH { "status": "archived" }`. But **archiving** may involve much more on the server:

- removing or deleting all projects under the organization,
- **notifying or emailing** its users,
- deleting all tasks in those projects…

So it's a **custom action**, not a simple field update:

```http
POST /organizations/:id/archive
```

The route follows the hierarchy: **all organizations → one organization → an action on it**.

Response: **`200 OK`** with the organization, now `archived`. It's a POST, but it **didn't create** anything, so it's **not 201**.

> **Don't assume** every POST returns `201`. Return what actually happened.

---

## 8. List endpoints: pagination, sorting, filtering

A typical **list** API supports all three.

### 8.1 Pagination

**Pagination** = returning only **a portion (page)** of a list per request, instead of everything.

**Why:**

1. **Serializing** a large list (e.g. 1,000 organizations) into JSON is **resource-heavy** and slows the API ([lesson 07](../07%20Serialization%20and%20Deserialization/07%20Serialization%20and%20Deserialization.md)).
2. The frontend **waits longer**, and users notice the delay (e.g. 3–4 seconds).
3. Users only see 10–20 items at first anyway; they scroll or click "next page" for more.

So: return the first portion (usually the latest, sorted by `createdAt`), and fetch the next portion when the user goes to page 2 or scrolls (**infinite scroll**). Less load on the user, the network, the client, and the server.

**Paginated response shape:**

```json
{
  "data": [ /* the items for this page */ ],
  "total": 5,
  "page": 1,
  "totalPages": 3
}
```

| Field | Meaning | Used by the frontend for… |
| --- | --- | --- |
| `data` | The items in this page | Rendering the list |
| `total` | Total number of items in the database (regardless of page) | "Showing 10 of 50" |
| `page` | Which page this response is | Current page indicator |
| `totalPages` | How many pages exist | Page buttons; **stopping infinite scroll** when `page == totalPages` |

**Query parameters** (GET requests have no body, so options go in the query string):

| Param | Meaning | Default if missing |
| --- | --- | --- |
| `limit` | How many items per page | e.g. **10 or 20** |
| `page` | Which page | **1** |

**Demo:** five organizations (Org 1 … Org 5) created in order.

```
?limit=2&page=1 → Org 5, Org 4      total 5, page 1, totalPages 3
?limit=2&page=2 → Org 3, Org 2
?limit=2&page=3 → Org 1             (last page has one item)
```

Five items with a limit of 2 → **3 pages** (2 + 2 + 1).

### 8.2 Sorting

| Param | Meaning | Default |
| --- | --- | --- |
| `sortBy` | Field to sort by: `name`, `status`, `id`… | **`createdAt`** |
| `sortOrder` | `asc` or `desc` | **`desc`** (newest first) |

**Demo:**

- `?sortBy=name` → Org 5, 4, 3, 2, 1 (**descending** by default).
- `?sortBy=name&sortOrder=asc` → Org 1, 2, 3, 4, 5.

**Why always sort by default?** Databases **don't guarantee any order** for stored rows. Without an explicit sort, the same request could return items in a **different order** each time. Sorting newest first (`createdAt desc`) is a natural default.

### 8.3 Filtering

Filter a list by field values using query parameters named after the fields:

```
GET /organizations?status=archived   → only archived organizations
GET /organizations?status=active     → only active ones
GET /organizations?name=Org 4        → only the one named "Org 4"
```

(Demo: a sixth organization was created with `status: "archived"` to test this.)

### 8.4 Sane defaults (key principle)

In the demo, calling the list API with **no parameters at all** still worked: **no validation errors** for a missing page or limit. The server should **not depend on the client** for obvious values:

- `page` → 1
- `limit` → 10 or 20
- `sortBy` → `createdAt`
- `sortOrder` → `desc`

---

## 9. Demo: project endpoints and consistency

The same patterns, repeated for **projects** (in Insomnia, requests were grouped into folders: `org`, `project`):

| Action | Method & route | Notes |
| --- | --- | --- |
| Create | `POST /projects` | Body: `{ name, organizationId, status, description }` (status e.g. `planned`); no `id`/`createdAt`/`updatedAt`. → `201` |
| List | `GET /projects` | Supports `limit`, `page`, sorting, filtering. With 3 projects, `?limit=1&page=2` → the second-newest project. |
| Get one | `GET /projects/:id` | → `200` |
| Update | `PATCH /projects/:id` | Body: `{ "description": "New description" }` → `200` + updated project |
| Delete | `DELETE /projects/:id` | → `204`, empty body |
| Clone (custom) | `POST /projects/:id/clone` | → `201` (see below). On an already-deleted project → `404 Project not found`. |

### Custom action: clone a project

The client *could* fake cloning by reading a project and calling `POST /projects` with the same values. But the server might need to do more when cloning: **also clone all its tasks**, **email the project owner**, etc. So cloning is a **custom action**:

```
POST /projects/:id/clone
```

Pattern: **server address → plural resource → specific resource ID → action name.** It could optionally accept a body with fields to override in the clone.

Response: **`201 Created`**, because cloning **created** a new project (e.g. "Project 2 clone" with the same fields as Project 2). Compare: **archive** returned `200` (nothing created), **clone** returns `201` (something created). The status code reflects **what actually happened**, not the method.

### JSON field naming: camelCase

The creator's recommended convention: JSON keys in requests **and** responses should use **camelCase**, e.g. `organizationId`, `createdAt`, `totalPages`. Sticking to an established convention means clients don't have to guess.

### Consistency across resources

Once a client integrates **one** endpoint, they **assume** the others work the same way.

- Organizations use `description` → projects must also use **`description`**, **not** `desc` or `dsc`.
- Organizations use the plural `/organizations` → projects must use **`/projects`**, not `/project`.

If you break the pattern, the frontend engineer hits validation errors and has to dig through docs. Don't make your API's consumers do **guesswork**. Keep **routes, payloads, query parameters, and responses** consistent across **all** resources. The creator calls this one of the most important traits of a good backend engineer.

For `tasks`, you'd follow exactly the same pattern: list, get, create, update, delete, and custom actions. **The patterns stay the same no matter how many resources you have.**

---

## 10. Best practices checklist

1. **Provide interactive documentation** (e.g. **Swagger / OpenAPI**). Plan it from the start. It serves as docs and as a testing playground for you and your API consumers. How consistently you create, maintain, and update your OpenAPI docs is something that sets backend engineers apart. (See [lesson 28](../28%20OpenAPI/28%20OpenAPI.md).)
2. **Be intuitive and consistent.** Routes, dynamic parameters, custom actions, JSON payloads: one style everywhere. Follow the global REST standards. If for some reason you don't, at least follow *your own* pattern **consistently**.
3. **Provide sane defaults.**
   - **List APIs:** `page = 1`, `limit = 10/20`, `sortBy = createdAt`, `sortOrder = desc`.
   - **Create APIs:** require only what's **absolutely necessary**; default the rest. Example: a new organization's `status` defaults to **`active`**, so a client can create one with just a `name` (description is optional).
4. **Avoid abbreviations** (`desc`, `dsc`…). Consumers don't have the context you have. Use clear, readable names for payload fields and query parameters.
5. **Design first, code later.** A REST API is **designed** before it's **programmed**. Spend a **separate session** designing the interface, without thinking about the programming language or framework, using an API client (Insomnia, Postman) or an OpenAPI tool (Swagger). It shows how consumers will use the API and leads to more intuitive designs.

---

## Key takeaways

- **REST** = **Re**presentational **S**tate **T**ransfer: resources have representations (JSON, HTML, XML) whose state is transferred over HTTP, under constraints that make the web **scalable** (client–server, uniform interface, layered, cacheable, stateless, optional code on demand).
- API URL: `https://api.example.com/v1/<plural-resource>/<id>/<action>`, lowercase, hyphens, no spaces or underscores.
- **Idempotent:** GET, PUT, PATCH, DELETE. **Not idempotent:** POST. POST is also used for **custom actions**.
- Prefer **PATCH** for partial updates; use PUT only for full replacement.
- Status codes: **201** for create, **200** for get/list/update and non-creating actions, **204** for delete, **404** only for a missing **specific** resource (empty lists are `200` + `[]`).
- List APIs need **pagination** (`page`, `limit` → `data`, `total`, `page`, `totalPages`), **sorting** (`sortBy`, `sortOrder`), and **filtering** (field query params), all with **sane defaults**.
- Workflow: **designs → nouns/resources → DB schema → actions → interface → code**.
- **Consistency, sane defaults, no abbreviations, camelCase JSON, interactive docs.**

## Review questions

1. Why do REST conventions still confuse people? How do MPAs and SPAs differ?
2. What six things did Tim Berners-Lee create for the World Wide Web?
3. List Roy Fielding's six constraints and explain why "stateless" helps scaling.
4. What do "representational", "state", and "transfer" each mean in REST? Give an example of each.
5. Label each part: `https://api.example.com/v1/books/harry-potter?tab=reviews#top`.
6. Why use `/books/123` instead of `/book/123`?
7. Turn "The Lord of the Rings" into a URL slug.
8. Define idempotency. Which methods are idempotent, and why is a second DELETE still idempotent even though it returns 404?
9. What's the difference between PUT and PATCH? Which does the creator prefer, and why?
10. When should you use POST for something that isn't "create"? Give an example.
11. Describe the five steps of the API design workflow.
12. Write the six organization endpoints (method, route, success code).
13. Why is "archive" a custom action instead of a PATCH? Why does it return 200 while "clone" returns 201?
14. When should you return 404, and when should you return 200 with an empty array?
15. Why paginate? With 23 items and `limit=5`, how many pages are there, and what does page 5 contain?
16. What are the default values for `page`, `limit`, `sortBy`, and `sortOrder`, and why must a list always be sorted?
17. Why should `description` be named the same in every resource's payload?
18. List five best practices from the checklist.

---

## Source

- [11. Complete REST API Design](https://www.youtube.com/watch?v=RG6q57DwV8Y&list=PLui3EUkuMTPgZcV0QhQrOcwMPcBCcd_Q1). Written from the video's auto-generated transcript, following its teaching order. The demos used the API client Insomnia against a local server on port 3000.
- The URL breakdown uses `example.com` in place of the creator's own domain. The send-email route, the `?tab=reviews#ratings` URL parts, and the JSON snippets are illustrative. Field names like `sortBy`, `sortOrder`, `totalPages`, and `organizationId` reflect the demo as transcribed; exact casing may differ slightly.
- Historical dates (1990, ~1993, 2000) are as given in the lesson. Preferring PATCH over PUT, using camelCase JSON keys, and treating consistency as a key trait of a good engineer are the creator's recommendations; other conventions (such as snake_case JSON) also exist in practice.

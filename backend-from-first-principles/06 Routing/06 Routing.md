---
tags:
  - backend
  - http
  - routing
created: 2026-11-03
status: complete
---

# 06 Routing

Part of [Backend from First Principles](../README.md) · Previous: [05 HTTP for Backend Engineers](../05%20HTTP%20for%20Backend%20Engineers/05%20HTTP%20for%20Backend%20Engineers.md) · Next: [07 Serialization and Deserialization](../07%20Serialization%20and%20Deserialization/07%20Serialization%20and%20Deserialization.md)

**Routing** is how a server decides **which piece of code** should handle an incoming request. This lesson covers the basic idea, path and query parameters, and the common kinds of routes you'll see in almost every backend codebase.

---

## 1. Method = "what", route = "where"

In [lesson 05](../05%20HTTP%20for%20Backend%20Engineers/05%20HTTP%20for%20Backend%20Engineers.md#6-http-methods), HTTP methods expressed the **intent** of a request. Routing adds the other half:

| Part | Answers | Example |
| --- | --- | --- |
| **HTTP method** | **What** do you want to do? | `GET` → fetch data |
| **Route** (URL path) | **Where**: on which resource? | `/api/users` → the users |

> `GET /api/users` reads as: "**Fetch** data **from** the users resource." The server responds with an array of users.

### The core definition

The server takes the **method + route** together and **maps** them to a **handler**: a function or set of instructions that runs the business logic and database operations and returns the result.

> **Routing = mapping a request's method and URL path to server-side logic.**

```
Request: GET /api/users
            │
            ▼
Server's route table
  GET    /api/users     → listUsers handler     ✅ match
  POST   /api/users     → createUser handler
  GET    /api/users/:id → getUser handler
            │
            ▼
listUsers runs (auth, database query, …) → response
```

---

## 2. Method + route together form a unique key

The demo (using **Burp Suite** again to view the traffic) sent two requests to the **same path**:

| Request | What happened |
| --- | --- |
| `GET /api/books` | Returned the list of books |
| `POST /api/books` | Created a new book and returned the books |

The path `/api/books` is identical, yet the server ran **different handlers**. That's because the server combines the method **and** the path into one key:

```
GET  + /api/books  → handler A
POST + /api/books  → handler B
```

These two never clash: the **method** tells them apart.

(`books` here is called a **resource**: a "thing" the API exposes. Resources are covered more in the REST lesson, 11.)

---

## 3. Static routes

A **static route** has **no variable parts**. The path is a fixed string that never changes, and it always returns the same kind of data.

```
GET /api/books
POST /api/books
```

You always send exactly `/api/books`. Nothing in the path changes from request to request.

---

## 4. Dynamic routes and path parameters

A **dynamic route** contains a **variable part**, a slot that can hold different values.

### Example

```
GET /api/users/123
```

Here `123` is a **user ID**. The endpoint fetches the details of **one** user. The server pulls the ID out of the path, uses it (e.g. to look up the user in the database), and returns the result. In the demo, the server simply echoed back the ID to show it had extracted it.

### How the server defines it

Server code typically declares the route with a **colon** to mark the variable slot (illustrative, framework-neutral):

```js
router.get("/api/users/:id", getUserHandler)
//      ▲         ▲      ▲
//   method    static  dynamic slot named "id"
```

When `GET /api/users/123` arrives:

1. The method `GET` matches.
2. `/api` and `/users` match the static parts.
3. `123` is placed into the `:id` slot → `id = "123"`.
4. The request goes to `getUserHandler`.

The `:name` convention is used across many languages and frameworks (Java, Python, Node.js, Go, Rust…); it's the most common style in the industry.

> **Important:** values taken from the path are **strings**. `123` looks like a number, but it arrives as the text `"123"`. Numbers and special characters in the path are all treated as text, so your code must convert them if it needs a number (see lesson 09 on transformations).

### Readable meaning

The route reads almost like a sentence:

> `GET /api/users/123` → "**Fetch** data **from users**, specifically the user **with ID 123**."

Being human-readable like this is a central idea of **REST APIs**.

### Terminology

The variable part of the path (`123`) is called a **path parameter** (also **route parameter**), because it sits **inside the path**, right after a `/`.

---

## 5. Query parameters

### What they look like

```
GET /api/search?query=some+value
```

| Part | Meaning |
| --- | --- |
| `/api/search` | The route. With the method, this is what the server matches to a handler. |
| `?` | Starts the query string. |
| `query=some+value` | A **query parameter**: a **key–value pair**. (`+` represents a space in the URL.) |

Several parameters are joined with `&`: `?page=2&limit=20&sort=asc`.

### Why do we need them?

- `POST`, `PUT`, and `PATCH` requests have a **body** to carry user data.
- `GET` requests **don't** have a body (in REST APIs). So how do you send extra values with a GET?

**Could you use path parameters?** Technically yes, e.g. `/api/search/some value`. But path parameters have a **specific purpose**: expressing **meaning** about *which resource* you want (`/users/123` = "user 123"). A search term isn't a resource. Putting it in the path is hard to maintain and defeats the point of readable, meaningful REST routes.

So query parameters exist to send **extra information about the request** (metadata), typically with `GET`.

### Common uses

| Use | Example |
| --- | --- |
| **Search** | `?query=harry+potter` |
| **Pagination** | `?page=2&limit=20` |
| **Filtering** | `?genre=fantasy` |
| **Sorting** | `?sort=price&order=desc` (ascending or descending) |

### Example: pagination

**Pagination** = splitting a long list into **pages** and returning one page at a time.

`GET /api/books` might return:

```json
{
  "data": [ /* 20 books */ ],
  "total": 100,
  "currentPage": 1,
  "totalPages": 5,
  "limit": 20
}
```

(The exact field names depend on the implementation.)

- The server has a **default limit** (say 20), so it returns the first 20 books, page 1.
- It tells the client there are **100 books in total**, which makes **100 ÷ 20 = 5 pages**.
- The client uses this **response metadata** to ask for more:

```
GET /api/books?page=2
```

The first request needed no query parameters because the server used its defaults. To get page 2, the client passes `page=2` as a query parameter.

### Path parameter vs query parameter

| | Path parameter | Query parameter |
| --- | --- | --- |
| Where | Inside the path: `/users/123` | After `?`: `/search?query=abc` |
| Purpose | Identify **which resource** | Extra **options/metadata**: search, filter, sort, page |
| Form | A value in a slot | `key=value` pairs |
| Example | `GET /api/users/123` | `GET /api/books?page=2&limit=20` |

---

## 6. Nested routes

A **nested route** isn't really a separate type of routing. It's a **common practice** in REST APIs: you nest resources inside each other to express how they're related. You'll see it in almost any API of moderate complexity.

Demo request:

```
GET /api/users/123/posts/456
```

Read it piece by piece. Each level is its **own route**, with its own handler and meaning:

| Route | Meaning |
| --- | --- |
| `GET /api/users` | All users |
| `GET /api/users/123` | The user with ID 123 |
| `GET /api/users/123/posts` | All posts **of user 123** |
| `GET /api/users/123/posts/456` | Post **456** of user 123 |

The full route has a static part (`/api/users`), a dynamic parameter (`123`), another static part (`posts`), and a second dynamic parameter (`456`). Nesting lets you express **"this belongs to that"**, producing different responses at each level.

---

## 7. Route versioning and deprecation

Demo requests:

```
GET /api/v1/products
GET /api/v2/products
```

Responses:

```json
// v1
{ "data": [ { "id": 1, "name":  "Pen", "price": 2 } ] }

// v2
{ "data": [ { "id": 1, "title": "Pen", "price": 2 } ] }
```

The field `name` became `title` in v2. A small example, but it shows the idea.

### Why version routes?

Imagine your API serves a web app. Later, you also build a mobile app (React Native, Android, Flutter…) that needs a **different response shape**. Changing the existing response would break the web app. This kind of change is a **breaking change**: one that breaks existing clients.

Options:

1. **Make a totally new route**, e.g. `/api/new-products`. This is messy and unclear.
2. **Version it**: keep `/api/v1/products` and add `/api/v2/products`.

Versioning is better because:

- It states the intent clearly: v1 has one format, v2 has another.
- You don't need to invent new route names.

### Deprecation workflow

**Deprecate** = mark something as outdated and scheduled for removal.

1. Release **v2** alongside v1.
2. Tell the frontend engineers (the API's clients) that **v1 is deprecated**.
3. They get a **window of time** to migrate their requests to v2.
4. Eventually **remove v1** completely; v2 becomes the main version.

This gives you a stable, predictable way to make breaking changes while giving clients time to adapt.

---

## 8. Catch-all routes

What happens if a client requests a route the server doesn't handle?

```
GET /api/v3/products     ← no v3 exists
```

After all the real routes are defined, the server adds a final **catch-all** route, often written as `*` (wildcard = "matches anything"):

```js
router.all("*", notFoundHandler)   // illustrative
```

Any request that didn't match an earlier route falls through to this handler, which returns a **friendly message** like "Route not found" (normally with a `404 Not Found` status code).

Without this, the client might get an empty or unhelpful default response. With it, the client clearly learns that this endpoint doesn't exist.

> Order matters: the catch-all must come **last**, or it would swallow requests meant for real routes.

---

## Key takeaways

- **Method = what**, **route = where**. Together they map to a **handler**.
- The same path with different methods (`GET /api/books` vs `POST /api/books`) goes to **different handlers**.
- **Static routes** are fixed strings; **dynamic routes** have slots like `:id`.
- **Path parameters** identify a resource (`/users/123`); their values arrive as **strings**.
- **Query parameters** (`?key=value&...`) carry extra options for GET requests: search, pagination, filtering, sorting.
- **Nested routes** express relationships: `/users/123/posts/456`.
- **Versioning** (`/v1`, `/v2`) lets you ship breaking changes safely; **deprecation** gives clients time to migrate.
- A **catch-all route** at the end returns a clear "not found" message.

## Review questions

1. In one sentence each, what does the HTTP method express and what does the route express?
2. Define routing.
3. How can `GET /api/books` and `POST /api/books` go to different handlers?
4. What makes a route static vs dynamic?
5. In `/api/users/:id`, what does `:id` mean? What value does `id` get for `/api/users/123`, and what type is it?
6. Why not put a search term in a path parameter?
7. Write a URL that fetches page 3 of books, 10 per page, sorted by price in descending order.
8. A list endpoint returns `total: 100` with a limit of 20. How many pages are there, and how does the client get page 2?
9. List each route level in `/api/users/123/posts/456` and what it returns.
10. What is a breaking change? How do versioning and deprecation help with it?
11. What is a catch-all route, and why must it be defined last?

---

## Source

- [6. What is Routing in Backend? How Requests Find Their Way Home](https://www.youtube.com/watch?v=SubuU1iOC2s&list=PLui3EUkuMTPgZcV0QhQrOcwMPcBCcd_Q1). Written from the video's auto-generated transcript. The code snippets (`router.get(...)`, `router.all("*", ...)`), the "Pen" product data, and the pagination field names are illustrative, not the demo's exact code or output. The transcript says that without a catch-all the default is a null response. In practice it depends on the framework, and the `404` status in the catch-all section is an added clarification.

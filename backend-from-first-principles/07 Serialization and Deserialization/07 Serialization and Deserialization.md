---
tags:
  - backend
  - serialization
  - json
created: 2026-11-03
status: complete
---

# 07 Serialization and Deserialization

Part of [Backend from First Principles](../README.md) · Previous: [06 Routing](../06%20Routing/06%20Routing.md) · Next: [08 Authentication and Authorization](../08%20Authentication%20and%20Authorization/08%20Authentication%20and%20Authorization.md)

How can a JavaScript app and a Rust server, two programs with completely different data types, understand each other's data? This lesson answers that with **serialization** and **deserialization**, and introduces **JSON**, the most common format used to do it.

---

## 1. The problem

A typical setup:

- **Client (frontend):** a JavaScript app running in a browser like Chrome, built with React, Angular, Vue, etc.
- **Server (backend):** running on `localhost` or in the cloud (AWS, GCP, Azure…).
- They talk over a **network**: HTTP (REST APIs), gRPC, WebSocket… This series focuses on **HTTP**.

As covered in [lesson 05](../05%20HTTP%20for%20Backend%20Engineers/05%20HTTP%20for%20Backend%20Engineers.md#4-http-messages), the client sends a request (method, URL, headers, body), and the server sends back a response that the client can read.

Now imagine:

- The **client** is written in **JavaScript**, and sends an object like `{ name: "Ana" }` in the request body.
- The **server** is written in **Rust**.

These languages are very different:

| JavaScript | Rust |
| --- | --- |
| **Dynamic**: types are checked while the program runs, and variables can hold any type | **Strict**: every type is fixed and checked before the program runs |
| Not compiled ahead of time | **Compiled** |
| Has "objects" | Has **structs** and its own data types |

So how does a JavaScript object travel across the Internet, arrive at a Rust server, get **understood** in Rust's own types, get processed, and then come back as a response the JavaScript app can understand again?

---

## 2. A quick note on the OSI model

Data travelling over a network passes through the layers of the **OSI model** (see [lesson 05](../05%20HTTP%20for%20Backend%20Engineers/05%20HTTP%20for%20Backend%20Engineers.md#2-http-https-and-the-network-underneath)):

- At the top: the **application layer** (where your app's data lives).
- At the bottom: the **physical layer** (cables, radio, light in optical fibre).
- In between, the data is turned into frames, IP packets, and finally **bits** (0s and 1s), sent as electrical or light signals.

The same layers exist on the server side, in reverse.

You don't need to master this. A high-level awareness is enough, and there are plenty of good explanations online. The important point for backend engineers comes next.

### The mental model to keep

```
Client (JavaScript)                                  Server (Rust)
      │                                                    ▲
      ▼  serialize → JSON                                  │  JSON → deserialize
 ┌────────────────┐                                  ┌────────────────┐
 │ Application    │  JSON                       JSON │ Application    │
 ├────────────────┤                                  ├────────────────┤
 │ lower layers   │  frames, packets, bits… 0101 ──► │ lower layers   │
 └────────────────┘                                  └────────────────┘
          (not your concern as a backend engineer)
```

As a backend engineer, **your responsibility ends at the application layer**. Think of it this way: the client produces **JSON**, and the server receives **JSON**. Whatever the network turns it into on the way (frames, packets, bits, signals) is handled for you, and it's always turned back into the same JSON before your server reads it.

---

## 3. The solution: a common standard

Imagine you had to solve this yourself: two machines, in different places, written in different languages, need to exchange data and both understand it, in a **language-agnostic** way (not tied to any one language).

The obvious solution: **agree on a common standard**, a shared set of rules for how data is written down. Both sides agree to send and receive data in that format.

```
JavaScript object ──serialize──► common format ──network──► common format ──deserialize──► Rust struct
                                                                                                │
                                                                                         business logic
                                                                                                │
JavaScript object ◄─deserialize── common format ◄─network── common format ◄──serialize──── Rust struct
```

1. **Client sends:** converts its JavaScript data → the common format → sends it.
2. **Server receives:** converts the common format → its own types (e.g. a **Rust struct**) → runs the business logic.
3. **Server responds:** converts its Rust data → the common format → sends it.
4. **Client receives:** converts the common format → JavaScript data → updates the UI or runs its own logic.

This agreed format is called a **serialization standard**.

### Definitions

- **Serialization**: converting data from a program's own in-memory form **into** a common format, so it can be **sent** (or **stored**).
- **Deserialization**: converting data **from** the common format **back into** the program's own types.

> **Serialization and deserialization = converting data to and from a common format, so that it can be transmitted (or stored) and understood by programs in any language or environment.**

The lesson focuses on **transmission**, but the same idea applies to **storage** (e.g. saving data to a file or database in a standard format).

---

## 4. Focus on the most-used technologies

Backend is a huge field with hundreds of technologies, and it's impossible to study them all. This series picks the **most widely used** option in each area. Once you have experience with that, you can learn the alternatives over your career.

| Area | Options that exist | What this series uses |
| --- | --- | --- |
| Client–server communication | HTTP, WebSockets, gRPC… | **HTTP / REST APIs**, still the most common |
| Databases | **Relational:** PostgreSQL, MySQL, SQLite · **Non-relational:** MongoDB, DynamoDB (AWS) | **PostgreSQL**, very popular and a common first choice for startups and enterprises |
| Serialization standards | JSON, XML, YAML, Protocol Buffers… | **JSON** |

---

## 5. Types of serialization standards

| Kind | Examples | Characteristics |
| --- | --- | --- |
| **Text-based** | **JSON**, **XML**, **YAML** | Human-readable. You can open and read them. |
| **Binary** | **Protocol Buffers** ("protobuf", the most popular), and others | Not human-readable, but compact and fast. |

Not all of these are typically used for HTTP client–server communication. XML and YAML are more often used for things like configuration, but they're all serialization formats.

The creator's rough estimate: JSON is used around **80% of the time** for client–server communication. So the rest of this lesson focuses on JSON.

---

## 6. JSON

**JSON** stands for **JavaScript Object Notation**.

- It looks very much like a JavaScript object, which explains the name.
- But it is **not limited to JavaScript**. Nearly every language can read and write it.
- Where you'll find JSON:
  - HTTP / REST API requests and responses (the focus here),
  - **configuration files**,
  - **log files**: a popular format for logging application or server data while it runs.
- One of its biggest strengths is that it's **human-readable**.

### A typical JSON object

```json
{
  "id": 1,
  "name": "Ana",
  "isActive": true,
  "skills": ["Go", "SQL"],
  "address": {
    "country": "India",
    "phone": 3456
  }
}
```

### The rules

1. The object **starts with `{`** and **ends with `}`**.
2. **Keys must be strings in double quotes**, e.g. `"name"`. No other type can be a key, and single quotes aren't allowed.
3. **Values** can be:

| Type | Example |
| --- | --- |
| String (double quotes) | `"India"` |
| Number | `3456`, `19.99` |
| Boolean | `true` / `false` |
| Array | `["Go", "SQL"]` |
| Object (nested) | `{ "country": "India" }` |

4. A **nested object** follows exactly the same rules: braces, double-quoted string keys, and values of the types above.

(JSON also has a `null` value for "nothing", which the lesson's roadmap mentions as a common source of errors.)

### Common mistakes (illustrative)

```text
{ name: "Ana" }        ✗ key not in double quotes
{ 'name': 'Ana' }      ✗ single quotes
{ 1: "Ana" }           ✗ key is not a string
{ "name": "Ana" }      ✓
```

---

## 7. What the demo showed

Using **Burp Suite** to inspect traffic (the same books demo as [lesson 06](../06%20Routing/06%20Routing.md)):

**Request**: `POST /api/books` with a JSON body:

```json
{ "id": 3, "title": "Some Title", "author": "Some Author" }
```

The braces, the double-quoted string keys, and the number and string values all follow the JSON rules.

**Response**: JSON again: an object with one key whose value is an **array** of book objects:

```json
{
  "data": [
    { "id": 1, "title": "…", "author": "…" },
    { "id": 2, "title": "…", "author": "…" },
    { "id": 3, "title": "Some Title", "author": "Some Author" }
  ]
}
```

The server **deserialized** the request JSON, used the ID and other fields, added the book, and **serialized** the updated list back into JSON. The client **deserialized** that response and **rendered** the books on the page.

(The values above are placeholders; the demo's exact titles weren't recorded in these notes.)

The client here was JavaScript, but it could just as easily have been PHP or anything else. The server could be any language too. JSON is the shared language between them.

---

## 8. Summary

Serialization and deserialization isn't a big set of concepts. It's a **phenomenon** that is happening all the time in the backend world, and you need to know it exists:

1. The client **serializes** its data into a standard format (usually JSON) and sends it.
2. The server **deserializes** it into its own types, understands it, and runs the business logic.
3. The server **serializes** its response into the same format.
4. The client **deserializes** it and uses it.

This is what makes data understandable **across languages and domains**.

## Key takeaways

- Clients and servers are often written in **different languages** with incompatible data types.
- They agree on a **common format** (a serialization standard) to exchange data.
- **Serialize** = native data → common format. **Deserialize** = common format → native data.
- Backend engineers work at the **application layer**: JSON in, JSON out. The network handles everything below.
- Formats are **text-based** (JSON, XML, YAML: readable) or **binary** (Protocol Buffers: compact and fast).
- **JSON** is the most common for HTTP APIs: `{}`, double-quoted string keys, values that are strings, numbers, booleans, arrays, or nested objects.

## Review questions

1. Why can't a Rust server directly use a JavaScript object sent by the browser?
2. Define serialization and deserialization in your own words.
3. Walk through the four conversion steps in a full request–response cycle between a JavaScript client and a Rust server.
4. As a backend engineer, which OSI layer do you work at? What happens to your JSON below that layer?
5. What are the two main categories of serialization formats? Give examples of each and one advantage of each.
6. What does JSON stand for? Name three places JSON is used.
7. List the rules for writing a valid JSON object.
8. Which of these are valid JSON, and why? `{ "a": 1 }`, `{ a: 1 }`, `{ 'a': 1 }`, `{ "a": { "b": [1, 2] } }`
9. In the books demo, where did serialization and deserialization each happen?
10. Besides network transmission, what else can serialization be used for?

---

## Source

- [7. Serialization and Deserialization for backend engineers](https://www.youtube.com/watch?v=vzg90tY3uM0&list=PLui3EUkuMTPgZcV0QhQrOcwMPcBCcd_Q1). Written from the video's auto-generated transcript. Format names were corrected from mis-transcriptions (YAML, Protocol Buffers). One more binary format was named in the transcript, but it wasn't clear which, so it's left out. The note about JSON's `null` value and the "common mistakes" examples are additions for clarity. The JSON snippets are illustrative; the demo's exact values weren't recorded. The "80%" figure is the creator's rough estimate.

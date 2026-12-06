---
tags:
  - it-careers
  - web
  - api
  - http
  - databases
  - beginner
source: "I Bet Nobody Explained Real Developer Life in IT Like This (3-Hour Course)"
created: 2026-11-11
status: evergreen
---

# 03 — How a Website Works

Part of [Real Developer Life in IT](README.md). Previous: [02 — Computers, Operating Systems and the Command Line](02%20Computers%2C%20Operating%20Systems%20and%20the%20Command%20Line.md). Next: [04 — Programming Basics](04%20Programming%20Basics.md).

## Summary

When you load a website, **DNS** turns the name into an address, the browser sends an **HTTP request** to a server, and a **response** comes back. An application has four main pieces: the **frontend** (what users see), the **backend** (server-side work), the **API** (the agreed way they talk) and the **database** (where data is stored). Every response carries a **status code**, which tells you quickly where a problem is. Websites and mobile apps are different **clients** that can share the same backend.

## What happens when you open a website

1. You open a browser (Chrome, Safari) and type an address like `example.com`.
2. The browser has to find the server that hosts that site. **DNS (Domain Name System)** translates the domain name into an **IP address**, the number computers use to find each other. Remember: **humans use names, computers use addresses.** (More detail: How DNS Works.)
3. The browser sends an **HTTP request** to that server, for example "give me the homepage". **HTTP** (HyperText Transfer Protocol) is the set of rules browsers and servers use to talk.
4. The server decides what to do. It might return an HTML page, fetch some data, or check whether you're logged in.
5. The server sends back a **response**, which can contain HTML, CSS, JavaScript, images or data.
6. The browser uses those files to display the page.

In short: **you request something, a server processes it, you get a response.**

You can watch this yourself. Every browser has **Developer Tools** (often opened with F12), and the **Network tab** lists every request a page makes.

### The website isn't all on your laptop

The browser displays and runs the **frontend**. The **backend** may run on a completely different machine, often in the cloud. So when someone says "the website isn't working", the problem could be in the browser, the network, the backend, or somewhere else. That's why developers need to understand how the pieces communicate.

## Frontend and backend

Example: an online shop where you browse products, search, add to cart and order.

| | **Frontend** | **Backend** |
|---|---|---|
| Where it runs | in the user's browser (or app) | on the server |
| Responsible for | what appears on screen, what happens on click, how the page reacts, how data is displayed | processing requests, applying **business rules**, accessing data, talking to other systems |
| Common technologies | HTML, CSS, JavaScript; frameworks like React, Angular, Vue | many languages (for example Java, C#, Python, JavaScript) |

**Business rules** (business logic) are the rules specific to how the company works, such as "an order can't be placed if the item is out of stock."

Example, clicking **Add to Cart**:

- The **frontend** knows you clicked the button.
- The **backend** checks the product, checks it's available, calculates the price and saves the cart.
- The **frontend** shows the result.

They're not two separate worlds. They **work together through APIs**. A frontend developer doesn't need to know every backend technology, and the other way round, but both must understand how their work connects:

- If the frontend sends the wrong request, the backend may reject it.
- If the backend returns the wrong data, the frontend may display it incorrectly.

## APIs

An **API (Application Programming Interface)** is a defined way for one piece of software to communicate with another. Frontend developers use APIs, backend developers build them, QA engineers test them, and cloud services talk through them constantly.

**Restaurant analogy:** you read the menu and tell the waiter your order. The waiter takes it to the kitchen and brings back the food. You never go into the kitchen. You use the interface you're given (the menu and the waiter). An API works the same way.

Example: the frontend needs a product list.

1. The frontend sends a request to a backend API **endpoint** (a specific address the API answers at) that means "give me the products".
2. The backend processes it and gets the data.
3. It sends back **structured data**: a list of products, each with an ID, name and price.
4. The frontend displays the products.

Key idea: **an API is a contract between systems.** It defines how one piece of software can ask another for something.

APIs aren't only for frontend ↔ backend:

- a payment system talks to a shopping app through an API
- a weather app requests data from a weather service
- a mobile app uses the same backend as a website

## Status codes: find the problem fast

Every response has a three-digit **status code**, the backend's short answer to "how did that go?" You only need a handful:

| Starts with | Meaning | Common examples |
|---|---|---|
| **2xx** | it worked | **200 OK**: here are the products you asked for |
| **3xx** | look somewhere else | **301 / 302**: redirect, the page moved |
| **4xx** | *the caller* got something wrong | **400** bad (malformed) request · **401** not logged in · **403** logged in but not allowed · **404** not found |
| **5xx** | *the backend* got something wrong | **500** generic server crash · **502 / 503** server down or overloaded |

Example conversation:

```http
GET /api/products

200 OK
[
  { "id": 1, "name": "Coffee Mug", "price": 12.99 }
]
```

(The product values are made up for illustration.) The response body is **JSON (JavaScript Object Notation)**, a simple text format for structured data. The frontend turns it into a product card on screen.

### Using the status code to find the problem

"The website isn't working." Where's the problem?

| What you see | Most likely problem area |
|---|---|
| the request never left the browser | **frontend** |
| it came back with a **4xx** | the **frontend probably sent the wrong thing** |
| it came back with a **5xx** | the **backend broke** |
| it came back **200** but the screen is wrong | the **frontend is displaying the data wrongly** |

One number tells you which situation you're in before you touch any code.

## Databases

You create an account, close the browser, and come back tomorrow. The account is still there because it was saved in a **database**, a system that stores and manages data so applications can retrieve and work with it.

Typical flow:

- the **frontend** collects the user's input,
- the **backend** processes the request,
- the **database** stores or returns the information.

Login example: the frontend sends your details → the backend checks them against stored account data → if they're correct, the backend responds and the frontend shows your dashboard.

Databases store things like users, products, orders and other business data. Two main families:

| Type | Examples | How data is stored |
|---|---|---|
| **Relational (SQL)** | MySQL, PostgreSQL, SQL Server | structured data in **tables** (rows and columns) |
| **NoSQL** | MongoDB | other data models; often chosen for particular data shapes or scaling needs |

Important distinction: **your backend code is not the permanent storage. The database is a separate system.** This matters in real jobs:

- "My order disappeared": the problem might be in the frontend, the backend *or* the database.
- "The app is slow": the database could be part of the cause.

## Websites vs mobile apps

A website on your laptop and the app on your phone may look different (layout, buttons, phone-only features), but **both can talk to the same backend.**

Example: you add an item to your cart on your laptop, open the phone app, and the item is already there. Both **clients** (programs that use a server's services) use the same backend and the same account data.

| Client | Possible frontend technology |
|---|---|
| website | React (or similar) |
| mobile app | Swift (iOS), Kotlin (Android), or cross-platform frameworks like Flutter or .NET MAUI |

You might join a frontend, backend or mobile team. The technologies differ, but the architecture is connected.

**The four pieces:** the frontend displays the experience, the backend processes requests, the API connects systems, and the database stores data.

## Review questions

1. What does DNS do, and why is it needed?
2. Describe the request → process → response cycle for loading a homepage.
3. Where can you watch every request a page makes?
4. What is the frontend responsible for, and what is the backend responsible for? Use "Add to Cart" as an example.
5. Explain an API using the restaurant analogy. Why is an API called a "contract"?
6. What do 200, 301, 401, 403, 404, 500 and 503 mean?
7. A request returns **200** but the page shows the wrong price. Where do you look first? What if it returns **500**?
8. What's the difference between relational and NoSQL databases?
9. How can a cart added on a laptop appear in the phone app?

## Source

- *I Bet Nobody Explained Real Developer Life in IT Like This*, Module 3, about 12:42–26:39. Written from the transcript you provided. The example JSON values and the F12 shortcut were added to these notes.

## Related notes

- How the Internet Works
- How DNS Works
- [What Is a Backend](../backend-from-first-principles/03%20What%20Is%20a%20Backend/03%20What%20Is%20a%20Backend.md)
- [HTTP for Backend Engineers](../backend-from-first-principles/05%20HTTP%20for%20Backend%20Engineers/05%20HTTP%20for%20Backend%20Engineers.md)
- [REST API Design](../backend-from-first-principles/11%20REST%20API%20Design/11%20REST%20API%20Design.md)
- [Databases with Postgres](../backend-from-first-principles/12%20Databases%20with%20Postgres/12%20Databases%20with%20Postgres.md)

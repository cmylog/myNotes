---
tags:
  - system-design
  - architecture
  - mvc
  - three-tier
  - beginner
source: "Introduction to System Design - MVC and Three-Tier Architecture (video transcript supplied by the reader)"
created: 2026-12-19
status: evergreen
part: 1
---

# 01 — Introduction to System Design: MVC and Three-Tier Architecture

## Main idea

Software doesn't arrive as a single box. Behind the page or app a user sees, there is **code organized into roles**, **systems running on one or more computers**, and **decisions about where data lives**. This series starts from zero and builds up to designing backends that can serve millions of users. The first lesson gives the vocabulary and two starting points:

- **MVC (Model–View–Controller)** — a *design pattern* for organizing the code inside one application.
- **Three-tier architecture** — a *software architecture* that places the front end, the back end, and the database in separate services on separate machines.

The most useful thing to notice early is that these are **different levels of thinking**.

| Level | Name | What it organizes | Central question |
| --- | --- | --- | --- |
| Code inside one project | **Design pattern** (e.g., MVC) | Files, classes, functions, responsibilities | "How do I keep this codebase from becoming one giant file?" |
| Interaction between systems | **Software architecture** (e.g., three-tier, monolith, microservices) | Services, servers, databases, network boundaries | "What separate systems exist, and how do they talk to each other?" |
| Solving a stated problem end to end | **System design** (e.g., "notify millions of users") | The whole solution: databases, backend services, front ends, trade-offs | "How would we build a system that solves this specific problem?" |

The talk's running example is a website that returns a list of users. The same MVC code can live in **one giant application on one server** (a **monolith**) or be split across **separate front-end, back-end, and database services** (three-tier). The code pattern stays similar; the architecture changes what runs where.

> **A note on the word "design."** In this series, *design* does **not** mean visual design — colors, logos, fonts, or layout. It means how the parts of a system are structured and how they fit together: databases, APIs, services, and servers.

> **What is left out:** opening and closing promotions for the speaker's mind map, mentorship program, and channel are omitted. Technology names are examples, not requirements; they will age faster than the concepts.

---

## 1. What an application looks like from each side

A **software application** (or just **app**) is any piece of software. It can be a website, a mobile app, a desktop program, or a backend service — the word doesn't automatically mean "mobile app."

Draw the app as a square. From the **user's** side, that square is all there is:

```text
You (user) ──────▶ [   the application   ]   "It works; I have no idea what's inside."
```

The user doesn't care what runs behind the scenes, and that's desirable: good systems hide their complexity. We are going to do what engineers do — zoom in and ask what could be inside that square.

The talk uses a **website** as the example application. Inside that square, code is divided into sections for organization. As a developer, you need a sense of how to structure things and where to put what. That is where design patterns come in.

---

## 2. The three terms: design pattern, architecture, system design

These words are often used loosely, so pin them down first.

### Design pattern — how code is organized inside a project

A **design pattern** is a reusable way to organize the code in an application: which responsibilities go into which files, classes, or sections, and how those sections interact. The goal is to avoid one enormous file with an endless pile of functionality in it.

The classic example used throughout this series is **MVC** — **Model–View–Controller** — which splits an application into three roles:

- the **model** handles data and the database,
- the **view** handles presentation,
- the **controller** coordinates between the two.

A design pattern describes **logical** sections inside one codebase. Those sections are usually just folders, files, functions, or classes. They are not yet separate machines.

### Software architecture — how separate systems work together

**Software architecture** operates at a larger scope. It asks how different **systems** interact to form a larger solution:

- Where is the data stored?
- Which kind of database is used?
- Is the database running locally or in the cloud?
- Is there a caching layer? What does it sit in front of?
- Which parts are separate programs, and how do they reach one another?

A **service** here means a separately running piece of software with its own responsibility — for example, a front-end server, a back-end server, or a database server. Architecture decides how many services exist and who talks to whom.

An architecture can also follow recognized **patterns**. The first one this series covers is the **three-tier architecture**, which splits presentation, application logic, and data into three separate tiers. It looks similar to MVC on the surface, but it is not the same thing: MVC organizes code; three-tier arranges running services.

### System design — solving a problem from end to end

**System design** is the process of taking a specific problem and working out a complete solution. The talk's example:

> We have a massive messaging app. We need to send millions of notifications to all of our users. How do we do that?

Answering that is a system-design exercise. You gather requirements, choose components, and produce an **architecture**: which databases, which backend services, which front ends, how they connect, and why. Along the way you might choose a design pattern inside one service, but at the system-design level the focus is usually on the larger pieces, not on folder structure.

### How the three relate

```text
System design   →  solves a problem; produces an architecture
Architecture    →  picks services and how they communicate
Design pattern  →  organizes the code inside each service
```

A useful check: **the same design pattern can be used in different architectures.** MVC can run in one monolith on one computer, or its logic can sit inside a backend service in a three-tier setup. Choosing MVC does not force you into a particular architecture — and choosing an architecture does not tell you how to name your files.

The series as a whole focuses mostly on the architecture and system-design levels: common problems, common solutions, and how an app scales from one user to millions.

---

## 3. MVC in detail: following one request

Start with the simplest setting: a **single application** in a **single project** (one repository) handling a website.

### The cast of characters

| Piece | Responsibility | Example in the walkthrough |
| --- | --- | --- |
| **Client** | The user's browser or device that sends a request and displays the response | Browser asking for a users page |
| **Router** | Reads the request path and method, and chooses which function handles it | `GET /users` → `getUsers` |
| **Controller** | Coordinates the work for one request: asks the model for data, then passes it to the view | `getUsers` function |
| **Model** | Represents data and knows how to fetch or save it; communicates with the database | `User` model, `User.getAll()` |
| **View** | Presents the data as something a person can see — here, HTML and CSS | Users page template |
| **Database** | Stores the actual data | PostgreSQL table of users |

A few definitions:

- A **request** is a message from the client asking the server to do something. In HTTP, `GET` means "read something," and `/users` is the **path** naming the resource.
- **HTML** is the markup language that defines page structure (headings, lists, links). **CSS** describes how those elements look.
- An **ORM** (object-relational mapper) is a library that lets code call functions like `User.getAll()` instead of writing raw SQL. The model's job is the same either way: get the data from the database.
- **SQL** is the language used to query a relational database.
- The **response** is what the server sends back; for a web page it includes the HTML/CSS the browser renders.

### The full flow, step by step

Suppose the user asks for the list of all users. The request is `GET /users`.

1. **The user makes the request.** Their browser sends `GET /users` to the application.
2. **The router matches the path.** The router associates `GET /users` with a function in the controller — call it `getUsers`.
3. **The controller coordinates.** `getUsers` runs. It needs the user information, so it calls the model, for example `User.getAll()`.
4. **The model queries the database.** The model fetches the rows from the users table (through an ORM or hand-written SQL) and turns them into a list of user objects in code.
5. **The model returns the data.** The controller receives the list of users.
6. **The controller hands the data to the view.** The view's job is presentation: take the user data and put it into HTML and CSS.
7. **The view produces the page.** The generated HTML/CSS — with the user information embedded — goes back to the controller.
8. **The controller sends the response.** The client receives the HTML and CSS and the browser displays the page with the users in it.

### The same flow as a diagram

```mermaid
flowchart LR
    U[Client<br/>GET /users] --> R[Router]
    R --> C[Controller<br/>getUsers]
    C --> M[Model<br/>User.getAll]
    M --> DB[(Database)]
    DB --> M
    M -->|list of user objects| C
    C --> V[View]
    V -->|HTML + CSS| C
    C -->|response| U
```

### A note about APIs

The talk points ahead: instead of generating HTML and CSS, the controller could return **JSON data** — structured text such as a list of user objects — for an **API**. Then a different client (a mobile app, another service, or a JavaScript front end) could present it however it likes. The flow is otherwise the same: route → controller → model → data → back to the client. Returning JSON for an API is the natural next step toward a separate front end.

### Why split the code at all?

Without a pattern, a small website can end up with everything in one place: routing, database queries, and page generation tangled together. Splitting responsibilities gives each part a clear job:

- database details stay in the model,
- request handling stays in the controller,
- markup stays in the view,
- and the router maps addresses to handlers.

The sections are **logical components**: files, classes, or folders inside the same project. They can call each other directly, with ordinary function calls, because they live in one program on one machine.

---

## 4. Naming the simplest setup: the monolith

Put all of that MVC code in **one repository**, deploy it as **one application**, and run it on **one server**. That one computer now does everything:

- handles the web requests and responses,
- runs the application functionality (routing, controller, model, view),
- and hosts the database.

It is simultaneously a **web server** and a **database server**. The simplest structure you can build; the talk's name for it is a **monolith** — everything in one giant application.

### What makes a monolith attractive

- **Simplicity.** One codebase, one deployment, one place to look. There is no network boundary between the router, controller, and model; they call one another in the same process.
- **No communication problems between components.** You don't have to design how the view finds the back end, or how the back end finds the database server, because they all share one machine.
- **Fast to start with.** It is an appropriate beginning for a small app, a prototype, or learning.

### Where the monolith runs into trouble

- **The codebase bloats.** One application accumulates every feature. It becomes harder to keep organized and up to date.
- **You cannot scale components independently.** If the view or the controller layer needs more capacity, you can only grow the whole application together. You cannot add a second server just for the view.
- **Everything fails together.** If one part brings the single server down, the whole site — database included — is unavailable. The talk's later scaling lessons build on this problem.

### Monolith versus microservices — a spectrum, not a switch

The alternative path is to split components out into **dedicated services**:

- First, take one section — the talk suggests the front end/view is the most obvious candidate — and run it as its own application. The original application still does routing and coordination for the back end.
- As the product grows, keep splitting more responsibilities into their own services. A setup built from many small, independently running services is a **microservice architecture**.

| | Monolith | Microservices |
| --- | --- | --- |
| Structure | One application doing everything | Many small services, each with one responsibility |
| Communication | Normal function calls inside one program | Network calls between separately running services |
| Scaling | Scale the whole application together | Scale each service independently |
| Main strength | Simplicity; nothing to coordinate across the network | Independent scaling and independent deployment |
| Main cost | Bloated code; no fine-grained scaling | More connection points, more network failures, more coordination work |

The key advice from the talk is to avoid treating this as black and white:

- **Too many microservices** is over-engineering. The complexity of keeping many services communicating — and of operating them all — can be worse than the problems it was meant to solve.
- **Too monolithic** is also bad: one giant service that can't be scaled in pieces and becomes hard to maintain.

Most real systems land somewhere on the **spectrum** between a single monolithic service and a swarm of microservices, with a handful of larger services that make sense for the product. This series comes back to finding that balance; for now, all that matters is that a single application on a single server is the baseline.

---

## 5. Three-tier architecture: the first real split

MVC gave us useful role boundaries inside the code. The next step is to take those boundaries and make some of them **separate services on separate machines**.

A **tier** is a layer of the architecture with a distinct responsibility. In a **three-tier architecture**, the three tiers are:

| Tier | Role | Typical responsibility |
| --- | --- | --- |
| **Presentation** (front end / view) | Show things to the user | HTML, CSS, JavaScript; a front-end library such as React |
| **Application / logic** (back end) | Handle requests and business rules | Router, controller, model logic; an API |
| **Data** (database) | Store and retrieve data | A database server such as PostgreSQL |

Two important clarifications before the walkthrough:

- **Three tiers are two applications you write plus a database you run.** You write the front end and the back end; the database is existing database software configured on its own machine. That is why the talk says "two applications across three services."
- **Three tiers do not mean three programming languages or three frameworks.** You could write both front end and back end in JavaScript, or the back end in Python, Go, or TypeScript. The architecture is about separation of services, not language choice.

### The change from the monolith, step by step

Start from the single-application version (router, controller, model, view, and database all on one computer and split the pieces out.

#### 1. Move the database to its own server

The very first change is to give the database its own machine (`database server`). In the application code, the only adjustment is the **connection string** — the text that tells the model how to connect to the database: its address, database name, credentials, and so on. Instead of pointing at a local database, it points at the separate computer.

The model still calls `User.getAll()` the same way; the controller still calls the model; the model now talks over the network to the database server.

#### 2. Keep the back end as its own service

The router, controller, and model logic stay together in the **back-end** application. That service handles incoming requests from the front end, routes them, talks to the model, and returns data. It no longer needs to include the view.

#### 3. Split the view out as its own application

The view becomes a **front-end application** on its own. In the talk's description, this is the web front end responsible for HTML, CSS, and JavaScript, commonly built with a **front-end library or framework** such as React. It requests data from the back end when it needs it, instead of the back end generating the whole page.

### The request flow in three tiers

Now a request travels differently:

1. The user, on a computer or phone, makes a request. It goes to the **front end** first — not to the monolithic server.
2. The front end requests the data it needs from the **back end**.
3. The back-end router matches the request to a controller function.
4. The controller asks the model for the data.
5. The model queries the **database server**.
6. The database returns rows; the model returns objects to the controller; the controller returns the data to the front end.
7. The front end displays the data in HTML, CSS, and JavaScript and sends the result back to the user.

```mermaid
flowchart LR
    U[User / device] --> FE[Front end<br/>HTML, CSS, JavaScript]
    FE -->|request data| BE[Back end<br/>router, controller, model]
    BE --> DB[(Database server)]
    DB --> BE
    BE -->|data| FE
    FE -->|page / response| U
```

### Server-side rendering versus front-end rendering

There is a small but important detail in how the talk describes the view. In the monolith version, the back-end view turns data into HTML/CSS and sends a finished page. In the split version, the front end is a separate application that displays data in HTML/CSS/JavaScript.

In everyday terms:

- **Server-side rendering** means the back end builds the HTML the browser receives. That is the original MVC flow, usually using a **view engine** in the back-end language.
- **Front-end rendering** means the back end sends data (very often **JSON** over an API) and the front-end application builds the interface in the browser. That is what a library such as React is for.

Either can be described as "the view formats the data." The architecture question is **where that formatting code runs** — on the back-end server or in the browser. This is a common point of confusion; keep the layers separate in your head:

```text
Data lives in:        database tier
Data is served by:    back-end tier (through the model and controller)
Data is presented by: front-end tier (the view)
```

### What the code change looks like in practice

The talk summarizes the change as modest:

- **New front-end application.** Pull the view into its own project built with a front-end library; have it call the back end when it needs data.
- **Back end stays mostly the same.** It serves data (for example as JSON) instead of full HTML pages.
- **Model connection string changes** to point at the database's new location.
- **Database service** runs independently; you don't write it, you configure and run it.

### Example technologies for each tier

The names are examples of roles, not a required stack:

| Tier | What you might use | Talk's example | Other common choices |
| --- | --- | --- | --- |
| Front end | JavaScript plus a UI library | React | Vue, Svelte; TypeScript with React |
| Back end | A language plus a web framework | Python with Django | TypeScript (Node.js), Go with its standard library or a framework |
| Database | Relational database storing tables | PostgreSQL | MySQL, SQL Server, and others |

You don't need to pick the same language in each tier. A TypeScript/React front end talking to a Go back end on PostgreSQL is a perfectly normal combination. The important thing is knowing which tier a piece of code belongs to.

### Where the tiers are hosted

The talk uses Amazon Web Services (AWS) to make the deployment picture concrete:

| Tier | AWS example | What it is |
| --- | --- | --- |
| Front end | **S3** | Object storage that can serve static website files |
| Back end | **EC2** | Virtual servers you rent and run your application on |
| Database | **RDS** | A managed relational database service |

The reason teams use a cloud provider is that it handles the hardware, networking, and much of the operational burden, and offers reliability, uptime, and scaling options. In exchange, you pay for the resources you use. The examples illustrate the pattern (a place for each tier); other providers and self-managed servers exist, and names and services change. What matters is the idea: **each tier runs as its own service, reachable over a network.**

---

## 6. Why split into tiers? The scaling conversation

The main benefit of the three-tier arrangement is that **each tier can be scaled on its own**.

Suppose the back end is the bottleneck: more users are calling the API than one back-end server can handle. With a monolith, you'd have to scale the entire application. With separate tiers, you can add more back-end servers without duplicating the database or front-end code.

But splitting introduces a new set of questions — this is the recurring theme of the series:

- **Which server does the front end talk to?** If there are now several back-end servers, the front end needs to know how to reach them and what to do if one is down. The answer starts with a **load balancer** — a component that receives requests and distributes them across several servers. The detail belongs in a later video; here, just note that it is a *new* problem created by the split.
- **How do you scale the database?** A database server can become the bottleneck too. Scaling it independently is possible, but it brings its own complexities (replication, read replicas, partitioning, caching — covered later).
- **More network calls means more failure points.** In a monolith, a call to the model is a function call. In three-tier, it is a network request that can time out or fail. Later lessons cover reliability and caching.

None of that makes splitting wrong. It is the trade-off: **boundaries buy independent scaling and separation of concerns; they cost coordination and operational complexity.**

### What this means for a real project

The talk gives direct advice at the end:

- Running everything — app and database — on a single server is **pretty uncommon for any meaningful real application**. Start with a **three-tier architecture** as the realistic minimum.
- Learn the **basics** of view engines and server-rendered templates for whatever backend language you choose, because the concept helps you understand MVC and older codebases.
- Then, for real applications, plan on a **dedicated front-end application** (a front-end library such as React) talking to a backend, with the database on its own service.
- Add microservices only as the product and team justify them. Don't start with thirty services because a blog post said so.

---

## 7. View engines: what the "view" can look like

A **view engine** (also called a template engine) is a tool provided in a backend language that produces HTML using backend code and data. Instead of concatenating strings by hand, you write a template file and fill in values.

Examples named in the talk:

- **Razor Pages** (in .NET),
- **Pug** (in Node.js),
- and equivalents in other backend languages.

A template can be as simple as a page that repeats one row for each user in a list. Its role in MVC is straightforward: the controller passes data, the view engine embeds the data into HTML/CSS, and the result is sent to the browser.

The talk's recommendation is not "ignore server-rendered pages forever," but:

1. Learn **just enough** about creating one view and using a view engine to understand how the view role works.
2. Don't build your whole career on backend templates from the previous generation; move to a **dedicated front-end application** early, because that is how most real applications are structured today.

Server-side rendering remains a legitimate choice for many sites and for performance reasons, but for a new developer the front-end/back-end split is the structure worth recognizing first.

---

## 8. Putting it together: one code pattern, two architectures

The same MVC responsibilities appear in both setups; only their **location** and **communication** change.

| Aspect | Monolith (single server) | Three-tier architecture |
| --- | --- | --- |
| **Repositories** | One | Front end and back end as separate projects (database is configuration) |
| **Applications** | One | Two: front end and back end |
| **Services / servers** | One computer does everything | Three: front end, back end, database |
| **Request target** | The single server | The front end first, then the back end |
| **Data access** | Model queries a local database | Model queries the database over the network |
| **View** | Inside the same app (often server-rendered HTML) | Separate front-end app (often renders JSON data in the browser) |
| **Scaling** | Scale the entire application only | Scale each tier independently |
| **Complexity** | Low to start; grows into a bloated codebase | More moving parts; network calls and load balancing can be needed |
| **Best fit** | Learning, prototypes, tiny apps | The realistic starting architecture for real applications |

The final mental model is four sentences:

1. **Design patterns** shape the code inside a project; **MVC** separates data, presentation, and request handling into model, view, and controller.
2. **Architecture** shapes the running system; a **monolith** puts everything on one server while a **three-tier** setup runs the front end, back end, and database as separate services.
3. **System design** is solving a problem end to end; the output is a chosen architecture with reasons for each choice.
4. **Splitting things up is a trade-off**: it enables independent scaling and cleaner responsibilities, but adds network communication and operational complexity — so settle in the middle rather than at either extreme.

The series continues from here with scaling an application from **one user to millions**, adding more servers, load balancing, caching, and the other tools that make a system support real traffic.

---

## Common mistakes and beginner tips

- **Mixing up the three terms.** If you're naming folders and functions, you're at the design-pattern level. If you're naming servers and databases, you're at the architecture level. If you're given a problem like "send millions of notifications," you're doing system design.
- **Assuming MVC means three servers.** MVC is a code pattern; all three roles can live on one machine. Three-tier is a separate architectural choice.
- **Thinking "three-tier" means three languages or frameworks.** It means three responsibilities; you can reuse the same language across tiers.
- **Forgetting the database is a service.** You don't write the database application, but it runs independently and needs to be hosted, secured, backed up, and sized.
- **Jumping straight to microservices.** Splitting early creates coordination problems before you have the traffic to justify them. Let the need drive the split.
- **Staying monolithic because it is easy.** One giant server that cannot scale layers or be maintained is its own trap. The talk's advice is to start with three tiers.
- **Underestimating the new problems a split creates.** Once there are multiple backend servers, you need load balancing; once the database is separate, its scaling is its own topic. That is normal, not a sign the architecture is wrong.

---

## Review questions

1. In this series, what does "design" mean — and what does it not mean?
2. What is a design pattern, and what does it organize?
3. What is software architecture, and how does its scope differ from a design pattern?
4. What is system design? Use the messaging-app notification example.
5. Explain the relationship between system design, architecture, and design patterns using the "levels of thinking" table.
6. Can MVC run inside a monolith? Can it be part of a three-tier system? Explain.
7. What is the role of a router?
8. What is the role of a controller? Why is "coordinator" a good description?
9. What does the model do, and how does it get data from the database?
10. What is the view's job in the classic MVC flow? What does it pass back to the controller?
11. Walk through a `GET /users` request from browser to response, naming each piece that touches it.
12. What is an ORM, and why doesn't the choice between an ORM and raw SQL change the MVC roles?
13. What could the controller return instead of HTML and CSS? What kind of client would want that?
14. Define a monolith and list everything the single server does in the talk's example.
15. Why is a monolith attractive at first? Give two advantages.
16. Name two problems with a monolith as the application grows.
17. Compare monoliths and microservices on structure, communication, and scaling.
18. Why does the talk describe monolith–microservice as a spectrum instead of a binary choice?
19. What is a "tier" in architecture? Name the three tiers and each one's responsibility.
20. Why does the talk say a three-tier setup is "two applications and three services"?
21. Which single line of code changes when the database is moved to its own server?
22. In three-tier, what is the first stop for a user's request? How does that differ from the monolith?
23. What is the difference between server-side rendering with a view engine and front-end rendering with a library such as React?
24. Name example technologies and one AWS hosting example for each of the three tiers.
25. What is the main benefit of splitting into tiers?
26. Once there are several back-end servers, what new problem appears for the front end, and what component addresses it?
27. Give two other new problems introduced by separating the tiers.
28. What does the talk recommend as the architecture for a real application? Why not a single server?
29. What does a view engine do? Name two examples from the talk.
30. Why does the talk suggest learning only the basics of view engines, then moving to a front-end library?
31. **Apply it:** pick a small app idea (for example, a recipe-sharing site). Sketch its MVC pieces, then sketch a three-tier deployment: what runs in the front end, back end, and database, and what technology you'd use for each.
32. **Apply it:** a team wants to add a feature that needs more computing power on the back end only. Explain how the three-tier setup lets them respond, and which new component they will likely need.

---

## Glossary

| Term | Meaning in this note |
| --- | --- |
| **API** | An agreed interface for one program to ask another for data or actions; often served as JSON over HTTP |
| **Application (app)** | Any piece of software — a website, mobile app, desktop program, or backend service |
| **Architecture** | The arrangement of separate systems or services and how they interact |
| **Client** | The computer, browser, or device making requests and displaying responses |
| **Cloud provider** | A company renting computing resources (servers, storage, databases) over the internet |
| **Connection string** | Text describing how code connects to a database: address, name, credentials |
| **Controller** | MVC role that coordinates a request: calls the model and chooses what to do with the data |
| **CSS** | The language that describes how HTML elements look |
| **Design pattern** | A reusable way to organize code inside a project, such as MVC |
| **Django** | A Python web framework named as the talk's example back-end technology |
| **Front-end library** | A toolkit for building user interfaces in the browser; React is the example used |
| **HTML** | The markup language that describes the structure of a web page |
| **JSON** | A structured text format for data, commonly used by APIs |
| **Load balancer** | A component that receives requests and distributes them across several servers |
| **Microservices** | An architecture made of many small, independently running services |
| **Model** | MVC role responsible for data and talking to the database |
| **Monolith** | An application in which all functionality (and often the database server) runs together on one server |
| **MVC** | Model–View–Controller: a code design pattern splitting data, presentation, and request handling |
| **ORM** | A library that maps code objects to database tables and queries |
| **Router** | The part that maps a request path (such as `GET /users`) to a handler function |
| **Server** | A computer (or program) that receives requests and responds |
| **Service** | A separately running piece of software with its own responsibility |
| **SQL** | The query language for relational databases |
| **System design** | The process of solving a problem end to end and producing an architecture |
| **Three-tier architecture** | An architecture splitting presentation (front end), application logic (back end), and data (database) into separate tiers |
| **Tier** | A layer of an architecture with a distinct responsibility |
| **View** | MVC role that presents data to the user, producing HTML/CSS or a browser interface |
| **View engine** | A backend-language template system that generates HTML from data (e.g., Razor Pages, Pug) |

---

## Source

- Talk: *Introduction to System Design — MVC and Three-Tier Architecture*, transcript supplied by the reader with timestamps. Concepts are followed in the talk's teaching order.
- No public URL was supplied with the transcript, so the source is identified by title only.
- Opening and closing promotions (the speaker's mind-map resource, mentorship program, and channel calls to action) are omitted.
- Technology examples — React, Django, PostgreSQL, Razor Pages, Pug, and Amazon Web Services (S3, EC2, RDS) — are examples of the roles each tier can play, not endorsements or requirements. Names, products, and prices change.
- The `GET /users` request, the `User.getAll()` call, and the sample diagrams are teaching illustrations written for these notes, not code copied from the talk.
- The talk previews a following video on scaling from one user to millions; that topic is not covered here.

---

## Related notes

- Thinking Before Coding — deciding what to build and how the pieces should fit before writing code.
- [Backend from First Principles](../backend-from-first-principles/README.md) — the backend concepts (servers, databases, APIs) that this architecture organizes.
- Proxy vs Reverse Proxy vs Load Balancer — the load-balancing component mentioned when a back end grows to several servers.
- Day 1 — From Code to a Live App — turning an application into a running service on a server.
- Day 3 — Domains, DNS, HTTPS, and Reverse Proxies — how a request finds the right server over the network.
- Day 6 — Databases, Config, and Secrets — connection strings, configuration, and keeping database credentials safe.

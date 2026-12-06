---
tags:
  - backend
  - learning-path
created: 2026-11-03
status: complete
---

# 02 Walk the Path of a True Backend Engineer

Part of [Backend from First Principles](../README.md) · Previous: [01 Roadmap for Backend from First Principles](../01%20Roadmap%20for%20Backend%20from%20First%20Principles/01%20Roadmap%20for%20Backend%20from%20First%20Principles.md) · Next: [03 What Is a Backend](../03%20What%20Is%20a%20Backend/03%20What%20Is%20a%20Backend.md)

This short lesson sets expectations. Lesson 01 listed the *topics*. This one describes the *learning path*: three phases that build on each other, from ideas → code → full projects.

---

## 1. The big picture: three phases

```
Phase 1: Story & philosophy      → understand the ideas (this playlist)
        │
        ▼
Phase 2: Implementation          → the same ideas in real code (Node.js / Go)
        │
        ▼
Phase 3: Production-level projects → combine everything into complete systems
```

Each phase depends on the one before it. You learn *why* first, then *how*, then you *build*.

---

## 2. Phase 1 — Story and philosophy (this playlist)

This playlist tells the **story of backend engineering**:

- the **philosophies** behind it (why things are designed the way they are),
- the **big questions** a backend has to answer,
- the **inner workings** of each part,
- how different **components and machines work together**.

### Why start with ideas instead of code?

Every day, developers use tools that hide complexity from them:

| Tool | What it is | What it hides |
| --- | --- | --- |
| **Programming language** | e.g. JavaScript, Go | How the machine actually runs instructions |
| **Runtime** | The program that runs your code, e.g. Node.js | Memory management, event handling, system calls |
| **Framework** | A ready-made app structure, e.g. Express | Routing, request parsing, middleware plumbing |
| **Library** | Reusable code for one job, e.g. a database driver | The details of a protocol or service |

Hiding details like this is called **abstraction**. Abstractions are useful, because you don't have to rebuild everything yourself. But if you only know the abstraction, you don't understand what's going on underneath. Phase 1 shows the concepts these tools hide, so you can **appreciate** and reason about them.

### The goal: language-agnostic skills

**Language-agnostic** means "not tied to any particular language." These are skills that go beyond a single framework or library. Once you see the common patterns that every backend application shares and understand how they connect, you can recognize them in any language or ecosystem.

> **Example:** "Validate input before it reaches your business logic" is true in Express, Spring Boot, Rails, and Go. The syntax changes, but the principle doesn't.

---

## 3. Phase 2 — Implementation

Once the foundations are clear, it's time to see how the principles look **in actual code**. This is the point where you choose a language and its **ecosystem** (the language plus its tools, libraries, and community).

- Planned as **separate playlists**, in two versions:
  - **Node.js** (JavaScript)
  - **Go** (Golang)
- These two were chosen because they're the languages the creator uses every day and has first-hand experience with.
- Each principle gets a **deep dive** in that language. Most videos in Phase 1 will have a matching implementation video in Phase 2.

### Example: databases

| Phase 1 (concept) | Phase 2 (Node.js) | Phase 2 (Go) |
| --- | --- | --- |
| Databases, drivers, migrations, and related concepts | PostgreSQL with the **postgres.js** driver | PostgreSQL with the **pgx** driver |

A **database driver** is a library that lets your program connect to and talk to a specific database. Here, both drivers talk to the same database (**PostgreSQL**, often called "Postgres"). Only the language around them changes.

---

## 4. Phase 3 — Production-level projects

This is where everything comes together:

- the concepts (Phase 1),
- the language-specific deep dives (Phase 2),
- the philosophies.

You build **production-grade** projects from start to finish. *Production-grade* means good enough to run for real users, following **industry standards and best practices**. There will be several projects, and you can follow along with them.

---

## 5. The end goal

If you complete the journey (internalize the ideas and build the projects), you should be able to call yourself a **backend engineer** and build real systems that:

- **scale**: start at zero users and grow to a million;
- are **maintainable**: people can keep working on them over a long time.

These match the qualities from lesson 01: reliable, scalable, fault-tolerant, maintainable, efficient.

---

## 6. Key takeaways

- Learning happens in **three phases**: story and philosophy → implementation → production projects.
- This playlist is **Phase 1**. It's about concepts, not a specific language.
- Frameworks and libraries **abstract** (hide) many concepts. Understanding those concepts gives you skills that work in any language.
- Implementation will come later in **Node.js** and **Go**, mostly with one implementation video per concept video.
- The final aim is building systems that **scale** and stay **maintainable**.

## 7. Review questions

1. What are the three phases of the learning path, and what does each one focus on?
2. Why does the series start with concepts instead of code?
3. What is an abstraction? Name four kinds of tools that create abstractions in everyday backend work.
4. What does "language-agnostic" mean, and why is it valuable?
5. In the database example, what stays the same between the Node.js and Go versions, and what changes?
6. What does "production-grade" mean?
7. Which two qualities of a good system are named as the end goal of the journey?

---

## Source

- [2. Walk the path of a true backend engineer](https://www.youtube.com/watch?v=3qFjZbFRSAU&list=PLui3EUkuMTPgZcV0QhQrOcwMPcBCcd_Q1). Written from the video's auto-generated transcript. The Phase 2 and Phase 3 playlists were described as planned at the time of recording. These notes don't confirm whether they have been released.

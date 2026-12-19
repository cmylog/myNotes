---
tags:
  - system-design
  - architecture
  - reliability
  - databases
  - scalability
  - beginner
source: "Essential System Design Concepts You Should Know - System Design Tutorial (video transcript supplied by the reader)"
created: 2026-12-19
status: evergreen
part: 2
---

# 02 — Essential System Design Concepts: A Terminology Tour

## Main idea

Before designing real systems, it helps to know the vocabulary used to describe **running systems made of more than one computer**. This lesson is a **thousand-foot tour**: every term gets a working definition, a small example, and the reason it matters. None of them needs to be mastered yet; they become the shared language for the rest of the series.

The terms form a connected tree:

| Area | Questions it answers | Terms in this note |
| --- | --- | --- |
| **Foundations** | What changes when one computer isn't enough? | Distributed systems, node |
| **Staying up** | Is the service reachable when I need it? | Availability, the nines, high availability |
| **Working correctly** | Is the service actually doing its job properly? | Reliability |
| **Data across copies** | Do all users see the same thing? | Consistency, strong vs eventual, replication, clusters, read/write nodes |
| **Handling more load** | Can the app support more traffic? | Scalability, over-provisioning, vertical/horizontal scaling, elasticity |
| **Surviving failure** | What happens when one piece breaks? | Single point of failure, redundancy, fault tolerance |
| **Database fundamentals** | How does one database keep data trustworthy? | ACID, transactions, partitioning, sharding |
| **Easing the burden** | How do people avoid building all of this themselves? | Caching, managed and serverless cloud services |

One theme runs through the whole note: **every capability is a trade-off.** More nines cost more money and skill; strong consistency costs latency; more servers bring coordination problems. There is rarely a single "right" choice — only the choice that fits an application's needs.

> **What is left out:** opening and closing promotions (resource links, subscription request) and a brief off-topic aside are omitted. References to future deep-dive lessons are noted where the talk points ahead.

---

## 1. Distributed systems (distributed computing)

**Distributed computing** means running something across **multiple computers** that work together to produce a **single result**.

This is a general term. It is not limited to the back end or databases — any part of an application can run in a distributed way. Instead of placing your service on one computer, you run copies or parts of it on several computers, and those computers cooperate so that, to the user, it behaves like one service.

```mermaid
flowchart LR
    U[Client request] --> S[Service, seen as one unit]
    S --> A[Computer 1]
    S --> B[Computer 2]
    S --> C[Computer 3]
    A --> R[One combined result]
    B --> R
    C --> R
```

The immediate consequence is that **coordination becomes a problem**. When one computer does everything, calling another part of the program is an ordinary function call. When several computers are involved, they must communicate over a network — with delays, partial failures, and the risk of disagreement. Most of the terms that follow exist because of this:

- One computer can fail — what then? → **availability**, **redundancy**, **fault tolerance**.
- Multiple copies must agree — what do users see? → **consistency**, **replication**.
- Several computers can share load — how far can it grow? → **scalability**, **elasticity**.

Distributed systems are not automatically better. They are how you go beyond the limits of a single machine, at the price of added complexity.

---

## 2. Availability and "the nines"

### What availability means

**Availability** is the ability to access a service when you need it. A **highly available** system keeps serving requests even when a component fails.

In the three-computer example, one node going down does not necessarily stop the service. The request is routed to one of the healthy nodes instead of the failed one, and the remaining computers absorb the work. The service as a whole stays reachable. (Routing requests only to healthy nodes is typically the job of a **load balancer**, covered in a later lesson.)

```mermaid
flowchart LR
    R[Requests] --> LB[Routing]
    LB --> N1[Node 1 up]
    LB --> N2[Node 2 up]
    LB --> X[Node 3 down]
    LB -.->|not sent to failed node| X
```

### 24/7 is a goal, not a guarantee

The target is to be available 24 hours a day, 7 days a week. That is **impossible to guarantee**: hardware fails, software has bugs, power goes out. So availability is not binary ("up" or "down"); it is a percentage — how close to always-on can the service get?

People measure it in **nines**:

| Nines | Availability | Worst-case downtime per year |
| --- | ---: | --- |
| 1 nine | 90% | about **36.5 days** (10% of a year) |
| 2 nines | 99% | about **3.65 days** |
| 3 nines | 99.9% | about **8.8 hours** |
| 4 nines | 99.99% | under **1 hour** (about 53 minutes) |
| 5 nines | 99.999% | about **5.3 minutes** |
| 6 nines | 99.9999% | about **31 seconds** |

The talk spells out the first, second, and fourth rows; the other rows follow from the same arithmetic (each extra nine removes 90% of the remaining allowed downtime). These are **worst-case allowances** — a service "guaranteed at least 99%" isn't down 3.65 days every year; that is its maximum permitted outage.

### How many nines should you aim for?

- **4 nines (99.99%, less than an hour a year)** is a practical benchmark for many applications. A few minutes of downtime now and then that add up to under an hour a year is acceptable for a lot of products.
- **Some domains need more.** Medical systems, financial systems, and military systems may treat even an hour of downtime as unacceptable — a few minutes can matter. Those demand more nines (and the engineering that goes with them).
- **More nines get dramatically harder.** Low nines are easy to reach. Moving from five to six nines (each row landing in seconds per year) is much harder than moving from one to two.

### The cost curve

As availability target rises, cost and implementation difficulty rise **exponentially**:

- **Infrastructure cost** — redundant servers, databases, hosting, and monitoring all cost money.
- **Skill cost** — the engineering required to build and operate such a system is harder. If you are hiring developers who can do it, they cost money too.

The summary to hold onto: **more nines → higher availability, but more cost and more engineering challenge.** Decisions about availability are business decisions as much as technical ones.

---

## 3. Reliability

**Reliability** is a service's ability to **do what it is supposed to do** — correctly.

Availability asks: *"Can I reach it?"* Reliability asks: *"When I reach it, does it actually work?"*

A service can be online 99.999% of the time and still be unreliable: it is reachable, but it returns errors, computes the wrong answer, or runs database operations that lose data. That is a reliability problem, not an availability problem.

The talk's analogy:

> Imagine a friend who is **always available** — you can call or text and they respond immediately, every time. But when you need them to come over and help you move, they either don't show up or arrive and are useless. They are extremely available, but not reliable.

The terms separate cleanly:

| Question | Concept | Focus |
| --- | --- | --- |
| Can users access the service? | **Availability** | Reachability / uptime |
| Does the service behave correctly? | **Reliability** | Correctness / functional success |

### Why reliability is harder to measure

Availability has a neat number: a percentage of time. Reliability is more abstract. There is no universal "reliability nines" scale; instead, **you define what success and failure mean for your application**:

- What should the app be doing in each operation?
- What does a correct result look like?
- What counts as loss of data or wrong behavior?

It is possible to have very high availability and very low reliability at the same time. For a working system you need both, and reliability is usually specified in the language of the business ("no order may be lost", "a payment must never be charged twice"), not just as a percentage.

---

## 4. Consistency: everyone sees the same data

**Consistency**, in the distributed-systems sense, means **everybody sees the same data at the same time**.

### A single server is always consistent

If one server serves all the data, consistency is automatic. Every client asks the same machine and gets the same answer. Consistency only becomes a question when the data is **copied across multiple nodes** in a distributed system.

### Where inconsistency appears

Picture three database nodes, each holding a copy of the data, with different clients reading from different nodes.

1. A client updates user ID 5's name from **John** to **Caleb** through one node.
2. That node now has "Caleb." The change begins to copy over to the other two nodes.
3. One other node receives the change in time; a client reading there gets **Caleb**.
4. The third node has not received the change yet; a client reading there still gets **John**.

Three clients asking for the same user get three different pictures: **Caleb, Caleb, John**. The data is inconsistent. If someone asked, "Is this setup consistent?" the answer would be **no**.

Strong vs eventual consistency are the two ways systems handle this window, and each makes a different trade-off.

### Strong consistency

**Strong consistency** means a write (a change) is **available immediately on all nodes**.

How a system achieves it: the write is placed in a **pending** state and is not confirmed until every other node has received and applied it. Only then is the change committed.

- **Benefit:** no client ever sees a stale value. Everyone has the same data at once.
- **Downside:** it takes time. The write cannot finish until replication finishes, so the operation is slower.

### Eventual consistency

**Eventual consistency** means the change is **eventually** copied to the other nodes — not immediately.

How it works in practice: the write to the accepting node is confirmed immediately, and the data is sent out to the other replicas in the background. A client reading from a replica that hasn't caught up yet sees **stale data** — the previous value.

- **Benefit:** writes are fast. The system doesn't wait for all replicas before confirming.
- **Downside:** for a short period, different clients can see different answers, so the data is temporarily not trustworthy across nodes.

The name "eventual" is the promise: **if no new updates are made, the replicas will converge** — but there is no guarantee about *when*.

### Trade-off, not right and wrong

The difference is captured by two levers:

| | Strong consistency | Eventual consistency |
| --- | --- | --- |
| When is the write visible everywhere? | Immediately after confirmation | Later, once it propagates |
| Write speed | Slower — waits for nodes | Faster — does not wait |
| Risk of stale reads | None | Briefly possible |
| Good when | Wrong or duplicate data is harmful | A short delay is harmless |

### Choosing between them

**Strong consistency** fits situations where stale data is expensive or dangerous:

- **Banking and finance.** Suppose you transfer your last $100. Your account should become $0 everywhere at once. If another node still shows $100, someone could make a second transfer, or a loan decision could be made on the wrong balance. Anything dealing with money should be strongly consistent.
- **Real-time medical systems**, where treatment decisions depend on current data. (Ordinary electronic health records are cited as a case that may not need strong consistency because records don't change often; the key is whether *changing* data could cause harm.)
- **Military and other high-stakes real-time decisions**, where disagreement about the current state is unacceptable.
- In general: consistency matters most when data is being **added or modified** and acting on an old value is harmful.

**Eventual consistency** fits cases where a short delay doesn't hurt:

- **Social media.** A post taking a few extra seconds to show up to everyone is not a crisis.
- **Ordinary CRUD apps** — create, read, update, delete applications where users update profiles, posts, comments, or records.
- Not real-time trading; nothing where a temporary stale value could cause a wrong decision.

The talk also flags a preview of the **CAP theorem**: making a distributed system strongly consistent can **harm availability**, because nodes may have to wait or refuse to serve during disagreement. That trade-off gets its own treatment later.

---

## 5. Scalability

### What it means

**Scalability** is an application's ability to **support an increase in workload** — a spike in traffic, a busy shopping day like Black Friday, or growth in users — by providing more computing power so the app doesn't slow to a halt or break.

### The simplest approach: over-provisioning

The easiest way to scale is **over-provisioning**: buy more capacity than you normally need.

Picture one server with its fixed resources:

| Resource | What it does |
| --- | --- |
| **CPU** | Executes instructions (processing) |
| **RAM** | Fast temporary working memory for running programs |
| **Storage** | Persistent data on hard disks or solid-state drives (SSDs) |

Utilization is how much of those resources are in use. At around 20%, there is plenty of room. As usage approaches the maximum, the server runs out of headroom — response times rise, requests fail, and "bad" things start happening. So you want a **gap** between what you need and what the machine can do.

Two things make over-provisioning tricky:

- **Daily patterns.** Usage might peak every morning at 8 a.m. Typical usage isn't enough; you must cover **peak usage**, not the average.
- **Rare spikes.** Something that happens once a year or once a quarter may exceed what any single machine you bought can do.

If even your worst peak fits comfortably within the server's capacity, you are scalable. If not, you need another strategy.

### Vertical scaling (scaling up)

**Vertical scaling** adds computing power to the existing server: upgrade it to a stronger machine with more CPU, more RAM, or faster storage. You still have **one server**; it is simply bigger.

- *Strength:* simple; no new servers to coordinate.
- *Limit:* there is a maximum size a single machine can reach, and it remains one machine — still a **single point of failure** (next section).

### Horizontal scaling (scaling out)

**Horizontal scaling** adds **more servers**. Instead of one server, several servers work in unison and share the traffic.

- *Strength:* capacity can keep growing by adding machines.
- *Challenge:* the servers now have to coordinate and divide work; requests must be routed among them (later lessons cover how).

### Doing both

Vertical and horizontal scaling can be combined: move to **several servers, each of them bigger** when one big machine is not enough and just adding small servers has limits too. Growth of this kind may be needed once in a while; the right frequency depends entirely on the application.

A key point about demand: **usage grows and shrinks** by time of day and season. Provisioning for maximum capacity permanently is wasteful; that is where elasticity comes in.

### Scalability is not availability

A single server can be vertically scaled to an enormous machine and still have terrible availability: if that one machine goes down, the whole service is gone, no matter how powerful it was. **Scalability is about handling load; availability is about staying reachable when components fail.** They are related goals but different concepts.

---

## 6. Elasticity

**Elasticity** is the ability to **automatically grow and shrink** computing power as workload changes.

Compare the two words, which are often used interchangeably but are not the same:

| | Scalability | Elasticity |
| --- | --- | --- |
| Core idea | Handle an **increase** in workload without failing | Adjust capacity **up and down** automatically with current demand |
| Direction | Focused on growth | Growth **and** shrinking |
| Automation | May require manual intervention (or over-provisioning) | Typically automatic |
| Typical cost pattern | Pay for capacity you provisioned | Pay more when busy, less when idle |

Put another way:

- **Scalability**: when demand rises, the system can increase compute enough to keep serving.
- **Elasticity**: when demand rises, compute increases; when demand falls, compute decreases — **hands-free**.

### How elasticity is possible

In practice elasticity is usually delivered by a **cloud provider**. The applications run on **virtualized** infrastructure: the provider maintains a pool of many physical servers and allocates more or fewer resources to your application as needed. To you, capacity goes up and down; behind the scenes nobody is walking into a data center to add a CPU or physically remove a disk. The provider shifts resources between applications.

When evaluating a hosting service, check whether it is elastic — whether compute automatically scales with usage.

---

## 7. Single point of failure, redundancy, and fault tolerance

### Single point of failure (SPOF)

A **single point of failure** is any part of a system whose failure takes down the entire system — a link in a chain that has no backup. If your service runs on one server, that server is a single point of failure: no matter how big and fast it is, its failure ends the service. Availability requires finding and removing those links.

### Redundancy

**Redundancy** is having an extra copy of a component ready in case the main one fails. The talk's everyday comparison is a **spare tire**: if one tire goes flat, you swap in the spare and keep going.

In ordinary conversation "redundant" often means unnecessary. In computing it is usually the opposite: **redundancy is desirable**, because it is what lets a service survive a failure. It does add cost — you maintain a component that may rarely be used — but it keeps the service available.

### Finding the SPOF in an architecture

Consider a layered application where:

- the **front end** has redundancy (several servers),
- the **back end** has redundancy (several servers behind a load balancer),
- the **database** is a single server.

Which is the single point of failure? The **database**. The front end and back end can lose a server and keep going, but the entire system depends on that one database node. Building highly available systems is largely a process of identifying exactly such components and removing them.

### Adding a standby database

The usual first fix is to add **redundancy**: a second database server acting as a **standby** (stand-in).

- The standby keeps a copy of the data, consistent with the primary.
- If the primary fails — the machine explodes, the data center loses power, anything — the standby is **promoted** to primary.
- Traffic is routed to the promoted node.

This differs from the back-end servers: multiple back-end servers normally **share the traffic**, all working at once. A standby database typically takes **no traffic** while the primary is healthy; it waits as an emergency replacement.

The cost: two database instances to maintain (and keep synchronized) instead of one.

```mermaid
flowchart LR
    APP[Back-end servers] --> P[(Primary database)]
    APP -.->|only if primary fails| S[(Standby database)]
    P -.->|replication| S
```

### Fault tolerance

A **fault-tolerant** system is one that **continues to function when something goes wrong**. That is the general term for the outcome of what we just did:

1. Identify single points of failure.
2. Remove them by adding **redundancy** (for the database: a standby replica).
3. The system is now **fault tolerant** — a fault does not bring it down.

Fault tolerance is a property of the design; redundancy is one of the main tools used to achieve it.

---

## 8. Nodes, database clusters, and replication

### Node

A **node** is **one computer in a multi-computer setup** — in this context, a server. More specifically, a node is a computer dedicated to running some service, such as a database. When the talk says "three nodes," it means three servers, even if you never call them servers elsewhere.

### Database cluster

Several database nodes working together form a **database cluster**. How the cluster is organized is an architecture choice; a very common pattern is:

- **one write node** (also called the **primary** or **master**) that receives changes, and
- **read nodes** (also called **read replicas**, **replicas**, or in older terminology **slaves**) that serve read queries.

The same data is **replicated** from the primary to the replicas.

### Replication

**Replication** is the act of creating and maintaining duplicate copies of data across nodes. If the write node is the original, the second node is a **replica**. How quickly replicas receive changes determines the consistency guarantees of the system.

### Synchronous vs asynchronous replication

There are two ways to copy a write to replicas, and they map directly onto the consistency choices above:

| | Synchronous replication | Asynchronous replication |
| --- | --- | --- |
| Confirmation | Waits for all replicas to apply the write before confirming | Confirms the write immediately; replicas catch up later |
| Consistency | **Strong** | **Eventual** |
| Write speed | Slower (must wait) | Faster (does not wait) |
| Risk | Higher latency | Replicas can briefly serve stale data |

The word used for the delay introduced by waiting is **latency**.

### Latency

**Latency** is the time from **request to response**. If you click a web page and it appears after 100 milliseconds, the latency was 100 ms. Latency can be measured at any level, including the database. As consistency increases (for example, with synchronous replication), latency goes up — and for the user, that means a slower experience.

### The typical first database setup

Once an application outgrows one database, a common starter design is:

- **one write node** for all writes,
- **several read replicas** receiving copies of the data,
- **read traffic sent to replicas, write traffic sent to the write node**,
- optionally a **standby write node** for redundancy.

Why this fits many apps: most applications are **read-heavy** — the talk's example is a workload that is roughly 80% reads and 20% writes. Reads can be spread across many replicas, and each replica can be scaled individually, while writes stay simple on one write node.

If the primary write node fails, the standby takes over. Running multiple write nodes at once (a **multi-master** setup) is possible but introduces harder coordination problems, so it is left for later lessons. Likewise, replicas may be consistent or eventually consistent depending on whether replication is synchronous or asynchronous.

```mermaid
flowchart LR
    APP[Application] -->|writes| W[(Write node<br/>primary)]
    APP -->|reads| R1[(Read replica 1)]
    APP -->|reads| R2[(Read replica 2)]
    W -->|synchronous or asynchronous replication| R1
    W -->|synchronous or asynchronous replication| R2
    S[(Standby write node)] -.->|takes over if primary fails| W
```

---

## 9. ACID: keeping one database trustworthy

So far we have discussed many databases in a distributed setup. Even on **one** database server there are rules to make the data trustworthy. **ACID** is an acronym for four properties of database transactions. Most **relational databases** — those storing data in tables, such as PostgreSQL — aim to be **ACID compliant**; some other databases relax parts of these properties for performance or flexibility.

A **transaction** is a group of database operations treated as one unit of work. You will also see the word **committed**: a transaction is committed when its changes are saved permanently.

| Letter | Property | Plain meaning | Concrete example |
| --- | --- | --- | --- |
| **A** | **Atomicity** | All or nothing: a transaction succeeds completely or fails completely; no partial completion | A money transfer that debits one account and credits another cannot succeed halfway |
| **C** | **Consistency** | The database begins in a valid state and ends in a valid state; changes follow all integrity rules | You cannot insert a row that references a record that doesn't exist (a broken foreign key) |
| **I** | **Isolation** | Transactions do not interfere with each other even when running concurrently; each appears to execute independently | Two people booking the same seat cannot corrupt each other's change |
| **D** | **Durability** | Permanence: once a transaction is committed, it stays saved | Data committed just before a power outage is still there after restart |

### Atomicity

An **atom** is something treated as a single indivisible unit. Atomicity means a transaction is one unit: **it either succeeds or it fails**. There is no half-applied change. If part of a transaction fails, none of it takes effect.

### The other "consistency"

This trips almost everyone up. The word **consistency** was used earlier in this note to describe **distributed data agreeing between nodes**; ACID's **C** is a different idea:

- **Distributed consistency**: do all nodes show the same current data?
- **ACID consistency**: does a change leave the database in a state that obeys its own rules?

An example of the second: **referential integrity** — the rule that a **foreign key** (a field pointing to a row in another table) must refer to a row that actually exists. If a database enforces those rules, a change that would break them is rejected, so the data keeps its **integrity**. The data moves from one valid state to another valid state.

| Phrase | Scope | Meaning |
| --- | --- | --- |
| **Strong / eventual consistency** | Distributed data across nodes | Do clients see the same value at the same time? |
| **ACID consistency** | One database and its rules | Does a transaction keep the data valid (e.g., respect foreign keys)? |

The dual naming is unfortunate but standard; remember which context you are in.

### Isolation

**Isolation** means transactions are independent from one another even when the database is processing several **concurrently**. Operations from different transactions should not step on each other or observe half-finished results. The talk calls this a topic worth a deeper look later, since "independent execution" is vague until you study concurrency details; for now, the key idea is that concurrent transactions should not corrupt one another.

### Durability

**Durability** is **data permanence**. Once data is committed, it is permanently saved. Even if a power outage occurs immediately after a transaction commits, the data is still there when the database comes back. A committed transaction is a checkpoint the system never rolls back past.

---

## 10. Partitioning and sharding

Both terms describe breaking a large dataset into smaller pieces. For a beginner, the difference between them can be reduced to two questions:

- **Partitioning** usually happens inside **one database**: split a big table into parts to make queries or maintenance more manageable.
- **Sharding** spreads pieces across **different database nodes**: each node holds only a subset of the whole dataset.

### Database partitioning

A table can become massive in two ways: it has **many columns**, or it has **many rows** (or both). Partitioning splits that problem in two directions.

#### Vertical partitioning

**Vertical partitioning** splits a wide table by **columns**. A row is wide because it has many columns; splitting means putting some columns in one table and the remaining columns in another. The tables stay linked by a shared key (a **foreign key**), so a row can be reassembled by joining the tables.

```text
Before:  users (id, name, email, bio, preferences, avatar, settings, ...)

After:   users_core (id, name, email)
         users_profile (user_id, bio, preferences, avatar, settings, ...)
         joined by user_id
```

The talk notes this is usually only worth doing at a fairly large scale; for ordinary projects, wide tables are managed normally.

#### Horizontal partitioning

**Horizontal partitioning** splits by **rows**. Each partition is a subset of rows kept in its own place (possibly as separate tables, or managed by the database itself). For example, assign rows to partitions 1, 2, 3 in rotation:

```text
Partition 1: rows 1, 4, ...
Partition 2: rows 2, 5, ...
Partition 3: rows 3, 6, ...
```

Then a query that only needs partition 1 touches a fraction of the dataset instead of all rows. The benefit is less data to scan; the trade-off is that the application or database must know which partition a query needs.

Some databases (for example, PostgreSQL) support horizontal partitioning natively; the database can present a parent table as if all rows were together — a **virtual table** — and route queries to the right partition. For manually split tables, you can create a **view**: a saved query that presents rows from several tables as though it were one table.

Importantly, partitioning at this level can be done **inside a single database instance** (and a single machine) without replication or distributed computing.

### Sharding

**Sharding** is partitioning taken across **multiple nodes**. The data is split into shards, and each database node stores only one subset.

```text
Sharding across nodes (each node holds ~1/3 of the data):

Node 1: shard 1
Node 2: shard 2
Node 3: shard 3
```

The talk stresses two things:

1. **Sharding is a specific kind of database partitioning** — it happens across nodes rather than inside one database.
2. **Node contents differ from replication.** With replication, every node has a full copy; with sharding, nodes have different pieces. In a sharded cluster, nodes may not hold complete data, so not every node can answer every query on its own.

Many details — how to decide how to split the data, how to design the shard key, how a query finds the right shard — are deferred to later lessons.

### Replication vs sharding

| Aspect | Replication | Sharding |
| --- | --- | --- |
| What each node holds | A full copy of the data | A subset (shard) of the data |
| Main reasons | Availability, fault tolerance, read scaling | Scaling data size and write volume across nodes |
| Data duplication | Yes | No (aside from any separate replication you add) |
| Query routing | Any replica can answer reads | Must reach the node(s) holding the relevant shard |

---

## 11. Caching and serverless: easing the burden

### Caching

**Caching** means temporarily storing data in a fast-access place so repeated requests don't have to be recomputed or fetched from the slower database. Its purpose is to **reduce the computation needed on the API or database layer**.

Why this belongs in a system-design overview: if a large share of requests are answered from a cache, far fewer reach the database. That means you can defer many of the complex database techniques in this note — clustering, many replicas, sharding — for longer. The talk suggests that with a good cache, a simpler database setup (a standby node for availability and vertical scaling of the primary) may be enough for much longer. Caching itself gets dedicated videos later.

### Managed cloud services and "serverless"

Cloud providers **abstract away** much of what this note describes. A managed database handles backups, clustering, and operations for you. A **serverless database** doesn't mean "no servers are involved"; it means the servers are **fully managed** by the provider:

- you **pay for usage** rather than a fixed server capacity,
- the service is **elastic** — it grows and shrinks automatically,
- you don't configure clusters or manage updates yourself.

The trade-off: it can be more **expensive** than well-managed servers, but it is **convenient** and can actually **save money** if the alternative would be over-provisioning idle hardware. The provider performs the database clustering and management behind the scenes.

The broader lesson: before building every availability feature yourself, check what a hosted/managed service already provides — and whether its cost fits your scale.

---

## 12. The concepts at a glance

| Term | One-line meaning |
| --- | --- |
| **Distributed system** | An application or service running across multiple computers cooperating to give one result |
| **Node** | One server/computer in a multi-computer system |
| **Availability** | Whether users can reach the service when needed; measured in nines |
| **The nines** | Uptime percentages: 99% (≈3.65 days down/year) up to 99.9999% (≈31 seconds/year) |
| **Reliability** | Whether the service does what it is supposed to do correctly |
| **Consistency (distributed)** | Whether all clients see the same data at the same time |
| **Strong consistency** | A write is visible everywhere immediately; waits for nodes, slower |
| **Eventual consistency** | A write becomes visible on replicas after a delay; faster, briefly stale |
| **CAP theorem** | The trade-off preview: strong consistency can reduce availability in a distributed system |
| **Scalability** | Ability to handle increased workload without breaking |
| **Over-provisioning** | Buying more compute capacity than normal usage needs |
| **Vertical scaling** | Making one server stronger (scaling up) |
| **Horizontal scaling** | Adding more servers (scaling out) |
| **Elasticity** | Automatically growing and shrinking compute with demand |
| **Single point of failure** | A component whose failure takes down the whole system |
| **Redundancy** | An extra copy/component ready if the main one fails |
| **Fault tolerance** | The system keeps functioning when something goes wrong |
| **Replication** | Copying data to duplicate nodes |
| **Database cluster** | Multiple database nodes working together |
| **Write node / primary** | The node that accepts changes (also "master") |
| **Read replica** | A node holding a copy of the data for read queries |
| **Standby** | An idle backup node promoted if the primary fails |
| **Synchronous replication** | Copy and confirm before finishing — strong consistency, more latency |
| **Asynchronous replication** | Confirm now, copy later — eventual consistency, less latency |
| **Latency** | Time from request to response |
| **ACID** | Atomicity, Consistency, Isolation, Durability — guarantees for database transactions |
| **Transaction** | A group of database operations treated as one unit |
| **Partitioning** | Splitting a database table or dataset into smaller parts |
| **Vertical partitioning** | Splitting a table by columns |
| **Horizontal partitioning** | Splitting a table by rows |
| **Sharding** | Splitting data across multiple database nodes |
| **View** | A saved query that presents data like a virtual table |
| **Caching** | Temporarily storing data for fast access to reduce database work |
| **Serverless (database)** | A fully managed, usage-billed, elastic service — servers still exist behind the scenes |

---

## Common mistakes and beginner tips

- **Treating scalability as availability.** One huge server is scalable but not available; if it fails, everything is gone.
- **Confusing reliability with availability.** A service can be reachable 99.999% of the time and still be broken. Availability answers "can I connect?"; reliability answers "does it work correctly?"
- **Believing 100% availability is achievable.** It isn't. Aim for a sensible nines target (4 nines is a common benchmark) and accept the cost curve of each additional nine.
- **Forgetting the cost of high availability.** Redundant infrastructure and the skills to run it both cost money; each extra nine is harder than the last.
- **Mixing up the two consistencies.** Distributed consistency is about copies agreeing; ACID's C is about one database obeying its integrity rules.
- **Assuming consistency is free.** Strong consistency and synchronous replication add latency to writes.
- **Thinking strong > eventual.** Eventual consistency is not "worse"; it is a deliberate trade (faster writes, brief staleness) for apps where a short delay is acceptable.
- **Confusing replication with sharding.** Replication copies the same data to several nodes; sharding splits different data across nodes.
- **Thinking partitioning always means multiple servers.** Partitioning can happen inside a single database instance.
- **Thinking "serverless" means no servers.** It means the servers are fully managed by someone else, billed by usage, and elastic.
- **Over-provisioning and forgetting the bill.** Over-provisioning is easy but can waste money; elasticity or a managed service may fit fluctuating usage better.
- **Calling a redundant component wasteful.** A spare tire isn't waste when you get a flat; redundancy is how fault tolerance is built.

---

## Review questions

1. Define a distributed system in one sentence. Why is the term not limited to back ends or databases?
2. What new problem appears when a service runs on several computers instead of one?
3. What does availability measure? What is the goal, and why is it unreachable?
4. In the three-node example, what happens when one node fails and the system is highly available?
5. Convert each nines value into a yearly downtime allowance: 90%, 99%, 99.9%, 99.99%.
6. Why is the downtime figure called a "worst-case" allowance rather than a prediction?
7. What is a practical availability target for many apps, and why do medical or financial systems aim higher?
8. Describe the cost curve as the number of nines increases. Name both kinds of cost.
9. Define reliability. How is it different from availability?
10. Give the friend analogy and explain what each half represents.
11. Why is reliability harder to express as a single number than availability?
12. Can a service have six nines of availability and low reliability? Explain how.
13. State the definition of consistency in distributed systems. Why does a single server always satisfy it?
14. Reconstruct the John → Caleb example. Which clients see which value, and what is the verdict on the setup?
15. What is strong consistency? What does a node have to do before confirming a write?
16. What is the main cost of strong consistency and the main benefit?
17. What is eventual consistency? When might a client read stale data?
18. What exactly does "eventual" promise?
19. Compare strong and eventual consistency on write speed, consistency, and risk.
20. Why is strong consistency important for banking? Use the $100 example.
21. Give two settings where eventual consistency is acceptable, and explain why.
22. In general, when does consistency matter most — reading old data or changing data? Explain.
23. What does the CAP theorem preview say about strong consistency and availability?
24. Define scalability. What kinds of increases in workload does it cover?
25. What is over-provisioning, and why is it the easiest way to scale?
26. Why must you consider peak usage (e.g., 8 a.m.) rather than typical usage?
27. Compare vertical and horizontal scaling: how each works, one strength and one limit of each.
28. What does "combination scaling" mean?
29. Why isn't a highly scalable single server considered highly available?
30. Define elasticity. How does it differ from scalability?
31. How can a cloud provider offer elasticity without sending technicians to add hardware? What enables this?
32. What is a single point of failure? Why is it compared to a weak link in a chain?
33. What is redundancy, and what is the spare-tire analogy?
34. In the front-end/back-end/database example, which component is the SPOF if the database has only one server?
35. How does a standby database differ from a back-end server that shares traffic?
36. What is fault tolerance, and what are the three steps relating SPOF, redundancy, and fault tolerance?
37. Define node and database cluster.
38. What is replication? Name the two types of replication and the consistency each matches.
39. What is latency? How does synchronous replication affect it?
40. Describe the typical starter database setup: roles of the write node, read replicas, and standby. Why does it fit read-heavy applications?
41. What is ACID, and which kind of database typically aims for it?
42. Define atomicity and explain why "no partial completion" matters for a transfer between accounts.
43. Explain the difference between ACID consistency and distributed consistency.
44. What is a foreign key and referential integrity? How do they illustrate ACID consistency?
45. Define isolation in your own words. Why does the talk call it vague without more study?
46. Define durability. Why does a power outage right after a commit not lose the data?
47. Differentiate partitioning and sharding.
48. Compare vertical and horizontal partitioning with a diagram or example for each.
49. How can a database present partitioned data as one table? What is a view?
50. Why do replicated nodes all hold full data while sharded nodes hold subsets? Give one benefit of each approach.
51. What does caching do, and how can it delay the need for complex database clustering?
52. What does "serverless database" mean — and what does it not mean?
53. When could a managed/serverless service actually save money compared with over-provisioning?
54. **Apply it:** a startup runs one server with a database inside it. Users complain the site is slow at lunchtime, and a power outage took the site down for a day last month. Using the vocabulary in this note, name the problems and propose a first improvement plan.

---

## Glossary

| Term | Meaning in this note |
| --- | --- |
| **ACID** | Atomicity, Consistency, Isolation, Durability: four guarantees for database transactions |
| **Asynchronous replication** | Replication that confirms a write immediately and copies it to replicas later; eventual consistency |
| **Atomicity** | A transaction is all-or-nothing; no partial completion |
| **Availability** | The ability to access a service; high availability means staying reachable despite failures |
| **CAP theorem** | A principle, previewed here, linking consistency and availability in distributed systems |
| **Caching** | Temporarily storing data for fast access to reduce work for the API or database |
| **CRUD** | Create, Read, Update, Delete — the basic operations of many applications |
| **Database cluster** | A group of database nodes working together |
| **Database partitioning** | Splitting a large table/dataset into smaller parts within a database |
| **Distributed system** | Software running across multiple computers that cooperate to produce one result |
| **Durability** | Committed data persists permanently, even across power loss |
| **Elasticity** | Automatically scaling computing resources up and down with demand |
| **Eventual consistency** | Replicas receive updates eventually; temporary stale reads are possible |
| **Fault tolerance** | A system continues to function when components fail |
| **Foreign key** | A field in one table that references a key in another; enforces referential integrity |
| **Horizontal partitioning** | Splitting a table's rows into subsets |
| **Horizontal scaling** | Scaling out by adding more servers |
| **Integrity rule** | A rule a database enforces so data stays valid (e.g., foreign keys) |
| **Isolation (ACID)** | Concurrent transactions execute independently without interfering |
| **Latency** | Time from request to response |
| **Load balancer** | A component that distributes requests across servers (mentioned as routing across nodes) |
| **Node** | One server/computer in a multi-computer system |
| **Over-provisioning** | Providing more compute capacity than typical usage requires |
| **Primary / master / write node** | The database node that accepts writes |
| **RAM / CPU / Storage** | A server's working memory / processing / persistent disk resources |
| **Read replica** | A database node holding a copy of the data to serve read queries |
| **Redundancy** | An extra copy or component standing by in case the main one fails |
| **Referential integrity** | The rule that foreign keys must point to existing records |
| **Reliability** | The ability of a service to do what it is supposed to do correctly |
| **Replication** | Copying data from one node to others to create duplicate nodes |
| **Scalability** | Ability to handle increased workload without breaking |
| **Serverless database** | A fully managed, usage-billed, elastic database service; servers still exist behind it |
| **Sharding** | Splitting data into subsets stored on different database nodes |
| **Single point of failure (SPOF)** | A component whose failure brings down the whole system |
| **Standby** | A backup node kept ready to replace a failed primary |
| **Strong consistency** | A write is immediately visible on all nodes; slower writes |
| **Synchronous replication** | Replication that waits for all nodes before confirming; strong consistency |
| **Transaction** | A group of database changes treated as one unit of work |
| **Vertical partitioning** | Splitting a table by columns into multiple linked tables |
| **Vertical scaling** | Scaling up by giving one server more resources |
| **View** | A saved query that presents rows like a virtual table |
| **Virtualization** | Running applications on a pool of servers so resources can be allocated/reassigned dynamically |

---

## Source

- Talk: *Essential System Design Concepts You Should Know — System Design Tutorial*, transcript supplied by the reader with timestamps. Concepts are followed in the talk's teaching order.
- No public URL was supplied with the transcript, so the source is identified by title only.
- Opening and closing promotions (resource links and subscription request) and a brief personal aside are omitted.
- The downtime-per-year figures for 99.9%, 99.999%, and 99.9999% are arithmetic extensions of the percentages; the talk explicitly names 90%, 99%, 99.9%, 99.99%, and the statement that four nines is under an hour a year.
- The examples — three nodes, the John-to-Caleb rename, the friend analogy, the $100 transfer, the 80/20 read/write ratio, and the layered front-end/back-end/database sketch — are teaching illustrations from the talk, not reports of real deployed systems.
- The talk repeatedly notes that each subject gets deeper treatment in later videos (consistency models, clustering, partitioning, caching); this note stays at the vocabulary level.

---

## Related notes

- [01 — Introduction to System Design: MVC and Three-Tier Architecture](01%20-%20Introduction%20to%20System%20Design%20-%20MVC%20and%20Three-Tier%20Architecture.md) — the previous lesson: design patterns, MVC, monoliths, and three-tier architecture.
- Proxy vs Reverse Proxy vs Load Balancer — the routing component that sends requests only to healthy nodes.
- [12 Databases with Postgres](../backend-from-first-principles/12%20Databases%20with%20Postgres/12%20Databases%20with%20Postgres.md) — hands-on database fundamentals.
- [13 Caching](../backend-from-first-principles/13%20Caching/13%20Caching.md) — how caching works in practice.
- [16 Error Handling and Fault-Tolerant Systems](../backend-from-first-principles/16%20Error%20Handling%20and%20Fault-Tolerant%20Systems/16%20Error%20Handling%20and%20Fault-Tolerant%20Systems.md) — building systems that keep working when things fail.
- [21.1 Scaling and Performance Engineering Part 1](../backend-from-first-principles/21.1%20Scaling%20and%20Performance%20Engineering%20Part%201/21.1%20Scaling%20and%20Performance%20Engineering%20Part%201.md) — deeper coverage of scaling concepts.
- Day 6 — Databases, Config, and Secrets — running and configuring databases for production.

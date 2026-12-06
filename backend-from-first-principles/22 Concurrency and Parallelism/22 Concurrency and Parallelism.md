---
tags:
  - backend
  - concurrency
  - parallelism
  - operating-systems
created: 2026-11-03
status: complete
---

# 22 Concurrency and Parallelism

Part of [Backend from First Principles](../README.md) · Previous: [21.2 Scaling and Performance Engineering Part 2](../21.2%20Scaling%20and%20Performance%20Engineering%20Part%202/21.2%20Scaling%20and%20Performance%20Engineering%20Part%202.md) · Next: [23 Object Storage Part 1](../23%20Object%20Storage%20Part%201/23%20Object%20Storage%20Part%201.md)

Every backend must **handle many things at once**. A server that can only process one request at a time would make thousands of other users wait or fail. This lesson isn't a list of techniques. It builds a **mental model** of how servers and operating systems do several things at once, what `async`/`await`, threads and goroutines actually do underneath, and above all the difference between **I/O-bound** and **CPU-bound** work. That understanding helps with debugging, structuring code and making architectural decisions.

---

## Contents

- [1. The problem: a server that waits](#1-the-problem-a-server-that-waits)
- [2. I/O-bound vs CPU-bound](#2-io-bound-vs-cpu-bound)
- [3. Concurrency vs parallelism](#3-concurrency-vs-parallelism)
- [4. Which one does a backend need?](#4-which-one-does-a-backend-need)
- [5. Mechanism 1: OS threads](#5-mechanism-1-os-threads)
- [6. The cost of threads](#6-the-cost-of-threads)
- [7. Mechanism 2: the event loop](#7-mechanism-2-the-event-loop)
- [8. Handling two requests: threads vs event loop](#8-handling-two-requests-threads-vs-event-loop)
- [9. Callbacks and async/await](#9-callbacks-and-asyncawait)
- [10. Go: goroutines and the runtime scheduler](#10-go-goroutines-and-the-runtime-scheduler)
- [11. async functions as state machines](#11-async-functions-as-state-machines)
- [12. The danger: shared state and race conditions](#12-the-danger-shared-state-and-race-conditions)
- [13. Preventing race conditions](#13-preventing-race-conditions)
- [14. Summary: choosing the right tool](#14-summary-choosing-the-right-tool)

---

## 1. The problem: a server that waits

A typical request: a browser sends a request → the server (routing, handler, service, repository layers; see [lesson 10](../10%20Controllers%2C%20Services%2C%20Repositories%2C%20Middlewares%20and%20Request%20Context/10%20Controllers%2C%20Services%2C%20Repositories%2C%20Middlewares%20and%20Request%20Context.md)) → a **database query** → wait for the result → respond.

How long does the database wait take?

| Where the database is | Approximate wait for a simple query |
|---|---|
| Same machine (localhost) | 1–2 ms |
| Different availability zone | 20–30 ms |
| Different, distant region | 90–100 ms |

**What is the server doing while it waits?** If it handles one request at a time, executing line by line (**synchronously**), it does **nothing**. The CPU sits **idle** waiting for the database's network packets.

### How much is wasted?

- A modern CPU core executes roughly **3 billion instructions per second**, i.e. **3 million per millisecond**.
- A 100 ms wait is about **300 million instructions** it could have executed. Instead it executes **zero**.

A typical mid-complexity API call:

- 3–5 database queries, plus 1–2 external calls (email provider, Redis cache…), about **5 network operations**,
- around 50 ms each, so roughly **250 ms waiting**,
- only about **10 ms** of actual CPU work.

So the CPU and memory sit **idle around 95% of the time**. Solving that waste is exactly what **concurrency** is for.

---

## 2. I/O-bound vs CPU-bound

**I/O (input/output)** is any operation where the program waits on something **outside the CPU**:

- network calls: database queries, external APIs, cache lookups,
- the **file system**: temporary files, uploads, downloads,
- standard input/output: keyboard input, printing or logging to the terminal.

| | **I/O-bound** | **CPU-bound** |
|---|---|---|
| Time is spent… | **Waiting** for external resources | Actually **computing** on the CPU |
| Examples | DB queries, API calls, file access, logging | Parsing and validating JSON, comparing and adding values; heavy: **image/video processing** (lots of matrix maths), **ML**, cryptography such as JWT signature checks and especially **password hashing** |
| Speeds up with… | **Concurrency** (do other work while waiting) | **Parallelism** (more cores working at once) |

Typical backend work is **mostly I/O-bound**. Often more than **70%** of a request's time is I/O. Light CPU work like validation or JSON parsing usually finishes in a millisecond or two because CPUs are so fast. (This matches what profiling and tracing reveal; see [lesson 21.1](../21.1%20Scaling%20and%20Performance%20Engineering%20Part%201/21.1%20Scaling%20and%20Performance%20Engineering%20Part%201.md#6-profiling-and-distributed-tracing).)

---

## 3. Concurrency vs parallelism

These two are often confused, for good reason.

| | **Parallelism** | **Concurrency** |
|---|---|---|
| Meaning | **Executing** multiple instructions **at the same instant** | **Dealing with** multiple tasks at once by starting, pausing and resuming them |
| Needs | **Hardware support**: at least 2 CPU cores (one core runs one instruction stream at a time) | Can work on **one core** |
| Really about | Doing more work at the same moment | **Structuring** the program so tasks interleave |

> Parallelism is **doing** multiple things at once. Concurrency is **dealing with** multiple things at once.

### Visualising it (one core)

Requests A and B arrive together, and there's **one core**:

```text
time (ms)   0    5         15                   40   50   55   60
Request A   [CPU][········ waiting for DB ·······][wait][CPU]
Request B   wait [CPU......][········ waiting for DB ···········][CPU]
```

*(Illustrative timeline.)*

1. **A** uses the CPU for parsing, routing and validation (0–5 ms), then starts a DB query and **no longer needs the CPU**.
2. The **scheduler** (OS or language runtime) gives the CPU to **B**, which does its own CPU work (5–15 ms), then also waits on the DB.
3. A's DB result arrives, but A doesn't necessarily get the CPU **instantly**. It waits its turn according to the scheduler's priorities, then finishes processing and responds. B then does the same.

Two points:

- **No CPU time was wasted**, even with one core. The idle waiting periods are filled with other work.
- From the client's view **both requests are in progress**, but if you zoom into any instant, only **one** is using the CPU. That's concurrency.

A real server interleaves far more than two requests: logging to stdout, sending telemetry, background jobs and hundreds of other tasks all share the CPU. Whenever one waits for I/O, the CPU moves on.

### With parallelism (two cores)

When B arrives, it gets the **second core** immediately. Both are in progress **and** both are using a CPU **in the same time window**.

---

## 4. Which one does a backend need?

- **Concurrency is mandatory** for I/O-bound work. Without it you'd handle one request at a time and waste about 95% of your resources. Whether you have 1 core or 8, the bottleneck for typical backends is **I/O**.
- **Parallelism** helps **CPU-bound** work finish faster by spreading it over several cores.

A real backend uses **both**: concurrency for many database, API, file and logging operations and background jobs; parallelism for heavy computation. Remember that most backend applications are **I/O-bound**, unless you do niche work like video encoding or heavy cryptography.

---

## 5. Mechanism 1: OS threads

Under the hood there are essentially **two** ways to do many things at once: **threads** and **event loops**. Every language feature, such as Go's **goroutines**, JavaScript's **async/await** and Java's **virtual threads**, is built on one of these.

### What a thread is

A **thread** is an **independent sequence of execution managed by the operating system**. When the OS creates one, it allocates:

- a **stack**: tracks **function calls** (e.g. `main` → `getUsers` → …) and **local variables** (e.g. `let a = 3`),
- an **instruction pointer**: where the thread currently is in the code, so it can resume after being paused.

### The OS scheduler

Which thread runs, pauses, blocks or resumes is decided by the **scheduler**, and for threads that scheduler belongs to the **operating system**. (Some language runtimes add their **own** scheduler on top; see section 10.)

- The scheduler gives each thread a **time slice** of CPU time (on the order of milliseconds).
- When the slice ends, it **pauses** the thread, **saves its state** (e.g. the last instruction), and **switches** to another thread.
- Because threads are stopped whether they like it or not, this is called **preemptive scheduling**.

> [!tip] Further reading
> *Operating Systems: Three Easy Pieces* (OSTEP) is a popular, beginner-friendly book on how operating systems, threads and scheduling work.

### Blocking operations

A **blocking operation** is one where the CPU can't help: I/O such as network calls (packets, TCP, HTTP), database calls (also network calls), logging and other device access.

1. When a thread hits one, the OS marks it **blocked**.
2. The scheduler **switches** to another thread.
3. When the I/O completes (e.g. the DB answers), the thread becomes **runnable** again. It isn't run instantly; it waits until the scheduler picks it.

### Processes vs threads and shared memory

- Every running program is a **process**. Threads from **different processes** are **isolated** and can't see each other's memory, for security and to prevent memory corruption.
- Threads in the **same process** **share memory**: the **heap**, global variables, anything allocated dynamically. If thread 1 creates an object, thread 2 can access it through its address (a pointer).
- That makes thread communication **fast**: no copying, no serialization. It's also **dangerous** (section 12).

### Real parallelism

With 2 cores, two threads can run truly **in parallel** in the same time window; with 4 cores, four threads. This genuinely speeds up **CPU-bound** work.

---

## 6. The cost of threads

| Overhead | Details |
|---|---|
| **Memory** | Each thread gets its own **stack**. On Linux the default reservation is about **8 MB**, mostly virtual memory that is only physically used when needed. Even at around 1 MB actually used, 10,000 threads mean about **10 GB** just for handling requests, so the server runs out of memory and crashes. |
| **Creation** | Creating a thread is a **system call** to the kernel: set up the stack, allocate data structures (instruction pointer etc.), and register it with the scheduler. That takes microseconds to milliseconds per thread, which is significant at scale. |
| **Context switching** | Each switch saves the current thread's **CPU registers**, updates bookkeeping, selects the next thread and restores its registers and state: about **1–10 µs** each on modern hardware (more if data isn't in the CPU cache). With 4 cores juggling hundreds or thousands of threads, this adds up to **milliseconds of pure maintenance**, not useful work. |

That's why the **thread-per-request** model has always struggled with **very high concurrency**.

---

## 7. Mechanism 2: the event loop

The **event loop** model usually runs your code on **one thread**. It handles many tasks by **never waiting**.

### How it works

1. A task (e.g. request A) needs a database result. Instead of blocking, it tells the event loop: *"Start this query. When the result arrives, resume me. Meanwhile, use the CPU for other things."* In code, that's usually `await` or a callback.
2. The task is **paused** and tracked by the event loop (in practice there are several queues with priorities; think of one simple queue).
3. The event loop keeps **looping**. On every iteration it:
   - asks the OS **which I/O operations have completed**,
   - runs the **callbacks** (continuations) of the tasks whose I/O is done,
   - goes back to the loop.

```text
loop forever:
    ready = os_poll()             # which sockets/files are ready?
    for task in ready:
        run task's callback       # must be quick!
```

*(Simplified pseudocode.)*

### OS support

The language alone can't do this. The **operating system** provides efficient ways to watch thousands of connections at once:

| OS | Mechanism |
|---|---|
| Linux | **epoll** |
| macOS / BSD | **kqueue** |
| Windows | **IOCP** (I/O completion ports) |

### Why it's efficient for I/O

- **One thread**: no context switches between threads and no stack memory for thousands of threads.
- For **I/O-bound** work, adding more threads doesn't help. More threads just means **more context switching**, which can make the program **slower**. The event loop avoids that.

### The trade-off: never block the event loop

Because everything shares **one** thread, a **CPU-heavy** piece of code (say, 100 ms or more of computation) **freezes the whole event loop**. No other request progresses until it finishes.

- Callbacks and the CPU parts of handlers must be **fast**.
- In typical SaaS backends that's usually fine, since latency comes from I/O. Heavy CPU work (images, video, ML) is the exception and should be moved elsewhere (worker threads, separate services, background jobs; see [lesson 14](../14%20Task%20Queues%20and%20Background%20Jobs/14%20Task%20Queues%20and%20Background%20Jobs.md)).

> [!note] Node.js detail
> Your JavaScript runs on one thread, but Node's underlying library (libuv) also keeps a small **thread pool** for operations the OS can't do asynchronously, such as some file-system and crypto work.

---

## 8. Handling two requests: threads vs event loop

The same scenario both ways: request A runs `SELECT * FROM users`, request B runs `SELECT * FROM orders`.

### Threading model

1. **A** (thread 1): parse the body and query parameters (CPU) → validate → get a DB connection (new TCP connection or one from the **pool**) → send the query bytes → call **`read`** on the socket, which is **blocking**.
2. Thread 1 **blocks**; the OS scheduler switches to thread 2.
3. **B** (thread 2): same steps → blocks on `read`.
4. If there's a thread 3, the scheduler runs it; otherwise the CPU waits.
5. Network packets arrive for A → the OS **wakes thread 1** → it processes the results: **deserialize** DB bytes into native structures (JS objects, Python dicts, Go structs) → **serialize** to JSON → send the response → thread 1 returns to the **thread pool**.

In code the blocking is **invisible**. It reads line by line:

```python
# Illustrative (threaded model, no async/await)
def handle_request(user_id):
    user = db.query("SELECT * FROM users WHERE id = %s", (user_id,))  # thread blocks here
    return user                                                      # resumes when the DB answers
```

### Event-loop model

1. **A**: parse → send the query → **register a callback** ("when the result arrives, run this") → **return** to the event loop. This doesn't send the HTTP response; it just hands back control.
2. The event loop picks up **B**: parse → send its query → register its callback → return.
3. The loop keeps iterating (also handling logging, emails…), polling with epoll/kqueue.
4. epoll reports **"socket B is readable"** → run B's callback: process the result, serialize to JSON, respond.
5. Later, A's socket is readable → run A's callback → respond.

The **sequence of work is the same**. What differs is how tasks are paused and resumed:

| | Threads | Event loop |
|---|---|---|
| Pause/resume by | OS saving and restoring thread state (stack, registers, instruction pointer) | **Callbacks** registered with the loop |
| Weight | Heavy | Lightweight |

---

## 9. Callbacks and async/await

### Callbacks (older JavaScript, before ES6)

```js
// Illustrative
function handleRequest(req, sendResponse) {
  db.query("SELECT * FROM users WHERE id = $1", [req.userId], (err, user) => {
    if (err) return sendResponse(500);
    sendResponse(200, user);           // runs only after the DB result arrives
  });
}
```

The third argument is the **callback**: logic given to the event loop in advance, run when the I/O completes (error first, result second).

With several I/O steps in a row, each needs its own nested callback, leading to deeply nested code often called **callback hell**.

### async/await (modern JavaScript)

```js
// Illustrative
async function handleRequest(req) {
  const user = await db.query("SELECT * FROM users WHERE id = $1", [req.userId]);
  const orders = await db.query("SELECT * FROM orders WHERE user_id = $1", [user.id]);
  return { user, orders };
}
```

`async`/`await` is **syntactic sugar** over callbacks and promises. Everything after an `await`, up to the end of that function, behaves as if it were passed as a callback to the awaited operation. You write flat, readable code; underneath, each `await` means *"give control back to the event loop until this I/O completes, then continue from here"*.

Event loops are therefore more efficient than thread-per-request for **I/O-bound** work. For **CPU-bound** work, parallel threads win.

---

## 10. Go: goroutines and the runtime scheduler

Go uses a third approach, neither plain OS threads nor an event loop: **goroutines**, which are conceptually **virtual threads** (Go's docs don't use that term).

- A Go program starts as the **main goroutine**, which can start others with the **`go`** keyword: `go doSomething()`.
- Go's standard HTTP server starts a **new goroutine for each incoming connection** (the `Serve` loop in `net/http` does `go c.serve(...)`). Each request is therefore handled in its own goroutine. With thread-per-request this would exhaust memory, but goroutines are cheap.

### Two layers of scheduling

```text
goroutines (thousands to millions)   G1 G2 G3 G4 G5 …
              │  Go runtime scheduler (inside your program)
OS threads (≈ number of cores)       M1 M2 M3 M4
              │  OS scheduler
CPU cores                            core 1 … core 4
```

- **OS threads** are still used, but only a few. **`GOMAXPROCS`** sets how many can run Go code at once; it defaults to the **number of CPU cores**.
- The **Go runtime scheduler** (part of the Go runtime, **not** the OS) places goroutines in **run queues** and runs them on those OS threads. One OS thread serves many goroutines over time.
- When goroutine **G1** blocks on I/O (e.g. a DB query), the runtime **parks** it and runs **G2** on the same OS thread. Go's runtime uses the OS's epoll/kqueue under the hood to know when the network I/O is done, then makes G1 runnable again.

```go
// Illustrative
func getUser(w http.ResponseWriter, r *http.Request) {
    row := db.QueryRow("SELECT * FROM users WHERE id = $1", r.URL.Query().Get("id"))
    // this goroutine is parked while waiting; other goroutines use the thread
    ...
}
```

### Why goroutines are lightweight

- Switching goroutines happens **in user space** inside the runtime, mostly just switching pointers, with no expensive kernel context switch.
- Goroutines start with a **tiny stack** (a few KB) that grows as needed.
- So you can run **orders of magnitude more** goroutines than OS threads.

Code still looks sequential, as in the threading model, but you get event-loop-like efficiency for I/O and real parallelism across cores for CPU work. That combination is why Go is efficient for **both**.

Java has a similar feature, **virtual threads** (Java 21+).

---

## 11. async functions as state machines

How can a runtime "pause" a function in the middle and resume it later? A useful mental model: the `async` function is turned into a **state machine**.

```js
// Original
async function fetchUserData(userId) {
  const user = await db.getUser(userId);
  const orders = await db.getOrders(user.id);
  return { user, orders };
}
```

```js
// Conceptual equivalent (illustrative, not what engines literally generate)
function fetchUserData(userId) {
  let state = 0, user, orders;
  return function step(resolve) {
    switch (state) {
      case 0:
        state = 1;
        db.getUser(userId).then(r => { user = r; step(resolve); });
        return;                       // event loop is free here
      case 1:
        state = 2;
        db.getOrders(user.id).then(r => { orders = r; step(resolve); });
        return;                       // event loop is free here
      case 2:
        resolve({ user, orders });
    }
  };
}
```

Each `await` is a **state transition**. Between states, the event loop is free to run other code.

This explains two rules:

1. **`await` only works inside `async` functions**: only `async` functions are transformed into resumable state machines.
2. **Blocking the event loop is so bad**: if the single thread is busy, no state machine can move to its next state, so every in-flight request stalls.

You don't need to know these internals to write code, but they make the behaviour much less mysterious.

---

## 12. The danger: shared state and race conditions

Most concurrency bugs come from one thing: **shared state** (shared memory).

### Lost update with threads

Two threads each run `counter = counter + 1` on a shared `counter = 0`. Incrementing is actually **three steps**: **read** the value into a CPU register → **add 1** → **write** it back.

| Time | Thread A | Thread B | `counter` |
|---|---|---|---|
| 1 | read 0 | | 0 |
| 2 | | read 0 | 0 |
| 3 | register = 1 | | 0 |
| 4 | | register = 1 | 0 |
| 5 | write 1 | | **1** |
| 6 | | write 1 | **1** |

Expected **2**, got **1**. One increment was lost. This is a **lost update**, a kind of **race condition**: the result depends on the unpredictable timing (interleaving) of concurrent operations.

### "I use single-threaded async JavaScript, so I'm safe?" No.

```js
// Illustrative
let balance = 100;

async function withdraw(amount) {
  if (balance >= amount) {             // 1. check
    await processWithdrawal(amount);   // 2. gives control back to the event loop!
    balance -= amount;                 // 3. act
  }
}

withdraw(100);
withdraw(100);
```

1. Call 1 checks `100 >= 100` ✅ → hits `await` → yields.
2. Call 2 runs: `100 >= 100` ✅ (balance not yet deducted) → `await` → yields.
3. Call 1 resumes: `balance = 100 − 100 = 0`.
4. Call 2 resumes: `balance = 0 − 100 = **−100**`. That's invalid.

Every `await` is a point where **other code can run and change shared state**. A check made before an `await` may no longer be true after it (a **check-then-act** race).

---

## 13. Preventing race conditions

This is a deep topic (see operating-systems books). Some common tools:

### Locks / mutexes

A **lock** (or **mutex**, short for *mutual exclusion*) protects a **critical section** so only **one thread at a time** can run it. The others wait until the lock is released.

```python
# Illustrative (Python)
import threading

counter = 0
lock = threading.Lock()

def increment():
    global counter
    with lock:            # only one thread inside at a time
        counter += 1
```

### Channels (message passing)

In Go, **channels** let goroutines **send messages** instead of all writing to a shared variable. One goroutine **owns** the data and applies updates in order, so there are no simultaneous writes. Go's motto: *"Don't communicate by sharing memory; share memory by communicating."*

### For the async example

- **Re-check after the `await`**, or keep the check and the update together with no `await` between them.
- Better, make the operation **atomic in the database**, e.g. `UPDATE accounts SET balance = balance - $1 WHERE id = $2 AND balance >= $1`, or use a transaction with row locking (see [lesson 12](../12%20Databases%20with%20Postgres/12%20Databases%20with%20Postgres.md)).

The goal of this lesson isn't to master locks. It's to understand **I/O-bound vs CPU-bound** and why concurrency needs care.

---

## 14. Summary: choosing the right tool

| Workload | Examples | Best fit |
|---|---|---|
| **I/O-bound, highly concurrent** | Web servers, API gateways, services calling other services | **Event loops / async-await**, **goroutines**, **Java virtual threads**: lightweight concurrency beats one OS thread per task |
| **CPU-bound** | Number crunching, string/image/video manipulation, heavy crypto | **Threads with parallelism** across cores (not a single event loop) |

- **Concurrency** keeps your program productive, so CPU cycles aren't wasted while waiting on I/O (network, files, stdin/stdout, databases, APIs).
- **Parallelism** uses multiple cores to do several things at the same instant.
- Most backend work leans on **concurrency**. Some workloads need parallelism more, or both. Knowing the difference lets you pick the right tool.

---

## Key takeaways

- A synchronous server wastes the CPU while waiting on I/O: around 95% idle in a typical API call.
- **I/O-bound** = waiting on the outside world; **CPU-bound** = computing. Backends are mostly I/O-bound.
- **Concurrency** = dealing with many tasks by interleaving them (works on one core). **Parallelism** = executing at the same instant (needs several cores).
- **OS threads**: OS-scheduled, preemptive, share memory within a process; costly in memory, creation and **context switches**.
- **Event loop**: one thread plus OS readiness notifications (**epoll/kqueue**) plus callbacks; very efficient for I/O, but **never block it** with CPU-heavy work.
- **async/await** is syntactic sugar over callbacks/promises; think of async functions as **state machines** that yield at each `await`.
- **Goroutines**: cheap virtual threads multiplexed onto about `GOMAXPROCS` OS threads by Go's runtime scheduler, good for both I/O and CPU.
- **Shared state** causes **race conditions**, even in single-threaded async code. Use locks, channels or atomic database operations.

---

## Review questions

1. Why can't a production server handle only one request at a time?
2. What is the CPU doing while a synchronous server waits for the database? How many instructions could it have run in 100 ms?
3. Define I/O-bound and CPU-bound work, with two examples of each.
4. What's the difference between concurrency and parallelism? Which one needs multiple cores?
5. Explain the one-core timeline for requests A and B. Why is no CPU time wasted?
6. Why is concurrency mandatory for backends while parallelism is optional for many?
7. What does the OS allocate when it creates a thread? What are the stack and instruction pointer for?
8. What is preemptive scheduling?
9. What happens to a thread when it performs a blocking operation, and when the I/O completes?
10. How do threads in the same process differ from threads in different processes regarding memory?
11. Describe the three overheads of threads. Why does thread-per-request struggle at high concurrency?
12. How does an event loop work? What role do epoll and kqueue play?
13. Why is the event loop efficient for I/O-bound work? What is its big weakness?
14. Walk through handling two DB-querying requests in the threading model and the event-loop model. What's the key difference?
15. What is a callback? What problem led to async/await?
16. What does `await` really do in terms of the event loop?
17. What are goroutines? How does the Go runtime scheduler relate to OS threads and `GOMAXPROCS`?
18. Why are goroutines so much cheaper than OS threads?
19. Explain the "async function as a state machine" model. Why can `await` only be used in `async` functions?
20. Walk through the lost-update race with two threads incrementing a counter.
21. Why can single-threaded async JavaScript still have race conditions? Explain the `withdraw` example.
22. What is a mutex? What is a critical section?
23. How do Go channels help avoid races?
24. Which concurrency approach fits I/O-bound workloads, and which fits CPU-bound workloads?

---

## Source

- [22. Concurrency & Parallelism: IO Bound vs CPU Bound](https://www.youtube.com/watch?v=bs9MEYRTA30&list=PLui3EUkuMTPgZcV0QhQrOcwMPcBCcd_Q1). Written from the video's auto-generated transcript, following its teaching order. The provided transcript **ends mid-sentence** in the closing summary.
- **Corrected names and terms:** epoll ("eol"), kqueue ("KQ"), `GOMAXPROCS` ("go max"), goroutines ("go routines"), scheduler ("shoulduler"), mutex, *Operating Systems: Three Easy Pieces*, Redis ("radius"), ES6, async/await ("asyncate", "async commit").
- **Clarifications and additions:**
  - Go's `net/http` server starts a goroutine **per connection** (`go c.serve(...)`), so each request ends up in its own goroutine. The transcript describes it as per request.
  - The transcript describes each OS thread as having a queue of goroutines. In Go's scheduler, run queues belong to logical processors (P), and network I/O is handled by the runtime's netpoller (epoll/kqueue); the note simplifies this to "run queues" and mentions the netpoller.
  - JWT verification is described as "encryption"; JWTs are usually signed rather than encrypted, so the note says "cryptography such as JWT signature checks" and adds password hashing as a CPU-heavy example (see [lesson 20](../20%20Backend%20Security/20%20Backend%20Security.md#10-storing-passwords)).
  - Added: IOCP for Windows, Node's libuv thread pool, goroutines' small growable stacks, Java 21 virtual threads, Go's "share memory by communicating" motto, the check-then-act term, and atomic database updates as a fix for the withdraw race.
  - The "threads always beat the event loop for CPU-bound work" point assumes threads can actually run in parallel. In CPython, the global interpreter lock limits CPU-bound threading (not covered in the video).
  - The one-core timeline in the video has inconsistent numbers (e.g. the DB result arrives at 40 ms but A resumes at 50 ms); the note keeps the idea (a ready task waits for the scheduler) with a simplified timeline.
  - The state-machine code is a conceptual model; real engines implement `async` functions differently internally.
- **Illustrative, not observed:** all numbers (1–2 / 20–30 / 90–100 ms DB waits, 3 billion instructions/s, 5 × 50 ms + 10 ms CPU, 95% idle, 8 MB stacks, 10,000 threads ≈ 10 GB, 1–10 µs context switches) and all code (Python, JavaScript, Go and pseudocode) are examples. The video showed Go's `net/http` source and JavaScript code on screen; the note's snippets were written for this note.
- **The creator's emphasis:** the main goal of the video is understanding I/O-bound vs CPU-bound; mastering locks and threading details is optional.

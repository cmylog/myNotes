---
tags:
  - backend
  - graceful-shutdown
  - operating-systems
created: 2026-11-03
status: complete
---

# 19 Graceful Shutdown

Part of [Backend from First Principles](../README.md) · Previous: [18 Logging, Monitoring and Observability](../18%20Logging%2C%20Monitoring%20and%20Observability/18%20Logging%2C%20Monitoring%20and%20Observability.md) · Next: [20 Backend Security](../20%20Backend%20Security/20%20Backend%20Security.md)

Every server has to stop at some point: for a deployment, a restart, or scaling down. **Graceful shutdown** is how a backend stops **without** breaking the work it is in the middle of. This lesson covers why it matters, how the operating system tells a process to stop (signals), and the two main jobs during shutdown: finishing in-flight requests and cleaning up resources.

---

## Contents

- [1. The problem: stopping in the middle of work](#1-the-problem-stopping-in-the-middle-of-work)
- [2. What graceful shutdown means](#2-what-graceful-shutdown-means)
- [3. Process life cycle](#3-process-life-cycle)
- [4. Signals: how the OS talks to your process](#4-signals-how-the-os-talks-to-your-process)
- [5. SIGTERM, SIGINT and SIGKILL](#5-sigterm-sigint-and-sigkill)
- [6. Step 1: connection draining](#6-step-1-connection-draining)
- [7. The shutdown timeout](#7-the-shutdown-timeout)
- [8. Step 2: resource cleanup](#8-step-2-resource-cleanup)
- [9. Demo: graceful shutdown in a Go backend](#9-demo-graceful-shutdown-in-a-go-backend)

---

## 1. The problem: stopping in the middle of work

Picture this: your server is processing a **critical payment** when it has to restart because someone pushed new code to production.

Techniques like **zero-downtime deployment** make sure the old server keeps running until the new server (with the new code) is up and ready for traffic. But at some point the **old server still has to shut down** and hand traffic over to the new one.

That hand-over moment is the critical part. If the old server is in the middle of a customer's checkout:

- Does the payment **get lost**?
- Does the customer get **charged twice** because of a **race condition** (two pieces of work clashing because of their timing)?
- Does data end up **corrupted**?

This problem is as old as servers, and the standard solution is **graceful shutdown**.

---

## 2. What graceful shutdown means

**Graceful shutdown** means stopping the server **politely, not abruptly**.

A good comparison is having guests over. When it's late and time to sleep, you don't push everyone out and slam the door. You let them finish their conversations, say goodbye, clean up, and *then* close the door.

A backend doing a graceful shutdown:

1. **finishes** what it is currently doing (ongoing requests),
2. **cleans up** after itself (connections, files and so on),
3. then **exits**.

Benefits:

- a better **user experience**: requests in progress still succeed,
- no **data corruption**,
- no lost transactions, double charges or refunds to process.

---

## 3. Process life cycle

Your backend runs as a **process**: a running program managed by the operating system. Everything that runs on an operating system runs as a process.

Like living things, every process has a **life cycle**:

| Phase | What happens |
|---|---|
| **Born** | The process starts (e.g. connects to the database, starts the server). |
| **Lives** | The process runs and does its work (serves requests). |
| **Dies** | The process is terminated. |

Graceful shutdown is all about handling the **last phase** properly, so you need to understand how the operating system ends a process.

---

## 4. Signals: how the OS talks to your process

When the operating system decides your application should stop, it doesn't simply pull the plug. It follows an **established protocol**, something like a conversation:

- **OS:** "It's time for you to stop."
- **App:** "OK, give me a few seconds, then I'll stop."

Programs don't talk in text, so this conversation happens through **signals**.

### What signals are

**Signals** are a concept in **Unix-like operating systems**: Linux (Ubuntu, Arch, …) and macOS, which also comes from a Unix core. This matters because most servers run Linux: cloud providers almost always deploy your app on Linux, with Windows Server used only for specialised cases.

Signals are a simple form of **IPC (inter-process communication)**: a way for processes (including the OS) to send each other short, predefined messages.

### Signal handlers

Your application can **register signal handlers**. A handler is code that waits in the background for a particular signal and runs when it arrives.

By registering a handler, the app is effectively telling the OS: "When you want me to stop, send me *this* signal, and I'll shut myself down using my own predefined steps."

---

## 5. SIGTERM, SIGINT and SIGKILL

The `SIG` prefix means **signal**; the rest is the command.

| Signal | Meaning | Who usually sends it | Can the app catch it? |
|---|---|---|---|
| **SIGTERM** | **Terminate**: a polite request to shut down | Process managers and orchestrators (Kubernetes, systemd, PM2) | ✅ Yes |
| **SIGINT** | **Interrupt**: a user-initiated stop | A developer pressing **Ctrl + C** in the terminal | ✅ Yes |
| **SIGKILL** | **Kill**: stop immediately | The OS or a process manager, as a last resort | ❌ No. It can't be caught or ignored |

### SIGTERM: the polite nudge

SIGTERM is like someone gently tapping your shoulder: *"Excuse me, could you please finish up and leave?"*

Because it's a request, not an order, the backend gets a **window of a few seconds** to:

1. **finish existing requests**: a backend may be handling 10–12 requests at any moment, or 500–600 concurrently if it's large,
2. **clean up resources**,
3. **exit**.

It is used by whatever system manages your process: **Kubernetes**, **systemd**, or **PM2** (a Node.js process manager).

### SIGINT: Ctrl + C

SIGINT is what your terminal sends when you press **Ctrl + C** to stop a running program. It is mostly used during **development**. Because it needs a key press, it's called a **user-initiated shutdown**; programs talking to each other normally use SIGTERM instead.

**Handle SIGINT and SIGTERM the same way.** Whether a developer presses Ctrl + C locally or PM2 stops the backend on an AWS EC2 instance, the intention is the same: shut down cleanly.

### SIGKILL: the nuclear option

SIGKILL **instantly kills** the process. It is special:

- it **can't be caught**: you can't register a handler for it, so there is no chance to clean up,
- it **can't be ignored**: the process stops at that exact moment.

It's like pulling the power plug instead of clicking *Shut down*.

### Why this makes graceful shutdown important

If your application doesn't respond to the polite signals (SIGTERM and SIGINT), it will **eventually receive SIGKILL** and be stopped without any chance to finish or clean up.

> [!example] How this plays out in Kubernetes
> When Kubernetes stops a pod, it sends **SIGTERM**, waits for a grace period (**30 seconds by default**), and then sends **SIGKILL** if the process is still running. Your shutdown code has to finish inside that window.

---

## 6. Step 1: connection draining

**In-flight requests** are the requests your server is already processing when the shutdown begins. There might be a dozen, or thousands, depending on scale.

### The restaurant analogy

When a restaurant has to close (say, at 11 pm), the owners don't turn off the lights and throw everyone out. Instead:

1. Someone at the door **stops letting new customers in**.
2. Existing customers are told: *"We're closing. You have 15–20 minutes to finish your meal, pay your bill, and leave."*

### The same idea for a backend

Doing this for a server is called **connection draining**. When the application receives SIGTERM or SIGINT:

1. **Stop accepting new connections/requests.** New work only makes things messier.
2. **Let in-flight requests finish.**
3. **Close the connections.**

The details depend on the kind of application, but the three-step idea is the same:

| Application | What draining means |
|---|---|
| **HTTP server** | Stop accepting new HTTP requests; let in-flight requests complete. |
| **Database** (also a kind of backend) | Stop taking new queries/transactions; finish existing ones; then close connections. |
| **WebSocket server** | **Notify clients** that the server is closing, *then* close the sockets, not abruptly. |

### Working with load balancers and service discovery

Draining also needs to be coordinated with the systems around your server:

- **Load balancers** (see Proxy vs Reverse Proxy vs Load Balancer) must stop sending new traffic to the instance that is shutting down. This is usually done through **health checks**: the instance starts reporting "not ready", so the load balancer moves traffic elsewhere.
- **Service discovery** is the mechanism that lets deployed services (backend, database, Elasticsearch, …) find and connect to each other. A shutting-down instance should **deregister** itself so nothing new is routed to it.

---

## 7. The shutdown timeout

The challenge with draining is **timing**. You want to give in-flight requests enough time, but you can't wait forever.

So production systems set a **shutdown timeout**, a hard limit such as **30 seconds** (the most common choice) or 60 seconds:

- Since no new requests are accepted, 30 seconds is usually **more than enough** for normal requests to finish.
- If something is still running when the timeout expires (e.g. a blocking operation), the process is **forcefully stopped**.

### Choosing the timeout

| Timeout | Risk |
|---|---|
| **Too short** | Legitimate operations get interrupted. |
| **Too long** | Shutdowns become sluggish, which slows deployments and hurts responsiveness. |

There's no fixed rule. Base it on your application's **typical request duration** and **operational needs**:

- a typical REST backend: about 30 seconds is fine,
- WebSockets or other long-lived or complex workloads: study your system and pick a value that fits.

---

## 8. Step 2: resource cleanup

Before leaving your desk, you tidy up: put the coffee cup in the sink, sort the cables. A backend should do the same.

**Resources** are things the application acquired while running:

- **file handles**,
- **network connections**,
- **database connections**,
- **temporary files**,
- **caches**,
- other system resources.

### File handles

To read or write a file, a program asks the operating system, which gives it a **handle** (also called a *file descriptor*) for that file. If handles are never released, they keep piling up: they use memory, and the OS **limits how many a process can have open**. Eventually the process can't open any more.

### Network connections (the most common case)

All network traffic passes through the **operating system**, which receives packets from the network card and hands them to your application:

```text
Internet ⇄ network card ⇄ operating system ⇄ your backend
```

So the OS knows about every connection your process has, and it **limits how many** a process can have open at once. Connections that are never released lead to resource exhaustion and performance problems.

### Database connections and transactions

Before the backend exits, every open **database transaction** must be explicitly **committed or rolled back** (see [lesson 12](../12%20Databases%20with%20Postgres/12%20Databases%20with%20Postgres.md)). Otherwise transactions may be left in an **inconsistent state**, which can cause **deadlocks** (two operations each waiting on the other forever) or **data corruption**.

### Clean up in reverse order

**Release resources in the reverse order you acquired them.**

```text
Startup:   1. Redis connection  → 2. database connection → 3. HTTP server
Shutdown:  3. HTTP server       → 2. database connection → 1. Redis connection
```

Why: something acquired later may **depend on** something acquired earlier. Releasing in reverse order means you never tear down a resource while something that depends on it is still running.

---

## 9. Demo: graceful shutdown in a Go backend

The demo is a **Go** backend (the same kind of app as in [lesson 18](../18%20Logging%2C%20Monitoring%20and%20Observability/18%20Logging%2C%20Monitoring%20and%20Observability.md)). You don't need to understand the code; follow the steps.

### What the code does

1. **Registers a handler** that waits for an **interrupt** from the operating system (in Go, using a *context*).
2. When the signal arrives, it calls a **graceful shutdown function**, which:
   1. **Shuts down the HTTP server.** Frameworks and HTTP libraries provide a shutdown method that stops accepting new connections and waits for existing ones to finish.
   2. **Closes the database.** The connection **pool** (several open **TCP** connections between backend and database) stops taking new queries, finishes existing ones, then closes its connections one by one.
   3. **Stops the background job server**, which uses **Redis**. Its shutdown also closes the Redis connections (see [lesson 14](../14%20Task%20Queues%20and%20Background%20Jobs/14%20Task%20Queues%20and%20Background%20Jobs.md)).

### An illustrative sketch

The following Go code is **illustrative**. It shows the usual pattern, not the demo's actual source.

```go
func main() {
    // 1. Handle SIGINT (Ctrl+C) and SIGTERM (process managers) the same way.
    ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
    defer stop()

    db := connectDB()          // acquired first
    jobs := startJobServer()   // acquired second (uses Redis)
    srv := &http.Server{Addr: ":8080", Handler: router()}

    go func() {
        if err := srv.ListenAndServe(); err != nil && err != http.ErrServerClosed {
            log.Fatal(err)
        }
    }()

    <-ctx.Done() // block until a shutdown signal arrives
    log.Println("shutdown signal received")

    // 2. Give everything at most 30 seconds.
    shutdownCtx, cancel := context.WithTimeout(context.Background(), 30*time.Second)
    defer cancel()

    // 3. Reverse order: stop taking requests, drain, then release resources.
    if err := srv.Shutdown(shutdownCtx); err != nil { // stops new connections, waits for in-flight ones
        log.Println("forced shutdown:", err)
    }
    jobs.Shutdown()  // waits for workers to finish, closes Redis
    db.Close()       // closes pooled connections
    log.Println("server exited properly")
}
```

### What was observed

The server was started, then stopped with **Ctrl + C**:

- **Startup logs:** connected to the database → starting the background job server → starting the server.
- **After Ctrl + C:**
  - the log showed the **signal received**, with type **interrupt**,
  - the **database connection** was closed and the **background job server** stopped,
  - the job library (**Asynq**) logged its own messages: starting graceful shutdown → waiting for all workers to finish → all workers have finished → exiting,
  - a final message said the **server exited properly**.
- With no in-flight requests on a local machine, the whole shutdown took **about 1 second**.

### Do you need to write this yourself?

Usually not from scratch. Most frameworks and libraries (Node.js, Go, Rust, Python) document a ready-made graceful shutdown pattern. What matters is **understanding what happens and why**, so you can adapt it to your system: which signals to handle, what to drain, what to clean up, in what order, and with what timeout.

---

## Key takeaways

- **Graceful shutdown** means stopping a server without breaking in-flight work: finish requests, clean up, then exit.
- Without it, a deployment can lose transactions, double-charge customers or corrupt data.
- Your backend is a **process**; the OS tells it to stop through **signals**.
- **SIGTERM** (from process managers like Kubernetes, systemd, PM2) and **SIGINT** (Ctrl + C) are polite and can be caught. **Handle them the same way.**
- **SIGKILL** can't be caught or ignored. If you don't shut down in time, you'll get it.
- **Connection draining:** stop accepting new connections → let in-flight requests finish → close connections.
- Use a **shutdown timeout** (often 30 s), chosen from your typical request duration.
- Coordinate with **load balancers, health checks and service discovery** so no new traffic arrives.
- **Clean up resources** (files, network and DB connections, transactions) **in reverse order** of acquisition.

---

## Review questions

1. What can go wrong if a server shuts down in the middle of a payment?
2. Zero-downtime deployment keeps the old server running until the new one is ready. Why is graceful shutdown still needed?
3. Describe the three phases of a process's life cycle.
4. What are signals, and what is IPC?
5. What is a signal handler?
6. What is the difference between SIGTERM and SIGINT? Who typically sends each?
7. Why should SIGTERM and SIGINT be handled the same way?
8. Why is SIGKILL called the "nuclear option"? What can't your app do when it receives it?
9. Explain connection draining using the restaurant analogy.
10. How does connection draining differ for an HTTP server, a database and a WebSocket server?
11. Why is a shutdown timeout needed? What happens if it's too short or too long?
12. How do health checks and service discovery help during shutdown?
13. Name four kinds of resources a backend should clean up.
14. What could happen if database transactions are neither committed nor rolled back before exit?
15. Why should resources be released in the reverse order they were acquired?
16. In the illustrative Go sketch, what does `srv.Shutdown(shutdownCtx)` do, and what happens when the 30 s timeout expires?

---

## Source

- [19. Graceful Shutdown](https://www.youtube.com/watch?v=6rfBgphiCWM&list=PLui3EUkuMTPgZcV0QhQrOcwMPcBCcd_Q1). Written from the video's auto-generated transcript, following its teaching order. The provided transcript **ends mid-sentence** in the closing remarks, so anything after that point is not covered.
- **Corrected names:** SIGTERM ("sig term", "sigtom"), SIGINT ("sig int"), SIGKILL, systemd, PM2, Redis ("radius"), Asynq ("async Q"), connection draining ("connection training").
- **Clarifications and additions:**
  - The transcript says Ctrl + C closes a process "abruptly". Ctrl + C actually sends SIGINT, which the app can catch and handle gracefully, as the demo shows.
  - The transcript says unreleased file handles make you run out of memory. The note adds the more common limit: the OS caps how many file descriptors and connections a process may have open.
  - Added for clarity: Kubernetes' SIGTERM → grace period (30 s default) → SIGKILL sequence; the health-check ("not ready") explanation of load-balancer coordination; the definitions of race condition, deadlock and file descriptor.
  - In the demo logs the database was closed before the background job server stopped. Strict reverse order (as taught) would stop the job server first, since its workers may still use the database. The illustrative sketch follows the taught reverse order.
- **Illustrative vs observed:**
  - **Illustrative:** the startup/shutdown order diagram, the network diagram and the Go sketch (written for this note, not the demo's source).
  - **Observed in the demo:** the startup logs, the "signal received: interrupt" log, the database and job-server shutdown logs, Asynq's worker messages, the final "exited properly" message, and the roughly 1-second shutdown.
- **The creator's opinions:** 30 seconds as a usually sufficient timeout for typical backends.

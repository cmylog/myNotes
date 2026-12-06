---
tags:
  - backend
  - real-time
  - websockets
  - sse
  - pub-sub
created: 2026-11-03
status: complete
---

# 25 Real-Time Backends

Part of [Backend from First Principles](../README.md) · Previous: [24 Object Storage Part 2](../24%20Object%20Storage%20Part%202/24%20Object%20Storage%20Part%202.md) · Next: [26 Testing for Backend Engineers](../26%20Testing%20for%20Backend%20Engineers/26%20Testing%20for%20Backend%20Engineers.md)

Everything the backend has done so far follows one shape: **the browser asks, the server answers**. Some features need the opposite: the **server must tell the browser something it never asked for**, the moment it happens. This lesson builds real-time communication from first principles: from **polling**, through **long polling** and **Server-Sent Events (SSE)**, to **WebSockets**. It then measures how many connections one machine can really hold, and shows what changes when real-time connections run on **many server instances** (pub/sub, delivery guarantees, catching up, fan-out).

---

## Contents

- [1. The requirement: a live board](#1-the-requirement-a-live-board)
- [2. The intuitive answer: polling](#2-the-intuitive-answer-polling)
- [3. Why polling doesn't scale](#3-why-polling-doesnt-scale)
- [4. Long polling](#4-long-polling)
- [5. Server-Sent Events (SSE)](#5-server-sent-events-sse)
- [6. SSE in practice, and its limit](#6-sse-in-practice-and-its-limit)
- [7. WebSockets: the handshake](#7-websockets-the-handshake)
- [8. WebSocket frames](#8-websocket-frames)
- [9. Masking: protecting proxies, not your data](#9-masking-protecting-proxies-not-your-data)
- [10. Heartbeats: ping and pong](#10-heartbeats-ping-and-pong)
- [11. How many connections can one machine hold? Limit 1: file descriptors](#11-how-many-connections-can-one-machine-hold-limit-1-file-descriptors)
- [12. Limit 2: ephemeral ports](#12-limit-2-ephemeral-ports)
- [13. Limit 3: memory](#13-limit-3-memory)
- [14. Many instances: a connection is state](#14-many-instances-a-connection-is-state)
- [15. Pub/sub between instances](#15-pubsub-between-instances)
- [16. Delivery guarantees and catching up](#16-delivery-guarantees-and-catching-up)
- [17. Fan-out and reconnection storms](#17-fan-out-and-reconnection-storms)
- [18. Summary and what's beyond](#18-summary-and-whats-beyond)

---

## 1. The requirement: a live board

Picture a task-management app. Two people are looking at the **same board**. One drags a task from **To do** to **In progress**. The other person, somewhere else in the world, should see the task move **live**: not after refreshing, not after navigating.

The obstacle: in HTTP, **the client always starts the conversation** (see [lesson 05](../05%20HTTP%20for%20Backend%20Engineers/05%20HTTP%20for%20Backend%20Engineers.md)). The server can only **reply** to something the browser already asked, or hold a request open for a while, but it can't **speak first**. If the server has news nobody asked for, there's no ordinary way to send it.

---

## 2. The intuitive answer: polling

If the server can't announce changes, the **client keeps asking** in a loop. This is **polling**:

> Every 3 seconds: *"Has anything changed on board 412 since my last check?"*

- **Usually** the answer is "no".
- **Occasionally** it's "yes", and the server sends either the specific change or "something changed, re-fetch the board".

```js
// Illustrative polling loop
setInterval(async () => {
  const res = await fetch(`/boards/412/changes?since=${lastSeen}`);
  const changes = await res.json();
  if (changes.length) applyChanges(changes);
}, 3000);
```

**Demo (shown in the lesson):** two browsers polling every 3 seconds, each with a **request counter** and an **"unchanged" counter**. Both counters climbed together almost all the time. Only when one browser moved a task did the other's next poll bring a real change. **Most requests were wasted.**

Polling **works**. For an internal tool with a few users, polling every few seconds is a perfectly reasonable choice. For a user-facing product at scale, it breaks down.

---

## 3. Why polling doesn't scale

### Delay

With a 3-second interval, a change waits on average **half the interval (about 1.5 s)** before the other user sees it. That's pure arithmetic: the average delay is always half the polling interval.

### Fixing the delay multiplies the cost

Try polling **every second** instead. With **10,000** people viewing boards at once:

| Interval | Requests per second |
|---|---|
| 3 s | about **3,333** |
| 1 s | **10,000** |

Each of these is a **full HTTP request**: load balancer → authentication middleware (token validation) → logging middleware → service → **database query** → JSON serialization (see [lesson 10](../10%20Controllers%2C%20Services%2C%20Repositories%2C%20Middlewares%20and%20Request%20Context/10%20Controllers%2C%20Services%2C%20Repositories%2C%20Middlewares%20and%20Request%20Context.md#1-the-request-life-cycle-inside-the-server)). That's thousands of DB queries per second, nearly all answering "nothing changed". Making the experience 3× snappier made the bill 3× worse.

### Cost scales with viewers, not events

A board where **nothing** happens all day costs as much as a board that changes every second. You pay for **requests** (the medium), not for **events** (the value).

### Mobile battery and data

Each poll wakes the phone's **radio**, one of the most power-hungry things a phone does. Polling drains users' battery and data even when nothing changes.

### What we actually want

1. **The server speaks first**, as soon as something happens.
2. We **pay per event**, not per viewer or per request.

---

## 4. Long polling

The first idea: if the server can only answer questions, **ask a question and let the server take its time answering**.

1. The browser sends a request.
2. The server **doesn't reply immediately**. It holds the request open, sometimes for a minute.
3. When something changes, the server sends the response, and that request ends.
4. The browser immediately sends a **new** long-poll request, and the cycle repeats.

This technique, and its problems, are documented in **RFC 6202**. The main weakness is the **gap**: after a response, the browser must process it and open a fresh request. During that window the server has **no open request** for that client, so events must be buffered or are missed.

- **Best case:** latency is about **one network transit**.
- **Worst case:** more than **three** (response, new request, next response).

Long polling was used for years, but it's a workaround.

---

## 5. Server-Sent Events (SSE)

A cleverer idea: **what if the response simply never ends?**

1. The browser sends a normal HTTP **GET**.
2. The server replies **`200`** with **`Content-Type: text/event-stream`**.
3. It **never closes** the response. Whenever there's news, it writes a few lines of text into the same open response.
4. The connection stays open as long as the tab does. If it drops, the client reconnects.

SSE is **not a new protocol**; it's plain HTTP (headers plus a streaming body).

### The format

```text
id: 1042
event: task.moved
data: {"taskId":"t_88","from":"todo","to":"in_progress"}

id: 1043
event: task.created
data: {"taskId":"t_91","title":"Write tests"}

retry: 5000

```

*(Illustrative stream. Each event ends with a blank line.)*

| Field | Purpose |
|---|---|
| `id` | Event ID. The client remembers the last one it received. |
| `event` | Event type, e.g. `task.moved`, `task.deleted`, `task.created` |
| `data` | The payload; the frontend uses it directly, e.g. to insert a card |
| `retry` | How many milliseconds the browser should wait before reconnecting |

That's essentially the whole format. Lines starting with `:` are comments, often used as keep-alives.

### Built-in reconnection and resume

SSE is a web standard, so the browser's **`EventSource`** API handles a lot for you:

- If the connection drops, the browser **waits and reconnects automatically**.
- On reconnect it sends a **`Last-Event-ID`** header with the last `id` it received, so the server can **send everything since then** and the UI catches up instantly. You don't write this logic yourself.

```js
// Illustrative client
const source = new EventSource("/boards/412/events");
source.addEventListener("task.moved", (e) => moveCard(JSON.parse(e.data)));
```

```bash
# Illustrative: watch an SSE stream with curl
curl -N -H "Accept: text/event-stream" http://localhost:8080/boards/412/events
```

**Demo (shown in the lesson):** using curl as the client against a local server, a stream of events appeared, each with an `id`, an event name (task moved, deleted, created) and `data`.

---

## 6. SSE in practice, and its limit

SSE is **not a toy version of WebSockets**. Real systems use it:

- **Uber's** push platform, which tells drivers about trips, was originally built on SSE.
- **LinkedIn's** instant messaging (including typing indicators and read receipts) used SSE.
- **LLM APIs** stream tokens to your CLI or browser using SSE. When you watch an answer appear word by word, each piece arrives in an SSE `data` field.

Because it's plain HTTP, SSE works almost everywhere without compatibility worries.

### The limit: one direction

As the name says, these are **server-sent** events. The server can talk all day, but the **browser can't send anything back over the same connection**. When a user drags a task, the browser must send a **separate POST** request.

For many products, **SSE for updates plus normal requests for actions** is a completely fine architecture. For the live board, though, we'd like **both directions on one connection**.

---

## 7. WebSockets: the handshake

**WebSockets** give **two-way** communication over a single connection.

**Demo (shown in the lesson):** a command-line WebSocket client connected to a local server on port 7821 at `/echo`. It logged a TCP connection, then **"connected"** with response headers `Upgrade: websocket`, `Connection: Upgrade` and `Sec-WebSocket-Accept`. Messages such as "task moved on board 412" were echoed back, and the server also pushed its own messages.

### It starts as HTTP

A WebSocket connection **begins as a normal HTTP GET**, so it passes through everything that already understands HTTP: proxies, load balancers, firewalls.

```http
GET /echo HTTP/1.1
Host: localhost:7821
Upgrade: websocket
Connection: Upgrade
Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==
Sec-WebSocket-Version: 13
```

```http
HTTP/1.1 101 Switching Protocols
Upgrade: websocket
Connection: Upgrade
Sec-WebSocket-Accept: s3pPLMBiTxaQ9kYGzzhZRbK+xOo=
```

*(This key/accept pair is the example from the WebSocket specification, RFC 6455.)*

1. The browser sends `Upgrade: websocket` and a **`Sec-WebSocket-Key`**: **16 random bytes, Base64-encoded**.
2. The server appends a **fixed string** defined in the specification to that key, takes the **SHA-1** hash, **Base64-encodes** it, and returns it as **`Sec-WebSocket-Accept`**, with status **`101 Switching Protocols`**.

```python
# Illustrative: how the accept value is computed
import base64, hashlib
GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"   # fixed string from RFC 6455
key = "dGhlIHNhbXBsZSBub25jZQ=="
accept = base64.b64encode(hashlib.sha1((key + GUID).encode()).digest()).decode()
# → "s3pPLMBiTxaQ9kYGzzhZRbK+xOo="
```

**This isn't security.** Anyone can compute it. Its job is to prove that whatever answered **actually understood the WebSocket request**, and isn't, say, a cache replaying an old `200` response.

### After the handshake

The connection stays open but is **no longer HTTP**: no headers, no methods, no status codes. It's a **bidirectional stream of frames**, and **both sides can write at any time**.

---

## 8. WebSocket frames

Each message travels as one or more **frames**. The start of a frame (from RFC 6455):

```text
 0               1
 0 1 2 3 4 5 6 7 0 1 2 3 4 5 6 7
+-+-+-+-+-------+-+-------------+
|F|R|R|R| opcode|M| payload len |
|I|S|S|S|  (4)  |A|     (7)     |
|N|V|V|V|       |S|             |
| |1|2|3|       |K|             |
+-+-+-+-+-------+-+-------------+
| extended length (0, 2 or 8 bytes) | masking key (0 or 4 bytes) | payload… |
```

| Field | Meaning |
|---|---|
| **FIN** (1 bit) | This is the **last piece** of a message |
| **RSV1–3** (3 bits) | Reserved (for extensions) |
| **Opcode** (4 bits) | Frame type: **0** continuation, **1** text, **2** binary, **8** close, **9** ping, **10** pong |
| **MASK** (1 bit) | Whether the payload is masked (section 9) |
| **Payload length** (7 bits) | **0–125**: that's the length. **126**: the real length follows in **2 bytes**. **127**: the real length follows in **8 bytes**. |

Small messages have a **tiny header**: **2 bytes**, plus a 4-byte masking key on frames sent by the browser. Compare that with polling, where every request carries **hundreds of bytes of HTTP headers**.

---

## 9. Masking: protecting proxies, not your data

Every frame **from the browser to the server** must be **masked**: each payload byte is **XORed** with one byte of a **4-byte key**, cycling through the key. The key is sent **in clear text** at the front of each frame, so anyone watching the network can unmask it with one line of code. **It isn't encryption.** (For confidentiality, use `wss://`, i.e. WebSockets over TLS.)

### Why it exists: cache poisoning

While the protocol was being designed, researchers showed an attack against real **caching proxies** on the internet:

1. A malicious page opens a connection to a server **the attacker controls** and performs something that looks like an HTTP upgrade.
2. It then sends bytes crafted to look like a **fresh HTTP GET for a popular file**, e.g. a widely used analytics script.
3. An intermediary proxy that **doesn't understand the new protocol** sees what looks like a normal request and response, and **caches the attacker's response**.
4. Everyone behind that proxy now receives the **attacker's file** instead of the real one.

**Masking prevents this.** The browser masks everything with a **fresh random key** that the page's JavaScript **can't predict**. The attacker controls what they send, but **not the bytes that appear on the wire**, so they can't forge an HTTP request inside the stream. That's why the specification requires a **new random key for every frame**.

Masking protects **the internet's infrastructure** (the arrangement between you, your users and the proxies in between), not your data.

---

## 10. Heartbeats: ping and pong

Opcodes **9 (ping)** and **10 (pong)**: either side can send a ping, and the other **must answer with a pong**. This is a **heartbeat**.

**Why it's needed:** TCP gives no warning when a connection silently dies. A user walks into a lift or the phone switches from Wi-Fi to mobile data, and **nothing** arrives: no error, no close. The server keeps holding a socket it believes is alive. To a socket, an **idle** connection and a **dead** one look exactly the same.

The only way to tell them apart is to **send something and see if anything comes back**. In practice, setups use a rule like: *if a ping gets no pong within about **30 seconds**, treat the connection as dead*, close it and free its resources.

---

## 11. How many connections can one machine hold? Limit 1: file descriptors

**Demo setup (shown in the lesson):** a Linux machine with **16 CPU cores** and about **61 GB of free memory**, running a few lines of **Go** that only **accept WebSocket connections and hold them**, with no application logic.

### Everything is a file

On Unix-like systems (Linux, macOS), **everything is a file**, including network sockets. A process refers to each open file through a **file descriptor** (FD), a small integer. **Every connection uses one FD**, so the number of connections is limited by how many **files a process may have open**.

```bash
ulimit -n        # → 1024 (the per-process soft limit in that shell)
```

**Demo results:**

- The server ran with a **1,024** limit and the load tester opened 2,000 connections. It stopped at **1,017**. The other **7 FDs** were overhead: stdin, stdout, stderr, the listening socket, and the **epoll** instance the runtime uses to watch sockets.
- **The client** got **no "connection refused"**. Its connections just **timed out** waiting for a handshake.
- **The server** logged **"too many open files"**, retrying with exponential backoff. It was **up and healthy** and still answered health checks, but **refused new connections**. That's a sneaky failure mode.

### Go raises its own limit

In the same shell, **Go** reported an FD limit of **1,048,575**, while **Python** reported **1,024**. The **Go runtime raises its own soft limit at startup**. A comment in Go's standard library explains why: some systems keep an artificially low soft limit for compatibility with old code using **`select`**, which has a hard-coded maximum FD (the size of `fd_set`). Go doesn't use `select`, so it lifts the limit for itself.

So the well-known *"you'll hit the 1,000-file-descriptor wall"* problem is **language-dependent**. Node, Python or Java programs usually need the limit raised (e.g. with `ulimit` or systemd's `LimitNOFILE`); Go handles it itself.

---

## 12. Limit 2: ephemeral ports

With about a million FDs available, the next run stopped at **28,190** connections with a different error: **"cannot assign requested address"**.

```bash
cat /proc/sys/net/ipv4/ip_local_port_range   # → 32768  60999
```

That's the range of **ephemeral ports** (temporary source ports the kernel assigns to **outgoing** connections): 60,999 − 32,768 + 1 = **28,232** ports. Minus **42** already used by other services on that shared machine gives **28,190**, exactly the limit observed. This limit can be **calculated in advance**.

### Whose ports ran out? The client's

A common myth: *"a server can only hold about 65,000 connections because there are only 65,535 ports."* **False.** A TCP connection is identified by a **4-tuple**:

```text
(source IP, source port, destination IP, destination port)
```

Every connection just has to be **unique across all four**.

- The **server** has one IP and one port (e.g. 7821), and that never changes.
- So connections must differ in the **source IP or source port**.
- The **load-testing client** had **one IP**, so only its **source port** could vary. Its ~28,000 ephemeral ports were the limit, **not the server's**.

**Fix:** give the client **three source IPs** and open **25,000 connections from each**. Result: **75,000 connections, zero failures**. The server held **75,009 FDs** (75,000 sockets plus the same overhead as before).

This is why real **load testing** needs **several client machines** (or several IPs) to generate enough connections.

---

## 13. Limit 3: memory

With ports no longer limiting, **memory** is the ceiling:

- **Idle server:** about **7.5 MB**.
- **With 75,000 open connections:** about **722 MB**.
- **Per connection:** about **9.7 KB** of the process's heap. Three measurements gave about 9,751, 9,752 and 9,881 bytes.

This is the **process's** memory only. The **kernel** keeps its own per-socket structures, which don't show up in the process's resident memory.

**Extrapolating:** **1 million** idle connections ≈ **just under 10 GB** of heap (plus kernel memory). That's very achievable on a 61 GB machine. So **a million idle connections is mostly a RAM question**.

Most of the roughly 9.7 KB isn't the socket itself. It's the **goroutine** started per connection (see [lesson 22](../22%20Concurrency%20and%20Parallelism/22%20Concurrency%20and%20Parallelism.md#10-go-goroutines-and-the-runtime-scheduler)) plus the **read/write buffers** given to it. That's why people pushing to extreme numbers **don't use one goroutine per connection**. They watch all sockets from one place with **epoll**, the event-loop approach (see [lesson 22](../22%20Concurrency%20and%20Parallelism/22%20Concurrency%20and%20Parallelism.md#7-mechanism-2-the-event-loop)).

---

## 14. Many instances: a connection is state

Production doesn't run one machine. There are several instances (autoscaling), and containers die and are replaced during **deployments** (see [lesson 19](../19%20Graceful%20Shutdown/19%20Graceful%20Shutdown.md)). Every user's connection may be dropped and must be re-established.

**Demo (shown in the lesson):** the same board, **two server instances** behind a **load balancer**.

1. Browser A connects and is routed to **instance 1**.
2. Browser B connects and is routed to **instance 2**.
3. A moves a task, and **nothing happens in B**.

**Why?** Instance 1 holds A's socket in its memory, a goroutine for it, and a note that this socket watches board 412. Instance 2 **has never heard of A**. They're separate processes, maybe in different countries.

The whole playlist worked to make the backend **stateless**, so any instance can serve any request (see [lesson 21.2](../21.2%20Scaling%20and%20Performance%20Engineering%20Part%202/21.2%20Scaling%20and%20Performance%20Engineering%20Part%202.md#1-statelessness-the-key-to-horizontal-scaling)). But **a persistent connection is state**: it lives in **one process's memory** and can't be moved or shared. Once an instance accepts a WebSocket, **it's the only one in the world that can talk to that user**.

### Sticky sessions don't solve this

A **sticky session** tells the load balancer to keep sending a client (including its reconnections) to the **same instance** (see [lesson 21.2](../21.2%20Scaling%20and%20Performance%20Engineering%20Part%202/21.2%20Scaling%20and%20Performance%20Engineering%20Part%202.md#2-load-balancers)). A stays on instance 1, but **B is still on instance 2**, which still knows nothing about A's change. Sticky sessions solve a different problem. The real need is for **instances to talk to each other**.

---

## 15. Pub/sub between instances

The usual solution is **publish/subscribe (pub/sub)**:

1. When something happens on board 412, the instance that **receives** the change doesn't try to deliver it itself. It **publishes** the event to a **topic** (e.g. `board:412`).
2. A broker such as **Redis**, **NATS** or **Kafka** hands the event to **every instance subscribed** to that topic.
3. Each instance checks **its own connections**, finds those watching board 412, and **writes the frame** to them.

```text
Browser A ──ws──▶ Instance 1 ──publish "board:412"──▶ ┌────────┐
                                                      │ Broker │──▶ Instance 1 → its watchers
Browser B ◀──ws── Instance 2 ◀──────────────────────── └────────┘──▶ Instance 2 → Browser B
```

The instance that **receives** a change and the one that **delivers** it can now be on different machines.

**Demo (shown in the lesson):** again two browsers on two instances, but with pub/sub. When browser A moved a task, browser B saw it **instantly**.

---

## 16. Delivery guarantees and catching up

### Redis pub/sub is fire-and-forget

**Redis pub/sub** (see [lesson 13](../13%20Caching/13%20Caching.md#10-where-backends-use-redis)) doesn't store messages. If an instance isn't subscribed **at the moment** a message is published, that message is **gone**: no queue, no delay, no retry.

Example: during a deployment, an instance goes down and its replacement comes up. Every message published **in the seconds between** for that instance's users is lost. Those users see the changes only after a **refresh**.

| Guarantee | Meaning | Tools |
|---|---|---|
| **At most once** | Delivered once or not at all; may be lost | **Redis pub/sub** |
| **At least once** | Stored and **acknowledged**; retried until confirmed, so duplicates are possible | **Redis Streams**, **Kafka**, message queues (see [lesson 14](../14%20Task%20Queues%20and%20Background%20Jobs/14%20Task%20Queues%20and%20Background%20Jobs.md#5-acknowledgements-and-visibility-timeout)) |

Choose knowingly.

### Catching up after a disconnect

Clients disconnect all the time: a phone switches networks, a laptop lid closes, or a load balancer hits its **idle timeout**. A production real-time system needs a **catch-up strategy**, not just a delivery strategy.

The shape is the same as SSE's `Last-Event-ID`:

1. **Number every message** (a sequence number or ID).
2. On reconnect, the client says **the last number it received**.
3. The server sends **everything after that** (which means recent messages must be **stored** somewhere to replay).

```text
client → "I'm at sequence 0"
server → msg 1, msg 2          … connection drops …
client → "reconnecting, last received: 2"
server → msg 3, msg 4, …
```

Uber's push system works this way.

---

## 17. Fan-out and reconnection storms

### Fan-out

**Fan-out** means delivering one event to many recipients. If **30,000** people watch the same board, one moved task means **30,000 writes**:

```text
work = number of events × number of subscribers
```

**Discord** wrote about communities with **30,000 people online**, where publishing a single event took about **900 ms to 2.1 s**, a serious problem for a messaging platform. Their fix was to **spread the fan-out across machines**, so each machine that **owns** some of the recipients does its share of the delivery.

### Reconnection storms

If an instance holding **50,000 connections** dies, all 50,000 clients **reconnect at the same moment**, and each wants its **initial state** (boards, tasks, who's online). That's **50,000 expensive requests in about one second**.

**Slack** described this problem. Their fix was to make connecting **cheap**: an **edge cache** holds what a client needs to start, so a reconnection storm is absorbed at the edge and **doesn't reach the core** services.

---

## 18. Summary and what's beyond

| Technique | How it works | Strength | Weakness |
|---|---|---|---|
| **Polling** | Client asks on an interval | Simple, works anywhere | Delay ≈ half the interval; cost scales with **viewers**, not events; drains battery |
| **Long polling** | Server holds each request until there's news | Near-instant delivery | Gap between responses; up to about 3 transits of latency |
| **SSE** | One HTTP response that never ends | Plain HTTP; automatic reconnect and `Last-Event-ID` resume | **Server → client only** |
| **WebSockets** | HTTP upgrade → bidirectional frames | Two-way, tiny frame headers | More moving parts (heartbeats, state, scaling) |

**Connection limits on one machine** (from the demo):

1. **File descriptors.** Every socket is a file; the default is often 1,024, but Go raises its own limit.
2. **Ephemeral ports.** About 28,000 per source IP; this limited the **load-testing client**, not the server.
3. **Memory.** About 9.7 KB of heap per idle connection in Go, so a million connections is roughly 10 GB.

**Multi-instance real-time** needs **pub/sub** between instances, a conscious choice between **at-most-once** and **at-least-once** delivery, a **catch-up** strategy using message IDs, and attention to **fan-out** and **reconnection storms**.

### Not covered (each is a deep topic)

- **Presence**: showing who's online.
- **Collaborative editing**: several people changing the same thing at once (like live cursors in Notion or Google Docs), which needs algorithms such as **CRDTs** (Conflict-free Replicated Data Types).

Everything in this lesson is the foundation those features build on.

---

## Key takeaways

- HTTP is **client-initiated**, so real-time features need a way for the server to **push**.
- **Polling** costs per viewer and wastes most requests. **Long polling** has gaps. **SSE** keeps one HTTP response open (server → client, with built-in reconnect and resume). **WebSockets** upgrade HTTP into a **two-way stream of frames**.
- The WebSocket **handshake** (`Sec-WebSocket-Key` → SHA-1 + fixed GUID → `Sec-WebSocket-Accept`, `101`) proves protocol understanding, not security.
- **Client-to-server masking** stops cache-poisoning attacks on proxies; it isn't encryption.
- **Ping/pong heartbeats** detect dead connections, which otherwise look idle.
- Connection capacity is limited by **FDs**, **ephemeral ports (per source IP, on the client)** and **memory**. A TCP connection is a **4-tuple**, so there's no 65k-per-server limit.
- **Connections are state**: across instances, use **pub/sub**. Sticky sessions don't help.
- **Redis pub/sub is at-most-once.** Use streams or queues for at-least-once, and **sequence IDs** for catch-up.
- Watch **fan-out** (events × subscribers) and **reconnection storms** (make connecting cheap).

---

## Review questions

1. Why can't a normal HTTP server push data to a browser that hasn't asked for it?
2. How does polling work? When is it a reasonable choice?
3. What is the average delay with a 3-second polling interval? Why?
4. How many requests per second do 10,000 viewers generate at 3 s and at 1 s intervals? What does each request cost?
5. What does "cost scales with viewers, not events" mean?
6. How does long polling work? What is its main weakness?
7. How does SSE work at the HTTP level? Which header identifies it?
8. Name the four SSE fields and their purposes.
9. What does the browser's `EventSource` do automatically on disconnect?
10. Give real-world examples of SSE. What is its key limitation?
11. Describe the WebSocket handshake. What does `101 Switching Protocols` mean?
12. How is `Sec-WebSocket-Accept` computed? Why isn't it a security feature?
13. Describe the fields of a WebSocket frame header. How does the payload-length encoding keep small frames cheap?
14. What is masking? Which direction is masked, and what attack does it prevent?
15. Why do WebSockets need ping/pong heartbeats?
16. Why does each connection use a file descriptor? What happened at the 1,024 limit, from both the client's and server's view?
17. Why did Go and Python report different FD limits in the same shell?
18. What is an ephemeral port? Why did the test stop at 28,190 connections?
19. Why is "a server can only hold 65k connections" false? What identifies a TCP connection?
20. How was the port limit overcome? Why does load testing need several machines?
21. About how much memory did each idle connection use, and where did most of it go?
22. Why does a persistent connection break statelessness? Why don't sticky sessions fix the live-board problem?
23. How does pub/sub let instances deliver each other's events?
24. What's the difference between at-most-once and at-least-once delivery? Which tools give each?
25. How does a client catch up after reconnecting?
26. What is fan-out? How did Discord address it?
27. What is a reconnection storm? How did Slack address it?
28. Name two real-time topics beyond this lesson's scope.

---

## Source

- [25. Real-Time Backends](https://www.youtube.com/watch?v=wUQryt697cs&list=PLui3EUkuMTPgZcV0QhQrOcwMPcBCcd_Q1). Written from the video's auto-generated transcript, following its teaching order. The transcript ends with the summary and the topics not covered.
- **Corrected names and terms:** Server-Sent Events ("server send events"), `text/event-stream` ("text /event dashream"), SHA-1 ("S1"), Base64 ("B 64"), bidirectional ("birectional"), XOR ("x odd", "exors"), epoll ("eole", "e- pole"), pub/sub ("popsup"), Redis ("radius"), Redis Streams ("ready streams"), NATS ("nats"), TCP ("T connection"), "1,017" ("1,17"), "1,048,575" ("1,4,575" / "1,48,575"), curl ("call"). The demo's WebSocket CLI was probably `websocat`; the note doesn't name it.
- **Clarifications:**
  - The transcript's port-exhaustion explanation first says the ports ran out "on the server", then explains it was the client's. The note follows the explanation: the **load-testing client's** ephemeral ports.
  - Only **client-to-server** frames are masked (server frames must not be), so a small browser frame has a 6-byte header, not 2.
  - RFC 6202 describes long polling's latency as about one network transit in the best case and over three in the worst case.
  - SSE's `EventSource` only supports GET and can't set custom headers. Over HTTP/1.1, browsers limit open connections per domain (about 6), which HTTP/2 relaxes. These weren't in the video.
  - Uber's push platform began on SSE and later moved to a different transport. LinkedIn's use of SSE is from its own engineering write-ups.
  - The cache-poisoning experiment is the 2011 study by Huang et al., which motivated masking in RFC 6455.
  - The 30-second pong timeout is a common configuration choice, not part of the WebSocket specification. Browser JavaScript can't send protocol-level pings itself; apps often add their own heartbeat messages.
  - The video's claim that Go sets the limit to "max minus one" to detect later changes, and the 1,048,575 value, are reported as shown in the demo; I didn't check Go's source.
  - Per-connection memory: the transcript gives about 9,750 bytes in the main text and "9.6 KB" in the summary; the note uses about 9.7 KB.
  - Discord's fan-out fix (a library called Manifold) and Slack's edge cache (Flannel) are named in those companies' engineering blogs; the video doesn't name them.
- **Illustrative, not observed:** the polling, SSE, `EventSource`, curl, Python and pub/sub snippets and the SSE stream were written for this note. The handshake key/accept pair is the example from RFC 6455. The demo numbers (1,017; 1,048,575 vs 1,024; 28,190; 75,000 and 75,009 FDs; 7.5 MB → 722 MB; 9,751/9,752/9,881 bytes) were shown in the video and are reported, not reproduced. The browser names in the two-browser demos are omitted.
- **The creator's views:** SSE is a serious tool, not an inferior one; polling is fine for small internal tools; collaborative editing and presence could fill hours of lectures.



!Pasted image 20261126091321.png
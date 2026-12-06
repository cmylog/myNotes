---
tags:
  - backend
  - caching
  - redis
created: 2026-11-03
status: complete
---

# 13 Caching

Part of [Backend from First Principles](../README.md) · Previous: [12 Databases with Postgres](../12%20Databases%20with%20Postgres/12%20Databases%20with%20Postgres.md) · Next: [14 Task Queues and Background Jobs](../14%20Task%20Queues%20and%20Background%20Jobs/14%20Task%20Queues%20and%20Background%20Jobs.md)

Caching is one of the main reasons fast applications feel fast. This lesson defines caching, shows how Google, Netflix and X (Twitter) rely on it, walks through the three levels of caching a backend engineer meets (network, hardware, software), and ends with the everyday uses of in-memory stores like **Redis**.

## Contents

1. [What caching is](#1-what-caching-is)
2. [Real-world examples](#2-real-world-examples)
3. [The three levels of caching](#3-the-three-levels-of-caching)
4. [Network caching: CDNs](#4-network-caching-cdns)
5. [Network caching: DNS](#5-network-caching-dns)
6. [Hardware caching and why RAM is fast](#6-hardware-caching-and-why-ram-is-fast)
7. [Software caching: in-memory key–value stores](#7-software-caching-in-memory-keyvalue-stores)
8. [Caching strategies: cache-aside and write-through](#8-caching-strategies-cache-aside-and-write-through)
9. [Eviction policies](#9-eviction-policies)
10. [Where backends use Redis](#10-where-backends-use-redis)

---

## 1. What caching is

**In one sentence:** caching is a way to **reduce the time and effort** needed to do some work.

**More precisely:** caching means keeping a **subset** of some data (not all of it) in a place that is **faster and easier to access** than where the data normally lives.

- The **primary** data stays in its main home (a database, an origin server, a slow computation).
- A **copy** of part of it is kept somewhere quick.
- Which part gets copied depends on things like **how often** the data is used and **how likely** it is to be needed again soon.

Two words you'll hear constantly:

| Term | Meaning |
| --- | --- |
| **Cache hit** | The data you asked for **is** in the cache, so it's returned quickly. |
| **Cache miss** | The data **isn't** in the cache, so it has to be fetched or computed the slow way (and is usually then stored in the cache for next time). |

Caching matters most in high-performance systems that measure **latency** (the time a request takes) in tens of microseconds or milliseconds.

---

## 2. Real-world examples

### Google Search: caching expensive computation

Answering a search involves **crawling**, **indexing** and **ranking** billions of web pages. That is **computationally expensive**: lots of CPU, memory and other resources.

A query like "what is the weather today" is searched millions of times a day. Without caching, Google would recompute the results **every single time**, which means high latency and heavy server load.

With caching (as described in the lesson, at a high level):

1. Google stores computed results in a **distributed in-memory cache**: cache servers spread across the world, holding data in RAM.
2. When someone searches, the system first checks the cache.
3. **Hit:** return the stored results instantly.
4. **Miss:** run the full ranking workflow, return the results, **and store them in the cache** so the next person searching the same thing gets them quickly.

### Netflix: caching heavy content close to users

Netflix streams enormous amounts of video (many terabytes) to millions of people worldwide, with little buffering.

- **Encoding:** each movie is prepared in several **resolutions** (1080p, 720p, 480p…). Depending on your device and network speed, you're sent a suitable version, which saves your bandwidth and Netflix's server load.
- **CDN (content delivery network):** Netflix's **origin servers** (say, in data centres in the US) hold the actual movies. Copies of content are also placed on servers at **edge locations** around the world.

Why edge locations matter: if every request went to US servers, people in the US would get low latency, but someone in India would wait much longer, simply because of physical distance. Serving content from a server **near the user** fixes that.

Netflix doesn't copy **everything** to every edge location; that would cost far too much. It uses algorithms (including machine learning and trend analysis of what people in each region watch) to decide **which subset** to cache where. This is the definition of caching in action: a carefully chosen subset, in a faster place.

CDNs aren't only for video. They're widely used for **images** and for websites' **static assets** (HTML, CSS, JavaScript). Platforms like **Vercel** have an edge network too: a request to a frontend deployed there is served from the nearest region instead of the origin.

### X (Twitter): caching results that change slowly

X's **trending topics** come from analysing millions of tweets in real time with heavy machine-learning algorithms, GPUs and terabytes of data.

If this ran for **every user** who opened the trending section, the servers would collapse within minutes.

But trends don't change every second. If an election is trending in a country, it'll probably stay there for hours or days. So it's **safe to cache**:

- Every few minutes (the exact interval and algorithms aren't public; this is a rough illustration), the trends are recomputed.
- The results are stored in an **in-memory key–value store** such as **Redis**.
- Users get the cached result instantly.

The same strategy applies to Facebook, LinkedIn, YouTube and other social platforms.

### The pattern

Caching comes into play when you want to avoid:

1. doing **heavy computation** again and again, or
2. sending **large amounts of data** from far away again and again.

And caching only works well because the cache is a **subset**: cache memory is **more expensive** than disk storage, so you can't keep everything there.

---

## 3. The three levels of caching

Caching exists everywhere, from CPUs to browsers. For backend work, three levels appear most often:

| Level | Examples |
| --- | --- |
| **Network** | CDNs, DNS caching |
| **Hardware** | CPU caches (L1, L2, L3), RAM |
| **Software** | In-memory stores like Redis and Memcached |

"Software caching" isn't purely software: Redis is fast **because** it uses RAM, a hardware feature. It's called software caching because **you interact with it through software**: a library in your code.

---

## 4. Network caching: CDNs

A **CDN (content delivery network)** caches content on servers that are **geographically close** to users, to reduce latency and take load off the **origin server** (the server that holds the original content).

Words with **"edge"** in them (edge servers, edge nodes, edge computing) all mean the same idea: **work happening on a server near you**, instead of at one central location.

### How a CDN request works

```
User's browser
   │ 1. requests https://cdn.example.com/video.mp4
   ▼
DNS lookup ──► 2. CDN's DNS picks the nearest PoP
   │
   ▼
PoP (a cluster of edge servers near the user)
   │ 3. Is the file in the cache?
   ├── hit  ──► 4a. serve it straight to the user
   └── miss ──► 4b. fetch from origin server, cache it, then serve it
```

1. The user requests a resource (an image, video or web page) by entering a URL.
2. The browser sends a **DNS query** to turn the domain name into an **IP address**. The CDN's DNS system routes the request to the nearest **PoP**.
   - **PoP (point of presence):** a location in a region that contains **multiple edge servers**.
   - The choice is based on things like the user's **geographic location** and **network conditions**. Example: a user in New York is directed to a PoP near New York.
   - (The lesson also gives a rough illustration where a user with a poor connection might be routed to a PoP holding lower-quality versions of a video.)
3. The edge server checks whether the content is **cached**.
4. **Cache hit:** it sends the content immediately (the happy path).
   **Cache miss:** it fetches the content from the **origin server** (e.g. in the US for a user in India), then serves it. The cached copy is a real copy of the origin's content, not something different.

### TTL (time to live)

CDNs keep content only for a set time, called the **TTL (time to live)**. Companies pick a sensible duration, e.g. a few hours, because after that there may be a new version or regional changes. When the TTL expires, the next request fetches **fresh content** from the origin and caches it with a new TTL.

(HTTP caching headers, which tell browsers and CDNs how long they may cache a response, are covered in [lesson 05](../05%20HTTP%20for%20Backend%20Engineers/05%20HTTP%20for%20Backend%20Engineers.md#9-http-caching).)

---

## 5. Network caching: DNS

Every time you visit a site, a **DNS lookup** turns its domain name into an IP address. With billions of users, DNS relies heavily on caching to keep this fast. (For a fuller explanation of DNS itself, see How DNS Works.)

### The full lookup (cache miss everywhere)

Suppose you type `example.com` and press Enter. Focusing only on DNS:

1. Your device sends a DNS query to a **recursive resolver**. This is usually run by your **ISP** (internet service provider: the company you get internet from, e.g. Jio, ACT or Airtel in India) or by a **public DNS provider** such as Google Public DNS or Cloudflare.
2. The resolver checks **its own cache**.
   - **Hit:** it returns the IP address immediately.
   - **Miss:** it asks other servers, step by step:
3. It asks a **root server**. Root servers don't know `example.com`'s IP, but they know where the **top-level domain (TLD)** servers are, e.g. for `.com`, `.org`, `.in`. The root server refers the resolver to the `.com` TLD server.
4. It asks the **`.com` TLD server**, which also doesn't know the IP, but knows the **authoritative name server** for `example.com`.
5. It asks the **authoritative name server**, the server that holds the real records for `example.com`, and gets the IP address.
6. It returns the IP to your device (and caches it).

It's called **recursive** because it keeps following referrals deeper and deeper until it finds the answer.

That's a lot of round trips, which is exactly why DNS caches at **many layers**.

### The layers of DNS caching

| Layer | What it does |
| --- | --- |
| **Browser** | Chrome, Firefox and other modern browsers keep their own DNS cache from earlier visits. |
| **Operating system** | Windows, macOS and Linux keep a local DNS cache. On a hit, the query never leaves your machine. |
| **Recursive resolver** | Your ISP's or a public resolver caches answers, so it can skip the root → TLD → authoritative chain. |
| **Authoritative / other servers** | Some also cache, to avoid further requests. |

Each answer is cached only for its own **TTL**, so changes eventually spread.

---

## 6. Hardware caching and why RAM is fast

### CPU caches

If you've studied computer science, you'll recognise this hierarchy:

```
CPU cores
  ├── L1 cache   (smallest, fastest, per core)
  ├── L2 cache
  └── L3 cache   (shared between cores)
RAM (main memory)
Disk (HDD / SSD), network storage…   (largest, slowest)
```

The CPU keeps frequently used or soon-to-be-used data in L1/L2/L3 so it doesn't have to wait for RAM.

**Example: arrays.** Looping through an array in order (1, 2, 3, 4, 5…) is very fast. When you start reading elements in sequence, the processor **predicts** you'll want the neighbouring elements and loads that block of memory into a CPU cache ahead of time.

### Why RAM is fast (and why it can't replace disk)

The part that matters most for backends is **RAM (random access memory)**, because in-memory stores like Redis and Memcached keep their data there.

| | **RAM** | **Hard disk (HDD)** |
| --- | --- | --- |
| How data is reached | Electronically: any memory address can be reached directly by its address, in roughly the **same time**, wherever it is. That's what "random access" means. | Mechanically: a read head has to move over a spinning disk to find the data. (SSDs have no moving parts but are still much slower than RAM.) |
| Speed | Very fast | Much slower |
| Capacity | Limited | Large |
| **Volatile?** | **Yes**: everything is lost when the power goes off | No: data is physically written and stays |

So RAM trades **capacity and persistence** for **speed**. It's not a replacement for disk; each has its role:

- **RAM:** fast access.
- **Disk:** slower, but the data is **persistent** (see [lesson 12](../12%20Databases%20with%20Postgres/12%20Databases%20with%20Postgres.md#3-disk-based-databases-ram-vs-disk)).

In-memory stores combine the two: they serve reads and writes from **RAM**, and some (notably Redis) can also save their data to **disk** in the background and load it back into memory when they restart. That is the tool's job, not yours. Every read or change you make happens in RAM, which is why they're so fast.

---

## 7. Software caching: in-memory key–value stores

In backend development, the common tools are **Redis**, **Memcached**, and managed cloud services such as **AWS ElastiCache**. They're often described as **in-memory, key–value, NoSQL databases**. Breaking that down:

| Part of the name | Meaning |
| --- | --- |
| **In-memory** | Data lives in **RAM**, not on disk like PostgreSQL or MySQL. That's why it's fast. |
| **Key–value** | No tables, rows or schemas. You store a value under a **key** and fetch it back by that key. The value can be a string, number, list, JSON… (the exact data types depend on the tool). |
| **NoSQL** | They don't enforce the strict structure of SQL databases. |

Using one from code is simple: install your language's client library (e.g. a Redis client for Node.js), then **set** a value under a key and **get** it back by the key. There are no complex queries or joins. Understanding what happens underneath helps you make good decisions about **what** to cache and **when**.

---

## 8. Caching strategies: cache-aside and write-through

### Cache-aside (lazy caching)

You only cache data **when someone actually asks for it**:

```
request ──► is it in the cache?
              ├── yes ──► return it
              └── no  ──► fetch from the database
                          ──► store it in the cache
                          ──► return it
```

The next request for the same data (from anyone) is a cache hit.

It's called **lazy** because you don't cache things in advance by predicting what will be needed. It's a very common pattern in backend development.

### Write-through

This is about **keeping the cache updated** when data changes.

Whenever something is created or changed (a `POST`, `PUT` or `PATCH`), in the **same request flow** you:

1. update the **database**, and
2. update the **cache** with the same change.

| Pros | Cons |
| --- | --- |
| The cache always holds the latest data, so you don't serve stale (outdated) data. | Every write does extra work, because it has to update two places. |

---

## 9. Eviction policies

The cache lives in RAM, which is limited (and managed services like ElastiCache have a storage limit). Sooner or later it fills up. Since a cache is only a **subset** of the data anyway, you must decide **what to remove** to make room for newer, more important data. Removing entries this way is called **eviction**, and the rule for choosing what to remove is the **eviction policy**.

Illustrative setup: the cache is full with keys 1, 2, 3, 4, and key 5 needs to go in.

| Policy | How it chooses | Example |
| --- | --- | --- |
| **No eviction** | Nothing is removed. New writes simply **fail** with an "out of memory" error. This is what you get if you don't configure a policy. | Inserting key 5 fails. |
| **LRU: least recently used** | Removes the key that was **accessed longest ago**. | Keys 1–3 were used today, key 4 yesterday → **key 4** is removed. |
| **LFU: least frequently used** | Removes the key accessed the **fewest times**. | Access counts: key 1 = 5, key 2 = 10, key 3 = 6, key 4 = 23 → **key 1** is removed. |
| **TTL-based** | Keys can be given a **time to live** and expire automatically. When space is needed, the key **closest to expiring** is removed. | Whichever key has the shortest remaining TTL is removed. |

---

## 10. Where backends use Redis

### 1. Caching database query results

**Situation:** a query joins many tables and aggregates millions of rows down to a few results. Monitoring shows the API that runs it is called very often (say, on the landing page or dashboard), putting heavy load on the database.

**Fix:**

1. Before running the query, check the cache.
2. On a miss, run the query **once** and store the result with a **TTL** (e.g. one hour).
3. Serve later requests from the cache.
4. When the underlying data changes, **update or delete** the cached entry.

This saves compute, reduces database load, and lowers the API's latency.

**Real-world examples:**

- **E-commerce (e.g. Amazon)** caches product details, prices (in some cases) and inventory data. During a big sale on a popular laptop, millions of people open the same product page. The description and images rarely change, so querying the database for each visit would be wasted load. The database is kept free for important work.
- **Social media (e.g. X, Facebook)** caches **user profiles**, which change maybe a few times a year. A celebrity's profile might be requested thousands of times a day, or millions around a movie release. When the user does edit it, the cache entry is **invalidated** (removed or replaced).

**The pattern:** data that is **read a lot** but **written rarely** is a strong candidate for caching.

### 2. Storing sessions

In session-based authentication (see [lesson 08](../08%20Authentication%20and%20Authorization/08%20Authentication%20and%20Authorization.md#3-three-building-blocks-sessions-jwts-cookies)), after a successful login a **session** is created for the user and stored somewhere. **Every** API request then needs to look that session up.

Keeping sessions in **Redis** instead of the main database:

- makes that lookup much faster (RAM vs disk), so every API call has lower latency, and
- keeps a flood of session lookups off your database.

### 3. Caching external API responses

**Situation:** your backend calls an external **weather API**, processes the data, and sends it to your frontend.

Without caching, **every** request to your API causes another request to the weather API. With many users, you'll make thousands of external calls and quickly:

- run up your **bill** (many APIs charge per call), or
- hit their **rate limit** (a cap on how many calls you may make).

Weather doesn't change every second, so it's safe to cache:

1. Fetch it once and store it in the cache with a **TTL of, say, one hour**.
2. For that hour, all requests use the cached value.
3. When the TTL expires, the cache drops it automatically; the next request fetches fresh data and caches it again.

Whenever you depend on an external API, think about caching.

### 4. Rate limiting

**Rate limiting** caps how many requests a client may make in a time window, e.g. **50 requests per minute**. It protects you from bots and saves resources on expensive APIs.

It's usually a **middleware** (see [lesson 10](../10%20Controllers%2C%20Services%2C%20Repositories%2C%20Middlewares%20and%20Request%20Context/10%20Controllers%2C%20Services%2C%20Repositories%2C%20Middlewares%20and%20Request%20Context.md#7-common-middlewares)) that runs before the request reaches your route handler:

1. Read the client's public IP address, usually from the **`X-Forwarded-For`** header. This header is added by a **reverse proxy** such as Nginx (see Proxy vs Reverse Proxy vs Load Balancer).
2. Use the IP as a **key** in the cache, and keep a **counter** for the current minute.
3. On each request, **increment** the counter: 1, 2, 3, …
4. If the counter goes past **50** within the minute, **block** the request and respond with **`429 Too Many Requests`**.
5. When the minute is up, the count starts again.

**Why store the counter in Redis instead of Postgres?** Postgres would work, but:

- **Latency:** reading from a relational database is slower. Even an extra 20–30 ms added to **every** request is significant.
- **Load:** with 1,000 users each making 100 requests a minute, your database would be flooded with rate-limit checks alone.

An in-memory store keeps rate limiting fast and off the main database.

### Next steps

Try **Redis** (or **Valkey**, an open-source alternative), install the client library for your language, and compare for yourself how it feels to work with an in-memory store versus a relational database.

---

## Key takeaways

- **Caching** = keeping a **subset** of data in a **faster, easier-to-reach** place, to save time and effort.
- **Hit** = found in the cache; **miss** = not found, fetch the slow way (then usually cache it).
- Cache when you want to avoid **repeated heavy computation** or **repeatedly moving large data** over long distances.
- **CDNs** cache content at **edge servers / PoPs** near users; on a miss they fetch from the **origin**; content expires after its **TTL**.
- **DNS** caches at the browser, OS, recursive resolver and beyond, to avoid the root → TLD → authoritative chain.
- **RAM** is fast but limited and **volatile**; disk is slow but **persistent**. In-memory stores (Redis, Memcached) serve data from RAM.
- **Cache-aside (lazy):** cache on first request. **Write-through:** update the cache together with the database on every write.
- **Eviction policies:** no eviction, **LRU**, **LFU**, **TTL-based**.
- Typical Redis uses: **query-result caching**, **sessions**, **external API responses**, **rate-limit counters**.
- Good caching candidates are **read-heavy, rarely-changing** data.

## Review questions

1. Define caching in one sentence, then more precisely. Why is a cache only a *subset* of the data?
2. What's the difference between a cache hit and a cache miss? What usually happens after a miss?
3. Why is caching search results valuable for Google? Why is caching trending topics safe for X?
4. What are origin servers, edge servers and PoPs? Walk through a CDN request that results in a miss.
5. What is a TTL and why do CDNs use one?
6. Describe a full DNS lookup for `example.com`, starting from the recursive resolver. Why is it called "recursive"?
7. List the layers where DNS answers are cached.
8. Why is sequential access through an array fast on modern CPUs?
9. Why is RAM called "random access" memory? Give two reasons RAM can't replace disk.
10. Explain each part of the phrase "in-memory key–value NoSQL database".
11. Compare cache-aside and write-through. What's the trade-off of write-through?
12. Your cache holds keys A (used 2 times, last used yesterday) and B (used 40 times, last used a week ago). Which key does LRU remove? Which does LFU remove?
13. What happens if no eviction policy is configured and the cache is full?
14. Give a real example of data that's a good caching candidate and one that's a poor candidate. What property separates them?
15. Why store sessions in Redis rather than in the main database?
16. How does caching an external weather API's responses help with cost and rate limits?
17. Describe how a rate-limiting middleware uses Redis. Which header and which status code are involved, and why not keep the counters in Postgres?

---

## Source

- [13. Caching, the secret behind it all](https://www.youtube.com/watch?v=estH64OkwxU&list=PLui3EUkuMTPgZcV0QhQrOcwMPcBCcd_Q1). Written from the video's auto-generated transcript, following its teaching order. The video's diagrams aren't in the transcript; the ASCII diagrams here are my own.
- **Corrections and clarifications:**
  - The transcript describes the OS DNS cache being checked before the browser's. In practice browsers usually check their own DNS cache first and then ask the OS, so the table lists the browser first.
  - The transcript was unsure of the number of root servers ("13 or 14"). There are **13** named root server identities, each run as many copies around the world.
  - Memcached keeps data only in memory and doesn't persist it to disk; the note's point about saving to disk applies to Redis, not every in-memory store.
  - Mis-transcribed names were corrected: Memcached, Redis, Valkey, AWS ElastiCache, Vercel, Cloudflare, PoP, `X-Forwarded-For`, Nginx (the reverse proxy named in the transcript was garbled; Nginx is used as an example), and status code `429` ("4 to9").
- **Illustrative, not verified facts:** how Google, Netflix and X cache internally is described at the level the lesson gives it; their exact systems, intervals and algorithms aren't public. The CDN example of routing a poor connection to a PoP with lower-quality video is the creator's rough illustration. The eviction-policy key counts, the 50-requests-per-minute limit and the one-hour TTLs are example numbers.

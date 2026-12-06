---
tags:
  - backend
  - object-storage
  - s3
  - file-uploads
  - cdn
created: 2026-11-03
status: complete
---

# 24 Object Storage Part 2

Part of [Backend from First Principles](../README.md) · Previous: [23 Object Storage Part 1](../23%20Object%20Storage%20Part%201/23%20Object%20Storage%20Part%201.md) · Next: [25 Real-Time Backends](../25%20Real-Time%20Backends/25%20Real-Time%20Backends.md)

[Part 1](../23%20Object%20Storage%20Part%201/23%20Object%20Storage%20Part%201.md) explained what object storage is, how it works inside, and how to upload files with pre-signed URLs. That works well for files up to a few hundred megabytes. This part covers what happens with **really large files** (multipart uploads, resuming), the **download** side (CDNs, pre-signed GET URLs, range requests, video streaming), the **cost model**, and finishes with a recap of both parts.

---

## Contents
[8. Downloads: never relay through your server](#8-downloads-never-relay-through-your-server)
- [1. Why a single PUT fails for large files](#1-why-a-single-put-fails-for-large-files)
- [2. Multipart upload: the protocol](#2-multipart-upload-the-protocol)
- [3. Choosing the part size](#3-choosing-the-part-size)
- [4. The multipart ETag trap and real integrity checks](#4-the-multipart-etag-trap-and-real-integrity-checks)
- [5. Abandoned multipart uploads: the hidden bill](#5-abandoned-multipart-uploads-the-hidden-bill)
- [6. Production architecture: multipart plus pre-signed URLs](#6-production-architecture-multipart-plus-pre-signed-urls)
- [7. Resuming an interrupted upload](#7-resuming-an-interrupted-upload)
- [8. Downloads: never relay through your server](#8-downloads-never-relay-through-your-server)
- [9. Download pattern 1: public content behind a CDN](#9-download-pattern-1-public-content-behind-a-cdn)
- [10. Download pattern 2: pre-signed GET URLs](#10-download-pattern-2-pre-signed-get-urls)
- [11. Download pattern 3: CDN signed URLs and cookies](#11-download-pattern-3-cdn-signed-urls-and-cookies)
- [12. Range requests](#12-range-requests)
- [13. What range requests unlock](#13-what-range-requests-unlock)
- [14. Video streaming: segments and adaptive bitrate](#14-video-streaming-segments-and-adaptive-bitrate)
- [15. What object storage costs](#15-what-object-storage-costs)
- [16. Recap of both parts](#16-recap-of-both-parts)

---

## 1. Why a single PUT fails for large files

Products that accept big videos, CAD files, database dumps, wedding or drone footage quickly outgrow a single upload request. There are four separate reasons.

### Reason 1: a hard size limit

On S3, a **single PUT can't exceed 5 GB**. This limit is enforced by the **storage API itself**, not by your backend or any HTTP specification. If you accept files larger than that, you're **architecturally required** to use something else.

### Reason 2: all or nothing

A single PUT either fully succeeds or fully fails. Imagine you've sent **4.8 GB** of a 5 GB file and your Wi-Fi blinks for a second (say, the power switches to a backup connection). The upload is **cancelled**. There's no resume button: the next attempt starts **from zero**.

On a typical consumer or mobile connection (not a fast 100–200 Mbps office line), such an upload can take **20–30 minutes**, and a brief network glitch in that time is very likely, especially on mobile.

### Reason 3: throughput of a single TCP connection

HTTP runs over **TCP**, and a single TCP connection usually **can't fill a fast network link**:

- Its throughput is roughly bounded by **window size ÷ round-trip time**. The **window** is how much unacknowledged data TCP may have "in flight" at once.
- It's very **sensitive to packet loss**. When a packet is lost, the **congestion window** (TCP's estimate of how much it can safely send) is cut sharply and has to grow back slowly.

So you might have a 200 or 500 Mbps connection, yet a single-stream upload stays around **30 Mbps**.

**The fix is more connections.** Several parallel streams each get their **own congestion window**, and if one stalls, the others keep going. This is exactly how **download managers** (e.g. Internet Download Manager, Free Download Manager) seem to "boost" speed: they don't change your physical network, they open **several connections** (e.g. 8) to the same file and download pieces in parallel.

### Reason 4: user experience

A single PUT gives only **coarse progress**, **no pause**, and **no way to survive** a network error or a closed tab.

---

## 2. Multipart upload: the protocol

**Multipart upload** splits a file into parts that are uploaded separately and then assembled. The protocol has three main calls (plus one for cancelling, section 5):

### Step 1: `CreateMultipartUpload`

You tell the service the **bucket, key and content type**. It returns an **upload ID**.

The upload ID identifies a **staging area**, similar to Git's staging area: changes collected but **not yet committed**, which you can still throw away. Parts accumulate there. **Nothing exists at the key yet**, so a GET for that key returns **404** until the final commit.

### Step 2: `UploadPart` (once per chunk)

For each chunk you send the **upload ID**, a **part number** and the **bytes**.

- Each part is a **completely independent HTTP request**, so parts can be sent **in parallel** and **in any order**: part 7 may arrive before part 2.
- If one part fails, **only that part is retried**; the others are unaffected.
- Each successful part returns an **ETag**. **Keep every ETag**: you need them at the end.

### Step 3: `CompleteMultipartUpload`

You send the **upload ID** plus the **full list of part numbers and their ETags, in order**. The service then makes them into **one object**.

Remarkably, this call takes about the **same time whether the object is 50 MB or 50 GB**. The service doesn't physically glue 50 GB together. It's a **metadata operation**: it records "this object consists of these parts, in this order". This is the data plane vs metadata plane split from [Part 1](../23%20Object%20Storage%20Part%201/23%20Object%20Storage%20Part%201.md#14-inside-object-storage-data-plane-and-metadata-plane) in action.

```text
CreateMultipartUpload(bucket, key, type)       → uploadId
UploadPart(uploadId, partNumber=1, bytes)      → ETag "a1…"
UploadPart(uploadId, partNumber=2, bytes)      → ETag "b2…"     (parallel, any order)
…
CompleteMultipartUpload(uploadId, [{1,"a1…"}, {2,"b2…"}, …])  → object now exists
```

*(Simplified call sequence.)*

---

## 3. Choosing the part size

There's a hard cap of **10,000 parts** per upload, so the part size decides the **largest file** you can upload:

| Part size | Maximum file size (× 10,000) |
|---|---|
| 5 MB | about **50 GB** |
| 16 MB | about **160 GB** |
| 32 MB | about **320 GB** |

**The trap:** if you hard-code 5 MB parts and someone uploads a **60 GB** file, the upload fails at **part 10,001**, after **50 GB has already been transferred**. That's very expensive.

### Compute the part size from the file size

1. **Minimum part size needed** = file size ÷ 10,000 (rounded up).
2. **Part size** = the **larger** of that number and your **default** (e.g. 16 or 32 MB).

This avoids tiny parts for small files and guarantees large files fit within 10,000 parts.

```js
// Illustrative
const MAX_PARTS = 10_000;
const DEFAULT_PART = 16 * 1024 * 1024;               // 16 MiB floor
const partSize = Math.max(DEFAULT_PART, Math.ceil(fileSize / MAX_PARTS));
const partCount = Math.ceil(fileSize / partSize);
```

With a 16 or 32 MB floor, files up to about 160 or 320 GB work without the formula even mattering (the creator's own default).

### Why not just use huge parts?

The part is your **retry granularity**: if a part fails, the **whole part** is sent again. A failed 500 MB part on a mobile connection means re-sending 500 MB. With 16–32 MB parts, retries are cheap. Around **16 MB up to about 64 MB** is a good sweet spot.

---

## 4. The multipart ETag trap and real integrity checks

For a **normal single PUT**, the object's ETag is usually the **MD5 hash** of its content (MD5 is a well-known hash function). So people reasonably write integrity checks like: *"hash the file locally, compare with the ETag; if they match, the upload is intact."*

That **breaks with multipart uploads**. A multipart ETag isn't the MD5 of the file. It's the **MD5 of the concatenated MD5s of the parts**, followed by a **hyphen and the number of parts**:

```text
"d41d8cd98f00b204e9800998ecf8427e"      ← single PUT (MD5 of content)
"9b2cf535f27731c974343645a3985328-42"   ← multipart upload with 42 parts
```

*(Illustrative values.)*

**For real end-to-end integrity, don't rely on ETags.** Instead:

- **Use the checksum feature.** Modern AWS SDKs compute checksums such as **CRC32C** or **SHA-256** per part, can request a **full-object checksum**, and S3 **verifies** it for you.
- **Or compute your own SHA-256** of the file on the client, send it as **user metadata**, and verify it in a **background job** after the upload. This also gives you **deduplication for free**: identical files have identical hashes (the creator's own approach).

---

## 5. Abandoned multipart uploads: the hidden bill

The fourth call is **`AbortMultipartUpload`**, which throws away a staging area and its parts.

What happens if an upload is abandoned halfway? Say **300 parts × 32 MB ≈ 10 GB** are in the staging area, then the user closes the tab. Neither Complete nor Abort is ever called:

- those 10 GB **stay stored**, and you're **billed for them every month, forever**,
- they **don't appear in normal listings or the console**, because no object exists yet, only parts.

**Demo (shown in the lesson):** a test bucket's console showed **one object of 184 MB**. Listing in-progress multipart uploads with the AWS CLI revealed **three** uploads started days earlier and never finished, holding about **460 MB** of parts. None of it appeared in any normal listing, but all of it was billed.

```bash
# Illustrative
aws s3api list-multipart-uploads --bucket demo-bucket
```

### The fix: a lifecycle rule on every bucket

Add a **lifecycle rule** that **aborts incomplete multipart uploads after 7 days**:

```json
{
  "Rules": [
    {
      "ID": "abort-incomplete-multipart",
      "Status": "Enabled",
      "Filter": {},
      "AbortIncompleteMultipartUpload": { "DaysAfterInitiation": 7 }
    }
  ]
}
```

*(Illustrative S3 lifecycle configuration.)*

Set this up on **every production bucket before writing any feature code**. Seven days is a good default, costs nothing and **permanently closes the leak**.

---

## 6. Production architecture: multipart plus pre-signed URLs

In production, large browser uploads combine **multipart upload** with **pre-signed URLs** (one per part) and the two-phase flow from [Part 1](../23%20Object%20Storage%20Part%201/23%20Object%20Storage%20Part%201.md#22-the-two-phase-upload-flow-and-cleanup).

```text
1. Browser ── POST /uploads/init {fileName, size, type} ──▶ Backend
               • authenticate + authorize
               • compute part size (section 3)
               • CreateMultipartUpload → uploadId
               • INSERT row (status = 'pending')
               • pre-sign an UploadPart URL for each part (in batches)
   Browser ◀── {uploadId, partSize, partUrls[]} ──

2. Browser ══ 4–6 parallel PUTs, one per part ══▶ Bucket
               (collect the ETag from each response)

3. Browser ── POST /uploads/complete {uploadId, parts: [{partNumber, etag}…]} ──▶ Backend
               • CompleteMultipartUpload
               • HEAD the object: size, content type as expected?
               • UPDATE row SET status = 'ready'
               • optionally emit a "file.uploaded" event to a queue
```

The optional **event** can drive audit logging, further processing (see [lesson 14](../14%20Task%20Queues%20and%20Background%20Jobs/14%20Task%20Queues%20and%20Background%20Jobs.md)), or a push to the frontend over a WebSocket to show a confirmation (real-time communication is the topic of [lesson 25](../25%20Real-Time%20Backends/25%20Real-Time%20Backends.md)).

### Practical notes

1. **Don't pre-sign 10,000 URLs up front.** The init response would become megabytes of JSON. Pre-sign in **batches** (e.g. 100 at a time) as the browser works through them.
2. **Use about 4–6 parallel uploads.** Going much higher makes parts compete for the same bandwidth with each other and with other devices and processes on the network.
3. **The browser can read a slice of a file without loading all of it.** A JavaScript `File` has a `slice()` method that returns a **`Blob`**, which is **lazy**: its bytes are read only when needed. Memory use is roughly **part size × concurrency**, not the whole file size.
4. **Expose the `ETag` header in the bucket's CORS configuration** (see [Part 1](../23%20Object%20Storage%20Part%201/23%20Object%20Storage%20Part%201.md#23-cors-for-direct-uploads)). Otherwise browser JavaScript can't read each part's ETag, and you can't complete the upload.

```js
// Illustrative browser code: upload parts with limited concurrency
async function uploadParts(file, partSize, partUrls, concurrency = 5) {
  const etags = [];
  let next = 0;

  async function worker() {
    while (next < partUrls.length) {
      const i = next++;
      const blob = file.slice(i * partSize, (i + 1) * partSize); // lazy, not loaded yet
      const res = await fetch(partUrls[i], { method: "PUT", body: blob });
      if (!res.ok) throw new Error(`part ${i + 1} failed`);  // real code: retry this part
      etags[i] = { partNumber: i + 1, etag: res.headers.get("ETag") };
    }
  }

  await Promise.all(Array.from({ length: concurrency }, worker));
  return etags;
}
```

**Demo (shown in the lesson):**

- **The plan:** for a **2 GB** file, the server started a multipart upload and returned **16 MB parts, 125 parts in total, 5 at a time**.
- **The progress grid:** one square per part. Grey squares were waiting, blinking blue squares were in flight (five at a time), and green squares were finished.
- **Smooth progress:** the progress bar, rate and time estimate were **computed in the browser** from finished and waiting parts, so the progress moved steadily instead of jumping.
- **Network panel:** it showed about **125 separate PUTs**, all going straight to the **bucket's domain**, not to the backend.
- **Completion:** after the last part, the browser sent one **complete** request, with the parts and their ETags, to the **backend API**, not to S3.

---

## 7. Resuming an interrupted upload

With this architecture, **resumable uploads come almost for free**:

1. The page is refreshed (or the tab reopened). The client asks the backend: *"Do I have an upload in progress for this file?"*
2. The backend finds the **pending row** in the database and calls **`ListParts`** with the upload ID to see **which parts the bucket already has**.
3. It returns **fresh pre-signed URLs only for the missing parts**.
4. The client continues from there, for example from part 341, instead of starting at zero.

---

## 8. Downloads: never relay through your server

Files are **downloaded far more often than they're uploaded**, so downloads are where most data moves.

**Rule:** don't **relay** (proxy) downloads through your application, i.e. a handler that calls `GetObject` and copies the bytes into the response. That would:

- **tie up a server worker** (goroutine, event-loop connection…) for the whole download (see [Part 1](../23%20Object%20Storage%20Part%201/23%20Object%20Storage%20Part%201.md#7-problem-5-serving-downloads)),
- make you **pay for bandwidth twice**. Cloud providers and platforms charge for data leaving your servers, not just for CPU and memory.
- be **slow**: your servers sit in one or a few regions, while **CDN** servers are spread across the world.

Bytes should go **from the bucket, or better a CDN in front of it, directly to the user**.

---

## 9. Download pattern 1: public content behind a CDN

For content that is genuinely **public**, such as website images, CSS bundles or product photos:

- You could make the bucket public, but **better**: keep the bucket **private**, put a **CDN** in front, and allow **only the CDN** to read the bucket (see [lesson 21.2](../21.2%20Scaling%20and%20Performance%20Engineering%20Part%202/21.2%20Scaling%20and%20Performance%20Engineering%20Part%202.md#8-cdns-caching-at-a-global-level)).
- Set a **very long `Cache-Control`** (see [lesson 05](../05%20HTTP%20for%20Backend%20Engineers/05%20HTTP%20for%20Backend%20Engineers.md#9-http-caching)).
- Use **content-addressed keys**: the key contains a **hash of the file's content** (e.g. `assets/app.3f9c1e.css`). When the content changes, the key and URL change, so caches never serve stale data and you never need to invalidate anything.

This is the **cheapest and fastest** option and is used very widely.

---

## 10. Download pattern 2: pre-signed GET URLs

For **private** files, use the same idea as pre-signed uploads, but for **GET**:

1. The browser asks your backend for the file.
2. The backend **authorizes** the request (does this user have access to this object?).
3. If allowed, it returns a **pre-signed GET URL** valid for a short time, e.g. **5–15 minutes**.
4. The browser downloads directly from the bucket or CDN.

### The caching problem

A pre-signed URL contains a **timestamp and a signature**, so each request for the same file produces a **different URL**. To a CDN, every URL is a different resource, so the **cache hit rate drops to zero**. You've put a CDN in front for caching, but it caches nothing, and you still pay full **egress** (data going out of the cloud provider).

**Cheap fix:** instead of "valid for 15 minutes from now", sign URLs that are **valid until the top of the next hour**. Everyone requesting the file within that hour gets the **same URL**, so the CDN can cache it. You trade some expiry precision for a better hit rate.

The **proper fix** at scale is pattern 3.

---

## 11. Download pattern 3: CDN signed URLs and cookies

CDNs have their **own signed URLs and signed cookies**. Authorization then happens **at the edge** (the CDN's servers spread around the world, close to users; see [lesson 21.2](../21.2%20Scaling%20and%20Performance%20Engineering%20Part%202/21.2%20Scaling%20and%20Performance%20Engineering%20Part%202.md#9-edge-computing)), and the CDN keeps full control over caching. Your backend isn't involved in each request.

**Signed cookies** are especially convenient for **video**. One viewing session fetches **hundreds or thousands of segment files**. Signing a URL for each one through your backend would be a lot of work; a signed cookie covers them all, and the CDN handles it.

---

## 12. Range requests

A **range request** lets a client say: *"Don't send the whole file. Send me only bytes 1,000,000 to 2,999,999."*

```http
GET /videos/talk.mp4 HTTP/1.1
Range: bytes=1000000-2999999
```

```http
HTTP/1.1 206 Partial Content
Content-Range: bytes 1000000-2999999/48211933
Content-Length: 2000000
```

*(Illustrative exchange. Byte ranges are inclusive and start at 0.)*

| Status | Meaning |
|---|---|
| **206 Partial Content** | Here is the part you asked for. `Content-Range` says which bytes these are and how big the whole file is. |
| **416 Range Not Satisfiable** | The requested range is invalid, e.g. beyond the end of the file. |

Range requests are **standard HTTP**, not an object-storage invention (see [lesson 05](../05%20HTTP%20for%20Backend%20Engineers/05%20HTTP%20for%20Backend%20Engineers.md#13-large-requests-and-responses)). Because object storage speaks plain HTTP, it supports them natively.

---

## 13. What range requests unlock

### Video seeking

You drag a video's scrubber from 0 to the **30-minute mark**. The browser doesn't download the first 30 minutes:

1. It uses the file's **index** (metadata in the video file mapping times to byte positions) to work out roughly which **byte offset** corresponds to 30:00. That's a quick calculation.
2. It sends a **range request** starting at that byte.
3. The CDN returns bytes from there, and playback starts almost instantly.

### Resumable downloads

A download manager reaches byte **400,000,000** and the connection drops. When the network comes back, it requests **from byte 400,000,000 onward** with a `Range` header instead of starting over.

### Parallel downloads

This is how download managers get their speed (section 1): open, say, **six connections** to the same object, each requesting a **different range**.

### Demo (shown in the lesson), against a local MinIO object store in Docker

- Requesting the **first 100 bytes** returned **206 Partial Content**.
- Requesting the **first 8 bytes** and piping them into a hex dump (`xxd`) showed a **PNG signature**. That proves the file is a PNG **without downloading the image**.
- A large download was **killed midway and resumed**: curl requested only the **missing range**, and the download continued from where it stopped.

```bash
# Illustrative curl commands
curl -s -o /dev/null -w "%{http_code}\n" -r 0-99 "$URL"   # → 206
curl -s -r 0-7 "$URL" | xxd                              # → 8950 4e47 0d0a 1a0a  .PNG....
curl -C - -o big.bin "$URL"                              # resume a partial download
```

Tricks like these reduce latency and avoid wasting bandwidth and processing.

---

## 14. Video streaming: segments and adaptive bitrate

Range-based progressive download works well up to a point. Its unfixable limit: there's **exactly one version of the file**. Every viewer gets the same quality, whether they're on fibre or a weak mobile signal.

Streaming services (Netflix, YouTube, Prime Video, Hotstar…) have complex systems, but the core idea is to **not serve the same file to everyone**. They use **segmented streaming** with formats like **HLS** (HTTP Live Streaming) or **DASH** (Dynamic Adaptive Streaming over HTTP):

1. **Transcode** the original video (convert its encoding) into **several qualities**, e.g. 240p, 720p, 1080p and 4K.
2. **Cut** each quality into **segments** a few seconds long.
3. Write a **manifest** file that lists the qualities and the segments for each.

On the client, the **player**:

1. fetches the **manifest** first,
2. fetches **segments one at a time**,
3. **measures** how long each segment took to download,
4. picks a **higher or lower quality** for the next segment accordingly.

This is **adaptive bitrate (ABR) streaming**.

**Nothing special is needed from object storage.** Segments are objects and the manifest is an object. **Object storage plus a CDN** covers the serving side of a video platform.

The **hard engineering** is elsewhere: the **transcoding pipeline**, triggered by a **background job** after each upload, with its queues and workers.

The creator's advice:

- If video is a **small feature** of your product, use a **hosted video service** such as **Mux** or **Bunny** (the two the creator has used) and let it handle transcoding.
- If video **is** the product (about 90% of what you do), build the pipeline yourself so the costs make sense.

---

## 15. What object storage costs

The pricing model affects architecture. You typically pay for three things:

| Cost | Measured as | Notes |
|---|---|---|
| **Storage** | GB per month | Includes hidden multipart parts (section 5) |
| **Operations** | Per request | **Writes** (PUT, COPY, POST, LIST) cost roughly **10× more** than **reads** (GET) |
| **Egress** | GB transferred **out** of the provider | Every download to users counts |

Egress is why **Cloudflare R2** is popular: it charges **no egress fees**, however much data you serve. That's a big deal for download-heavy apps.

Prices change every few years, so check providers' **pricing pages** rather than memorising numbers.

---

## 16. Recap of both parts

**Why and what:**

- Object storage exists because **local file storage doesn't scale**. It gives up **mutability** (no in-place edits, no rename, no real folders, no locks) in exchange for practically **infinite capacity**, **eleven nines of durability** and a **plain HTTP interface**.
- An object is a **key + bytes + metadata** in a **flat namespace** (the bucket). Folders are a **group-by on strings**.

**Keys and metadata:**

- **Generate keys yourself**, put **high-entropy** parts first, and **encode ownership**.
- **Set metadata at write time**: changing it later means rewriting (copying) the object.

**Inside:**

- There's a **metadata plane** and a **data plane**.
- Durability comes from **erasure coding**, which is cheaper and stronger than replication.
- **Durability is not a backup.** For backups, explicitly enable **versioning** and **replication**.
- **Don't LIST in the request path.** Your **database** records which files exist and who owns them; object storage just returns the exact file you ask for.

**Uploads:**

- **Small files** may go through your server if you **stream** them and **cap the body size**.
- **Large files** go **directly from the browser** with **pre-signed URLs**. Prefer a **pre-signed POST with `content-length-range`** over a plain pre-signed PUT, which is an **unlimited write capability** someone could abuse.
- **Record intent in the database before the upload**, **verify with HEAD** on completion, and **clean up** abandoned uploads in the background.
- **For very large files, use multipart**: create, upload parts in parallel, complete.
  - Compute the **part size from the file size**.
  - **Don't trust multipart ETags** for integrity.
  - Add an **abort-incomplete-multipart lifecycle rule** to every bucket from day one.

**Downloads:**

- **Never relay** downloads through your server.
- Use **pre-signed GET URLs** for private files, or a **CDN in front of a private bucket**.
- **Range requests** enable seeking, resuming and parallel downloads, natively.
- For **video**, use **segmented, adaptive streaming** with specialised players.

---

## Key takeaways

- A single PUT is limited to **5 GB**, is **all-or-nothing**, is throttled by **single-connection TCP** throughput, and gives poor UX.
- **Multipart upload** = create → upload parts (parallel, any order, individually retried) → complete. Completion is a cheap **metadata** operation.
- Max **10,000 parts**: part size = max(default, file size ÷ 10,000). Parts of **16–64 MB** balance size limits against retry cost.
- **Multipart ETags aren't content MD5s**; use **checksums** or your own **SHA-256**.
- **Abandoned parts are invisible but billed**: add an **abort-incomplete-multipart rule (7 days)** to every bucket.
- Large uploads combine multipart, per-part pre-signed URLs, 4–6 parallel uploads, lazy `Blob.slice()`, an exposed `ETag` header, and `ListParts` for resuming.
- **Downloads** go from bucket/CDN to user, never through your server: CDN for public content, pre-signed GET (watch the cache hit rate), or CDN signed URLs/cookies.
- **Range requests** (`Range` → **206** / **416**) power seeking, resuming and parallel downloads.
- **Video** at scale uses **HLS/DASH** segments plus a manifest with **adaptive bitrate**. The hard part is transcoding, not serving.
- Costs = **storage + requests (writes ≫ reads) + egress**.

---

## Review questions

1. Give four reasons a single PUT stops working for large files.
2. Why can't a single TCP connection always use your full bandwidth? How do parallel connections help?
3. What are the steps of a multipart upload? What does the upload ID represent?
4. Why can parts be uploaded in parallel and in any order? What must the client keep from each part?
5. Why is `CompleteMultipartUpload` fast even for a 50 GB object?
6. What limits the maximum file size in a multipart upload? What goes wrong with fixed 5 MB parts and a 60 GB file?
7. How should you compute the part size? Why not use very large parts?
8. How does a multipart ETag differ from a single-PUT ETag? How should you check integrity instead?
9. What happens to parts of an abandoned multipart upload? How do you prevent the cost?
10. Walk through the production architecture for large browser uploads, from init to completion.
11. Why pre-sign part URLs in batches? Why limit parallel uploads to around 4–6?
12. How does `Blob.slice()` keep browser memory low?
13. Why must the bucket's CORS configuration expose the `ETag` header?
14. How does resuming an interrupted upload work? Which S3 call is used?
15. Give three reasons not to relay downloads through your server.
16. How should public assets be served? What is a content-addressed key and why does it help caching?
17. How does a pre-signed GET flow work? Why can it ruin a CDN's cache hit rate, and what are the two fixes?
18. Why are CDN signed cookies convenient for video?
19. What is a range request? What do 206 and 416 mean, and what does `Content-Range` contain?
20. Explain how video seeking, resumable downloads and parallel downloads use range requests.
21. What limitation of progressive download does segmented streaming solve?
22. Describe HLS/DASH: transcoding, segments, manifest and adaptive bitrate.
23. Where is the hard engineering in a video platform? When should you use a hosted video service?
24. What are the three components of object storage pricing? Why is zero egress significant?

---

## Source

- [24. Object Storage - Everything You Need to Know: Part - 2](https://www.youtube.com/watch?v=iWrVCxexUWY&list=PLui3EUkuMTPgZcV0QhQrOcwMPcBCcd_Q1). Written from the video's auto-generated transcript, following its teaching order. The transcript ends with the recap.
- **Corrected names and terms:** multipart ("multiart"), abort ("abot"), MinIO ("menu"), `xxd` ("XXT"), Mux ("Mox"), Bunny ("Bunny Cydian", likely Bunny CDN / Bunny Stream), CRC32C and SHA-256 ("CRC 32C or a 256"), billed ("build"), CDN ("CPOV", "city"), cache ("cash"), database dumps ("database terms").
- **Clarifications:**
  - Dividing the file size by 10,000 gives the **minimum part size**, not the number of parts as the transcript says.
  - When a TCP packet is lost, the congestion window is reduced sharply (often halved, more after a timeout) rather than fully collapsing every time.
  - A multipart ETag is the MD5 of the concatenated binary MD5 digests of the parts, plus `-<part count>`. A single-PUT ETag equals the content MD5 only for some encryption settings (not, for example, SSE-KMS).
  - "Zero bandwidth cost" with a CDN means no bandwidth through your servers. CDN egress is still billed, though usually cheaper.
  - Rounding the expiry to the hour only gives identical URLs if the **signing time** is also fixed (e.g. truncated to the hour), since SigV4 URLs include the signing timestamp.
  - The transcript announces three download patterns but names two plus a "proper fix". The note lists CDN signed URLs and cookies as pattern 3.
  - The recap says to always use a pre-signed POST rather than a PUT, but multipart parts are uploaded with pre-signed **PUT** URLs. For multipart, enforce size by checking the planned size at init and verifying with `ListParts`/HEAD before completing.
  - S3 per-request prices: PUT/COPY/POST/LIST cost about 12.5× GET in S3 Standard at the time of writing; the video rounds this to "10×".
  - Size limits (5 GB per PUT, 10,000 parts) are S3 limits; other providers may differ. Check current documentation.
- **Illustrative, not observed:** all code, CLI commands, JSON, HTTP exchanges and ETag values were written for this note. Example numbers (4.8 GB, 20–30 minutes, 30 Mbps, 300 × 32 MB, 4–6 connections) are illustrative. The demo results (184 MB object vs 460 MB of hidden parts, the 2 GB / 125-part upload grid, 206 responses and the PNG header from MinIO) were shown in the video and are described, not reproduced.
- **The creator's opinions and practices:** a 16–32 MB part-size floor and 16–64 MB as the sweet spot, computing your own SHA-256 as user metadata, 7 days for the abort rule, 4–6 parallel parts, Mux and Bunny as hosted video services.

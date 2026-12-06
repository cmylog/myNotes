---
tags:
  - backend
  - background-jobs
  - task-queues
created: 2026-11-03
status: complete
---

# 14 Task Queues and Background Jobs

Part of [Backend from First Principles](../README.md) · Previous: [13 Caching](../13%20Caching/13%20Caching.md) · Next: [15 Full-Text Search with Elasticsearch](../15%20Full-Text%20Search%20with%20Elasticsearch/15%20Full-Text%20Search%20with%20Elasticsearch.md)

Some work doesn't need to happen while the user waits. This lesson explains **background jobs**, how a **task queue** hands that work to separate **workers**, the kinds of tasks you'll meet, and how to design them so they're reliable at scale.

## Contents

1. [What a background task is](#1-what-a-background-task-is)
2. [Example: sending a verification email](#2-example-sending-a-verification-email)
3. [Common background tasks](#3-common-background-tasks)
4. [How a task queue works](#4-how-a-task-queue-works)
5. [Acknowledgements and visibility timeout](#5-acknowledgements-and-visibility-timeout)
6. [Types of tasks](#6-types-of-tasks)
7. [Design considerations](#7-design-considerations)
8. [Best practices](#8-best-practices)

---

## 1. What a background task is

A **background task** (or **background job**) is any code that runs **outside the request–response cycle**.

```
Client ──request──► Server ──response──► Client
                      │
                      └──► (background task runs separately, later)
```

Normally, a client sends a request and waits while the server does its work and replies. A background task is work the server **doesn't** do while the client waits:

- It doesn't need to finish **immediately**.
- The response doesn't depend on its result; it's **not synchronous**. (**Synchronous** means the caller waits for the work to finish before carrying on.)
- So it can be **offloaded** to a separate process, which finishes it in its own time.

Knowing how to use background jobs is key to building **scalable**, **responsive** backends.

---

## 2. Example: sending a verification email

### The sign-up flow

1. A user signs up on a SaaS platform with their name, email and password.
2. The frontend sends an API request to the backend.
3. The backend validates the data (email format, password length and complexity…) and stores the user.
4. The backend sends a **verification email**, to prove the address really belongs to the user. It contains either:
   - a **link** to click, which leads back to the frontend, or
   - a **one-time code** (e.g. 6 or 8 digits) to type into the app.

### How sending an email actually works

Your backend doesn't send email itself. It uses a third-party **email provider** such as **Resend**, **Mailgun** or **Brevo**:

1. Your backend builds the email: an **HTML template** filled in with the link or code, plus the recipient address, the sender address and the subject.
2. It makes an **API call** to the provider's server.
3. The provider checks things like your API key and whether you own the sending address, sends the email, and replies to your server with success or failure.

### The problem with doing it synchronously

The email provider is **someone else's server**. You don't control it. A traffic spike or an outage can make it slow or unavailable.

Suppose you send the email **inside** the sign-up request, and the provider is down:

| Your error handling | What the user experiences |
| --- | --- |
| **None** for the email call | The failure breaks the **whole sign-up request**. Sign-up itself fails, which is a very bad experience. |
| **Proper** error handling | Sign-up succeeds and the frontend says "we've sent you a verification email"… but it was **never sent**. The user has to come back and click "resend" (if that exists), and if the provider is still down, the same thing happens again. |

### The background-job version

1. The backend does the sign-up work: validation, saving the user, generating the verification code, building the email.
2. Instead of calling the email API, it **packages** everything the email needs (template, addresses, subject, user details) into a **serialized** format such as JSON (see [lesson 07](../07%20Serialization%20and%20Deserialization/07%20Serialization%20and%20Deserialization.md)).
3. It **pushes that task into a queue**. Nothing is sent yet; the task just says "this function needs to run at some point".
4. It immediately returns a success response (`200` or `201`). The user instantly sees "we've sent a verification email".

On the other side of the queue:

5. A **worker** (also called a **consumer**), a program running in a **separate process** from the main backend, takes the task out of the queue.
6. It **deserializes** the JSON into its own language's format: a dictionary in Python, an object in JavaScript, a struct in Go.
7. It runs the **handler** registered for this kind of task, which is the same email-sending code you would have run synchronously. That code calls the email provider's API.
8. The user receives the email.

Workers are configured in advance with **which queue** to read from, **what data** to expect (part of their deserialization step), and **which handler** to run. You can have separate queues, each with its own workers: one for emails, one for in-app notifications, one for mobile push notifications, and so on.

**Is the delay a problem?** No. With a nearly empty queue the email goes out within milliseconds to a few seconds, and even under heavy traffic usually within 5–10 seconds. Verification links typically stay valid for 15–20 minutes.

### When the email provider is down: retries

If the provider's API fails, the **worker's handler fails**, so the **task fails**. Synchronously, this would have meant a `500 Internal Server Error` for the user. In the background, the task-queue library puts the task **back in the queue to retry**.

A popular retry strategy is **exponential backoff**: wait longer after each failure, usually doubling the wait each time, up to a **maximum number of retries** (say 5):

| Attempt fails | Wait before retrying |
| --- | --- |
| 1st | 1 minute |
| 2nd | 2 minutes |
| 3rd | 4 minutes |
| 4th | 8 minutes |

Big providers rarely stay down for minutes on end; outages usually last seconds. So a task might fail once or twice and then succeed. The user still gets their email, even though the provider had a problem.

Libraries that handle this for you:

| Language | Library |
| --- | --- |
| Python | **Celery** |
| Node.js | **BullMQ** |
| Go | **Asynq** |

### Why use background tasks: summary

- **Responsiveness:** API calls aren't blocked by slow external services or heavy processing, so they **don't time out**.
- **Reliability:** failure-prone work gets automatic **retries** and failure detection.
- **Better user experience** overall.

---

## 3. Common background tasks

| Task | Why it goes in the background |
| --- | --- |
| **Sending emails** | Depends on an external service (section 2). |
| **Processing images or videos** | After an upload, the file is resized or converted into several versions (small for phones, large for desktops) so each device and network gets an optimised one. This is slow work. |
| **Generating reports** | E.g. a project management app emails daily, weekly or monthly reports (as HTML or a PDF) with completed and pending tasks and sprint stats. These run on a **schedule**, using **cron jobs** (cron is the classic tool for running jobs at set times) or the **scheduled-task** features of libraries like Celery and BullMQ. |
| **Sending push notifications** | See below. |

### How push notifications work

**Push notifications** are the alerts that appear in your phone's notification panel, like a food-delivery app (e.g. Swiggy or Zomato) telling you your order is on its way.

1. When you install the app, your device is registered with the operating system's **push notification service**: Google's for Android, Apple's for iOS.
2. The app's backend stores a **code identifying your device** (a device token) in its database.
3. To notify you, the backend calls **Google's or Apple's** service with that token and the message.
4. **That service** delivers the notification to your phone. The backend can't send it to your phone directly.

Since this involves a call to an external service, it's done in the background.

---

## 4. How a task queue works

A **task queue** is a system for **managing and distributing background jobs**. It's the engine that lets you reliably hand work to a separate process.

```
Producer (your app)           Broker (the queue)            Consumer / worker
┌──────────────────┐  enqueue  ┌──────────────────┐ dequeue  ┌──────────────────┐
│ create task,     │ ───────►  │ [task][task][…]  │ ───────► │ deserialize,     │
│ serialize → JSON │           │ holds tasks      │          │ run the handler  │
└──────────────────┘           └──────────────────┘          └──────────────────┘
                                        ▲                              │
                                        └──────── acknowledgement ─────┘
```

Think of it as a **to-do list for your backend**: your application adds items, and workers pick them off one at a time and do them.

| Part | Role |
| --- | --- |
| **Producer** | Your application code (Node.js, Python, Go…). It **creates** the task with everything the worker needs: a user ID, the user's name and email, an image to process, report data… It **serializes** the task (usually to JSON) and pushes it into the queue. Adding an item to a queue is called **enqueuing**. |
| **Broker** (the queue) | **Stores tasks** until a worker is ready: a temporary holding area. |
| **Consumer / worker** | Runs in a **separate process or thread**, either in the same codebase or a separate one. It **constantly watches** the queue; when a new task appears, it takes it out (**dequeuing**) and runs the handler registered for it. |

(Enqueue and dequeue are standard terms from data structures for adding to and removing from a queue.)

### Technologies used as brokers

| Technology | Notes |
| --- | --- |
| **RabbitMQ** | A dedicated message broker. |
| **Redis** | Widely used as a backend for task queues. The lesson mentions its **Pub/Sub** (publisher/subscriber) feature. |
| **Amazon SQS** | AWS's managed queuing service ("Simple Queue Service"), available in many regions. A good fit if you need to scale task processing across many machines worldwide. |

---

## 5. Acknowledgements and visibility timeout

### Acknowledgements

When a worker **finishes** a task, it sends an **acknowledgement** ("ack") back to the queue, telling it the task succeeded and **can be removed**.

If no acknowledgement arrives, the queue decides what to do based on what happened, for example whether the task **failed** or became **unresponsive**, and applies the appropriate retry behaviour. Libraries like Celery, BullMQ and Asynq handle these edge cases for you.

### Visibility timeout

A worker has taken a task out of the queue. What if it then **crashes**, or hangs waiting for an external service, and never acknowledges? Without protection, the task would be **lost**.

The **visibility timeout** solves this:

- It's the period during which a task counts as **in progress** with one worker, and is hidden from other workers.
- If the worker doesn't acknowledge within that time, the queue makes the task **available again** to other workers.

So someone always has to send an acknowledgement, marking the task as succeeded or failed, before it's gone for good.

---

## 6. Types of tasks

### 1. One-off tasks

A single task triggered by something that happened in a request. These are the **most common**.

Examples:

- send a **verification email** after sign-up,
- send a **welcome email** after verification,
- send a **password-reset email**,
- send a **notification** when someone messages you on a social app.

### 2. Recurring tasks

Tasks that run **periodically** at fixed intervals.

- **Reports:** daily, monthly, quarterly or yearly stats emails.
- **Cleanup and maintenance:** with **stateful** (session-based) authentication (see [lesson 08](../08%20Authentication%20and%20Authorization/08%20Authentication%20and%20Authorization.md#4-the-four-types-of-authentication)), sessions are stored in a database table. As users log in and out over time, **abandoned ("orphan") sessions** pile up. A recurring job (say, monthly or every few months) deletes old inactive sessions to free up space.

### 3. Chained tasks

Tasks with a **parent–child** relationship: a child can only start after its parent has **completed successfully**.

**Example: a course platform (LMS).** An **LMS (learning management system)** is a platform like Udemy, where instructors upload course videos.

1. The instructor uploads a video. The backend replies immediately so the request isn't blocked, while the upload continues (for example straight to **S3** using a **pre-signed URL**; see [lesson 23](../23%20Object%20Storage%20Part%201/23%20Object%20Storage%20Part%201.md)).
2. Once uploaded, a chain of tasks begins:

```
Encode video into several resolutions/formats
      │
      ├──► Generate thumbnails ──► Process thumbnails into several sizes
      │
      └──► Generate audio transcription (subtitles)
```

- **Encoding** must finish first: it produces versions for different devices and network speeds, ready to serve from CDNs.
- **Thumbnail generation** and **transcription** both depend on encoding, but **not on each other**, so they can run **in parallel**.
- **Thumbnail processing** depends on thumbnail generation.

### 4. Batch tasks

Many tasks triggered together, or one task that kicks off many others.

**Example 1: deleting an account.** On a big platform, a user's data may be spread across many tables, database shards or regions. Deleting it all inside one request could take 40–50 seconds or more, and you can't block an API call that long. So:

- The delete-account endpoint pushes a **delete-account task** into the queue and immediately returns **`200`**. The frontend logs the user out.
- Some platforms add a **grace period** (e.g. 3 or 7 days) in which the user can log back in and cancel. Others delete right away.
- In the background, a worker goes through everything: removing the user from projects they own (in a project management app), deleting their profile, deleting assets like logos and cover images, deleting the account itself, and finally emailing "your account has been deleted".
- The delete-account task can itself trigger **many smaller tasks**, one per kind of data. That's what makes it a batch.

**Example 2: scheduled reports for everyone.** At midnight or the end of the week, a large platform triggers **thousands of identical tasks**, one report per user, all at once.

---

## 7. Design considerations

These matter most at scale, with thousands of users and a busy queue.

### Idempotency

An **idempotent** task can be run **more than once** safely, with **no extra side effects** (the idea is the same as for HTTP methods in [lesson 11](../11%20REST%20API%20Design/11%20REST%20API%20Design.md#5-idempotency-and-http-methods)). This matters because failed tasks get **retried**.

**Example: the delete-account task.** It removes or nulls out many of the user's records. Suppose it fails halfway through, because of a database error or a failed external call:

- If the database work runs inside a single **transaction** (a group of changes that either all happen or none do), it can be **rolled back**, undoing the partial changes.
- The retry then starts **from scratch (0%)**, with no half-deleted mess left behind.

### Error handling

Tasks run in a separate process, out of sight, so you need **thorough error handling** to **catch and log** every error and to let failed tasks be **retried**. Don't leave edge cases unhandled. (Error handling gets its own lesson: [lesson 16](../16%20Error%20Handling%20and%20Fault-Tolerant%20Systems/16%20Error%20Handling%20and%20Fault-Tolerant%20Systems.md).)

### Monitoring

At any moment you should know:

- how many tasks are **in the queue**,
- how many **succeeded** and how many **failed**,
- **why** they failed (an external service? an internal bug?).

A common setup records a **metric** (a number measured over time) every time something happens, for example each time a task is created, and views those metrics with tools like **Prometheus** and **Grafana**. Logs, traces, metrics and the ELK stack are covered in [lesson 18](../18%20Logging%2C%20Monitoring%20and%20Observability/18%20Logging%2C%20Monitoring%20and%20Observability.md).

### Scalability

If your user base doubles, you need more processing power. Design so you can **scale consumers horizontally**: add more worker machines, and processing stays responsive.

### Ordering

If tasks must run **in a specific order**, make sure your library or broker supports **ordered delivery**.

### Rate limiting

If tasks call external services, **limit how fast** they do so. Those services charge per call and enforce their own rate limits, so you mustn't overload them. (Compare the rate limiting section in [lesson 13](../13%20Caching/13%20Caching.md#10-where-backends-use-redis).)

---

## 8. Best practices

These are the creator's recommendations from experience.

1. **Keep tasks small and focused.** Each task should do **one unit of work**.
   - If one step fails, only that small task is retried, not everything before it. A giant task that fails near the end must repeat all its earlier work, wasting CPU.
   - If one step depends on another, use **chained tasks**, so a failing child is retried on its own (with backoff) and doesn't fail the parent.
   - Small tasks are easier to scale, debug, monitor and retry.
2. **Avoid long-running tasks.** A task that takes a long time is a sign it's doing too much. Split it into smaller pieces that run either **concurrently** or as a **parent–child chain**.
3. **Use proper error handling and logging.** This gives the queue a chance to retry, and gives you the information to work out what went wrong (an external service or an internal bug).
4. **Monitor queue length and worker health, with alerts.**
   - If the queue grows past a threshold, find ways to scale.
   - If workers keep going down, investigate why.

---

## Key takeaways

- A **background task** runs **outside the request–response cycle**, for work that doesn't need to finish before replying.
- Offloading keeps APIs **responsive**, prevents **timeouts** caused by slow external services, and adds **retries**.
- **Producer** creates and **enqueues** a serialized task → **broker** holds it → **worker** **dequeues**, deserializes and runs the handler → sends an **acknowledgement**.
- **Visibility timeout**: an unacknowledged task becomes available to other workers again, so it isn't lost.
- **Exponential backoff** retries after growing delays (1, 2, 4, 8 minutes…) up to a maximum.
- Common tools: **Celery** (Python), **BullMQ** (Node.js), **Asynq** (Go); brokers: **RabbitMQ**, **Redis**, **Amazon SQS**.
- Task types: **one-off**, **recurring**, **chained** (parent–child), **batch**.
- Design for **idempotency**, **error handling**, **monitoring**, **horizontal scaling**, **ordering** and **rate limiting**.
- Keep tasks **small, focused and short**, and **monitor queue length and worker health**.

## Review questions

1. Define a background task. What makes a piece of work suitable for one?
2. Describe the two bad outcomes of sending a verification email synchronously when the email provider is down.
3. Walk through the background-job version of sign-up, from the request to the user receiving the email.
4. What does a worker need to be configured with in advance?
5. Why isn't the few-second delay of a background email a problem?
6. Explain exponential backoff. If the first retry waits 1 minute, how long does the fourth wait?
7. Name four common kinds of background tasks and explain why each belongs in the background.
8. Why can't a backend send a push notification straight to a phone? What does it store and call instead?
9. What are the producer, the broker and the consumer? What do "enqueue" and "dequeue" mean?
10. What is an acknowledgement, and what problem does the visibility timeout solve?
11. Give an example of each task type: one-off, recurring, chained, batch.
12. In the video-upload chain, which tasks can run in parallel, and why?
13. Why is account deletion often done in the background? What is a grace period?
14. What does it mean for a task to be idempotent? How does a database transaction help?
15. What should you monitor in a task queue system?
16. Why should tasks be small and focused? What should you do with a long-running task?
17. Why might a task that calls an external API need its own rate limiting?

---

## Source

- [14. Task queues and background jobs](https://www.youtube.com/watch?v=r-nQsyguU1Y&list=PLui3EUkuMTPgZcV0QhQrOcwMPcBCcd_Q1). Written from the video's auto-generated transcript, following its teaching order. The diagrams here are my own; the video's drawings aren't in the transcript.
- **Corrected names:** Resend, Brevo, Mailgun, Celery, BullMQ, Asynq, RabbitMQ, Redis Pub/Sub, Amazon SQS, Prometheus, Grafana, Zomato.
- **Clarifications:**
  - The push-notification services are named here only as "Google's" and "Apple's", as in the lesson. They are commonly known as Firebase Cloud Messaging and the Apple Push Notification service.
  - The transcript describes idempotency mainly through transactions and rollback. The general definition (safe to run more than once, with no extra side effects) is added for clarity.
  - On Redis as a broker: Redis Pub/Sub on its own doesn't store messages for workers that aren't listening. Task-queue libraries such as BullMQ use other Redis data structures to hold jobs.
- **Illustrative examples, not real configurations:** the retry intervals and maximum of five retries, the 15–20 minute link expiry, the 40–50 second deletion time, and the 3/7-day grace periods. The best-practices list is the creator's own advice.

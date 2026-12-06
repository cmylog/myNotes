---
tags:
  - backend
  - security
  - authentication
  - authorization
created: 2026-11-03
status: complete
---

# 08 Authentication and Authorization

Part of [Backend from First Principles](../README.md) · Previous: [07 Serialization and Deserialization](../07%20Serialization%20and%20Deserialization/07%20Serialization%20and%20Deserialization.md) · Next: [09 Validations and Transformations](../09%20Validations%20and%20Transformations/09%20Validations%20and%20Transformations.md)

Every time you sign up or log in somewhere, you go through an **authentication flow**. This lesson explains what authentication and authorization are, where they came from, the building blocks (sessions, JWTs, cookies), the four main types of authentication, role-based authorization, and two security details every backend engineer should know.

## Contents

1. [The two-sentence summary](#1-the-two-sentence-summary)
2. [A short history of authentication](#2-a-short-history-of-authentication)
3. [Three building blocks: sessions, JWTs, cookies](#3-three-building-blocks-sessions-jwts-cookies)
4. [The four types of authentication](#4-the-four-types-of-authentication)
5. [Which type to use when](#5-which-type-to-use-when)
6. [Authorization and RBAC](#6-authorization-and-rbac)
7. [Security details: error messages and timing attacks](#7-security-details-error-messages-and-timing-attacks)

---

## 1. The two-sentence summary

| | Question it answers | Meaning |
| --- | --- | --- |
| **Authentication** | **Who are you?** | Giving a **subject** (a user, a device, a program) an **identity** in a given context: a platform, an operating system, a phone… |
| **Authorization** | **What can you do?** | Working out your **permissions**: your capabilities in that context. |

> **Example:** Logging into a note-taking app with your email and password is **authentication**. Whether you're allowed to open the admin dashboard is **authorization**.

---

## 2. A short history of authentication

Knowing how we got here explains *why* modern techniques look the way they do.

### 2.1 Pre-industrial societies: implicit trust

- Identity = **recognition**. People knew each other.
- A respected person (e.g. a **village elder**) could **vouch** for someone.
- Deals were sealed with a **handshake**, a sign of mutual recognition.
- This was authentication based on **human, contextual trust**.

**Problem:** it doesn't **scale**. As populations grew and people dealt with strangers, a village elder wasn't trusted in other villages, countries, or continents. Society needed **explicit** proof of identity that worked **without knowing the person**.

### 2.2 Medieval period: seals, "something you have"

- **Wax seals** with a unique pattern were pressed onto letters and agreements, acting like **signatures**.
- They were among the first widely used **authentication tokens**: a physical object that proves identity.
- Principle: **something you have** (possession). If you hold the seal, you're trusted.
- **Weakness:** seals could be **forged**, an early example of an **authentication bypass attack** (getting around authentication with malicious intent).
- This led to more sophisticated tools like **watermarks** and **coded messages** in trade documents, and the beginnings of **cryptographic thinking**.

### 2.3 Industrial Revolution: passphrases, "something you know"

- Communication systems advanced; the **telegraph** became critical infrastructure.
- Operators used **pre-agreed passphrases** to validate messages, an early form of **shared secrets**.
- These were **static** (fixed) passwords.
- Principle shifted to **something you know**: a secret in your head, instead of an object you hold.

### 2.4 Mid-20th century: mainframes and the first digital passwords

- In the early 1960s at **MIT**, researchers working on **CTSS** (Compatible Time-Sharing System) introduced **passwords** so several users could share one computer **without seeing each other's data**.
- Passwords were stored in **plain text** (readable as-is), a critical weakness. It became obvious when the password file was **printed out** for everyone to see.
- This incident is seen as the beginning of **secure password storage**: the idea that passwords should **never be stored in plain text**.

#### Hashing

This led to **hashing**: running a password through a mathematical algorithm that produces a **fixed-length**, **irreversible** string.

```
hash("cat")                         → 77af778b51abd4a3c51c5ddd97204a9c3ae614ebccb75a606c3b6865aed6744e
hash("a much, much longer password") → (different string, but the SAME length)
hash("cat") again                   → exactly the same string as before
```

Properties:

- **Fixed length:** a 3-character and a 100-character input give outputs of the same length (depending on the algorithm).
- **Deterministic:** the same input always gives the same output.
- **One-way (irreversible):** you can't turn the hash back into the password.

Authentication began to follow the **CIA triad**, the core principles of information security:

- **Confidentiality**: only the right people can see the data.
- **Integrity**: data can't be secretly changed.
- **Availability**: the system works when needed.

### 2.5 1970s: public-key cryptography

- **Whitfield Diffie** and **Martin Hellman** invented the **Diffie–Hellman key exchange**, introducing **asymmetric cryptography**.
- It lets two parties create a **shared secret** over an **untrusted** channel (one that others may be listening to).
- **Asymmetric cryptography** uses a pair of keys: a **public key** (shareable) and a **private key** (kept secret). It's the backbone of modern authentication, through **PKI** (Public Key Infrastructure).
- **Kerberos** introduced **ticket-based authentication**: a **trusted third party** issues tickets that verify both the user and the service. This was a forerunner of today's **token-based** authentication.

### 2.6 1990s: the Internet and multi-factor authentication

As the Internet grew, plain username + password wasn't strong enough against:

- **Brute-force attacks**: trying every possible password.
- **Dictionary attacks**: trying lists of common passwords and words.

This led to **MFA** (Multi-Factor Authentication), which combines different kinds of **factors**:

| Factor | Examples |
| --- | --- |
| **Something you know** | Password, PIN |
| **Something you have** | Smart card, phone or OTP generator (one-time password) |
| **Something you are** | **Biometrics**: fingerprint, retina scan |

**Biometric authentication** uses pattern recognition and statistical models to identify unique physical traits. But it has its own problems: **false positives** (accepting the wrong person), **false negatives** (rejecting the right person), and keeping the stored biometric **templates** secure.

### 2.7 21st century: cloud, mobile, APIs

Cloud computing, mobile devices, and API-based architectures needed more advanced frameworks. Key modern pieces:

- **OAuth / OAuth 2.0** (delegated access, covered below)
- **JWTs** (covered below)
- **Zero-trust architecture**: never trust a request automatically because of where it comes from; verify every time.
- **Passwordless authentication**, e.g. **WebAuthn**: no password at all. It relies on public/private keys stored in **hardware devices** (security keys, phones, laptops).

### 2.8 The future (at the time of recording)

- **Decentralized identity**: identity systems built on technologies like **blockchain**. Promising, but still experimental.
- **Behavioral biometrics**: identifying people by *how* they behave (e.g. typing patterns).
- **Post-quantum cryptography**: today's algorithms (e.g. **RSA** and other public/private-key algorithms) are hard to break with current computers. Powerful **quantum computers** could break them. Post-quantum cryptography means algorithms designed to stay secure even against quantum computers. Some already exist.

---

## 3. Three building blocks: sessions, JWTs, cookies

These three appear in almost every authentication and authorization flow.

### 3.1 Sessions

#### Why sessions exist

HTTP is **stateless** by design: each request is isolated, and the server remembers nothing about previous ones (see [lesson 05](../05%20HTTP%20for%20Backend%20Engineers/05%20HTTP%20for%20Backend%20Engineers.md#1-two-core-ideas-of-http)).

That was fine for the early web: mostly **static pages** people just read. But the web soon became **dynamic and interactive**:

- An **e-commerce** site must remember what's in your **cart**.
- A user must **stay logged in** while moving between pages.

These needs required **stateful** interactions. **Sessions** were the answer: a way to give the server **temporary, server-side memory** about each user.

#### How sessions work

```
1. Login
   Client ──(email + password)──► Server
                                   ├─ creates a unique session ID
                                   └─ stores { sessionId → user data, role, cart… }
                                      in a persistent store (database or Redis)

2. Server ──(Set-Cookie: sessionId=abc123)──► Client (browser saves it)

3. Every later request
   Client ──(Cookie: sessionId=abc123)──► Server
                                           └─ looks up abc123 in the store → knows who you are

4. Sessions expire (e.g. after 15 minutes). After that, a new session must be created.
```

1. **Creation:** on login, the server creates a unique **session ID** and stores it with the user's data (role, name, cart items… whatever it needs repeatedly) in a **persistent store**.
2. **Sent as a cookie:** the session ID goes to the browser in a **cookie**. Every following request automatically includes it, so the server can look up the user's data.
3. **Expiry:** sessions are **short-lived**. When one expires, a new one is created.

#### Where session data lived over time

| Era | Storage | Notes |
| --- | --- | --- |
| Early | **Files** on the server | Simple, but didn't scale as users grew |
| Later | **Databases** | Handled large user bases and survived server restarts |
| Distributed systems | **In-memory stores**: **Redis**, **Memcached** | **In-memory** = stored in RAM rather than on disk, so much faster than database lookups |

Sessions are still widely used today for exactly this purpose: giving the server memory.

### 3.2 JWTs (JSON Web Tokens)

#### Why JWTs appeared

By the mid-2000s, web apps had become **globally distributed systems**, and stateful sessions caused bottlenecks:

1. **Memory:** storing session data for millions of users became **expensive**.
2. **Replication:** servers in different regions had to **synchronize** session data, which added **latency** (delay) and **consistency** problems (servers disagreeing).

Developers wanted to **move state off the server** while keeping security and integrity. JWTs were formalized in **2015** as a **stateless** way to transfer **claims** (statements about a user, like "user ID is 123, role is admin") between parties or systems.

**Key idea: self-contained tokens.** A JWT carries the user's data (ID, role…) **and** a **cryptographic signature**, all in one string.

#### Structure of a JWT

You can inspect JWTs at **jwt.io**. A JWT has three parts separated by dots:

```
xxxxx.yyyyy.zzzzz
header.payload.signature
```

| Part | Contains | Example (decoded) |
| --- | --- | --- |
| **Header** | Metadata about the token, e.g. the **signing algorithm** | `{ "alg": "HS256", "typ": "JWT" }` |
| **Payload** | The data: the **claims** | `{ "sub": "123", "iat": 1730000000, "name": "Ana", "role": "admin" }` |
| **Signature** | Proof the token was issued by you and **hasn't been changed** | made using a **secret key** only the server knows |

Common payload fields:

| Field | Meaning |
| --- | --- |
| `sub` (subject) | The **user ID**. From your database, an auth provider, or any other context. |
| `iat` (issued at) | **When** the token was created |
| Optional | Name, **role** (admin, member, editor, viewer…), and anything else you need |

**How verification works:** the server signs the token with its **secret key**. When the token comes back, the server checks the signature with the same key. If anyone **changed** the token (e.g. edited `role` to `admin`), the signature won't match, so the token is **rejected**. No database lookup is needed.

> **Beginner warning:** the header and payload are only **Base64URL-encoded**, not encrypted. Anyone who has the token can **decode and read** them (try it on jwt.io). The signature stops **tampering**, not **reading**. Never put secrets like passwords in a JWT payload.

#### Advantages of JWTs

| Advantage | Why |
| --- | --- |
| **Stateless** | No server-side session storage, so no storage costs. |
| **Scalable** | In microservice and distributed architectures, any server that holds the **shared secret key** can verify the token. A cookie set for one domain can't be used by a server on another domain, but a JWT can be sent to many servers. |
| **Portable** | Lightweight, URL-friendly strings. They can be sent in headers, cookies, or URLs, and stored in small storage spaces (local storage is possible but **not recommended**). |

#### Disadvantages of JWTs

1. **Token theft:** if someone steals your JWT, they can **impersonate** you until it expires. The server has **no stored state** to cancel it. The only "fix" is to **change the secret key**, which invalidates **every** user's token and forces everyone to log in again.
2. **Revocation:** for the same reason, the server can't easily **revoke** (cancel) a specific user's access, e.g. after an account is hacked.

#### The hybrid approach (and its dilemma)

Normal JWT flow: user logs in → gets a JWT → sends it on every request (e.g. in the `Authorization` header) → server verifies it with the secret key → no storage lookup.

**Hybrid:** after verifying the JWT, the server **also** checks a **blacklist** of revoked tokens stored in a database or Redis. This lets you block hacked or malicious accounts.

**But:** the whole point of JWTs was avoiding storage lookups. If you look up storage on every request anyway, **why not just use stateful sessions**, which are simpler to revoke and considered more secure? This debate comes up often in the industry.

#### The creator's advice

For **medium to large production systems**, consider using an **external auth provider**, e.g. **Auth0** or **Clerk**. Choosing token types, hashing algorithms, salts, and secure flows becomes *their* job. Implementing your own auth **while learning** is very valuable for understanding the trade-offs. In production, use a provider unless you're very confident in your own authentication workflow.

### 3.3 Cookies

A **cookie** is a small piece of data (any string) that a **server stores in the user's browser**.

Key properties:

- The server sets it (via the HTTP response, with the `Set-Cookie` header).
- A cookie is only accessible to the **server that set it**. Servers can't read each other's cookies, which is a security feature of browsers.
- The browser **automatically sends** the cookie back with **every later request** to that server.

Cookies in an authentication flow:

1. The client logs in with username and password.
2. If successful, the server **sets a cookie** containing a token (a session ID or a JWT, depending on the implementation).
3. On every following request, the browser (Chrome, Firefox…) **automatically sends** the cookie.
4. The server validates the token, identifies the user, and authorizes the request.

Cookies **automate** passing the token back and forth, all controlled from the server side.

---

## 4. The four types of authentication

1. **Stateful** authentication
2. **Stateless** authentication
3. **API key** authentication
4. **OAuth 2.0 / OpenID Connect**

### 4.1 Stateful authentication

```
Client (browser)                               Server                      Redis / DB
   │ ── POST /login {email, password} ───────►  │
   │                                            │ check credentials
   │                                            │ create session ID ──────► store {id → user data}
   │ ◄── Set-Cookie: sid=…; HttpOnly ────────── │
   │                                            │
   │ ── GET /notes  (Cookie: sid=…) ──────────► │
   │                                            │ look up sid ────────────► exists? expired? user?
   │ ◄── 200 OK (data) ──────────────────────── │
```

1. The client sends credentials (username/email + password).
2. The server checks them.
3. If valid, the server creates a **session ID**, bundles it with the **user data**, and stores it, usually in **Redis** (fast access) or a database.
4. The server sends the session ID back in an **`HttpOnly` cookie**, which **JavaScript can't read**. This protects it from malicious scripts.
5. Every later request carries the cookie automatically.
6. The server looks up the session ID in Redis: Does it exist? Has it expired? Whose is it? Then it authenticates and authorizes the request.

The session ID can be any **cryptographically random string** (or even a JWT), depending on the implementation.

### 4.2 Stateless authentication

```
Client                                         Server (holds SECRET KEY)
   │ ── POST /login {email, password} ───────►  │ check credentials
   │                                            │ sign JWT {sub, role…} with secret
   │ ◄── { token: "eyJ…" } ──────────────────── │
   │                                            │
   │ ── GET /notes                              │
   │    Authorization: Bearer eyJ… ───────────► │ verify signature with secret
   │                                            │ read user ID from token (no DB lookup)
   │ ◄── 200 OK  or  401 / 403 ──────────────── │
```

1. The client sends credentials.
2. The server checks them and creates a **signed JWT** with its **secret key**, containing user info (ID, role…). The secret key must be **stored securely**: it's used to both **sign** and **verify** tokens.
3. The server sends the JWT to the client.
4. On later requests, the client sends the JWT, by convention in the **`Authorization`** header: `Authorization: Bearer <token>`.
5. The server **verifies** the token with the secret key and reads the user ID from it.
6. If verification fails, the server returns an error such as **401 Unauthorized** (or 403, depending on convention).

**Why "stateless"?** Stateful auth needs a lookup in a **persistent store**. Stateless auth doesn't: everything needed is **inside the signed token**, which is **self-contained**.

### 4.3 Stateful vs stateless: pros and cons

| | Stateful (sessions) | Stateless (JWT) |
| --- | --- | --- |
| **Pros** | **Centralized control**: real-time view of all active sessions. **Easy revocation**: log a user out instantly. Suits apps with moderate traffic and strict session needs. | **Scalable**. **No session store** dependency. Ideal for **distributed** systems and **mobile apps** (where cookies aren't natural). |
| **Cons** | Limited **scalability**. More **operational complexity** in distributed, multi-region systems (latency…). | **Revocation is hard**: once issued, a JWT is valid until it expires. The only blunt tool is rotating the secret, which logs out **everyone**. |

**Example of why revocation matters:** a user's account is compromised and they contact support asking to end all sessions. With sessions, you delete them. With pure JWTs, you can't, short of logging out every user.

**The creator's opinion:** most applications should use **stateful** authentication, because it's more secure and makes revoking access easy.

**A hybrid design:**

- **Web app in the browser** → **stateful** (sessions + cookies).
- **Mobile apps and third-party / server integrations** → **stateless** (JWTs) for scalability and simplicity.

### 4.4 API key authentication

API keys serve a **different purpose** from the two methods above.

#### How it works

1. You log into a platform's UI and click **"Generate API key"**.
2. You get a **cryptographically secure random string**.
3. Your program sends that key with its requests (e.g. in a header, depending on the server) to get **programmatic access** to the platform's **server**.

#### Example: ChatGPT vs the OpenAI API

- **ChatGPT** is a UI: you type, and many servers in the cloud generate a response that the UI displays nicely.
- But some people want **programmatic access** to the models behind it (GPT-4, GPT-3.5…), for example:
  - building their **own UI** for a specific use case,
  - calling the model **from their own server**, with no UI at all.
- **OpenAI API keys** provide that. Access can be limited by **permissions** and **expiry dates**, and the platform tracks your plan and remaining **quota** using the key.

#### Machine-to-machine communication

| Type | Description |
| --- | --- |
| **Human → machine** (client to server) | A person uses a UI with mouse and keyboard; the UI sends requests to the server and renders the responses. |
| **Machine → machine** | One **server** calls another **server** directly, with no human or UI involved. |

> **Example:** On your app, a user pastes a paragraph and clicks "Summarize". Your **server** sends that text to OpenAI's server, using your API key (kept in an **environment variable** or other secure storage). OpenAI identifies you, checks your plan and quota, returns the summary, and your server sends it back to the user's UI.

**Why API keys fit machine-to-machine:** stateful and stateless logins need a **human** step (typing a username and password in a form, then saving a token). A machine can't easily do that. With an API key, the machine just stores the secret and sends it with every request.

**Advantages:**

- **Easy to generate**: one click.
- **Ideal for machine-to-machine** (programmatic) communication.

### 4.5 OAuth 2.0 and OpenID Connect

#### The problem: too many passwords, and the need for delegation

With username/password everywhere, each new site meant another set of credentials:

1. **Security risk:** people **reused passwords** (often weak ones like `12345` or `password`). One **breach** exposed accounts on many sites.
2. **Fatigue:** too many accounts to manage.

Then a new kind of problem appeared: **delegation**, where one platform needs access to **your resources on another platform**:

- A **travel app** wants to read your **Gmail** to find flight tickets.
- A **social media app** wants to import your **contacts** from Google.

**The first "solution": sharing passwords.** Users gave their Google password to the other app. This was a disaster:

- **Full access:** a password unlocks *everything* (photos, map history, calendar, contacts). There's no way to limit permissions.
- **No way to revoke** without **changing your password**, and if you reused it, changing it everywhere.

#### OAuth 1.0 (2007): share tokens, not passwords

**OAuth** = **Open Authorization**. Engineers from companies such as Google and Twitter worked to standardize delegation **without sharing passwords**. The idea: share a **token** with **specific, limited permissions**.

| Password | Token |
| --- | --- |
| Full access to everything in your account | Access only to a **specific part**, e.g. "**read** contacts" (not add or delete) |

**The four roles in OAuth:**

| Role | Meaning | Example (Facebook wants your Google contacts) |
| --- | --- | --- |
| **Resource owner** | The user who owns the data | **You** |
| **Client** | The app requesting access | **Facebook** |
| **Resource server** | The server holding the data | **Google's** contacts server |
| **Authorization server** | The server that **authenticates the user and issues tokens** | **Google's** auth server |

(In this example, Google runs both the resource server and the authorization server, but they're different roles.)

**OAuth 1.0 flow:**

```
1. Client (Facebook) redirects you → Authorization server (Google)
2. You log in to Google and approve: "Allow Facebook to read my contacts"
3. Authorization server → sends a token → Client (Facebook)
4. Client uses the token → Resource server (Google contacts) → gets your contacts
```

No password shared, and only the permissions you approved.

#### OAuth 2.0 (around 2010)

OAuth 1.0 worked, but it had limits:

1. It was **complex** for developers to implement.
2. Its required **cryptographic signatures** were **error-prone**.

OAuth 2.0 improved on this:

1. **Bearer tokens**: whoever "bears" (holds) the token can use it. This is **simpler** to implement, but more vulnerable if a token is stolen.
2. **Different flows for different app types:**

| Flow | For |
| --- | --- |
| **Authorization code flow** | **Server-side** apps |
| **Implicit flow** | Browser-based apps. **Now discouraged** due to security risks. |
| **Client credentials flow** | **Machine-to-machine**: server to server, no user involved |
| **Device code flow** | Devices with **limited input** (no keyboard or mouse), e.g. **smart TVs** |

#### OpenID Connect (around 2014): adding authentication

**OAuth handles authorization** (what an app may access), **not authentication** (who the user is). **OpenID Connect (OIDC)** was built **on top of OAuth 2.0** to fill that gap.

OIDC added the **ID token**, which is a **JWT** containing:

- the **user ID**,
- **when** they logged in (`iat`),
- the **issuer**: which authority or platform issued the token,
- profile details such as **name** and **email**, whatever the requesting app asked for.

OIDC is what powers **"Sign in with Google / Facebook / Discord"**. The app takes your identity (email, name, profile picture…) from the provider and uses it to log you in, or saves it in its own database, **without building its own password system**.

**OIDC flow (example: a note-taking app with "Sign in with Google"):**

```
1. You click "Sign in with Google" on the note app (the client)
2. Note app redirects you → Google's authorization server
3. You log in to Google and grant the requested permissions
   (e.g. email, name, profile picture, access to Google Keep notes)
4. Google sends back an AUTHORIZATION CODE (and sometimes an ID token already)
5. Note app's server exchanges the code with Google → gets
     • an ACCESS TOKEN (to act on your behalf)
     • an ID TOKEN (a JWT with your identity), if it didn't get one in step 4
6. Note app uses the ACCESS TOKEN to fetch your Google Keep notes from Google's servers
```

The note app can act **on your behalf**, but **only** for what you approved: here, your Google Keep notes, nothing else.

**OAuth 2.0 + OIDC** are like the **security guards and key makers** of the modern web: no user or platform gets more access than it needs or asked for. Together they turned the web from **password-sharing chaos** into a **secure, interconnected** system where platforms can safely integrate and share specific resources.

---

## 5. Which type to use when

| Type | Best for |
| --- | --- |
| **Stateful** (session ID + persistent store) | **Web apps**, which covers much of the SaaS world, where user-specific session data lives on the server |
| **Stateless** (JWT) | **APIs** and **scalable, distributed** systems where tokens carry the user info |
| **OAuth 2.0 / OIDC** | **Third-party integrations** and **"Log in with Google/Facebook/Discord"** |
| **API keys** | **Server-to-server / machine-to-machine** communication, or simple single-purpose programmatic API access |

In the creator's experience, you'll use **stateful** and **stateless** authentication most often when building your own APIs.

---

## 6. Authorization and RBAC

Recall: **authentication = who you are**, **authorization = what you can do**.

### Why authorization is needed: an example

You run a **note-taking platform**. Logged-in users can create, update, and delete notes.

- "Deleting" a note moves it to a **trash bin**. After **30 days**, it disappears for the user but isn't fully removed from the database; it moves to a hidden area, let's call it the **"dead zone"**.
- You, the **creator/administrator**, want a separate **admin UI** to manage dead-zone notes: a power **ordinary users must not have**.

**A naive solution:** invent a secret "god mode" string and send it with your admin API calls; the server grants special powers when it sees the string.

Problems:

1. **Security:** if anyone **intercepts** that string, they can wipe the database or mess with other users' data.
2. **Management:** to give friends or maintainers the same powers, you'd share the string or create more strings and add server support for each. That's complicated and even less secure.

**Authorization** solves this properly: **giving specific permissions to specific users**. Not all users have the same capabilities; some have more, some fewer, some entirely different ones.

> **Multi-tenant example:** in an app where users create **organizations**, the org admin can give some members **read + write** and others **read only**.

### RBAC: Role-Based Access Control

One of the most widely used authorization techniques.

- Define **roles**: `user`, `admin`, `moderator`, or your own custom roles.
- Give each role a set of **permissions**, possibly **per resource**:

| Role | Notes | Dead-zone notes |
| --- | --- | --- |
| `user` | read, write, delete | ❌ none |
| `moderator` | read, write | ❌ none |
| `admin` | read, write, delete | ✅ access |

(Illustrative. You can make roles and permissions as **granular** (fine-grained) as you need.)

### RBAC workflow

```
1. User signs up → server assigns a role (e.g. "user" or "admin")
2. Later request → client sends its credential (session ID cookie or JWT)
3. Early in the request (e.g. in an auth middleware), the server works out the user's role,
   either from the token or with a database lookup,
   and attaches it to the request so later code can use it
4. The handler checks the role:
      GET /admin/dead-zone-notes
        role == "admin" → 200 OK
        role == "user"  → 403 Forbidden ("you don't have permission")
```

**Middleware** (code that runs before the main handler) and passing data along a request are covered in [lesson 10](../10%20Controllers%2C%20Services%2C%20Repositories%2C%20Middlewares%20and%20Request%20Context/10%20Controllers%2C%20Services%2C%20Repositories%2C%20Middlewares%20and%20Request%20Context.md).

---

## 7. Security details: error messages and timing attacks

### 7.1 Keep authentication error messages generic

"Helpful" messages during login help **attackers** too:

| Specific message | What the attacker learns |
| --- | --- |
| "User not found" | This email **isn't registered** → move on to the next one on their list |
| "Incorrect password" | The email **is registered** → focus on cracking the password with **brute-force** or **dictionary** attacks |
| "Account locked due to too many failed attempts" | Confirms the account exists |

**Rule:** in **authentication** flows, always return a **generic** message for every failure, e.g. **"Authentication failed"** or **"Invalid credentials"**. Keep attackers guessing.

(User-friendly, specific messages are fine elsewhere, e.g. form **validation** or other APIs.)

### 7.2 Timing attacks

A **timing attack** uses **how long** the server takes to respond to learn secrets. It's rare, but real.

A typical login check:

```
1. Find the user by email/username      → not found? stop here (FAST)
2. Check if the account is locked       → (servers lock accounts for a while,
                                            e.g. 2 min, 4 min, a day, after many failed attempts)
3. Hash the submitted password and
   compare it with the stored hash      → slow, because hashing takes time
```

**How password checks work:** passwords are stored only as **hashes**. Even the server can't recover the plain text. At login, the server **hashes the submitted password the same way** and compares the result with the stored hash. If they match, the password is correct.

**The leak:**

- **Wrong username** → fails at step 1 → **fast** response.
- **Right username, wrong password** → fails at step 3, after the slow hashing → **slower** response (e.g. a couple of hundred milliseconds more).

By measuring this difference, an attacker can tell **which usernames exist** and decide whether to target usernames or passwords.

**Defences: make response times equal.**

1. **Constant-time comparison:** use cryptographically secure **constant-time** functions to compare hashes. Their running time doesn't depend on how similar the inputs are.
2. **Simulated delay:** when the username isn't found, **wait** before responding (e.g. ~200 ms, using `setTimeout` in Node.js or `time.Sleep` in Go), so failures at step 1 and step 3 take about the same time.

---

## Key takeaways

- **Authentication = who you are. Authorization = what you can do.**
- History moved from **trust** → **something you have** (seals) → **something you know** (passphrases, passwords) → **hashing** → **public-key cryptography** → **MFA** → modern **tokens, OAuth, passwordless**.
- **Never store passwords in plain text**; store **hashes** (fixed-length, deterministic, one-way).
- **Sessions** = server-side memory keyed by a session ID (in a cookie), stored in Redis or a DB. **JWTs** = self-contained, signed tokens; stateless and scalable, but **hard to revoke**, and their payload is **readable**.
- **Cookies** let the server store a value in the browser that's **sent automatically** with every request; use **`HttpOnly`** for auth cookies.
- Four auth types: **stateful**, **stateless**, **API keys** (machine-to-machine), **OAuth 2.0 / OIDC** (delegation and "Sign in with…").
- **RBAC**: roles → permissions; a check fails with **403 Forbidden**.
- Use **generic** auth error messages, and guard against **timing attacks**.
- In production, consider an **auth provider** (e.g. Auth0, Clerk) unless you're very confident in your own implementation.

## Review questions

1. Define authentication and authorization using the two key questions.
2. Why did "village elder" trust stop working? What replaced it?
3. Match each era to its principle: wax seals, telegraph passphrases. ("Something you have" / "something you know".)
4. What went wrong with CTSS's password storage, and what practice did it lead to?
5. List three properties of a hash function.
6. What is the CIA triad?
7. What did the Diffie–Hellman key exchange make possible?
8. Name the three MFA factor types with an example of each.
9. Why did HTTP's statelessness become a problem? How do sessions solve it?
10. Describe the session flow, from login to a later request.
11. Why did session storage move from files → databases → Redis/Memcached?
12. What are the three parts of a JWT? What do `sub` and `iat` mean?
13. How does a server detect that a JWT was tampered with? Can anyone read a JWT's payload?
14. Give three advantages and two disadvantages of JWTs.
15. What is the hybrid JWT + blacklist approach, and what's the argument against it?
16. What is a cookie, and why does `HttpOnly` matter?
17. Compare stateful and stateless authentication: how each verifies a request, plus pros and cons.
18. Why are API keys better than username/password for machine-to-machine communication? Give an example.
19. What was the "delegation problem", and why was sharing passwords a bad solution?
20. Name the four OAuth roles and identify them in the "Facebook wants your Google contacts" example.
21. What did OAuth 2.0 change compared with OAuth 1.0? Name its four flows and when each is used.
22. What does OpenID Connect add on top of OAuth 2.0? What is an ID token?
23. Walk through the "Sign in with Google" flow, including the authorization code and the access token.
24. What is RBAC? Describe how a request for an admin-only resource is handled for a normal user.
25. Why should login error messages be generic?
26. Explain how a timing attack can reveal valid usernames, and give two defences.

---

## Source

- [8. Authentication and authorization for backend engineers](https://www.youtube.com/watch?v=A95rliroC8Q&list=PLui3EUkuMTPgZcV0QhQrOcwMPcBCcd_Q1). Written from the video's auto-generated transcript, following its teaching order.
- **Corrected names:** Kerberos, Whitfield Diffie and Martin Hellman, Memcached, Auth0, Clerk, OAuth, WebAuthn.
- **Clarifications added:** the transcript sometimes describes hashing as "encrypting"; hashing is one-way, so the note uses "hash" throughout. The note that a JWT payload is readable (Base64URL-encoded, not encrypted) is an added beginner warning. In the OIDC flow, the transcript says the client exchanges the authorization code with the "resource server"; it's written here as exchanging it with **Google** (strictly, the authorization server's token endpoint). The transcript also blurs the resource server and authorization server roles; the note defines them separately.
- **Dates:** dates are the creator's approximate ones. The CTSS work is placed in the early 1960s; the printed-password-file incident happened some years after passwords were first introduced there. OAuth 2.0 work began around 2010, and the final standard was published in 2012.
- **Examples:** the hash output, JWT example values, the RBAC permission table, and the ASCII flow diagrams are illustrative. The 15-minute session expiry, 30-day trash period, and ~200 ms delay are examples from the lesson. The preferences for stateful auth and auth providers are the creator's opinions.

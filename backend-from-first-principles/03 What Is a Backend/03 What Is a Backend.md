---
tags:
  - backend
  - networking
created: 2026-11-03
status: complete
---

# 03 What Is a Backend

Part of [Backend from First Principles](../README.md) · Previous: [02 Walk the Path of a True Backend Engineer](../02%20Walk%20the%20Path%20of%20a%20True%20Backend%20Engineer/02%20Walk%20the%20Path%20of%20a%20True%20Backend%20Engineer.md) · Next: [04 Benefits of Learning Backend from First Principles](../04%20Benefits%20of%20Learning%20Backend%20from%20First%20Principles/04%20Benefits%20of%20Learning%20Backend%20from%20First%20Principles.md)

This lesson answers three questions:

1. **What** is a backend?
2. **How** does a request travel from a browser to a backend server and back?
3. **Why** do we need a backend at all? Why not do everything in the frontend?

---

## 1. What is a backend?

In its traditional definition, a **backend** is a computer that:

- **listens** for requests: HTTP, WebSocket, gRPC, or other kinds;
- does this through an **open port** (usually **80** for HTTP or **443** for HTTPS);
- is **reachable over the Internet**, so clients (browsers, mobile apps, other frontends, other servers) can connect to it;
- **sends data** to clients and **accepts data** from them, depending on the request.

### Key terms

| Term | Meaning |
| --- | --- |
| **Request** | A message a client sends asking the server to do something ("give me the users list", "save this like"). |
| **HTTP** | The main protocol (set of rules) for web communication. Covered in lesson 05. |
| **WebSocket** | A long-lived, two-way connection, used for real-time features like chat. |
| **gRPC** | A fast way for programs to call functions on other machines, often used between services. |
| **Port** | A numbered "door" on a computer. One machine can run many programs; the port number tells the operating system which program a message is for. See Network Ports Explained. |
| **Client** | The program that sends the request (e.g. your browser). |

### Why is it called a "server"?

Because it **serves** content. That content can be:

- **static files**: images, JavaScript files, HTML files, CSS;
- **data**: usually **JSON**, a text format for structured data, e.g. `{"name": "Alice", "age": 30}`.

It also **accepts** data the client sends, like a form submission.

---

## 2. Following a request from browser to server

The lesson uses a live demo: a small Node.js backend deployed on **AWS** (Amazon Web Services, a cloud provider). Visiting a URL like `https://backend-demo.<domain>/users` in the browser returns some sample user data as JSON.

> The domain names, IP address, and ports below come from the creator's demo setup. They show one common, real-world way to deploy a server. Your own setup may look different.

### How to watch the request yourself

1. Open your browser's **developer tools** → **Network** tab.
2. Tick **Disable cache**, so the browser actually contacts the server instead of reusing an old copy.
3. Refresh the page. You'll see the request, its status code, and the response.

(Requests and responses get a detailed look in lesson 05.)

### The full journey

```
Browser
  │  1. "Where is backend-demo.<domain>?"
  ▼
DNS server ──► answers with an IP address (A record)
  │
  ▼  2. Request travels over the Internet to that IP
AWS firewall (security group) ──► is port 80/443 allowed?
  │
  ▼  3. Request reaches the EC2 instance (the virtual machine)
Nginx (reverse proxy) ──► "requests for this domain go to localhost:3001"
  │
  ▼  4. Final hop
Node.js server on localhost:3001 ──► builds the response
  │
  ▼
Response travels all the way back to the browser
```

Each machine or program the request passes through is called a **hop**. Let's walk through each one.

### Step 1: DNS, turning a name into an IP address

The URL contains a **domain name** (e.g. `example.xyz`) and a **subdomain** (e.g. `backend-demo` in `backend-demo.example.xyz`). Computers find each other using **IP addresses** (e.g. `203.0.113.10`), not names, so the browser must first look up the IP. It does this with **DNS** (Domain Name System), the Internet's "phone book".

DNS stores **records**. The two basic ones:

| Record | Points a name to… | Example |
| --- | --- | --- |
| **A record** | an **IP address** | `backend-demo` → `203.0.113.10` |
| **CNAME record** | **another domain name** | `www` → `example.xyz` |

In the demo, there's an **A record** for the `backend-demo` subdomain pointing to the public IP of the AWS server.

More detail: How DNS Works and DNS Records Explained.

### Step 2: The IP address leads to an EC2 instance

- **EC2** (Elastic Compute Cloud) is AWS's service for renting virtual computers.
- An **instance** is one of those virtual computers.
- In the AWS console, the instance's **public IP address** matches the IP in the DNS A record. That's how the subdomain leads to this exact machine.

### Step 3: The firewall checks the port

Before the request reaches the machine, it passes through a **firewall**: a system that decides which network traffic is allowed in or out.

In AWS, this firewall is configured with a **security group**, a list of rules saying which **ports** are open to the Internet. The demo allows three:

| Port | Used for |
| --- | --- |
| **22** (SSH) | Logging into the server from a terminal to run commands. |
| **80** | HTTP traffic. |
| **443** | HTTPS (encrypted HTTP) traffic. |

> **Important:** If ports 80 and 443 aren't allowed, AWS blocks the request at the firewall and it never reaches your server, even if your app is running perfectly.

### Step 4: The reverse proxy (Nginx) forwards the request

Once inside the machine, the request first reaches **Nginx**, which acts as a **reverse proxy**.

- A **reverse proxy** is a server that sits **in front of** other servers and forwards requests to them.
- Benefit: you manage redirects, domains, and settings in **one central place** instead of configuring every app separately.
- See Proxy vs Reverse Proxy vs Load Balancer.

What the demo's Nginx config does:

1. Listens on **port 80** and **redirects** HTTP requests to **port 443** (HTTPS).
2. Uses **Certbot** to obtain and install **SSL/TLS certificates** automatically. Certificates make HTTPS (encryption) work.
3. Uses `server_name` to match the domain `backend-demo.<domain>`.
4. Forwards any request for that domain to **`localhost:3001`**, where the Node.js server is running.

A simplified idea of that config (illustrative, not the demo's exact file):

```nginx
server {
    server_name backend-demo.example.xyz;

    location / {
        proxy_pass http://localhost:3001;
    }
    # listen 443 ssl; certificates managed by Certbot...
}
```

**`localhost`** means "this same machine". From the server's point of view, the Node app is just running locally on port 3001. Nginx plus DNS make it reachable from the Internet.

### Step 5: The final hop, the Node.js app

- The apps are managed by **PM2**, a process manager for Node.js that keeps apps running and restarts them if they crash.
- `pm2 list` showed **two processes**: one for the frontend and one for the backend.
- Running `curl localhost:3001/users` **on the server itself** returns the same JSON as the browser did. That proves the public URL and the local app are the same thing, just reached through different hops.
  - **curl** is a command-line tool for sending HTTP requests.

### Summary of the journey

**Browser → DNS → AWS (IP) → firewall → EC2 instance → Nginx → localhost:3001 (Node server)**, and the response goes back the same way.

On your own computer during development, you skip all of this: just open `http://localhost:3000/users` (or whichever port your app uses).

---

## 3. Why do we need a backend?

### Example: liking an Instagram post

You scroll your feed, see a friend's post, and tap **Like**. A moment later, your friend gets a notification. What happened in between?

1. The app sends a **request** to the server.
2. The server works out **who you are** (your user ID).
3. The server **saves** ("persists") the like, usually in a **database**.
4. The server finds **whose post** it was (your friend's user ID).
5. The server **triggers a notification** to your friend's phone.

This only works because there is a **central computer** that knows about **all users and all their data** (the **state** of the whole system).

- Your app only shows *your* feed, *your* follows, *your* actions.
- Your friend only receives notifications meant for *them*.
- But *something* has to hold everyone's information and connect the two. That's the backend.

### The backend in one word: **data**

Stripped down to its core, the backend's job is about **data**:

- **fetching** data,
- **receiving** data,
- **persisting** (saving) data,
- and every action that deals with data.

---

## 4. Why not do everything in the frontend?

A fair question: the user's phone or laptop is also a computer. Why not connect to the database and run all the logic there? Wouldn't spreading the work across everyone's devices be faster?

To answer it, first look at how a frontend actually works.

### How a frontend works

The demo includes a **Next.js** frontend (a React-based framework) deployed on the **same EC2 instance**. Its route through the network is almost the same:

- a DNS **A record** for `frontend-demo` → the same public IP;
- the same firewall rules (80/443);
- the same Nginx setup, but this time forwarding to **`localhost:3000`** instead of 3001.

What happens when you load the page:

1. The browser fetches the main **HTML** document first.
2. The HTML references other resources (JavaScript, CSS, fonts, images), which the browser fetches in **separate requests**.
3. Once the **CSS** arrives, the browser **paints** the page: colors, fonts, button styles.
4. Once the **JavaScript** arrives, the browser **hydrates** the page. It attaches **event listeners** (code that reacts to clicks, typing, etc.), so buttons start working.

### The key difference

| | Backend | Frontend |
| --- | --- | --- |
| What the server sends | The **result** of processing | The **code** itself |
| Where the logic runs | On the **server** | In the **user's browser** |
| Runtime | Server runtime (e.g. Node.js) | The **browser** |

All the frontend JavaScript you write is **downloaded and executed on the user's machine**. The browser is the **runtime**.

### The browser is a sandbox

Browsers run code in a **sandbox**: an isolated environment cut off from the operating system, other processes, and the file system. Code in a browser can only access a limited set of things:

- the **DOM** (Document Object Model), the page's structure, which JavaScript can read and change;
- **browser APIs**, such as `localStorage` and cookies;
- **external APIs**, but only if they allow it with the right **CORS headers**.

**CORS** (Cross-Origin Resource Sharing) in short: by default, browsers stop JavaScript on one domain from reading responses from a *different* domain. The other server must explicitly allow it with HTTP headers. For example, code on `frontend-demo.example.xyz` can't freely call an API on some other domain. See CORS and Same-Origin Policy.

**Why the sandbox makes sense:** a browser downloads code from remote servers you don't control and runs it on your computer. Without isolation, any website you visit could read your files and send your private data to its own servers. The restrictions protect users.

### Reasons backend logic can't live in the frontend

**1. Security restrictions.** Backends often need to access the file system (e.g. to write log files) and to read **environment variables** (settings like secret keys stored outside the code). The browser sandbox doesn't allow this.

**2. Calling external APIs.** Backends regularly fetch data from many other servers. From a browser, you can only call an external API if it sends the right CORS headers. You don't control most external APIs, so this is a deal-breaker.

**3. Databases.**

- Server runtimes can use **native database drivers**, e.g. `pg` for PostgreSQL, or the MongoDB driver.
- These drivers need things browsers can't do: open raw **socket connections** (low-level network connections), handle **binary data**, and keep **persistent connections** open.
- Backends keep a **connection pool**: a set of already-open database connections that get reused.

> **Why pooling matters:** a backend may receive thousands of requests per second. Opening and closing a new database connection for each one would overwhelm the database. A pool reuses a small number of connections instead.

- If every user's browser connected straight to the database, each would need its own connection. The database would be flooded, and there'd be no good way to manage pooling or efficient queries.

**4. Computing power.** Frontends run on all kinds of devices, including weak ones (imagine 256 MB of RAM and a single-core CPU). Heavy business logic would lag or crash there. A **central server** can be upgraded with more memory and CPU whenever needed, serving many clients reliably.

The list could go on, but the conclusion is clear: putting backend logic in the frontend is a bad idea, even where it's technically possible.

---

## 5. Key takeaways

- A **backend** is an Internet-reachable computer listening on a port (usually 80/443) that **serves** content and **accepts** data.
- A request's path: **browser → DNS → IP → firewall → server machine → reverse proxy → app on localhost**.
- Every hop must be configured correctly. For example, a closed port in the firewall blocks everything.
- The backend exists to manage **data** centrally: everyone's state lives in one place.
- Frontend code **runs in the user's browser** (a sandbox). Backend code **runs on the server**.
- Backend logic belongs on the server for **security**, **external API access**, **database connections/pooling**, and **computing power**.

## 6. Review questions

1. Give a one-sentence definition of a backend. Which ports does it usually listen on?
2. Why is a backend called a "server"? Name two kinds of content it can serve.
3. What does a DNS A record do? How is it different from a CNAME record?
4. What is an EC2 instance?
5. What would happen if port 443 were not allowed in the AWS security group?
6. What is a reverse proxy, and what was Nginx doing in the demo?
7. Why does `curl localhost:3001/users` on the server return the same data as the public URL?
8. List the steps the server takes between you liking a post and your friend getting notified.
9. What single word summarizes the backend's responsibility?
10. Where does frontend JavaScript actually run? Where does backend code run?
11. What is a browser sandbox, and why does it exist?
12. Give four reasons backend logic shouldn't run in the frontend.
13. What is a connection pool, and why does a backend use one?

---

## Source

- [3. What is a Backend, how do they work and why do we need them?](https://www.youtube.com/watch?v=6Ss4dJD9Kzg&list=PLui3EUkuMTPgZcV0QhQrOcwMPcBCcd_Q1). Written from the video's auto-generated transcript. Mis-transcribed tool names were corrected (Certbot, PM2, Nginx). The transcript says the security group allows three ports but doesn't name the login port; it's written here as 22 (SSH), the standard port for terminal logins. The demo's exact domain wasn't clear in the transcript, so placeholders like `example.xyz` are used instead. The Nginx snippet and IP address are illustrative, not the creator's real configuration.

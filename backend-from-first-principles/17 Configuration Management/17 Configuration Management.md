---
tags:
  - backend
  - configuration
  - security
created: 2026-11-03
status: complete
---

# 17 Configuration Management

Part of [Backend from First Principles](../README.md) · Previous: [16 Error Handling and Fault-Tolerant Systems](../16%20Error%20Handling%20and%20Fault-Tolerant%20Systems/16%20Error%20Handling%20and%20Fault-Tolerant%20Systems.md) · Next: [18 Logging, Monitoring and Observability](../18%20Logging%2C%20Monitoring%20and%20Observability/18%20Logging%2C%20Monitoring%20and%20Observability.md)

Configuration is much more than "where do I put the database password". This lesson covers what counts as configuration, the main types, where configuration is stored, why it differs between environments, and how to keep it secure and correct.

---

## 1. What configuration management is

**Configuration management** is the systematic way of **organising, storing, accessing and maintaining all the settings** of a backend application.

A useful way to think of it: configuration is your application's **DNA**. It decides how the **same code** behaves in different environments.

### More than secrets

Most people first think of:

- database passwords and connection URLs,
- authentication secrets, such as a **JWT secret** (see [lesson 08](../08%20Authentication%20and%20Authorization/08%20Authentication%20and%20Authorization.md)),
- API keys for external services, e.g. an email provider.

Those matter, but stopping there is like saying a car is just its engine. Configuration also controls:

- how the application **starts up**,
- how it **connects** to external services,
- how it behaves in each **environment**,
- **whether, what and where** it logs,
- where it sends **performance and business metrics**,
- which **features** are enabled in this deployment, and **for which users**.

### Example: an e-commerce backend

| Setting | Example |
| --- | --- |
| Database connection | host, port, username, password, timeouts |
| Payment processor | a **Stripe** API key |
| Feature flags | use the **new checkout flow** or the old one, possibly for only some users |
| Performance tuning | database **connection pool size** |
| Security | **session timeout** (e.g. 30 or 60 minutes) |
| Business rules | the **maximum order amount** per user |

These settings have different **characteristics**:

- **Sensitivity:** some are **secrets** that would cause real damage if leaked; others aren't secret but control how the app behaves.
- **Change frequency:** some change often; others once a month or once a quarter.
- **Environment:** some are the **same** in development, staging and production; others **differ** per environment.

---

## 2. Why it matters: distributed systems and configuration chaos

Modern backends rarely run alone. They're part of a **distributed system**: multiple services, databases, caches like Redis, message queues, and third-party integrations for authentication, email and more.

Each connection point needs configuration: not only **how to connect**, but also how to **handle failures**, **optimise performance** and **stay secure**, often differently per environment.

Without a systematic approach, you get **configuration chaos**:

- **hard-coded values** scattered across the codebase instead of one central place,
- **inconsistent behaviour** between environments,
- **security holes** from exposed secrets,
- **debugging nightmares**: you can't reproduce issues because you don't know which setting caused a production problem.

**The stakes are higher on the backend.** A misconfigured frontend might show the wrong dialog or redirect to the wrong page. A misconfigured backend can **expose customer data**, **process payments incorrectly**, or **bring the whole platform down**. And backends run in many kinds of places (different cloud providers, on-premises servers, containers, serverless and edge functions), each with its own configuration needs.

---

## 3. Types of configuration

Not all configuration is equal. Knowing the type helps you choose **where to store it**, **how to secure it**, and **who and which environments can access it**.

### 3.1 Application settings (the most common)

| Setting | Example and why it matters |
| --- | --- |
| **Log level** | `debug` in development, to see detailed logs while building; `info` in production, so valuable production logs aren't cluttered. (See [lesson 18](../18%20Logging%2C%20Monitoring%20and%20Observability/18%20Logging%2C%20Monitoring%20and%20Observability.md).) |
| **Port** | Often `8080` locally; may differ in production depending on the setup (a VPS, Kubernetes…). |
| **Connection pool size** | The maximum number of open database connections kept for reuse. |
| **Timeout values** | How long the server waits for a request to complete. |

**Timeout example (illustrative):** an endpoint generates an AI image and returns it as base64. Generation takes about **80 seconds** on average, but the request timeout is **60 seconds**, so the request is dropped and the client gets a **504** (Gateway Timeout).

### 3.2 Database configuration

Everything needed to connect: **host**, **port**, **username**, **password**, **database name**. These combine into a **connection URL**, e.g. (illustrative):

```
postgres://app_user:s3cret@db.example.com:5432/shop
```

It can also include settings like a **query timeout** (how long a query may run before being cancelled).

### 3.3 External services

API keys and settings for services you integrate with:

- email providers: **Mailchimp**, **Resend**…
- payment processors: **Stripe**
- authentication providers: **Clerk**

### 3.4 Feature flags

**Feature flags** let you **turn features on or off dynamically**, without changing code.

**Example:** you've built a **new checkout flow** that uses a different API. Rather than launching it for everyone, you want **A/B testing** (showing different versions to different groups to compare them), for instance enabling it only for users in the **US** and keeping the old flow for users in **India**. A feature flag in configuration makes that possible.

### 3.5 Other types

| Type | Examples |
| --- | --- |
| **Infrastructure** | DevOps-related settings |
| **Security** | JWT secret, session secret |
| **Performance tuning** | In Go, environment variables such as the maximum number of CPUs the program may use |
| **Business rules** | Logic rules enforced in the application but **centralised** in configuration, e.g. the maximum order amount |

---

## 4. Where configuration is stored

The right place depends on **security**, **speed** and **environment**.

### 4.1 Environment variables (the most common)

**Environment variables** are named values provided by the **operating system** to a running program. Every language supports reading them (Node.js, Python, Go…).

**Locally:** you put values in a **`.env`** file, and a library such as **dotenv** loads them into the process's environment, instead of you typing `export NAME=value` for each one by hand.

```bash
# .env (illustrative, never commit real secrets)
PORT=8080
LOG_LEVEL=debug
DATABASE_URL=postgres://localhost:5432/shop_dev
```

```js
process.env.DATABASE_URL   // reading it in Node.js
```

**When deployed** (e.g. in containers on Kubernetes or a cloud platform):

1. The deployment starts.
2. At some stage it **fetches the values** from a **secrets manager**: HashiCorp Vault, AWS Parameter Store, Azure Key Vault, Google Secret Manager…
3. It **loads them into the environment**.
4. The application starts and reads them.

### 4.2 Configuration files

| Format | Notes |
| --- | --- |
| **JSON** | Doesn't support **comments**, which is a big drawback for configuration. |
| **YAML** | Increasingly popular; supports comments, so teams can explain settings to each other. |
| **TOML** | A newer format, also widely used for configuration. |

**Real codebases shown in the lesson:**

- **Authelia**, an open-source authentication server written in Go, keeps its settings in a `configuration.yml`: server, log level (`debug`), storage, notifications, identity settings, regulation, sessions…
- **Apache Answer** (from the Apache Incubator) has config files with application settings: server port, a local **SQLite** database, and **Swagger UI** settings.

Searching GitHub for `config.yaml` shows how common this pattern is in open-source projects.

### 4.3 Key–value stores

Lightweight, simple stores that work much like environment variables. Dedicated cloud-native tools include **Consul** and **etcd**.

### 4.4 Cloud secrets managers

**HashiCorp Vault**, **AWS Parameter Store**, **Azure Key Vault** and **Google Secret Manager** are dedicated services for configuration and **secrets management**.

They make the most sense for companies with real production traffic and **distributed** deployments (Kubernetes, autoscaling, sometimes several cloud providers at once). There, one **central** store that already supports all those environments, with good documentation and integrations, is far easier than scattered files.

### 4.5 Hybrid strategies

Often several sources are combined. A **config loader** runs at startup and builds the final runtime settings from multiple places, with a **priority order** you decide in advance. Illustration:

```
1. AWS Parameter Store   (highest priority)
2. config.yaml
3. environment variables (lowest priority)
→ merged into one runtime config, chosen per environment
```

---

## 5. Why configuration differs per environment

Each environment has **different priorities**:

| Environment | What it is | Top priority |
| --- | --- | --- |
| **Development** | Your machine, `localhost` | **Developer productivity** and **debugging**, to work and catch issues fast |
| **Test** | E.g. an environment created by a **GitHub Actions** run for unit and integration tests | **Automated validation** and **quality assurance** |
| **Staging** | A hosted copy that behaves **as close to production as possible** | Catching and debugging issues **before** they reach production, while **keeping cloud costs down** |
| **Production** | What real users use | **Reliability**, **security** and **performance** |

The **application code stays the same**. Only the configuration changes, and with it the app's behaviour. If values were hard-coded, you'd have to change code; with centralised configuration, you **never need to touch the code** to change behaviour.

**Example: database connection pool size** (illustrative values from the lesson):

| Environment | Max pool size | Why |
| --- | --- | --- |
| Development | 10 | Plenty for local testing; modern laptops handle it easily. |
| Staging | 2 | Used only by developers and testers. Some delay is acceptable, and it saves a lot on cloud costs. |
| Production | 50 | Must serve a large user base and handle traffic spikes. |

Staging aims to mirror production, but an **exact** copy would cost as much as production, so teams trade a little realism for savings on settings like this.

---

## 6. Security

### 6.1 Never hard-code secrets

Production database URLs and API keys for services like Clerk, your email provider or your payment processor must **never** be written into the codebase.

### 6.2 Prefer a cloud secrets manager

Whenever possible, use **HashiCorp Vault**, **AWS Parameter Store**, **Azure Key Vault** or **Google Secret Manager**. The creator's view: when it comes to security, it's fine to **over-engineer**.

These services handle essentials for you:

- **Encryption at rest:** secrets are encrypted wherever they're stored.
- **Encryption in transit:** secrets are encrypted while being sent to your infrastructure, and only decrypted in your trusted environment (CI pipeline, repository secrets, Kubernetes…).

### 6.3 Access control: least privilege

On larger teams, plan **who can access which configuration**, following the **principle of least privilege**: everyone gets **only the access they need**.

| Team | Should access |
| --- | --- |
| Frontend developers | The backend API URL, keys for frontend integrations |
| Backend engineers | Database, Redis, Elasticsearch… |
| DevOps | Cloud infrastructure credentials (e.g. for EC2 instances) |

### 6.4 Rotate secrets

**Rotate** (replace) API keys, JWT secrets and similar values **periodically**, so a leaked value doesn't stay useful for long.

### 6.5 Validate all configuration at startup

The point the creator stresses most. It's common to load variables and read them directly (`process.env.SOMETHING`) **without checking them**.

Instead, when configuration loads (usually at startup, right after deployment), **validate everything**, whatever the source (environment variables, AWS Parameter Store, a YAML file…):

- use a proper validation library: **Zod** for TypeScript, **go-playground/validator** for Go, or whatever your language or framework offers,
- decide which values are **required**, which are **optional**, and what **defaults** the code sets for optional ones,
- **fail immediately** if something required is missing or invalid.

An illustrative TypeScript sketch:

```ts
import { z } from "zod";

const ConfigSchema = z.object({
  PORT: z.coerce.number().default(8080),
  LOG_LEVEL: z.enum(["debug", "info", "warn", "error"]).default("info"),
  DATABASE_URL: z.string().url(),          // required
  STRIPE_API_KEY: z.string().min(1),       // required
});

export const config = ConfigSchema.parse(process.env); // throws at startup if invalid
```

Why it matters: a missing required variable is **hard to spot**. Production either breaks or behaves strangely, and it isn't obvious why. Failing at startup surfaces the problem immediately (see the configuration errors in [lesson 16](../16%20Error%20Handling%20and%20Fault-Tolerant%20Systems/16%20Error%20Handling%20and%20Fault-Tolerant%20Systems.md#1-types-of-errors)).

> **If you take one thing from this lesson: always validate your configuration, wherever it comes from.**

---

## Key takeaways

- **Configuration management** = systematically organising, storing, accessing and maintaining **all** of an app's settings, its "DNA".
- It covers far more than secrets: startup, connections, logging, metrics, feature flags, performance and business rules.
- Settings vary in **sensitivity**, **how often they change**, and **whether they differ per environment**.
- Without a system you get **configuration chaos**: hard-coded values, inconsistency, leaked secrets, unreproducible bugs.
- Types: **application settings**, **database**, **external services**, **feature flags**, plus infrastructure, security, performance tuning and business rules.
- Storage: **environment variables** (`.env` + dotenv locally), **files** (JSON, YAML, TOML), **key–value stores** (Consul, etcd), **cloud secrets managers** (Vault, Parameter Store, Key Vault, Secret Manager), or a **hybrid** with priorities.
- Environments have different priorities (productivity → testing → production-likeness at low cost → reliability, security and performance), so **same code, different config**.
- Security: **never hard-code secrets**, use a **secrets manager**, apply **least privilege**, **rotate** secrets, and **validate all config at startup**.

## Review questions

1. Define configuration management. Why is "it's just secrets" too narrow?
2. List six kinds of settings an e-commerce backend might have.
3. What three characteristics can differ between configuration values?
4. What is configuration chaos, and why is a misconfigured backend more dangerous than a misconfigured frontend?
5. Why would you use `debug` logging in development but `info` in production?
6. Explain the timeout example. What happens if a request takes longer than the server's timeout?
7. What are feature flags? Describe how you'd roll out a new checkout flow to US users only.
8. How do `.env` files and dotenv work? How do deployed apps get their environment variables?
9. Why is YAML often preferred over JSON for configuration files?
10. What are cloud secrets managers, and when do they make the most sense?
11. What is a hybrid configuration strategy?
12. What is each environment's main priority (development, test, staging, production)?
13. Why might the staging pool size be smaller than both development's and production's?
14. What is the principle of least privilege? Give an example of how to apply it to configuration.
15. Why rotate secrets?
16. Why should configuration be validated at startup, and what should validation check?

---

## Source

- [17. Production-grade Configuration Management](https://www.youtube.com/watch?v=GR9NtirPXyc&list=PLui3EUkuMTPgZcV0QhQrOcwMPcBCcd_Q1). Written from the video's auto-generated transcript, following its teaching order. A sponsor segment in the middle of the video is omitted.
- **Corrected names:**
  - Tools and libraries: dotenv, YAML, TOML, Consul, etcd, HashiCorp Vault, AWS Parameter Store, Azure Key Vault, Google Secret Manager, Zod, go-playground/validator.
  - Projects and services: Authelia ("AIA" in the transcript), Apache Answer ("incubator answer"), Mailchimp, Resend, Stripe, Clerk.
  - The key–value store part of the transcript is garbled; it clearly names Consul and etcd as dedicated tools.
- **Clarifications:**
  - The transcript says "development environment" where it means **staging** when discussing cost savings; the note uses staging.
  - A 504 is typically returned by a gateway or proxy in front of the app when the upstream takes too long. The exact code depends on which component times out.
  - The session timeout was given as "30 seconds, 60 seconds"; minutes are a more realistic unit, so the note uses minutes. The values remain illustrative.
- **Illustrative, not real configurations:** the connection URL, the `.env` file, the Zod snippet, the priority order, the pool sizes (10 / 2 / 50) and the 60 s / 80 s timeout example. The Authelia and Apache Answer files were shown on screen and are described only at the level the transcript gives.

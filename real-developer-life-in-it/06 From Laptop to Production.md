---
tags:
  - it-careers
  - devops
  - ci-cd
  - containers
  - security
  - deployment
  - beginner
source: "I Bet Nobody Explained Real Developer Life in IT Like This (3-Hour Course)"
created: 2026-11-11
status: evergreen
---

# 06 — From Laptop to Production

Part of [Real Developer Life in IT](README.md). Previous: [05 — How a Team Works on Code](05%20How%20a%20Team%20Works%20on%20Code.md). Next: [07 — The Cloud](07%20The%20Cloud.md).

## Summary

"It works on my machine" doesn't mean it's ready for customers. Code is **built** into a package (often a **container image**), and a **CI/CD pipeline** tests it and moves it through environments automatically. **Configuration and secrets** stay outside the code. Every developer is expected to have basic **security habits**. A **deployment** isn't finished until the app is confirmed healthy, and if it isn't, the team **rolls back**. Teams also protect **personal data**, build for **accessibility**, use **feature flags** to separate deploying from releasing, and keep APIs **backward compatible** for older callers.

## The journey to production

Before your change reaches customers:

```text
write → commit → build → test → package → deploy → verify
```

Along the way, security or quality checks may run. A small app might have a very simple pipeline, while a large enterprise app might have dozens of automated checks.

- If a test fails after your change, the pipeline can **stop the deployment** before the problem reaches customers.
- Sometimes a deployment *succeeds technically* but the app still misbehaves. That's why teams watch **logs, metrics and application health** after a release.
- If something goes wrong, the team needs to be able to **roll back** or quickly deploy a fix.

Teams automate these steps so nobody has to remember every check by hand. This automation is called **CI/CD** (continuous integration / continuous delivery). **Writing code is only one part of delivering software.**

## What "building" means

**Building** turns **source code** (what you write) into something that can actually run or be deployed.

- Some languages are **compiled** (translated into another form before running, as with Java, C# or Go).
- Others are **interpreted** (run more directly, as with Python or JavaScript) or packaged in other ways.

```text
source code + dependencies + configuration + tests
                     │  build process
                     ▼
application package (container image, compiled app, or another deployment artifact)
```

An **artifact** is the output of a build that gets deployed.

Why bother?

- Developers don't copy random source files onto a production server. A **repeatable** process produces the deployable thing.
- The build catches problems early: compilation errors, missing dependencies, wrong configuration.
- **The same source code should produce the same result every time.**
- Once built, the artifact moves through testing and deployment without anyone assembling it by hand.

## Containers

Problem: the app works on your laptop, then breaks on the test server because of a different OS version, a different library version, or a missing config file. *"But it works on my machine!"*

A **container** packages the application **together with everything it needs to run**: code, **runtime** (the software needed to run it, such as a specific Node or Python version), libraries and settings. It's one sealed box that runs the same on your laptop, the test server and the cloud, because it carries its own environment.

- **Docker** is a widely used container tool.
- A **Dockerfile** is the recipe, a small text file often at the root of a repository. It says: start from this base, copy my code in, install the dependencies, and run this command.

Illustrative Dockerfile (practice example):

```dockerfile
FROM node:22               # start from a base image
COPY . /app                # copy my code in
WORKDIR /app
RUN npm install            # install dependencies
CMD ["node", "server.js"]  # the command to run
```

| Word | Meaning | Analogy |
|---|---|---|
| **Image** | the packaged box sitting on a shelf | a recipe |
| **Container** | that image actually running | the meal |
| **Registry** | a storage shelf for images | |

Flow: the pipeline builds an **image** → pushes it to a **registry** → at deploy time, the server **pulls** the image and runs it as a container.

You won't write Dockerfiles on day one, but you'll understand "the image didn't build" or "the container keeps restarting."

## CI/CD

- **CI, Continuous Integration**: developers merge their changes into the shared codebase regularly, and automated checks catch problems early.
- **CD** means one of two things:
  - **Continuous Delivery**: the app is always kept ready to release, often with a **manual approval** before production.
  - **Continuous Deployment**: changes that pass every required check are released **automatically**.

Example: you push code → the **pipeline** picks it up → builds → runs tests → runs quality checks → deploys.

Pipelines are **triggered by events** like pushing code, opening a pull request, or merging into a particular branch. Nobody logs into a server and copies files by hand. This is one of the big differences between a personal project and a mature engineering team. The more software you have, the more automation is worth.

**A red (failed) step isn't a disaster. It's the pipeline doing its job**, catching the problem before a customer does. Teams set up **notifications** so developers know which step failed. You don't want production to depend on someone remembering 15 manual steps. You want the process itself to be repeatable.

## Configuration and secrets

Your **code** is usually the same in every environment, but the **configuration** isn't. An app might need a database URL, an API endpoint, a storage account, app settings, **feature flags** and credentials.

- Don't **hardcode** (write directly into source code) the production database URL.
- Apps read these values from configuration, often **environment variables** (named values set outside the program), with names like `DATABASE_URL`, `API_URL` or `STORAGE_ACCOUNT`.
- Values differ per environment. Development might use a local database while production uses a managed cloud database. **The code stays the same, and the configuration decides which one is used.**

**Secrets** (passwords, API keys, credentials) need special care:

- Don't commit them to Git. **Even if you delete a secret in a later commit, it still exists in the repository's history.**
- If a secret is exposed, **rotate it** (replace it with a new one and invalidate the old one) immediately. Deleting the file isn't enough.
- Environment variables are a way to *provide* configuration. They aren't automatically a *secure* place for secrets. Production apps often use a dedicated **secret manager**, a service that stores secrets and controls who can read them.

Key idea: **keep code and environment-specific configuration separate.**

## Five security habits every developer is expected to have

Nobody expects a junior developer to be a security expert, but companies assume you already have these habits.

1. **Secrets never go into Git.** Passwords, API keys, tokens and connection strings stay in history forever once committed. On public repos, automated bots scan for leaked keys and often find them quickly. Use environment variables or a secret manager, and a **`.gitignore`** file (which tells Git which files to never track). If you commit a secret by accident, **tell your team immediately and rotate/revoke it.**
2. **Never paste production data or secrets into an AI tool, public chat or ticket.** It's tempting when debugging ("just paste the whole log with the customer's email in it"). Don't. Remove sensitive details first. Leaks like this have caused real, costly incidents. Even with company-approved tools, learn their data-handling rules and use **sanitized** (cleaned) examples.
3. **Never trust input from outside.** A user can type anything into the email field, including input designed to break your database. The backend validates every input as if someone were trying to attack it. Not because most users are, but because one will. Validation isn't enough for every threat: database queries should use **parameterized statements** instead of building SQL by gluing user input into the query (which allows **SQL injection**).
4. **HTTPS, always.** HTTPS is the padlock in the browser. It means data between user and server is **encrypted**. Use it for every login form, every API and every environment, including test. Don't disable **certificate validation** just to make a connection work. That check confirms you're talking to the right server.
5. **Least privilege.** You get access to what you need and nothing more. Not having write access to the production database on day one isn't the company being difficult. It's protecting you, since a junior with full production access is one typo away from a very bad day. The same applies to applications: a service should only have the permissions it needs, and credentials shouldn't be shared casually between people or apps.

Experienced developers do all five without thinking. Start now and they'll be automatic by your first job.

## Deployment

Everything passed and the new version needs to reach the environment. That might mean deploying a container, updating a cloud service, publishing a package, running infrastructure changes or updating a server.

A mature deployment isn't "upload and hope":

- **health check** right after deploying (is the app up and responding?)
- **smoke tests** (quick tests of the most important features)
- **ongoing monitoring** before it counts as a success

Ways to reduce risk:

| Strategy | How it works |
|---|---|
| **Gradual rollout** | release to a small percentage of users first, then everyone |
| **Blue-green deployment** | keep two environments (old "blue" and new "green") and switch traffic between them, so switching back is easy |
| **Canary deployment** | introduce the new version gradually and watch how it behaves before expanding |

Deployments can fail: the app can't reach the database, a config value is missing, a change throws an unexpected error. Or the deploy succeeds but users see slower responses or errors that testing missed. So don't only ask *"did the deployment finish?"* Also ask **"is the application actually healthy after it?"** Success means the app keeps working reliably for its users.

## Rollback

A release can pass every automated test and still break production: an edge case wasn't covered, production data differs from test data, or an external service behaves differently.

A **rollback** moves the app back to a previous **known-good version**. For example, version 1.5 breaks checkout for some customers, so the team puts 1.4 back while they investigate. Customers don't wait for a fix.

Watch out: **rolling back code doesn't automatically undo database changes.** If a release changed the database structure or existing data, the team must check whether the old version still works with it.

The principle: **don't design systems assuming nothing will go wrong. Design the process so that when something does, the team can detect it, respond and recover safely.** Plan the recovery strategy *before* a risky release, not during an incident.

## Personal data (PII)

Scenario: a support engineer pastes a customer's name, email and order history into a chat tool to get debugging help. Nothing malicious happened, but the data left a system built to protect it.

**PII (Personally Identifiable Information)** is anything that can identify a specific person: a name, email or phone number. Sometimes details that aren't identifying alone *become* identifying when combined.

- Careless handling isn't only a security slip. In many places it's a **legal** issue, under laws like **GDPR** in Europe, which require companies to know where personal data lives, who can see it, and how to delete it on request.
- Daily habit, **minimize exposure**:
  - strip personal details from logs and examples before sharing them, just as you'd hide a password in a screenshot
  - when building a feature, ask whether you need to store the data at all, or whether a reference to it elsewhere would do

**Data you never collected can never leak.**

## Accessibility

**Accessibility** means making software usable by people with disabilities. It's easy to treat as optional, but it isn't. A meaningful share of users use a **screen reader** (software that reads the screen aloud), don't use a mouse, or have reduced vision. Small things matter:

- don't convey meaning through **colour alone** (for example, an error shown only in red)
- give images **alternative text** (alt text) describing what they show
- make sure every interface element can be reached and used **with only a keyboard**

You don't have to be a specialist. Before shipping a screen, check whether someone using only a keyboard could get through it.

Privacy and accessibility have the same shape: **invisible when done right, visible (often publicly and expensively) when done wrong.** That's why they're easy to skip under deadline pressure, and why teams that make them habits avoid the worst outcomes.

## Feature flags: deploying vs releasing

- **Deploying** = moving code to production.
- **Releasing** = letting users actually reach a feature.

Usually these happen together. A **feature flag** separates them on purpose. It's a setting (often just true/false) that the code checks before choosing which path to run: flag off means old behaviour, flag on means new behaviour.

```python
if flags.new_checkout_enabled:
    show_new_checkout()
else:
    show_old_checkout()
```

(Illustrative pseudocode.)

Example: a team finishes a new checkout flow and deploys it with the flag **off**. The code is live on every server, but nobody sees it. They turn it on for themselves, then a small percentage of users, then everyone, watching for problems at each step.

- If it breaks, the fix is **flipping the flag off**, which usually takes seconds, instead of a rollback and redeploy. The bad code is still in production, but nothing runs it.
- Other uses: hiding an unfinished feature from everyone except the team; letting support turn a feature off for one customer; **A/B tests** (two user groups get different code paths so results can be compared).

**Catch:** every flag adds an if/else branch to the code. Old flags nobody removes pile up into confusing code, and a forgotten flag is a common source of strange bugs. Good teams **remove flags once the decision is final**.

"Deployed but not released yet" usually means the code is in production and someone hasn't flipped the switch.

## Backward compatibility and API versioning

Scenario: a mobile app reads a customer's `name` field. The backend team changes it to `firstName` and `lastName` and deploys. Within minutes, the app crashes for anyone who hasn't updated, because it's still looking for `name`.

The new design wasn't wrong. The problem is that **someone is always running older code against your newest API**: phones that haven't updated, partners' systems, a script someone wrote last year.

**Backward compatible** = old callers keep working exactly as before, even though something changed underneath.

| Usually safe | Usually breaking |
|---|---|
| **adding** a new optional field (old code ignores fields it doesn't recognize) | **renaming** a field, **removing** one, or **changing what it means** |

When a breaking change can't be avoided, teams **version the API** instead of changing it in place:

- a version in the URL, like `/v1/customers` vs `/v2/customers`, or
- a version in a request **header** (extra information sent with a request).

Old callers keep using v1 and new callers move to v2 when ready. The old version stays for a **deprecation window**, a period announced in advance before it's switched off, so everyone has time to move.

So "just rename this field" is rarely simple. The code is easy. The hard part is every caller you can't see and don't control.

## Key terms

- **Build / artifact**: turning source code into a deployable package, and that package.
- **Container / image / Dockerfile / registry**: see the table above.
- **CI / continuous delivery / continuous deployment / pipeline**: automated build-test-deploy.
- **Environment variable / secret / secret manager / rotate**: configuration and credential handling.
- **Least privilege**: only the access you need.
- **Health check / smoke test / canary / blue-green**: safer deployment tools.
- **Rollback**: return to a previous known-good version.
- **PII / GDPR**: personal data and a law that regulates it.
- **Feature flag**: a switch that turns a code path on or off without redeploying.
- **Backward compatibility / API versioning / deprecation**: keeping old callers working.

## Review questions

1. List the steps between committing code and the app being verified in production.
2. What does "building" an application mean, and why must it be repeatable?
3. What problem do containers solve? What's the difference between an image and a container?
4. Explain CI, continuous delivery and continuous deployment. How do the two CDs differ?
5. Why is a red pipeline step a good thing?
6. Why shouldn't you hardcode a production database URL? Where should it come from?
7. You committed an API key and deleted it in the next commit. Are you safe? What should you do?
8. Name the five security habits.
9. What is a parameterized statement protecting against?
10. Why isn't "the deployment finished" enough? Explain blue-green and canary deployments.
11. Why doesn't a rollback always solve a problem caused by a database change?
12. What is PII? Give two habits for minimizing exposure.
13. Name three quick accessibility checks.
14. What's the difference between deploying and releasing? How does a feature flag help?
15. Which API changes are safe and which are breaking? How does versioning help?

## Source

- *I Bet Nobody Explained Real Developer Life in IT Like This*, Module 6, about 46:58–1:10:52. Written from the transcript you provided. The Dockerfile, feature-flag pseudocode, and compiled/interpreted language examples were added to these notes for illustration.

## Related notes

- [DevOps for Backend Engineers](../backend-from-first-principles/30%20DevOps%20for%20Backend%20Engineers/30%20DevOps%20for%20Backend%20Engineers.md)
- [Configuration Management](../backend-from-first-principles/17%20Configuration%20Management/17%20Configuration%20Management.md)
- [Backend Security](../backend-from-first-principles/20%20Backend%20Security/20%20Backend%20Security.md)
- [The Twelve-Factor App](../backend-from-first-principles/27%20The%20Twelve-Factor%20App/27%20The%20Twelve-Factor%20App.md)
- [REST API Design](../backend-from-first-principles/11%20REST%20API%20Design/11%20REST%20API%20Design.md)

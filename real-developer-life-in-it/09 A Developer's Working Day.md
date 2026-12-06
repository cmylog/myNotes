---
tags:
  - it-careers
  - agile
  - incidents
  - monitoring
  - communication
  - beginner
source: "I Bet Nobody Explained Real Developer Life in IT Like This (3-Hour Course)"
created: 2026-11-11
status: evergreen
---

# 09 — A Developer's Working Day

Part of [Real Developer Life in IT](README.md). Previous: [08 — AI Tools in Development](08%20AI%20Tools%20in%20Development.md). Next: [10 — People, Career and Growth](10%20People%2C%20Career%20and%20Growth.md).

## Summary

A developer's day is a mix of **coding, reading code, meetings and questions**, not eight hours of typing. Teams use **Scrum/Agile meetings** (standup, planning, retro), and distributed teams rely on **async** writing with full context. Much of the work is **maintenance** and paying down **technical debt**. On bad days, **production breaks**: you find the impact first and communicate before fixing. **On-call** for juniors mostly means acknowledging, assessing and escalating. **Blameless postmortems** turn failures into concrete changes, and **monitoring** catches trouble before customers do. As a newcomer, you'll learn an order to follow before asking for help, five things to do in your first weeks, and how to write so the point comes first.

> The video says this module's topics are mixed together and some come up twice (team meetings, production problems). These notes follow the same order. The second time a topic appears, it goes deeper.

## A normal day

A day doesn't start with eight hours of coding. It might look like:

1. **Standup meeting**: what you did yesterday, what you're doing today, whether anything **blocks** you (stops you from progressing). It's short, and it's the moment to raise a blocker before it delays you further.
2. **A few hours on your ticket**: reading existing code, searching the repository, checking a database query, running the app, reading logs, and asking another developer a question.
3. A "small" task turning out bigger: it depends on another service, the existing behaviour isn't documented, or you need to understand an older part of the app first.
4. **A meeting** about a new requirement.
5. **Code review feedback**: you make changes, rerun tests, update the pull request.
6. **Communication**: explaining your approach, discussing alternatives, clarifying a requirement with whoever asked for it.
7. **An afternoon investigating a different problem** because something broke elsewhere.

Some days are mostly coding, some have almost none. With experience you get better at handling interruptions, choosing what needs attention first, and knowing when to ask for help instead of being stuck for hours. **The job is coding, debugging, communication, investigation, meetings, reviews and problem solving combined.**

## Standup and team vocabulary

A **daily standup** is a short meeting where everyone shares what they're working on and whether they're blocked:

> "Yesterday I finished the customer API changes. Today I'm working on the validation ticket. I'm blocked because I don't have access to the test database."

Everyone gets **visibility** into what the team is doing.

Other terms:

| Term | Meaning |
|---|---|
| **Sprint** | a fixed period (often 1–2 weeks) in which the team works on a planned set of work |
| **Backlog** | the list of work that may need to be done |
| **Planning** | deciding what work to take on next |
| **Retrospective (retro)** | discussing what went well, what didn't, and what to improve |

**Retros** are worth understanding because they're one of the few meetings about improving *how* the team works, not *what* it ships. Pattern: what went well → what didn't → what we'll **actually try differently next sprint**. The value is in that last step: leaving with one or two concrete changes, not a list of complaints repeated every retro. As a junior you don't run these meetings, but you should **contribute**. A small process annoyance you noticed is exactly what retros are for.

Companies follow **Scrum**, **Kanban** (a continuous flow of work on a board, without fixed sprints) or their own mix. Don't obsess over the terms. **Software development is a team activity, and your code is only one part of the process.**

## Working across time zones

More and more teams are spread across countries. A teammate may be finishing their day as yours starts. This changes communication:

- **Async** (not expecting an immediate reply) becomes the default.
- A one-line question like *"does this work?"* to someone 8 hours ahead may get an answer tomorrow, and the follow-up question takes *another* day.

**Fix: give enough context the first time.** Say what you're trying to do, what you've tried, and exactly what you need, so one reply can unblock you.

- ❌ "I'm getting an error, can you help?"
- ✅ Say which application, what you were trying to do, the exact error, what you've already checked, plus a relevant log or screenshot. Your teammate can investigate while you're offline.

Some distributed teams run **async standups**: everyone posts yesterday / today / blockers in a channel. That's not a lesser standup. It's a sensible adaptation.

You also need to **make progress independently**. If you're blocked, document what you found, switch to another ticket, or investigate another part of the problem while you wait.

A fast reply doesn't make you look more dedicated, and a reasonably slower one doesn't make you look less committed. What matters is whether **your communication gives people what they need without you both being online at once.**

## Maintenance and technical debt

Many developers don't spend their time on exciting new features. **A lot of software work is maintenance:**

- fixing a bug that appeared after a release
- updating an old dependency or upgrading a framework version
- improving a slow database query
- adjusting a configuration value
- investigating a customer complaint
- adding logging, removing unused code
- changing a feature that's existed for five years

Sometimes the fix is tiny, such as a single configuration change, but finding it takes hours. **Understanding *why* something broke is often harder than fixing it.**

Companies have applications that have run for years, make money and that customers depend on. An online banking app might be old, but customers use it every day to check balances, transfer money and pay bills. The team can't stop everything and rebuild whenever a better technology appears. It must improve the app **carefully, without breaking what people rely on.**

### Technical debt

**Technical debt** is the future cost of shortcuts. It's not necessarily bad code. Usually it's a shortcut that made sense at the time: a quick fix to hit a deadline, or a design that worked until the app outgrew it.

Like financial debt, it isn't automatically a disaster, but it **accumulates interest**: the longer it's ignored, the slower and riskier future changes become. Part of maintenance is **paying some down on purpose**.

Example: code that works but is hard to understand and has no tests. Every change takes extra time to understand and to make sure nothing else breaks. Adding tests and simplifying it delivers no new feature, but makes every future change safer and faster.

So don't be surprised if your first ticket is "fix this existing issue" rather than "build an amazing new app". That's normal.

## When production breaks

Customers can't log in, an API returns errors, orders get stuck, or a recent deployment introduced a problem.

**First priority: understand the impact, not write new code.**

- What's actually broken?
- How many users are affected?
- When did it start?
- What changed recently?
- What do the logs show?

Then the team might **roll back** the deployment, **disable a feature** (for example with a feature flag), **fix a bad configuration value**, or ship a **hotfix** (a small, urgent fix) to stop the damage.

After it's under control comes a **root cause analysis** / **post-incident review**: why did it happen, and how do we prevent it? A useful one asks a *chain* of questions:

- The deployment caused it. Sure, but **why did that change get through review and testing?**
- **What would need to be true for it to be caught next time?**

The output is a short list of **concrete follow-up actions** that someone owns and completes, such as better test coverage here, or an alert that should have fired sooner there.

Vocabulary: **incident, hotfix, rollback, root cause, post-incident review.** These describe how teams respond when real systems fail, and production problems are a normal part of working with software.

## On-call

**On-call** means that for a set period (often a week) one person on the team gets **alerted** if something breaks outside working hours: a server problem at 2 a.m., a spike of errors on a weekend. Systems don't stop when the office closes.

Example: an online shop stops processing payments late at night. The on-call engineer gets an alert, checks the **monitoring dashboard**, reads the error logs, and works out whether all customers or only some are affected. The priority is to **understand the impact and restore service safely**, not rush a random fix.

For a junior:

- You're rarely on-call from day one. Teams ease you in, often by **shadowing** an experienced teammate first.
- You're **not** expected to fix everything alone at 2 a.m. Your job is to **acknowledge** the alert, **assess** how serious it is, and **escalate** (bring in someone with more context) if it's beyond what you can safely handle. **Knowing when to wake someone up is a real on-call skill, not a failure.**
- Teams prepare in advance: they document common issues, define who to contact, and write **runbooks** (step-by-step guides for the first checks to do). Good monitoring and clear instructions help most when the responder didn't build the failing part.

Not every company or role has on-call. It depends on how critical the system is. If yours does, it's a **rotation**, usually introduced gradually, and asking for help during an alert is exactly what it's for.

## Knowing when (and how) to ask for help

As a beginner it's easy to think *"I should figure this out myself"* and spend 3 hours trying random things. That's usually worse than 10 minutes asking a good question.

**Order to follow before asking:**

1. **Read the whole error message**, not just the first line.
2. **Check the project's documentation or README.** Many "bugs" are setup steps you skipped.
3. **Search the exact error text in quotes.** Someone has almost certainly hit it before.
4. **Ask an AI assistant to explain the error**, and treat the answer as **a lead, not a verdict**.
5. **Still stuck after 15–20 minutes? Ask a person.**

The 15–20 minutes isn't a strict timer. Some problems need longer investigation. Others should be escalated sooner, especially if they affect production or block the team. The goal is a **genuine effort first**, and the sequence gives you a list of what you already tried.

**How to ask:**

- ❌ "It's not working, can you help?"
- ✅ "I'm working on the customer API. The request reaches the service, but the database call is timing out. I checked the logs and the timeout starts right after the query runs. I haven't changed the database configuration. Do you know whether this environment has had this issue before?"

The good version says what you're doing, what you expected, what happened and what you checked, so your teammate has somewhere to start instead of a mystery with no clues.

**After you get help:** make sure you understand the fix. Write down what caused it, why the solution worked, and how you'd recognize it next time, or you'll get stuck on the same thing in a few weeks.

Experienced developers don't expect beginners to know everything. They **do** expect you to investigate before asking.

## Your first weeks at a new company

You'll hear a hundred unfamiliar terms and understand maybe half of most conversations. That's normal. Instead of trying to understand everything, do these five things:

1. **Get the app running on your machine.** It doesn't need to be perfect, just running. Clone the repo and follow the README. When setup steps are out of date (they usually are), **write down every step that didn't work.** Fixing the README is often a great first pull request.
2. **Find the five places where everything happens:** where the **tickets** live, where the **code** lives, where the **pipeline** runs, where the app is **deployed**, and where the **logs** are. Know those five and you can follow almost any team conversation.
3. **Watch one change go all the way through.** Follow any teammate's pull request through review comments, merge, pipeline and deployment. You'll learn more about the real workflow from one PR than from any onboarding document.
4. **Take a small ticket early**, such as a typo fix, a log message or a tiny bug. The point isn't the ticket. It's going through the whole workflow once while the stakes are low.
5. **Keep a personal glossary.** Write down every internal system name, every acronym, every *"oh, that's the service that handles payments"* moment. In a month it becomes your map of the system.

Confidence doesn't come from knowing everything. It comes from **gradually needing less context to understand what's going on.**

## Incidents in more depth: severity and postmortems

A customer is staring at an error page and your team just found out. **What happens in the next 10 minutes matters more than the next 10 hours.**

### Severity levels

Teams grade problems by **severity**, often written **SEV**:

| Level | Meaning |
|---|---|
| **SEV 1** | the worst: a full outage or data loss affecting many customers |
| **SEV 3 / SEV 4** | a minor issue affecting a few people, with an easy **workaround** |

Severity decides how loudly to raise the alarm, whether to wake people up overnight, and whether leadership must know immediately. **Getting it roughly right quickly matters more than getting it exactly right.** A SEV 1 called in as a SEV 3 can be ignored while customers suffer. The reverse just means someone double-checks and downgrades it.

### Communicate before you fix

A new developer's instinct is to start trying fixes. A better first move is almost always to **communicate**:

- say what you know
- say what you don't know yet
- say what you're checking next

Do this, often, in a dedicated channel everyone affected can watch. It isn't bureaucracy. Several people quietly trying different fixes alone is slower and more dangerous than one person saying clearly *"I'm about to restart this service"* before doing it.

### Blameless postmortems

After the fire is out, teams write a **postmortem**: what happened, why, and what will change so it's less likely to happen again.

Good ones are **blameless**. They describe the sequence of events and the **gaps in the system** that allowed it, not which person to blame. This isn't about being nice. If admitting *"I pushed the change that caused this"* leads to blame, people start **hiding problems** instead of reporting them early, which makes the next incident worse.

A good postmortem separates two questions:

1. **What happened**: plain, specific detail, with the sequence of events, timestamps and exact symptoms.
2. **What will change**: a test that should have caught it, a check missing from the deploy pipeline, an alert that should have fired sooner.

The second part is where the value is. A postmortem with no concrete follow-up tends to repeat itself.

As a newer team member you'll **read** more postmortems than you write. Read them anyway. They're one of the fastest ways to learn how a system behaves under stress rather than on a good day.

## Writing things people will actually read

Three weeks after you finish a feature, someone asks a question your commit message could have answered, if you'd written a useful one. Most documentation problems aren't about writing too little. They're about **writing in a way nobody comes back to.** A giant README nobody updates helps nobody. A short, specific note where people will actually look helps a lot.

**README:** at minimum it should quickly answer:

1. What is this?
2. How do I run it?
3. Where do I go if something's broken?

If a new teammate still has to ask you those three after reading it, the README isn't doing its job, no matter how long it is.

**ADR (Architecture Decision Record):** for bigger decisions, a short document covering what problem you were solving, which options you considered, and why you chose the one you did. Its value is for the person six months from now (maybe you) wondering *why on earth* it was done this way.

**Async messages: conclusion first, reasoning after.**

- ✅ "Going with option B. Here's why…" can be read in two seconds.
- ❌ Several paragraphs of background before the point often get skimmed, misread, or answered wrongly by someone who stopped halfway.

If someone needs to act, make the action obvious without reading everything.

**Status updates during ongoing work:** *"Still looking into it"* said once and then silence reads very differently from the same words repeated regularly **with what's been ruled out so far.** The second costs you almost nothing and shows progress is happening.

One question before you hit send or save:

> **If someone read only the first sentence, would they know what to do next?**

If not, move that sentence to the top.

## Sprint planning and retros in more depth

Besides standups, a team running sprints has two other recurring meetings that shape the work.

### Sprint planning (start of the sprint)

A **sprint** is a fixed block of time, often one or two weeks, that the team commits to. In planning the team looks at the **backlog** and decides what fits. For each ticket someone explains what it involves and the team estimates the effort, often in **story points** rather than hours.

You'll see a ticket argued over for 10 minutes. Usually that's not because the task is hard, but because nobody's sure what **"done"** means for it yet. Specific tickets make planning easier:

- ❌ "Fix the login page" invites confusion.
- ✅ "Fix the login page so it shows an error message when the password is wrong" doesn't.

### Retro (end of the sprint)

It's not about reviewing the product. It's about reviewing **how the team worked**. Common questions:

1. What went well?
2. What didn't?
3. What should we change going forward?

Retro material: a **flaky test** (one that randomly passes or fails) that wasted a day, a ticket much bigger than estimated, a deployment that went smoothly for once.

What makes retros useful is **psychological safety**: feeling able to say *"I underestimated this"* or *"that process didn't work"* without it being held against you. A retro where nobody is honest just produces the same problems next sprint.

If planning feels like arguing over tickets and retro feels like structured complaining, that's normal. Both are how the team gets a bit better at predicting and working together, one sprint at a time.

## Monitoring

A service has been quietly failing for 20 minutes before anyone notices. It didn't crash: **one in every 20 requests** returned an error and nobody was watching that number. It looked up, but wasn't fully working.

**Shipping code and watching it work are two different skills.** A team that's good at the first but blind to the second hears about problems from angry users instead of its own tools.

**Monitoring** means collecting numbers about a running system over time. The most common:

| Metric | Question it answers |
|---|---|
| **Error rate** | how often do requests fail? |
| **Latency** | how long do requests take to come back? |
| **Traffic** | how many requests are coming in? |

- A **dashboard** turns these numbers into graphs you can glance at, instead of reading log lines one by one.
- An **alert** is a rule that watches a graph and notifies someone when it crosses an important line (for example, error rate above a certain percentage, or latency above a certain number of seconds).

**Good alerts are specific enough to act on.** A vague alert that fires constantly for things nobody needs to act on trains people to ignore it, so the one time it matters, it gets ignored too.

**Monitoring vs incident response:** incident response happens *after* something is clearly broken and everyone knows. Monitoring catches problems quietly, often before users notice and sometimes before they become incidents at all.

As a junior you won't build this, but you'll be expected to **glance at a dashboard before and after you deploy** and to know that **a quiet dashboard is a good sign, not a boring one.**

## Key terms

- **Standup, sprint, backlog, planning, retro, Scrum, Kanban**: team process vocabulary.
- **Blocker**: something stopping your progress.
- **Async**: communication without expecting an immediate reply.
- **Technical debt**: the growing cost of past shortcuts.
- **Incident, hotfix, rollback, root cause, post-incident review/postmortem**: responding to failures.
- **On-call, escalate, runbook, shadowing**: out-of-hours support.
- **SEV levels**: how serious an incident is.
- **Blameless**: focused on system gaps, not personal fault.
- **README, ADR**: project and decision documentation.
- **Psychological safety**: feeling safe to admit mistakes and disagree.
- **Monitoring, error rate, latency, traffic, dashboard, alert**: watching running systems.

## Review questions

1. Describe a realistic developer day. Why isn't it eight hours of coding?
2. What three things do you share in standup? Give an example including a blocker.
3. What makes a retro useful rather than just a complaint session?
4. Rewrite "I'm getting an error, can you help?" as a good async message.
5. What is technical debt, and why is it compared to financial debt?
6. When production breaks, what five questions come before writing any code?
7. What does a useful root cause analysis produce?
8. What is a junior's actual job when on-call? Why is escalating not a failure?
9. List the five steps to try before asking a person for help.
10. What are the five things to do in your first weeks at a new company?
11. What's the difference between SEV 1 and SEV 4? Why is it worse to under-rate severity than over-rate it?
12. Why should postmortems be blameless? What two questions should they answer?
13. What three questions must a README answer?
14. What is an ADR, and who is it really for?
15. Name the three most common monitoring metrics. What makes a good alert?

## Source

- *I Bet Nobody Explained Real Developer Life in IT Like This*, Module 9, about 1:41:13–2:09:40. Written from the transcript you provided.

## Related notes

- [Logging, Monitoring and Observability](../backend-from-first-principles/18%20Logging%2C%20Monitoring%20and%20Observability/18%20Logging%2C%20Monitoring%20and%20Observability.md)
- [Error Handling and Fault-Tolerant Systems](../backend-from-first-principles/16%20Error%20Handling%20and%20Fault-Tolerant%20Systems/16%20Error%20Handling%20and%20Fault-Tolerant%20Systems.md)
- Note-taking Guide

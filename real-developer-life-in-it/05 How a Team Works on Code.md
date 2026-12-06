---
tags:
  - it-careers
  - developer-workflow
  - git
  - agile
  - code-review
  - beginner
source: "I Bet Nobody Explained Real Developer Life in IT Like This (3-Hour Course)"
created: 2026-11-11
status: evergreen
---

# 05 — How a Team Works on Code

Part of [Real Developer Life in IT](README.md). Previous: [04 — Programming Basics](04%20Programming%20Basics.md). Next: [06 — From Laptop to Production](06%20From%20Laptop%20to%20Production.md).

## Summary

This is where the real job starts. On a team you rarely decide on your own what to build. Work arrives as a **ticket** in an **existing codebase**. Someone asks for an **estimate**. You make the change on a **Git branch**, and the code moves through several **environments** on its way to customers. When you're done, you open a **pull request**, a teammate **reviews** it, and it gets **merged**.

The flow for one ticket:

```text
ticket → understand the code → estimate → branch → commit → push
       → pull request → code review → merge → environments → production
```

## Working in code you didn't write

New developers are often surprised that they're almost never starting from an empty folder. You join, **clone** (download a copy of) the **repository** (the project's stored code and its history), and find hundreds of files: APIs, database queries, configuration, tests, logging, authentication, deployment scripts, and code written by people who left years ago.

Then you get a ticket like *"Add a new field to the customer API."* It sounds simple, but first you need to find out:

- where that API is implemented
- where its data comes from and which database table holds the field
- whether another service uses the same data model
- whether tests already exist
- whether adding the field could break something else
- how the app is configured and how changes move from development to production

**Often the hardest part isn't making the change. It's finding everything the change might affect.**

So a big part of the job is **understanding existing code**: following the flow of data, spotting the important files, and seeing how parts connect. Your first skill on a real project isn't typing faster. It's getting comfortable moving around code you didn't write.

## Tickets

In many companies, work starts as a **ticket** (a work item) in a tool such as **Jira, Azure DevOps, Linear or GitHub Issues**. The tools differ but the idea is the same: someone records a piece of work that needs doing.

Example ticket:

> **Add email validation to customer registration**
> *Description:* users should not be able to register with an invalid email address.
> *Acceptance criteria:*
> - the email format is validated
> - an error message appears when it's wrong
> - unit tests are added
> - existing valid registrations keep working

- **Acceptance criteria**: the conditions that must be true for the work to count as done.
- **Unit tests**: small automated tests that check one piece of code on its own.

A ticket describes **the problem and the expected outcome**, not every line of code. Your job is to understand the requirement and decide how to build it. If details are unclear, ask questions, discuss **edge cases** (unusual inputs or situations), and clarify what should happen when something goes wrong.

Ticket types:

| Type | Meaning |
|---|---|
| **Bug** | something isn't working correctly |
| **Task** | a piece of implementation work |
| **Story** (user story) | a larger piece of functionality described from the user's point of view |
| **Epic** | a large body of work made of many smaller tickets |

Once you see a ticket as the **starting point of an engineering problem**, not just an order from your manager, you'll also think about how the change fits the existing app and what risks it brings.

## Estimates and story points

Once you understand the problem, someone asks: *"How long will this take?"*

Many teams don't answer in hours. They use **story points**, a rough, *relative* measure of effort and complexity.

- A small, well-understood change: **1 or 2**.
- Something touching several parts of the system or with many unknowns: **5 or 8**.

The scale differs between teams. **The number matters less than the conversation that produces it.**

What beginners aren't told: **your estimates will sometimes be wrong**, especially in your first year. That's expected. A "two-day" ticket can become a week when you find an edge case nobody mentioned or a part of the system that behaves differently from its documentation.

What matters is **noticing early and saying so.** If you're one day into a two-day ticket and can already see it'll take four, raise it then (in **standup** and on the ticket), not on the last day. For example:

> "This is turning out bigger than expected because of X. I think it's closer to four days now."

An estimate is **your best guess with the information you had**, not a promise carved in stone. Updating it honestly is part of the job, not a failure.

## Git

**Git** is a **version control system**. It tracks every change to the code and lets many people work on the same codebase safely. The everyday workflow:

1. **Pull** the latest code.
2. Create a **branch**, a separate line of work isolated from the main code.
3. Make your changes.
4. **Commit** them (save a snapshot with a message describing the change).
5. **Push** the branch to the shared repository.
6. Open a **pull request (PR)** asking for your branch to be merged.
7. A teammate **reviews** it.
8. Once it's approved, it gets **merged** into the main codebase.

Practice example of the commands:

```bash
git pull
git checkout -b add-email-validation
# ...edit files...
git add .
git commit -m "Add email format validation to registration"
git push -u origin add-email-validation
```

Git isn't just storage for code. It's **how teams work on the same code safely**:

- Two developers (one adding payments, one fixing login) work on separate branches without overwriting each other's work.
- The PR gives the team a chance to review changes before they reach the main code.
- When two changes edit the same part of a file, you get a **merge conflict**. You have to understand both changes and decide how to combine them.
- Git keeps **history**, so you can see what happened and go back to earlier versions.

Terms you'll meet: **commit, branch, merge, pull request, rebase, conflict, checkout, clone.** You don't need to master Git before your first job, but you must understand why it exists and how it fits the workflow.

## Environments

Your code doesn't go straight from your laptop to real users. It passes through several **environments** (separate copies of the system used for different purposes):

| Environment | Purpose |
|---|---|
| **Development (dev)** | developers build and try out their changes |
| **Integration (int)** | everyone's changes are combined for the first time to check they don't conflict (not every team has this) |
| **Test / QA** | the application is checked before release |
| **Staging** | set up to look and behave almost exactly like production for one final check |
| **Production (prod)** | the real system customers use |

```text
your machine → dev → (int) → test/QA → staging → production
```

Not every company uses all of these, and some combine them, but the goal is the same: **catch problems early in a safer place before they reach a real customer.**

This is why you don't:

- test a **database migration** (a change to the database structure) on the production database
- let unfinished features appear in front of customers
- casually change production configuration while trying to fix something

**Your laptop is not production.** (Module 6 covers how CI/CD moves code between environments.)

## Writing a good pull request

After you finish the ticket, a teammate who wasn't inside your head has to work out what you changed and why, usually in the middle of their own busy day.

- **Weak PR:** "Fixed the bug" plus a link to the ticket.
- **Good PR:** says **what changed**, **why** you chose that approach, and **how to test it** (a specific input, screen and expected result).

Think of it like handing work to a coworker before you go on holiday: what you touched, what you didn't touch, and what to double-check.

The same applies to **commit messages**:

- ❌ `Fixed stuff` tells a future developer nothing.
- ✅ `Fix null pointer when discount is applied to an empty cart` says exactly what problem existed and when it happened.

And to **code comments**: don't repeat what the next line obviously does. Explain what the code *can't* show, such as **why** an edge case needs a special check or **why** you didn't use the simpler approach.

Good documentation helps whoever investigates a problem later understand the original decision without hunting down the author. **The aim isn't to write more. It's to write exactly enough that the next person (maybe you in six months) doesn't have to guess.**

## Code review

**Code review**: a teammate reads your change before it joins the main codebase.

- Sometimes it's approved straight away.
- Often you get comments: a question, a case you missed, or a simpler approach.
- You make the changes and **push to the same branch**. The PR updates automatically.
- Once approved, your branch is merged.

Review comments can feel personal at first. **They're about the code, not you.** Senior developers get them too, and they teach you how your team likes things done.

## Key terms

- **Repository (repo)**: where a project's code and its history are stored.
- **Clone**: download a full copy of a repository.
- **Ticket / acceptance criteria / edge case**: see above.
- **Story points**: a relative estimate of effort and complexity.
- **Branch, commit, push, merge, merge conflict**: Git basics.
- **Pull request (PR)**: a request to merge your branch, where review happens.
- **Environment**: a separate copy of the system (dev, test, staging, prod).

## Review questions

1. Before adding a field to the customer API, what should you find out?
2. What are acceptance criteria? Why doesn't a ticket list every line of code?
3. What's the difference between a bug, task, story and epic?
4. What are story points? What should you do when you realize your estimate was too low?
5. List the Git workflow steps from pulling code to merging.
6. What is a merge conflict, and why does it happen?
7. Name the environments code usually passes through and what each is for.
8. Rewrite "fixed stuff" as a useful commit message for a bug of your choice.
9. What makes a pull request description good?
10. How should you react to code review comments?

## Source

- *I Bet Nobody Explained Real Developer Life in IT Like This*, Module 5, about 35:10–46:58. Written from the transcript you provided. The Git commands are a practice example added to these notes.

## Related notes

- Thinking Before Coding
- [Testing for Backend Engineers](../backend-from-first-principles/26%20Testing%20for%20Backend%20Engineers/26%20Testing%20for%20Backend%20Engineers.md)

---
tags:
  - it-careers
  - ai
  - code-review
  - beginner
source: "I Bet Nobody Explained Real Developer Life in IT Like This (3-Hour Course)"
created: 2026-11-11
status: evergreen
---

# 08 — AI Tools in Development

Part of [Real Developer Life in IT](README.md). Previous: [07 — The Cloud](07%20The%20Cloud.md). Next: [09 — A Developer's Working Day](09%20A%20Developer%27s%20Working%20Day.md).

## Summary

AI tools can now write code. Does the rest of this course still matter? **Yes.** **AI agents** can read your codebase, edit many files and run tests mostly on their own, but they only know what's in their **context**. So a change can pass every test and still be wrong. Your job shifts from *typing* code to **scoping, directing and reviewing** it, and **you're still responsible for the result.** Strong fundamentals make AI tools *more* useful. AI is also changing other IT roles and pushing companies to invest more in **planning**.

## What today's tools can do

AI in coding used to mean **autocomplete**: finishing a line or suggesting a small function. Now developers work in **AI-native IDEs** (an **IDE**, Integrated Development Environment, is the program you write code in) and agent tools such as **Cursor, Claude Code and Copilot's agent mode.**

You can hand them a task and they will:

- read across your codebase
- edit multiple files
- run your tests, see what failed, and try again, mostly on their own

Work that once meant jumping between files, tracing dependencies, editing and running tests by hand can now happen in one AI workflow. That's a real jump in capability.

### What hasn't changed

These tools only know what's in their **context** (the information they've been given or can see). They don't know:

- *why* a strange workaround exists in your billing code
- what a stakeholder *really* meant by a vague ticket
- which "obvious" refactor (restructuring code without changing its behaviour) will quietly break an unwritten rule

Even when the code looks clean and tests pass, the tests might not cover a business rule, or the agent might have misunderstood the feature.

On a five-year-old app with thousands of files and undocumented assumptions, an agent can produce something that **runs**. That doesn't mean it's **correct**. You still need to understand the problem, give the tool the right context, and review the result before it ships.

The right mindset isn't *"the AI will handle this."* It's: **"The AI can do much more of the work, so my job has shifted from typing code to reviewing and directing it, and I'm still responsible for the result."**

## AI on a normal ticket

Ticket: *add validation to the customer registration API.*

In an AI-native IDE you might describe the task to the agent. It can find the registration **endpoint**, draft the validation, write tests, run them and fix failures, sometimes before you've read a line of the existing file.

But humans still had to:

- **write the ticket clearly**
- **decide what "valid" means for this business**: is an empty phone number allowed? Are existing users **grandfathered in** (allowed to keep the old rules)?

**The agent can carry out a well-scoped task fast. It can't decide what the right scope is.** A developer who understands the business can spot missing requirements, ask the right questions, and give the agent enough context to avoid bad assumptions.

After the agent finishes, the developer still:

1. opens the **diff** (the line-by-line view of what changed)
2. reads what changed across all the files
3. checks it against the ticket
4. sends it through normal code review

The agent might fix the immediate problem while causing another, such as breaking an existing **API contract** or changing how another part of the app behaves.

The workflow has **shifted**: less time typing the implementation, more time **scoping clearly up front** and **reviewing carefully afterwards**. Experienced developers know when to let the agent run and when a task is sensitive enough to slow down and do it themselves.

## Why "the tests pass" isn't enough

An agent can change 10 files, every test can pass, and the change can still be wrong. It might:

- break a business rule nobody wrote down
- "clean up" logic that looked redundant but was handling a rare, important case
- introduce a security gap while technically solving the ticket as written

The tricky part: a small wrong suggestion is easy to spot. A **large, multi-file change that's mostly right and subtly wrong** is much harder, because it *looks* thorough. It ran, the tests passed, and it reads like careful work.

When reviewing AI-generated code, ask:

- **What** did the code actually change?
- **Why** were those changes necessary?
- Does anything else **depend on the old behaviour**?
- What did this change **assume** that might not be true?

You still read the change, run it yourself, and check it against the real business requirement. **Approving an AI change you don't understand doesn't save time.** It moves the hard part to whenever it breaks, and then you're debugging code you never understood.

## Fundamentals make AI more useful

> **The better your fundamentals are, the more useful an AI-native IDE becomes.**

An agent hands you a six-file change using a pattern you've never seen:

- **Without fundamentals** (programming, APIs, databases, Git) you accept it and hope.
- **With fundamentals** you read the diff, spot the bad assumption, ask the agent to fix just that part, and judge whether the whole approach fits your app.

Examples:

- **Debugging:** if you understand how the pieces fit, you can trace a problem and give the agent useful feedback instead of blindly saying "try again".
- **Git:** if you understand branches, commits and diffs, you can see exactly what the agent changed, compare it with the original, and **undo** it if needed.
- **Databases and APIs:** you can tell whether a changed query or API response might hurt performance, break another service or affect existing users.

You don't need every language or framework, but you need a solid foundation to tell **a good solution from one that only looks good.** Same tool, completely different outcome. The difference is you.

## Worked example: reviewing an AI-written change

Same ticket: **add email validation to customer registration.** The agent finishes in two minutes and the tests pass. Beginners see green lines and green tests and want to ship it. Read it like a reviewer instead.

The video shows the diff on screen. It isn't in the transcript, so below is an **illustrative reconstruction** of the kind of change described:

```python
import re

def is_valid_email(email):
    # letters, numbers, dots, underscores, hyphens, then @, domain, dot, 2+ letters
    return re.match(r"^[A-Za-z0-9._-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$", email)

def save_customer(customer):          # shared: used by register AND profile update
    if not is_valid_email(customer.email):
        raise ValueError("Invalid email")
    ...
```

**What's good:** a reusable `is_valid_email` function. Good.

**Problem 1, a wrong assumption in the pattern.** Before the `@`, it only allows letters, numbers, dots, underscores and hyphens. Real addresses often contain a **plus sign**, like `name+newsletter@gmail.com`. They're completely valid, and this pattern rejects them.

Why did the tests pass? **The agent also wrote the tests**, and it only tested addresses it already believed were valid. *The tests agreed with the code because the same assumption wrote both.*

**Problem 2, the change is in the wrong place.** The ticket's acceptance criteria say *existing valid registrations must continue working*. The agent put the check in the **shared `save_customer` function**, not the registration function. `save_customer` also runs when an existing customer updates their profile. So a long-time customer with a `+` in their email would suddenly be blocked from updating their profile.

Neither problem shows up as a red test. **Both would show up as a support ticket next week.**

**A good review comment** (specific, not just "this is wrong"):

> "This pattern rejects plus addresses, which are valid. Also, the validation runs in `save_customer`, so it affects profile updates. Can we move it to the registration path and add a test for a plus address?"

Hand that back to the agent and it fixes it in 30 seconds. **That's the skill.** You're not competing with the tool on typing. You're checking its work against the **ticket**, the **business**, and **what real users actually do.**

## AI across other IT roles

The same kind of AI agent is appearing across IT:

- **support engineer:** summarizing a messy incident timeline
- **data team:** drafting and explaining **SQL** (the language for querying relational databases)
- **tester:** generating a first set of test scenarios
- **manager:** pulling together a project update before a meeting

The pattern repeats. A data engineer still checks that the **joins** (how tables are combined) are correct and the results make sense. A tester still decides whether the important edge cases are covered. **Work gets faster, but knowing what good work looks like still matters.**

Think of AI as **a layer under almost every role**, doing more first drafts so people spend more time deciding, reviewing and judging. Being good at your job now includes using these tools well, recognizing their mistakes, and taking responsibility for the outcome. Tools will change. The lasting skill is knowing **when to hand something to AI, how to direct it, and how to verify what comes back.**

## How AI is changing how companies plan

How software development has evolved:

1. **Waterfall**: plan everything up front, then build it in one long sequence.
2. **Agile**: short, iterative cycles.
3. **CI/CD and DevOps**: automated testing and deployment, so releases happen constantly instead of once a year.
4. **AI**: the next layer *on top* of these, not a replacement.

Now that an agent can build and test a well-defined task in minutes, **the bottleneck has moved.** It's no longer *"how fast can we write this code?"* but **"how clearly can we define what we want?"** Companies are investing *more* in planning: defining the problem, the requirements and what's **explicitly out of scope** before any agent touches the code.

People call this **"shifting left"**. Strictly, the phrase comes from testing (running tests earlier in the process rather than at the end), but the spirit is the same: **catch the problem while it's still cheap to fix.**

Why it matters now: an AI agent follows instructions literally and can **move very fast in the wrong direction.** A vague requirement makes it guess confidently and often wrongly. A clear, well-scoped one, including what's out of scope, lets it move fast in the right direction.

This doesn't replace human judgment. Whether a problem is worth solving, or a product worth building, is still a human decision. AI carries out the decision faster once it's made.

Expect smaller, more flexible teams, more time spent turning rough ideas into clear plans, and AI tools doing more of the implementation. The fundamentals in this course (requirements, systems, how pieces fit together) are what make you valuable there.

## Review questions

1. What can AI-native IDEs do today that autocomplete couldn't?
2. Why can't an agent know why a workaround exists in your code?
3. In the registration-validation ticket, what decisions still had to be made by humans?
4. Why is a large, mostly-right AI change harder to review than a small wrong one?
5. List four questions to ask when reviewing AI-generated code.
6. Why did the agent's tests pass even though the email check was wrong?
7. What were the two problems in the worked example, and how would you phrase the review comment?
8. Why do strong fundamentals make AI tools more useful?
9. What does "the bottleneck has moved" mean? What is "shifting left"?

## Source

- *I Bet Nobody Explained Real Developer Life in IT Like This*, Module 8, about 1:25:53–1:41:13. Written from the transcript you provided. The code in the worked example is a reconstruction for illustration. The actual diff appears on screen in the video and isn't in the transcript. The video's related assignment is not included.

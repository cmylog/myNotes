---
tags:
  - it-careers
  - career
  - communication
  - teamwork
  - beginner
source: "I Bet Nobody Explained Real Developer Life in IT Like This (3-Hour Course)"
created: 2026-11-11
status: evergreen
---

# 10 — People, Career and Growth

Part of [Real Developer Life in IT](README.md). Previous: [09 — A Developer's Working Day](09%20A%20Developer%27s%20Working%20Day.md).

## Summary

This module is about everything *around* the work: the **company** you join, the **people** you work with, and where your **career** can go. It covers product vs service companies, the roles on a team, and what companies really expect from a junior. Then it turns to the people side: handling rejected work, pressure to skip steps, workplace politics, and too many tasks. Finally it covers your growth: building fundamentals, keeping a **work log**, using **one-on-ones** well, translating for non-technical colleagues, understanding the **company ladder**, and finding a **mentor**.

## Product companies vs service companies

| | **Product company** | **Service company** |
|---|---|---|
| What it does | builds and runs **its own** software product (banking platform, e-commerce app, developer tool, **SaaS** product) | provides technology services **to clients** |
| Your work | improving and maintaining the same product over time | moving between client projects (a bank, then a retailer), often with different technologies and industries |
| Strength | deep understanding of one product and its architecture | variety, which is valuable early in a career |

Example: a company making a project-management tool used by thousands of businesses. Its developers spend months on the same product, adding features, fixing bugs and responding to feedback. In contrast, at a service company your client might be a bank (build an API, migrate data to the cloud, maintain an app), and then you're moved to a retail client with a completely different tech stack.

**Don't simplify this to "product good, service bad."** A great team at a service company can give you more practical experience than a badly managed product team. The two overlap too: product companies hire consultants, and service companies sometimes maintain a client's systems for years.

**Questions that matter more than the label:**

- What will I work on day to day?
- What technology will I use?
- Will I touch real production systems?
- Will I actually get code reviews?
- Are there experienced people around me?
- Will I own work that matters?

Your first job doesn't lock you into one path. You can build experience and move later.

## Roles in an IT team

Titles include software developer, frontend developer, backend developer, data engineer, data analyst, DevOps engineer, cloud engineer, QA engineer, security engineer, product manager and more. They overlap at some companies but usually focus on different parts of the system.

Example: an online shopping app.

| Role | Focus | In the shop |
|---|---|---|
| **Frontend developer** | what users interact with | product pages and shopping cart |
| **Backend developer** | APIs, business logic, databases, services | orders, payments, customer accounts |
| **Data engineer** | systems that collect, transform, move and prepare data | getting sales and customer data into systems where it can be analyzed |
| **QA engineer** | validating software and catching problems before users do | testing checkout, including when a payment fails |
| **DevOps / platform / cloud engineer** | infrastructure, deployment, automation, reliability | keeping the app running, managing pipelines, making sure infrastructure handles the load |
| **Security engineer** | vulnerabilities and protection | protecting customer information |

Roles outside direct development:

- **Product manager**: what should be built and why (defines the customer problem)
- **Designer**: shapes the user experience (how it should look and work)
- **Project / delivery people**: coordinate the work

Example for a new checkout feature: the product manager defines the problem → the designer shapes the experience → developers implement it → QA validates it → others make sure it can be deployed and run reliably.

**Real software is rarely built by one person.** When you join a company, don't only learn who writes code. Learn **who does what**. It makes the whole system easier to understand.

## What companies really expect from a junior

Nobody expects you to know every framework, cloud service or internal tool on day one. What they need is more basic. Can you:

- **understand a requirement**
- **read existing code**
- **solve a reasonably scoped problem**
- **test your own work**
- **speak up clearly when blocked**
- **pick up something you've never seen before**
- **take feedback without getting defensive**

From the team's point of view, a senior developer can teach you the application or a new technology. But they need to trust that you'll **ask when something is unclear, check your work before handing it over, and say honestly when something goes wrong.**

You can learn the deployment system. But no amount of technical knowledge makes up for not asking questions, not testing, not communicating problems, or not accepting feedback.

You will make mistakes, misunderstand requirements, and need help with things that seem obvious to everyone else. What matters is learning from them and gradually working more independently. **Don't just collect technologies. Build the ability to learn and work inside an existing system.**

## Handling pushback and disagreement

### When QA rejects your ticket

You're proud of your finished ticket. The **QA engineer** moves it back to *In Progress* with a note: *"Fails when the email has uppercase letters."* It stings, and that's human.

**QA rejecting your ticket is not QA rejecting you.** It's the system working as designed. Someone was going to find that bug. Better a teammate on Tuesday than a customer on Saturday.

What to do: say **"good catch"**, reproduce it, fix it, and **add the uppercase case to your tests** so it never comes back. Developers who earn respect fast aren't the ones who never have bugs. They're the ones who handle bugs without drama.

### When someone wants you to skip steps

A product manager asks: *"Can we just ship the registration change today? The marketing campaign starts tomorrow."* Your code review isn't done and the staging tests haven't run. You're new and want to help, and "just ship it" *feels* helpful. It isn't.

A better answer (usable word for word):

> "I can't skip the review and staging run safely. What I can do is get it into review right now and flag it as urgent. If it passes, it can go out this afternoon. If we skip those steps and it breaks registration during the campaign, that's a worse day for everyone."

This doesn't say no. It says **what's possible, what the risk is**, and puts the decision where it belongs.

**Most important rule for a junior:** decisions like that don't happen in a private chat. They happen **on the ticket or in the team channel** where your lead can see them. If the product manager still wants to skip steps, that's **your lead's call, not yours.** Escalating isn't tattling. It protects both the product and you.

### When a senior pushes back in code review

You're sure you're right. **Ask why, genuinely.** Usually there's a reason you haven't seen yet, such as an old incident or a system you didn't know about. Sometimes you'll actually be right, and *"Here's what I was thinking. Does that change anything?"* is how you find out.

Disagreement is normal when building software with others. **Handle it calmly and keep it visible**, and it builds trust faster than almost anything else.

## Workplace politics

Even healthy teams have different incentives, priorities and opinions about who deserves credit. That's not necessarily toxic. It's what happens when people work together. The question is how to move through it without damaging your reputation.

**Habit 1: keep decisions and disagreements visible.** A disagreement in a side conversation can later become two different stories. On the ticket, in the PR or in the team channel, everyone can see what was said and agreed. This isn't distrust. It protects everyone, including you.

Example: you suggest one approach and a teammate suggests another. Explain your reasoning, listen to theirs, and **document the final decision**. If the team chooses theirs, support it and move on. You don't have to win the argument to contribute something valuable.

**Habit 2: don't vent about a coworker to other coworkers.** It feels good briefly and almost always comes back around. If someone's work or behaviour is genuinely a problem, talk to **your manager**, calmly and factually. Focus on **specific behaviour and its impact**, not guesses about intentions:

- ✅ "The missed handover delayed my work" gives your manager something concrete to address.
- ❌ "They're lazy / don't care" turns it into a judgment of character.

**Habit 3: be consistently easy to work with.** Follow through on what you say you'll do, give credit to people who helped you, and help teammates without immediately expecting something back. A reputation for being straightforward and reliable opens more doors than self-promotion.

This isn't naivety. You don't have to accept everything or take responsibility for problems that aren't yours. You can **disagree respectfully, set boundaries and speak up when something is unfair.** Being professional means handling those situations constructively, not pretending they don't exist. You don't need to win every disagreement or be liked by everyone. **You need to be someone people trust to act the same way whether or not they're in the room.**

## Protecting your time

Someone gives you a new task while you're already juggling two others, and every instinct says yes. As a beginner, saying yes to everything feels safe, but it often causes the most damage:

- something gets less attention than it needed, **or**
- you work long hours just to keep up.

Neither is sustainable, and neither is what a good manager wants. And if you never raise concerns, your manager assumes your workload is fine. By the time a deadline slips or quality drops, the problem is much harder to fix.

**The skill isn't refusing work. It's making the trade-off visible:**

> "I'm currently finishing the payment ticket and reviewing a teammate's pull request. I can start this new one today, but the payment ticket would slip to tomorrow. Which would you like me to prioritize?"

That hands the decision to the person with the full picture instead of silently overcommitting.

This matters even more when you're new, because you may not know yet how long things take. If something proves more complicated, **say so early**. You don't need a perfect solution or new deadline ready. Just explain what you found, what remains, and where you need help.

**Outside work hours:** occasionally something urgent really can't wait. But if every evening or weekend feels like an emergency, that's not a personal failing to push through quietly. It's a **signal to raise with your manager**, because the workload or process probably needs to change. Some roles do include agreed after-hours support. The distinction is between **an agreed responsibility you can plan for** and **a constant pattern of unexpected work** that stops you from switching off.

Protecting your time isn't about doing less. It's making sure whoever sets priorities has **accurate information**.

## Your career path won't be a straight line

Your career probably won't follow the plan you have now. You might:

- start as a developer and move into cloud
- start in testing and end up in automation
- start with one language and spend most of your career in another
- discover you prefer data, or infrastructure, over application code

Sometimes the change comes from a project you never expected, such as being assigned to a cloud migration and finding that's the part you enjoy most. You don't need your whole career figured out before you start.

**Build a strong foundation, not attachment to one tool:** programming, databases, networking, Git, cloud concepts, debugging, systems thinking and communication. With those solid, new tools become far easier. If you understand databases, a new database platform is just a different implementation of familiar concepts. The same goes for a new cloud provider's networking if you understand networking.

Frameworks go out of fashion, cloud services get replaced and languages rise and fall, but **the ability to learn quickly and solve problems stays useful.** So don't feel pressured to learn every new technology the moment it appears. Focus on what's relevant to your role, go deep where you work, and explore new tools when there's a real reason. **Knowing a few things well often beats knowing a little about everything.**

Real career growth usually isn't about politics or self-promotion. It's the **compounding effect** of consistently delivering, owning problems beyond your assigned ticket, and being reliable. Visibility matters (see the work log below), but only when there's real substance underneath. Growth without that foundation tends to be short-lived.

## Keep a work log so your work gets noticed

Your manager **doesn't remember most of what you did six months ago**. Not because they don't care, but because they track a whole team. At **appraisal** (performance review) time they often rebuild your year from memory, a few Jira tickets, and whatever you tell them. If you don't tell them, that work disappears from the story.

**The fix is a habit:** once a week, write two or three lines for yourself:

- what you shipped
- what problem it actually solved
- anything notable: a teammate you unblocked, a bug you caught before customers saw it, a process you improved

It doesn't need to be polished. It just needs to exist outside your memory.

- ❌ "Worked on the payment API."
- ✅ "Fixed a timeout issue that was causing payment requests to fail intermittently." This captures the **impact**.

This isn't pushy self-promotion. Your manager is probably **advocating for you in rooms you're not in**, deciding raises, promotions and opportunities, often with incomplete information. Giving them an accurate record of your impact just makes sure your representative has the facts.

Benefits:

- At appraisal time the log becomes your **self-review** almost automatically: specific, honest and grounded in what happened.
- It shows **patterns in your growth**: taking on more complex tasks, helping teammates more, becoming the go-to person for some area. That shows what you're improving at and where to grow next.

## Making the most of one-on-ones

Your manager will schedule a recurring **one-on-one** (often 15–30 minutes, just the two of you). Many juniors treat it as a status update and miss most of its value. **It's one of the few work meetings that's actually about *you*, not the sprint.** Status updates already happen at standup.

Use it for things that don't fit a five-minute team meeting:

- a **blocker** you've been quietly sitting on
- **feedback** you want but haven't received
- questions about **where your career could go**
- flagging that a **project timeline feels off** before it becomes a bigger problem

Example: you've struggled with part of the codebase for two weeks but haven't mentioned it because you don't want to look inexperienced. Bring it up here: explain what you tried and ask for guidance. You don't need every problem solved first. Knowing when to ask is part of getting better.

**Bring your work log.** Instead of a vague *"things are going fine"*:

> "I shipped the discount feature, the one support said came up a lot. I'd like to try something closer to the payment service next. Is that realistic?"

**Act on feedback.** If your manager suggests improving how you communicate progress, don't forget it after the meeting. Pick **one practical thing** to work on before the next one-on-one, then follow up on how it went. That's how short conversations turn into real progress.

You don't need an agenda every week, but bring **at least one real thing** (a blocker, a question, or something you want feedback on). Managers generally want to help, but they can only act on what you bring them.

## What makes a developer good

The person who knows the most **syntax** isn't necessarily the strongest developer. Someone can know 10 languages and still struggle with a simple production issue. Another may know one language really well but be excellent at breaking down problems, debugging systems, communicating and making changes safely.

Software engineering is bigger than writing code. Besides technical skills you need **judgment**. Know when to:

- ask for help vs keep investigating
- avoid a risky change
- accept a quick fix vs find a deeper solution

You build judgment by working through **real problems**, not just tutorials or new frameworks. When something breaks, take time to understand **why** it broke, what caused it, and how to prevent it. Over time this changes how you approach problems. You also need to communicate clearly and remember **your code affects other people**, not just your to-do list.

### The ticket-closing trap

You can close ticket after ticket for months and still barely understand how the system fits together. **Finishing tickets keeps you employed. Understanding the system makes you genuinely valuable.** That means sometimes:

- reading code you weren't assigned to touch
- asking **why** something was built a certain way, not just how to change it
- noticing how your piece connects to the rest

The developers people go to for help aren't necessarily those who closed the most tickets. They're the ones who can answer *"Wait, how does this whole thing actually work?"*

You don't need to understand everything overnight. Start with your part and **follow the connections**:

- Where does the data come from?
- What calls this service?
- What happens after your code runs?

Each answer widens the picture, and problems that once seemed confusing start making sense. **Measure yourself not by how much code you write, but by the problems you can understand and solve.**

## Talking with non-technical teammates

A product manager asks, *"Can we just add a filter to this page by Friday?"* A developer answers with "schema migration" and "cache invalidation." Both leave frustrated, and neither was wrong.

Different roles **optimize for different things**:

| Role | Mainly thinking about |
|---|---|
| **Product manager** | what the business and customer need, and when |
| **Designer** | how it looks and feels, and whether it's usable |
| **QA** | what could go wrong and whether it's been checked |

None of them is thinking about your database **schema** (the structure of the database), and they shouldn't have to.

**Habit: translate constraints into outcomes, not mechanisms.**

- ❌ "That requires a schema migration."
- ✅ "That's possible, but it touches how we store existing data, so it'll take a bit longer and needs to go out carefully. Probably Tuesday instead of Friday."

That gives a **timeline and a reason** they can act on, not a term to look up.

**It works both ways.** For vague requests like *"make it faster"* or *"make it feel more modern"*, don't answer technically straight away. **Ask what specific moment prompted it.** "Make it faster" often means one screen felt slow to one person on one day, not that the whole system needs redesigning. Finding that moment turns a vague request into a concrete, solvable problem.

**With QA:** you already know not to take a rejected ticket personally. The missing half is **asking for the exact steps to reproduce** what they saw. Your vague memory against their precise steps isn't a disagreement to win. It's missing information to go and find.

This doesn't mean hiding technical reality. It means remembering the other person is optimizing for something just as real, and that the fastest way through a disagreement is **translating your constraint into their terms**. Get good at this and much of the friction of a first job disappears.

## How the company ladder works

You ask your manager for something small, like a paid tool licence costing less than a dinner out. Two weeks later there's still no answer. It's tempting to think the company is slow or doesn't care. Usually **your request is standing in a line you can't see.**

Most engineering organizations run **two ladders**, and both use the word "senior" somewhere:

| **Individual contributor (IC) track** (people who keep writing code and solving technical problems) | **Management track** (people who manage people) |
|---|---|
| Junior → Mid-level → Senior | Engineering Manager → Director → VP of Engineering |
| → (at some companies) **Staff / Principal Engineer**: still hands-on, but their decisions shape how *multiple teams* build | → sometimes **CTO** (Chief Technology Officer), the most senior engineering role |

The difference that matters day to day:

- An **engineering manager** supports the team: runs one-on-ones, gives feedback, sets priorities, clears obstacles. They usually write little production code.
- A **senior or staff engineer** may outrank many people in **technical judgment** while having **nobody reporting to them**.

**Seniority and being someone's boss are not the same thing.** Mixing them up is an easy early mistake.

**Where did your request go?** Budget items, even small ones, usually follow the **management** ladder:

1. Your manager might approve it alone.
2. If not, it goes to their manager, a **director**, who weighs it against requests from several teams.
3. If it's bigger, it may need a **VP**, who thinks about the budget for a whole part of the company.

Each step isn't someone being difficult. Each person weighs your request against everyone else's, and that takes longer than you'd expect from outside.

The **CEO**: at a small startup you might talk to them directly. At a large company they're several layers away, focused on the whole company.

The **product side** has a parallel ladder: Product Manager → Director of Product → VP → sometimes **Chief Product Officer**. The engineering and product ladders meet near the top to decide what the company builds and in what order.

You don't need to learn everyone's name. Almost everything you do goes through **your direct manager** and maybe a **tech lead** or senior engineer you work closely with. The rest of the chain mostly explains **timing**, and the occasional "no" that has nothing to do with you. **A slow approval is rarely about you personally. It's waiting its turn in a line.**

## Finding a mentor

Some questions don't belong in a one-on-one with your manager, for example *"Should I stay on this team or try to move?"* Your manager is the one **evaluating** you, which changes what you can safely say to them.

A **mentor** is different in one important way: they **don't decide your raise, write your review, or influence your promotion.** That's what makes them useful. You can ask things you wouldn't ask your manager and get an honest answer without career risk.

Some companies assign a mentor on day one. Most don't. **If nobody gives you one, you're allowed to find one yourself.**

**How to find one:**

- Look for someone whose day-to-day work looks like **where you'd like to be in a couple of years**. They don't need to be the most senior person, just a few steps ahead of you, doing something you find interesting.
- **Don't ask "Will you be my mentor?"** It puts too much weight on one moment, and people often say no even if they'd say yes to something smaller.
- **Ask for something small:** *"I've got a couple of questions about how you do code review. Could I grab 15 minutes sometime?"* That's an easy yes. If it goes well, ask again next month.

**Habits that keep it sustainable:**

- come with a **specific question**, not just "can we chat?"
- keep it **short and end on time**, even if they offer to go longer
- **actually use their advice**. Nothing kills a mentor relationship faster than asking the same question twice because you didn't act on the answer

No title is needed. Just one person a little further down the road, willing to answer a question every few weeks.

## Closing message

Your first IT job can feel overwhelming: unfamiliar tools, meetings full of unknown terms, huge codebases, and tickets that make no sense until you dig in. Some days you'll feel like everyone else knows what they're doing and you don't. **That's normal.** Don't expect to be an expert in your first weeks.

The people who seem to know everything were beginners once too. They had confusing days, broke things by accident, and spent hours on problems that now seem obvious to them. You're seeing their experience today, not the steps it took to get there.

Your goal is to **keep building context** and gradually take on more responsibility. After a few months the tools look familiar, you understand the architecture, and you know where to look when something breaks and who to ask when you're stuck.

Don't try to learn everything at once. Focus on the task in front of you, understand **what** you're doing and **why**, and learn something from each experience. **You don't need to know every answer. You need to get a little better at finding answers.** One day a new developer will ask you a question you once had, and you'll see how much you've learned.

## Key terms

- **Product company / service company**: builds its own product vs builds for clients.
- **QA engineer**: validates software before users see it.
- **Escalate**: bring a decision or problem to someone with more authority or context.
- **Appraisal / self-review**: periodic performance evaluation.
- **One-on-one**: a regular private meeting with your manager.
- **Schema**: the structure of a database.
- **IC track / management track**: technical career ladder vs people-management ladder.
- **Staff / principal engineer**: senior individual contributors whose decisions span multiple teams.
- **Mentor**: an experienced person who advises you but doesn't evaluate you.

## Review questions

1. What's the difference between product and service companies? Which questions matter more than the label?
2. In an online shop, what does each of these do: frontend dev, backend dev, data engineer, QA, platform engineer, security engineer?
3. List five things companies really expect from a junior.
4. QA sends your ticket back. What four things do you do?
5. A product manager asks you to skip review to ship today. What do you say, and where should that decision happen?
6. What are the three habits for handling workplace politics?
7. How do you respond to an extra task when you're already full, without just saying no?
8. Why should you build fundamentals instead of attaching yourself to one technology?
9. What goes in a weekly work log? Rewrite "worked on the login page" to show impact.
10. What should you bring to a one-on-one instead of a status update?
11. What's the "ticket-closing trap," and how do you avoid it?
12. Translate "this needs a cache invalidation strategy" into outcome language for a product manager.
13. What's the difference between a staff engineer and an engineering manager?
14. Why might a small budget request take two weeks?
15. How should you approach someone you'd like as a mentor? What habits keep the relationship going?

## Source

- *I Bet Nobody Explained Real Developer Life in IT Like This*, Module 10, about 2:09:40–2:46:04. Written from the transcript you provided. The closing request to comment and subscribe was left out. The transcript sometimes writes "Q&A" where the speaker means **QA** (quality assurance). These notes use QA.

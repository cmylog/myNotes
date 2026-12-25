---
tags:
  - software-performance
  - beginner
source: "Introduction to Software Performance"
created: 2026-12-25
status: evergreen
---

# 01 — Introduction to Software Performance

First note in the **Software Performance** series. It sets the goal for the whole playlist: when a program feels slow, you should be able to see **where the time is actually going**, name the cause, and choose a fix along with its trade-offs.

## Summary

Software performance is not a bag of tricks for making computers faster. It is the skill of **looking at a slow program and spotting where the delay comes from**. This introduction uses two everyday stories to show the main idea behind most optimizations: **do the work before the critical moment arrives**. It also shows why every such trick is a gamble with a cost, and why you still need to understand it even when an AI agent can suggest optimizations for you.

## Story 1: The phone photo that caught the jump

You are holding a phone, trying to photograph a child jumping from a wall. You press the button, but you feel you were too late: by the time you react, the child is already on the ground. You check the photo anyway, and the child is **in mid-air**.

How did the phone know you would press the button a moment later?

### The clever idea

The camera app **does not wait for your finger**. While the camera is open, it keeps taking many pictures, many times per second. At the same time it throws away older pictures so the phone's memory does not fill up. When you finally press the button, the app takes the **last few seconds** of those already-captured pictures and picks or combines the best one: the moment the child was in the air.

In this example, the phone kept shooting for about **two minutes** before you pressed the button. It may have captured hundreds of pictures, kept only a few dozen for the final selection, and saved **one** picture. All the other shots were thrown away.

### What really changed

- The camera did **not** become faster.
- The phone did **not** predict the exact moment of the press.
- The work that mattered was simply **done earlier**, before the photo was needed.

This is similar to what Google's phones do when they capture a moving moment: by the time you press the button, the useful frames already exist.

### The price of the trick

Capturing hundreds of pictures costs something. The phone was busy the whole time, and that work used **battery energy**. Most of that work was discarded. So the speed was not free: it was paid for in energy and wasted work.

## Story 2: The stroke hospital

A person arrives at a hospital in Helsinki with a stroke, which means part of the brain is not getting enough blood. There is medicine that can help, but **every minute counts**.

In the early days, about **105 minutes** passed from the patient arriving until treatment began. Thirteen years later, that time was cut to **20 minutes**.

What changed? Not a faster ambulance and not a faster doctor. The hospital moved as much work as possible to **before the patient arrived**:

- The ambulance staff call ahead while driving to the hospital.
- The doctor starts reading the patient's previous records from the road.
- The scanner that will be used is already free and ready.
- Connections and preparations are already done.

When the patient walks in, almost all the preparation is finished.

### The shared principle

You cannot choose **when** a critical moment happens. So you do everything you can **before** it happens.

The camera and the hospital use the same idea:

| | Phone camera | Stroke hospital |
|---|---|---|
| Critical moment | Your finger presses the button | The patient arrives |
| Work done early | Takes pictures continuously | Calls ahead, reads records, frees the scanner |
| Work done at the moment | Keeps and selects the last frames | Starts treatment immediately |
| Cost of the bet | Battery and discarded pictures | Extra preparation and coordination |

## Every trick is a bet

Both stories **bet on something happening soon**:

- The camera bets that you will press the button soon. If you just open the camera, put the phone in your pocket, and never take a photo, the battery was wasted for nothing.
- The hospital bets that preparing before arrival will help the next patient. The work only pays off if the patient actually arrives.

This is the trade-off behind nearly every performance trick:

- The trick usually makes something **faster or smoother**.
- It costs **extra work, energy, memory, or coordination**.
- It only pays off if the guess about the future is right often enough.

So performance work is not "make it fast whatever it takes." It is asking: **is this trade-off worth it here?**

## The work you have to do as an engineer

AI agents already know many of these classic tricks. If you ask an agent to "make my app faster," it can produce a long list of optimizations. That raises a fair question: if the agent knows the tricks, why study them yourself?

Imagine a web page that calls a server, which talks to a database. You click a button and wait **four seconds**. During those four seconds, the computer is doing something, but what?

There are three very different possibilities:

1. **Work**: the processor is busy computing something.
2. **Transmission**: data is being carried from one place to another, such as across a network or from disk.
3. **Waiting**: the program is idle, waiting for something else to respond (often called **I/O**, input/output).

From the outside, all three look the same: the button spins and the user waits. That shared symptom is called **perceived latency**.

### Two ways to respond

**Approach 1: Hand it to the agent.** You tell the agent "make this faster." It changes something and reports success. This can work, but the more you do it, the less you understand your own program. Your mental model gets weaker.

**Approach 2: Look at the evidence first.** You check a gauge or an observation and notice that the processor is **idle** during those four seconds. That tells you the delay is probably waiting or transmission, not computation. You then guide the agent toward that area. The agent still verifies your idea, but now it searches in the right place.

You do not need to know the exact file or line. You need a **mental model** of where time can go and which questions to ask.

### Does this matter if I use AI coding agents?

Yes. These notes are not about a language, framework, or editor. They are about **how computers behave**. Whether you write code by hand or let an agent write it, someone has to judge whether a change actually makes sense and what it costs. That someone is you.

## What the playlist covers

The series groups the many clever performance ideas into **sixteen common concepts**. Once you recognize one idea, you start seeing its variations everywhere:

- **Do the work earlier**, like the camera and the hospital.
- **Do not do the work at all**, which leads to ideas like **caching**.
- **Find a smarter way** to get the same result.
- **Gather everything the work needs in one place**, so collecting it is cheaper.
- **Share work** with other work happening at the same time.

The later videos apply these ideas to different places where software runs:

- Programming languages, where a program can appear to do a billion additions by never actually doing them.
- Databases, where a slow query can appear even when nobody changed the code.
- The backend, where a click may wait on many machines, and the **slowest one decides the total time**.
- The frontend, where the browser feels slow for its own reasons.
- The cloud, where servers, databases, and infrastructure live.
- Developer tools, AI models, agents, and the role of performance in all of them.

You do not need to be an expert to follow along. The series starts from fundamentals, such as what a CPU or chip does and how it works, and explains terms as they appear. Some prior familiarity with the cloud will help in the later cloud sections, because explaining cloud basics from scratch would make the series far too long.

The next video builds the understanding from a very simple program: one that just **adds numbers**. Then it tries to make that program slow in different ways and watches what happens.

## Key terms

- **Latency**: the delay before a response arrives; the waiting time you feel.
- **Perceived latency**: the delay as the user experiences it, which can come from work, transmission, or waiting.
- **I/O (input/output)**: communication with something outside the processor, such as a disk or network; often mostly waiting.
- **CPU / chip**: the part of the computer that performs calculations.
- **Caching**: reusing a saved result instead of doing the work again.
- **Optimization**: a change that reduces latency, cost, or resource use, usually with a trade-off.
- **Trade-off**: what you give up, or pay, to get the improvement.

## Review questions

1. Why did the phone's photo show the child in mid-air even though you pressed the button too late?
2. What was the cost of the phone's trick, and when did that cost become pure waste?
3. What did the stroke hospital change to cut arrival-to-treatment time from about 105 minutes to 20 minutes?
4. What do the camera and hospital stories have in common? State the principle in one sentence.
5. What does the phone "bet on"? What happens if the bet is wrong?
6. A button click takes four seconds. Name the three possible causes of that delay.
7. Why can a user not tell the difference between computation, transmission, and waiting just by watching the spinner?
8. How does observing that the processor is idle change the way you direct an AI agent?
9. Why does the speaker argue that understanding performance still matters even when agents know the tricks?
10. In the backend, when a request waits on several machines, which machine determines the total time?

## Source

- *Introduction to software performance* (opening video of the software performance playlist). Written from the transcript you provided. The transcript has no video URL or channel name, so none is invented here.

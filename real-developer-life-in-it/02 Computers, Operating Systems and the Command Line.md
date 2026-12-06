---
tags:
  - it-careers
  - operating-systems
  - hardware
  - command-line
  - beginner
source: "I Bet Nobody Explained Real Developer Life in IT Like This (3-Hour Course)"
created: 2026-11-11
status: evergreen
---

# 02 — Computers, Operating Systems and the Command Line

Part of [Real Developer Life in IT](README.md). Previous: [01 — What IT Really Is](01%20What%20IT%20Really%20Is.md). Next: [03 — How a Website Works](03%20How%20a%20Website%20Works.md).

## Summary

Every program follows the same loop: **input → process → output**, and your job as a developer is to write the *process* part. Code depends on three physical parts: **storage**, **RAM** and the **CPU**. Wasting them makes cloud bills go up or crashes the app. The **operating system** sits between your code and the hardware and keeps programs from damaging each other. Most servers run **Linux** with no screen or mouse, so developers get comfortable with the **command line**.

## A computer, the way a working developer sees it

In a computer science degree you spend time calculating **binary**. Working developers almost never do that on the job.

A computer is a **digital machine**: it stores everything as tiny electrical switches that are either on or off (1 or 0). Every photo, song and program is just millions of these switches. You don't need to read them. You only need to know that a computer is a very fast calculator that does three things:

| Step | Meaning | Logging-in example (Instagram, Netflix) |
|---|---|---|
| **Input** | data goes in | you type your password and click a button |
| **Process** | the computer works on it | the system checks whether the password is correct |
| **Output** | a result comes out | your feed loads |

Every piece of software you will work on runs this loop. **Your job is to write the process part.**

A computer does not try to fix your code. It follows instructions like an obedient robot. **If your code is broken, the machine runs the broken code perfectly.** That's why **debugging** (finding and fixing the cause of wrong behaviour) is such a big part of the job.

## The three physical parts every app depends on

If any one of them fails, your app fails.

| Part | Role | Speed and size |
|---|---|---|
| **Storage** (hard drive / SSD) | where data lives *permanently* | holds a lot, but reading from it is slow |
| **RAM** (Random Access Memory) | *active* working memory | fast, but strictly limited |
| **CPU** (Central Processing Unit) | the engine that runs your logic and does the math | does the actual work |

When someone opens your app, the system copies it from slow storage into fast RAM so it runs smoothly. **If your code loads too much data at once, RAM fills up and the app freezes or crashes.**

Short version: **storage is where data is saved, RAM is where data works, and the CPU does the heavy lifting.**

### Why a developer should care

When a company hosts an app in the cloud, it **pays for these resources based on usage**. Bloated code that wastes RAM and CPU:

- increases the cloud bill (for example on AWS), or worse,
- crashes in **production** (the live system real users use) because the server ran out of memory.

## The operating system

Your code doesn't run directly on the hardware. In fact it isn't allowed to touch it. Hardware only understands electricity. It has no idea what a database or web browser is.

The **operating system (OS)**, such as Windows, macOS or Linux, acts as a middleman. Hiding the messy details of a lower layer behind a simpler interface is called **abstraction**. When your backend reads from a database or sends a response over the network, it isn't doing that directly. It **asks the OS to do it.**

### Kernel mode and user mode

To keep things safe, the OS splits the system into two zones:

- **Kernel mode**: the core of the OS (the **kernel**). It has full power over the hardware.
- **User mode**: where your code runs. It is a restricted bubble. Your app can't touch the hardware directly or interfere with other programs.

If your code tries to use memory it doesn't own, the kernel stops it immediately. That's why one buggy app usually can't take down the whole machine. It's also why you'll see errors like:

- **segmentation fault**: the program tried to access memory it isn't allowed to use
- **out of memory**: the program asked for more memory than is available

In both cases, the kernel is stopping a program before it damages anything else.

### Servers run Linux

You probably use macOS or Windows, but the servers that run the internet overwhelmingly use Linux. Among web servers whose OS can be identified, more than 9 out of 10 run a Unix-style system, and most of those are Linux.

You don't need to be a Linux expert yet. Just know that **the machine where you write code is usually different from the Linux server where it runs.** On that server there's usually no mouse.

## The command line

- **GUI (Graphical User Interface)**: windows, icons and a mouse. This is what you're used to.
- **CLI (Command Line Interface)**: a text screen where you type commands. Those black screens with white text aren't "hacking". The CLI does the same things your mouse does.

Example: typing a command to make a folder does the same as right-clicking and choosing **New Folder**. A practice example on Linux/macOS:

```bash
mkdir reports      # make a folder called "reports"
ls                 # list what's in the current folder
```

Developers use the CLI for two reasons:

1. **Speed**: for repetitive or technical tasks, typing is usually faster than clicking.
2. **Automation**: you can't easily automate 100 mouse clicks, but you can write a one-line script that does the job instantly.

Also, a backend deployed to a Linux server in the cloud often has **no screen and no mouse**. It's a remote machine that expects text commands. Even on teams where deployments run through an automated pipeline, that pipeline is usually built and maintained with the CLI. Sooner or later you'll need it.

You don't need to memorize lots of commands now. Just expect to see developers relying heavily on the keyboard.

## Key terms

- **Binary**: the 1s and 0s computers use to store everything.
- **Debugging**: finding and fixing the cause of a problem in code.
- **Production (prod)**: the live environment used by real customers.
- **Operating system (OS)**: software that manages the hardware and gives programs a safe way to use it.
- **Abstraction**: hiding complicated details behind a simpler interface.
- **Kernel**: the core part of the OS with full control over the hardware.
- **GUI / CLI**: graphical interface vs typed-command interface.

## Review questions

1. Describe input → process → output using an example of your own. Which part does a developer write?
2. Why does a computer "perfectly" run broken code?
3. What is the difference between storage and RAM? What happens when RAM fills up?
4. Give two consequences of writing code that wastes memory and CPU in the cloud.
5. What does "abstraction" mean in the context of an operating system?
6. What is the difference between kernel mode and user mode? Why does this stop one app from crashing the whole machine?
7. What does a "segmentation fault" tell you?
8. Give two reasons developers use the CLI instead of a GUI.

## Source

- *I Bet Nobody Explained Real Developer Life in IT Like This*, Module 2, about 5:12–12:42. Written from the transcript you provided. The `mkdir`/`ls` commands are a practice example added to these notes, not something shown in the transcript.

## Related notes

- [Concurrency and Parallelism](../backend-from-first-principles/22%20Concurrency%20and%20Parallelism/22%20Concurrency%20and%20Parallelism.md)

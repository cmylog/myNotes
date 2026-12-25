---
tags:
  - software-performance
  - beginner
source: "Introduction to software performance"
created: 2026-12-25
status: in-progress
---

# Software Performance

Study notes on why software feels slow and where the time actually goes. Instead of memorizing tricks, the goal is to look at a slow program and tell whether the delay comes from **work**, **transmission**, or **waiting**, then choose a fix and understand its trade-offs.

The recurring idea: most optimizations either do useful work **before** the critical moment arrives, avoid the work entirely, or share it with other work. Every trick is a bet on the future and has a cost.

## Notes

1. [01 — Introduction to Software Performance](01%20-%20Introduction%20to%20Software%20Performance.md) — the phone camera and stroke hospital stories, doing work before the critical moment, the cost of every bet, the three causes of latency, why performance understanding still matters with AI agents, and the playlist roadmap.

## Source

- The **software performance** video playlist. Written from transcripts supplied by the reader.

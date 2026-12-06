---
tags:
  - it-careers
  - cloud
  - devops
  - beginner
source: "I Bet Nobody Explained Real Developer Life in IT Like This (3-Hour Course)"
created: 2026-11-11
status: evergreen
---

# 07 — The Cloud

Part of [Real Developer Life in IT](README.md). Previous: [06 — From Laptop to Production](06%20From%20Laptop%20to%20Production.md). Next: [08 — AI Tools in Development](08%20AI%20Tools%20in%20Development.md).

## Summary

The cloud is still **computers, storage, networks and databases**. You **rent** them from a provider instead of buying them. Most cloud apps are built from the same few **building blocks**, and how much you manage yourself depends on the service type (**IaaS, PaaS, SaaS**). Apps grow through **vertical or horizontal scaling**, and extra copies alone don't guarantee **availability**. Developers mostly touch the cloud through **logs, deployments and metrics**. Anything left running keeps **costing money**. Roles like **DevOps, SRE and platform engineering** focus on different layers of the same system.

## What the cloud really is

The cloud isn't a different kind of technology. Instead of your company buying physical servers, putting them in a **data center** and managing everything, you **rent** resources from a **cloud provider** such as **AWS (Amazon Web Services), Microsoft Azure or Google Cloud**, which run huge data centers.

Through their platform you request what you need, for example:

- a **virtual machine (VM)**: a software-simulated computer running on a real one
- **object storage**: storage for files such as images and videos
- a **managed database**: a database the provider runs for you
- a **serverless function**: code that runs on demand without you managing any server

You configure the service and **pay based on the service and how much you use it.**

Example online shop: the app runs on a VM, product images sit in cloud storage, and customer and order data live in a managed database. These services work together.

Other advantages:

- **Scale** as needs change: add capacity, or configure services to scale automatically.
- **Managed services**: the provider handles many operational tasks so your team can focus on the application.

"Our app runs in the cloud" doesn't mean it's floating somewhere. It runs on infrastructure provided through a cloud platform.

## The basic building blocks

You don't need to memorize hundreds of services. Start with four:

| Block | What it is | Shop example |
|---|---|---|
| **Compute** | where the application runs (VM, container platform, serverless function) | runs the shop app |
| **Storage** | files and objects: images, videos, backups, documents | product images |
| **Database** | the app's actual data: customers, orders, products, transactions | customer and order details |
| **Networking** | connects everything and controls how traffic flows | lets customers reach it from their browsers |

A simple app: users → app → database (+ maybe object storage).

A larger app adds pieces around that, each solving a specific problem:

- a **load balancer** spreads incoming traffic across several copies (**instances**) of the app
- a **cache** in front of the database reduces repeated database requests
- **more app instances** handle more users
- later: **monitoring** (tracking health), **identity services** (controlling who can access it) and **backups** (recovering from failure)

Cloud apps are built by **combining the same few building blocks at different scales.** (See Proxy vs Reverse Proxy vs Load Balancer.)

## How much do you manage? IaaS, PaaS, SaaS

Example: your app needs a database.

- **Option 1, run it yourself on a VM:** you're responsible for updates, backups, monitoring, scaling and maintaining the OS.
- **Option 2, a managed database service:** the provider handles much of that, so you focus on the database and the application.

But **"managed" doesn't mean the provider does everything.** Your team may still own database access, data security, query performance, and deciding how backups and recovery work.

| Model | You manage | Control vs effort | Example |
|---|---|---|---|
| **IaaS**, Infrastructure as a Service | more of the infrastructure (OS, software, updates) | most control, most operational work | renting virtual machines |
| **PaaS**, Platform as a Service | mostly your app and data. The provider runs the platform | less platform work | a managed database or app-hosting platform |
| **SaaS**, Software as a Service | nothing technical, you just use the software | finished product | Microsoft 365 |

The right choice depends on what you're building, how much control you need, your team's skills, and how much operational work you're ready to take on. The important lesson isn't the three letters. It's **understanding how much infrastructure your team is responsible for.**

## Scaling and availability

Your app normally has 1,000 users, then a marketing campaign brings 100,000. **Scaling** is handling that jump: adding copies of the app, giving existing ones more resources, or adding caching to absorb the load.

| Approach | Meaning |
|---|---|
| **Vertical scaling** (scale up) | give an existing server more resources (CPU, memory) |
| **Horizontal scaling** (scale out) | add more instances so the work is shared |

**Availability** means the app stays up and usable. Businesses don't want to go down because one server failed, so cloud architectures spread things across multiple **instances, zones and regions** (separate data-center locations) with backups. If one instance becomes unhealthy, a **load balancer** sends traffic to healthy ones while the team investigates.

But **running multiple instances doesn't guarantee high availability.** The architecture must also account for dependencies, database failures, network issues and other **points of failure**.

**Cost** matters too. Compute, storage, networking and databases all have a price. Developers start asking not just "does this code work?" but **"how much does this application cost to run?"**

## What a developer actually touches in the cloud

You're not necessarily expected to be a cloud administrator, but application developers interact with cloud systems daily:

- open **application logs** to see what happened
- check the **status of a deployment**
- look at **environment variables**
- glance at **metrics** (numbers like response time and error rate)
- confirm a service is **healthy**

When something breaks you might check database connectivity, find out why a deployment failed, or investigate why an API started returning errors. Example: an API suddenly gets slow, so you check its response times, look for errors in the logs, and see whether the database or another dependent service is causing the delay. Cloud **dashboards** help you see resource usage, find unhealthy services, and tell whether a problem started after a recent deployment. These clues narrow things down *before* you change anything.

You don't need to know every cloud service. You need to understand **how your app fits into the cloud environment around it.**

## Cloud costs: the forgotten server

Someone starts a cloud server to test something on Friday afternoon and forgets it. On Monday a shared channel asks: *"Whose instance has been running since Friday?"* This happens often enough that companies build habits around it.

- Cloud resources are **billed by usage**, not by a fixed yearly fee like older on-site hardware. A server, database or block of storage **costs money for every hour it exists, used or not.**
- Being able to start something in minutes is the same convenience that makes it easy to leave it running.

Habits and tools:

- **Stop or delete anything you started for testing once you're done**, especially before a weekend. It sounds obvious, which is exactly why it's repeated so often in onboarding.
- **Tagging**: label resources with who created them and which project they belong to.
- **Budgets and alerts**: notify someone when spending crosses a limit.

Cost isn't usually a developer's main job, but it's part of the judgment that separates "does it work?" from "what does it cost to keep it working?" A feature that works perfectly but quietly runs up an unnecessary monthly bill is still a problem, just on a different dashboard.

## Roles around the cloud

These roles overlap, and the boundaries vary by company. Treat this as a rough map:

| Role | Main focus |
|---|---|
| **Software developer** | the application itself, the features customers use |
| **DevOps engineer** | the systems that **build, test and deploy** the app: pipelines, infrastructure, automation |
| **SRE** (Site Reliability Engineering) | keeping existing services **running well**: deciding how reliable a service must be, noticing when it isn't, and writing code to reduce repetitive manual operations work |
| **Platform engineer** | **internal tools and self-service systems** that let other developers deploy and run their own services without deep infrastructure knowledge |
| **DevSecOps** | **security built into the pipeline**: automatically scanning code and dependencies for known **vulnerabilities** (security weaknesses) on every change, instead of a separate review at the end |

None of these is "more advanced" than application development. They're different focuses on different parts of the same system: the feature, the pipeline, the infrastructure, reliability and security. Many developers move between them during a career, and smaller companies often blend several into one role.

**A way to find your lean:** which part of a production incident interests you most?

- *"Why did this feature behave wrong?"* → application development
- *"Why did our pipeline let this through?"* → DevOps
- *"Why didn't we notice this getting slower weeks before it broke?"* → SRE

There's no wrong answer, and you don't have to know yet. Most people find out by doing the work for a while.

## Review questions

1. What is the cloud, really? What changes compared to owning servers?
2. Name the four basic building blocks and give a shop-app example of each.
3. What do a load balancer and a cache each add to a larger app?
4. Explain IaaS, PaaS and SaaS. What does "managed" still leave to your team?
5. What's the difference between vertical and horizontal scaling?
6. Why don't extra instances alone guarantee high availability?
7. List four cloud things an application developer checks regularly.
8. Why does a forgotten test server cost money? Name three habits or tools that prevent it.
9. How do DevOps, SRE and platform engineering differ?

## Source

- *I Bet Nobody Explained Real Developer Life in IT Like This*, Module 7, about 1:10:52–1:25:53. Written from the transcript you provided.

## Related notes

- Proxy vs Reverse Proxy vs Load Balancer
- [Caching](../backend-from-first-principles/13%20Caching/13%20Caching.md)
- [Scaling and Performance Engineering Part 1](../backend-from-first-principles/21.1%20Scaling%20and%20Performance%20Engineering%20Part%201/21.1%20Scaling%20and%20Performance%20Engineering%20Part%201.md)
- [Object Storage Part 1](../backend-from-first-principles/23%20Object%20Storage%20Part%201/23%20Object%20Storage%20Part%201.md)
- [DevOps for Backend Engineers](../backend-from-first-principles/30%20DevOps%20for%20Backend%20Engineers/30%20DevOps%20for%20Backend%20Engineers.md)

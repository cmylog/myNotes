---
tags:
  - backend
  - devops
  - containers
  - kubernetes
  - deployment
created: 2026-11-03
status: complete
---

# 30 DevOps for Backend Engineers

Part of [Backend from First Principles](../README.md) · Previous: [29 Webhooks](../29%20Webhooks/29%20Webhooks.md)

Everything built in this series so far runs on **one machine, over `localhost`**, where no user can reach it. This lesson follows a change from a commit on your laptop to a running, reachable service that **stays up while you keep shipping changes**. That journey is what people call **DevOps**. It covers:

- builds and pipelines
- how containers really work inside the Linux kernel
- running a service on one machine, then on many (Kamal, Kubernetes)
- deployment strategies, GitOps and infrastructure as code
- how teams measure reliability and handle incidents

The goal is a **mental model**, not a full DevOps course.

## Contents

- [1. From localhost to the internet](#1-from-localhost-to-the-internet)
- [2. The old split: development vs operations](#2-the-old-split-development-vs-operations)
- [3. The DevOps movement](#3-the-devops-movement)
- [4. Measuring it: the four DORA metrics](#4-measuring-it-the-four-dora-metrics)
- [5. Speed and stability are not a trade-off](#5-speed-and-stability-are-not-a-trade-off)
- [6. Continuous integration](#6-continuous-integration)
- [7. Branching: Git Flow vs trunk-based development](#7-branching-git-flow-vs-trunk-based-development)
- [8. What a build is](#8-what-a-build-is)
- [9. Deployment pipelines](#9-deployment-pipelines)
- [10. GitHub Actions](#10-github-actions)
- [11. Cloud credentials: repository secrets vs OIDC](#11-cloud-credentials-repository-secrets-vs-oidc)
- [12. Versioning a deployment](#12-versioning-a-deployment)
- [13. Ship the environment, not just the code](#13-ship-the-environment-not-just-the-code)
- [14. Containers vs virtual machines](#14-containers-vs-virtual-machines)
- [15. Namespaces: what a process can see](#15-namespaces-what-a-process-can-see)
- [16. A container in about 76 lines](#16-a-container-in-about-76-lines)
- [17. Control groups: what a process can use](#17-control-groups-what-a-process-can-use)
- [18. Layered file systems and OverlayFS](#18-layered-file-systems-and-overlayfs)
- [19. What a container image really is](#19-what-a-container-image-really-is)
- [20. Dockerfiles and the build cache](#20-dockerfiles-and-the-build-cache)
- [21. Multi-stage builds](#21-multi-stage-builds)
- [22. Registries](#22-registries)
- [23. Who actually starts the container](#23-who-actually-starts-the-container)
- [24. The OCI standards](#24-the-oci-standards)
- [25. What makes a good image](#25-what-makes-a-good-image)
- [26. Buildpacks and Nixpacks](#26-buildpacks-and-nixpacks)
- [27. Running on one machine](#27-running-on-one-machine)
- [28. Free HTTPS: ACME and Let's Encrypt](#28-free-https-acme-and-lets-encrypt)
- [29. Several machines with Kamal](#29-several-machines-with-kamal)
- [30. Snowflakes vs immutable infrastructure](#30-snowflakes-vs-immutable-infrastructure)
- [31. Orchestration and Kubernetes' architecture](#31-orchestration-and-kubernetes-architecture)
- [32. Pods and labels](#32-pods-and-labels)
- [33. ReplicaSets, Deployments, Services and Ingress](#33-replicasets-deployments-services-and-ingress)
- [34. ConfigMaps, Secrets and resource limits](#34-configmaps-secrets-and-resource-limits)
- [35. Rolling updates](#35-rolling-updates)
- [36. Probes: readiness, liveness, startup](#36-probes-readiness-liveness-startup)
- [37. Scaling and autoscaling](#37-scaling-and-autoscaling)
- [38. Do you need Kubernetes?](#38-do-you-need-kubernetes)
- [39. Continuous delivery vs continuous deployment](#39-continuous-delivery-vs-continuous-deployment)
- [40. Deployment strategies](#40-deployment-strategies)
- [41. GitOps](#41-gitops)
- [42. Environments: preview environments and promotion](#42-environments-preview-environments-and-promotion)
- [43. Infrastructure as code](#43-infrastructure-as-code)
- [44. Terraform state](#44-terraform-state)
- [45. Drift](#45-drift)
- [46. SLIs, SLOs and SLAs](#46-slis-slos-and-slas)
- [47. Error budgets](#47-error-budgets)
- [48. On-call and paging](#48-on-call-and-paging)
- [49. Incident response](#49-incident-response)
- [50. Postmortems and blameless culture](#50-postmortems-and-blameless-culture)
- [51. Operating principles and chaos engineering](#51-operating-principles-and-chaos-engineering)
- [52. The software supply chain](#52-the-software-supply-chain)
- [53. Closing: a map, not the territory](#53-closing-a-map-not-the-territory)

---

## 1. From localhost to the internet

Requests, handlers, the database: everything so far has run on **your machine**, served over `localhost`. Users can't reach it.

This lesson answers two questions:

1. How does that backend become **reachable over the internet**?
2. How does it **keep running** while you push changes every day?

The path from **commit → running public service** is what people mean by **DevOps**, a merge of two words: **Dev**elopment and **Op**eration**s**.

The road ahead:

- what a build is
- how containers work at the system-call level
- running a fleet of machines for thousands or millions of users
- getting every change live **with no human steps and no downtime**
- describing infrastructure as files that become real infrastructure

---

## 2. The old split: development vs operations

Traditionally, in mid-size and large companies, there were two teams with different jobs:

| | **Development** | **Operations / infrastructure** |
|---|---|---|
| Who | Backend, frontend and test engineers: everyone who writes code | People who set up servers, deploy, and watch for downtime and alerts |
| Measured by | **How fast** features reach production | **How rarely** production goes down |
| Wants | **More** deployments | **Fewer** deployments, since each one adds risk ("entropy") |

This is a **conflict of interest**, and it created constant friction:

- When production broke, developers said "it's the machines" and ops said "it's your code".
- Because every release needed everyone in sync, releases slowed to **once a week or once every two weeks**.

---

## 3. The DevOps movement

Teams started trying solutions, scaling up what worked, and writing it down. That collection of ideas became the **DevOps movement**: practices for streamlining **development and deployment** together. Some of them:

- **Infrastructure as code** instead of hand-configuring each server (section 43).
- **Shared version control** (Git and GitHub) for both the code **and** the infrastructure configuration.
- **One command to build** and **one command to deploy**, not a long manual checklist.
- **Feature flags**: turn features on or off from a central place (a database, an edge cache, …) **without redeploying**.
- **Shared observability**: logs, metrics and alerts (CPU, memory, errors) are visible to developers too, not just ops, so developers can see how their code behaves in production (see [lesson 18](../18%20Logging%2C%20Monitoring%20and%20Observability/18%20Logging%2C%20Monitoring%20and%20Observability.md)).

**The common thread: make deployment small, cheap and boring.**

- **Small and cheap** means one command, one button, merging to a branch, or clicking "Run". It should take seconds to start, not two or three hours of checking and preparing.
- **Boring** means it's no big deal, so people happily deploy **many times a day**.

---

## 4. Measuring it: the four DORA metrics

**DORA** (DevOps Research and Assessment) has surveyed tens of thousands of teams over many years. It tracks **four numbers**:

| Kind | Metric | Meaning | Example |
|---|---|---|---|
| Speed | **Change lead time** | Time from a commit being merged to it being **live in production** | Merged at 9:00, live at 11:00 → **2 hours** |
| Speed | **Deployment frequency** | How often you deploy to production | |
| Stability | **Change failure rate** | % of deploys that cause a failure in production | 4 bad deploys out of 100 this month → **4%** |
| Stability | **Failed deployment recovery time** | How long it takes to recover when a deploy fails | |

**The 2024 results:**

| Group | Deploys | Lead time | Failure rate | Recovery |
|---|---|---|---|---|
| **Top** (~20% of teams) | On demand | **< 1 day** | **~5%** | **< 1 hour** |
| **Bottom** | Once every **1–6 months** | | **~40%** | **About a week** |

---

## 5. Speed and stability are not a trade-off

The surprise is that **the teams that deploy most often are also the most stable**. That contradicts the old ops instinct that "more deploys = more risk". **Speed and stability aren't a trade-off; good practices give you both.**

**Why?** Compare what a single deploy contains:

| | Deploy once a month | Deploy every change |
|---|---|---|
| Contents | A month of work from 10–20 people, maybe **~200 commits** | **One change** from one person, written an hour or a day ago |
| When it breaks | Which of 200 commits did it? Finding out can take **a day** | Obvious: it's the one change |
| The fix | Another big, risky deploy | A small fix |
| Author's memory | Long forgotten | **Still fresh**, so the fix is faster |

**Rule of thumb: make deployments as frequent and as small as possible.**

---

## 6. Continuous integration

**Continuous integration (CI):** every developer merges their work into **one shared branch at least once a day**, and **every merge** is checked by an **automated build that runs all the tests**.

- People often say "CI" to mean the **server** that runs tests on each push.
- Strictly, CI is the **practice**, and the server is just the **tool** that enforces part of it. The server can check that a merge passes the tests, but it **can't make people merge often**.

**Why at least once a day?**

| Long-lived branches                                                                                                               | Daily merges                                                                        |
| --------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------- |
| Two engineers each work on a feature branch for **three weeks**                                                                   | Each engineer merges small changes every day                                        |
| The branches drift far apart, so merging takes **hours** of conflict resolution, with a real risk of breaking each other's intent | You only compare against **one day** of other people's changes                      |
|                                                                                                                                   | Conflicts are rare, small, and fixed in minutes while everyone remembers their work |

---

## 7. Branching: Git Flow vs trunk-based development

A long-debated question: which **branching model** should you use?

**Git Flow** (a very popular and still common model):

- a `develop` branch
- `release/*` branches
- `hotfix/*` branches
- `main` (or `master`), which holds only finished releases

Ten years after publishing it, **its own author** added a note: for **web apps that ship continuously, use something simpler**.

- Git Flow suits software that ships **versions people install** (desktop and mobile apps). There you must keep supporting v2 while building v3.
- A web backend has **one version in production**: the latest. It doesn't need parallel release lines.

**Trunk-based development** (the more modern choice for web services):

- There is **one main branch** (the "trunk").
- **Short-lived feature branches** last a day or two, are merged into `main`, then **deleted**.
- **Every release comes from `main`.**

**What about a feature that takes 2–3 weeks?** Merge it in small pieces anyway, deploy them, and keep the unfinished feature **hidden behind a feature flag**. The code is in production, but users can't reach it.

---

## 8. What a build is

A **build** transforms source code into something **runnable**:

1. **compile** the code
2. **download dependencies**
3. **package** everything into an **artifact** (a binary or executable)

**A good build is reproducible** (compare [factor 2](../27%20The%20Twelve-Factor%20App/27%20The%20Twelve-Factor%20App.md#6-factor-2-dependencies) and [factor 5](../27%20The%20Twelve-Factor%20App/27%20The%20Twelve-Factor%20App.md#10-factor-5-build-release-run) in lesson 27):

- It must **not depend on whatever happens to be installed** on the build machine.
- It **declares its own compiler version** and the **exact versions of its dependencies**.
- The same source plus the same build configuration should produce the **same output, ideally byte-for-byte**, every time.
- The **lock file** is the input list that makes this possible.

| Language | Reproducible build |
|---|---|
| Go | `go build` with a **pinned Go version** and a committed **`go.sum`** (never gitignored) that fixes the exact dependencies |
| Node.js | **`npm ci`** with the committed **`package-lock.json`** |

**Stamp the commit into the artifact.** Builds usually embed the **commit hash** they were built from, so you can ask a **running server** which commit it is running.

---

## 9. Deployment pipelines

A **deployment pipeline** combines build and tests into a **sequence of stages** that code passes through, ending with production.

**Order the stages from fast and cheap to slow and expensive:**

1. **Compile + unit tests.** This takes minutes. If it fails, **stop immediately** and tell the developer, so they can fix it while it's fresh.
2. **Slower checks:**
   - integration tests against **real databases** (see [lesson 26](../26%20Testing%20for%20Backend%20Engineers/26%20Testing%20for%20Backend%20Engineers.md#17-databases-test-against-the-real-thing))
   - deploying to a **staging** environment
   - maybe some manual checks
3. **Production.**

---

## 10. GitHub Actions

**GitHub Actions** is one of the most widely used pipeline tools. It has five key terms:

| Term | Meaning |
|---|---|
| **Workflow** | A **YAML file** committed in **`.github/workflows/`**. It defines when to run and what to run. |
| **Event** | What triggers it: a **push**, a **pull request**, a **schedule**, or a **manual click** |
| **Job** | A set of steps that runs on **one machine**. Jobs can run **in parallel** or **wait for each other**. |
| **Runner** | That machine: a **fresh virtual machine** from GitHub, discarded after the job (you can also **self-host** runners) |
| **Step** | One command or reusable **action** inside a job |

The runner is **fresh every time**, so everything must be installed from scratch or restored from a cache. That's why every workflow **starts with a checkout** step.

```yaml
# illustrative workflow with the same shape as the demo
name: ci
on: [push]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-go@v5
        with: { go-version-file: go.mod }
      - run: go test ./...
  build:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-go@v5
        with: { go-version-file: go.mod }
      - run: go build -o app ./cmd/app
      - uses: actions/upload-artifact@v4
        with: { name: app, path: app }
  image:
    needs: [test, build]
    runs-on: ubuntu-latest
    steps:
      - run: echo "build and push the container image here"
```

> [!example] Demo (shown in the lesson)
> A push triggered a workflow with three jobs:
> - **test**: on a fresh Linux runner, check out the code, set up Go, run the tests
> - **build**: wait for test, build the binary, upload it as an artifact
> - **image**: wait for both (covered later)
>
> The run page listed the produced artifact with its **size and digest**.

---

## 11. Cloud credentials: repository secrets vs OIDC

At some point the pipeline must touch **your cloud**: push an image, deploy to a machine or cluster. The pipeline runs on **GitHub's** infrastructure and your cloud is a **different company**, so it needs **credentials**.

**The old way: repository secrets.**

- You store API keys in the repository's secret store and reference them from workflows. They are never printed in logs.
- **But:**
  - **every job and action** in the repo can read them
  - they are **long-lived**: if one leaks, anyone can use it **from anywhere** until someone **rotates** (replaces) it

**The better way: OIDC (OpenID Connect).**

1. When a job starts, GitHub's identity provider issues a **short-lived, signed token** (a JSON document) that says "this is a job in **this repo**, on **this branch**, in **this workflow**".
2. Ahead of time, you configured the cloud (e.g. **AWS**) to **trust GitHub-signed tokens**, but only when the claims say **this repo** and **the main branch**.
3. The job presents the token. AWS checks the signature and the claims, then returns **temporary credentials**.
4. Those credentials **expire when the job ends**, so they're useless anywhere else.

No permanent cloud key is stored in the repo at all. (Compare secrets handling in [lesson 27](../27%20The%20Twelve-Factor%20App/27%20The%20Twelve-Factor%20App.md#8-secrets-are-environment-variables-enough).)

---

## 12. Versioning a deployment

**For libraries**, versions exist **for your users**. The convention is **semantic versioning**, `MAJOR.MINOR.PATCH`:

| Bump | When |
|---|---|
| **Patch** | A bug fix with no behaviour change |
| **Minor** | A new feature that breaks nothing existing |
| **Major** | A **breaking** change |

**For a deployed service**, users are just HTTP clients. They don't care about the deployment's version. (This is different from **API route versioning**; see [lesson 06](../06%20Routing/06%20Routing.md#7-route-versioning-and-deprecation).) The version is **for you**, so instead of semver you use the **commit hash** of `main`, sometimes plus a **build ID**:

- The **artifact** contains the commit hash.
- The **container image** is **tagged** with it.
- The **running service** exposes it, e.g. via a health or info endpoint. After a deploy you can check that the latest commit is really live.

```go
// illustrative: a version injected at build time
// go build -ldflags "-X main.commit=$(git rev-parse --short HEAD)"
var commit = "dev"

func versionHandler(w http.ResponseWriter, r *http.Request) {
    fmt.Fprintf(w, `{"commit":%q}`, commit)
}
```

---

## 13. Ship the environment, not just the code

You have an artifact and a pipeline. **What exactly do you ship?**

**"It works on my machine"** (illustrative failures):

- You build a Go binary and copy it to the server, where it **fails**. The server has:
  - an **older system library**, or
  - a **different certificate store**, or
  - **no time zone database**
- Your Node.js code uses a **Node 22** feature, but the server has **Node 18**.

**The fix: ship the environment too.** Not the whole operating system, but everything your process needs:

- the **runtime**
- the **libraries**
- the **files**
- all at **exact versions**

These are packaged as one unit that **behaves the same** on your laptop, a data-centre server, or a rented VPS.

That unit is a **container**: a **process that has its own file system** and sees only the small part of the machine it needs.

---

## 14. Containers vs virtual machines

A common misconception is that a container is just a small virtual machine. **It isn't.**

| | **Virtual machine (VM)** | **Container** |
|---|---|---|
| What it is | Virtualisation software **partitions the hardware**: virtual CPUs, disks, and so on | An **ordinary process** on the host |
| Kernel | **Its own kernel** (the core of the operating system) | **Shares the host's kernel** |
| Isolation | **Very strong**: the host and hypervisor keep VMs completely apart | Provided by **kernel features** (namespaces, cgroups) |
| Cost | **Heavy**: a full OS, GBs of RAM, slow boot, its own disk | **Light**: starts like a process |

**A container is just a process.** Run `ps` on a Linux host and the container's process appears in the list like any other.

**What makes it a container is special treatment from the host kernel.** The kernel gives the process its own **view** of the machine, an illusion of being alone:

- its own **process IDs**
- its own **hostname**
- its own **file system root**
- its own **network interfaces**
- **limits** on memory and CPU

Three Linux kernel features make this possible:

1. **namespaces**
2. **control groups (cgroups)**
3. a **layered file system**

---

## 15. Namespaces: what a process can see

A **namespace** wraps a **global resource** of the machine so that a group of processes sees **its own copy** of it.

The OS normally has one global set of:

- process IDs (visible with `ps`)
- hostnames
- mount points
- network settings

Namespaces give a container its own private version of each.

**Linux has eight namespace types:**

| Namespace | Gives the container its own… |
|---|---|
| **PID** | Process list. It sees only its own processes, and **the first one is PID 1**. It can't see or touch anything outside. |
| **UTS** | **Hostname** |
| **Mount** | Table of **mount points** |
| **Network** | Interfaces, ports and routing table. **Two containers can both listen on port 80.** |
| **IPC** | Inter-process communication objects |
| **User** | User and group ID mappings (root inside ≠ root outside) |
| **Cgroup** | View of the cgroup hierarchy |
| **Time** | Certain clocks |

Only the kernel can create namespaces. Programs ask it to through **system calls**:

| System call | Does |
|---|---|
| **`clone`** | Creates a new process; with the right flags it starts **in new namespaces** |
| **`unshare`** | Moves the **calling** process into new namespaces |
| **`setns`** | **Joins an existing** namespace |

Every container tool (Docker, Kubernetes) ultimately uses these three calls.

---

## 16. A container in about 76 lines

> [!example] Demo (shown in the lesson): "Containers from Scratch"
> A Go program of about 76 lines, from **Liz Rice**'s well-known talk *Containers from Scratch*. It **runs itself twice**.
>
> **Parent:**
> - starts a child with **three clone flags**: new **UTS**, new **PID** and new **mount** namespaces
> - the command it runs is **its own binary with the argument `child`**
>
> **Child (now PID 1 in its namespace):**
> 1. sets its **hostname** to `container`, which only its UTS namespace sees
> 2. **changes its root** (chroot) to a folder holding an **Ubuntu file system**, so `/` now means that folder
> 3. **mounts a fresh `/proc`**, so `ps` reads the new PID namespace
> 4. runs the requested command: a **shell**
>
> **Result:**
> - Inside, `hostname` prints `container`, `ps` shows only a few processes (PID 1 is the program itself), and the files are Ubuntu's.
> - On the host, `ps` shows that same shell as an **ordinary process with a normal host PID**.

Roughly the important lines (simplified sketch):

```go
// parent
cmd := exec.Command("/proc/self/exe", append([]string{"child"}, args...)...)
cmd.SysProcAttr = &syscall.SysProcAttr{
    Cloneflags: syscall.CLONE_NEWUTS | syscall.CLONE_NEWPID | syscall.CLONE_NEWNS,
}

// child
syscall.Sethostname([]byte("container"))
syscall.Chroot("/path/to/ubuntu-fs")
syscall.Chdir("/")
syscall.Mount("proc", "proc", "proc", 0, "")
// ...then exec the shell
```

---

## 17. Control groups: what a process can use

Namespaces control what a process can **see**, not how much it can **use**. A container that sees only its own processes could still **eat all the host's memory**.

**Control groups (cgroups)** limit resource use. They are surprisingly simple:

- The kernel exposes a file system at **`/sys/fs/cgroup`**.
- **Create a folder** there and you have a new group.
- Inside are **plain files**:

| File | Meaning |
|---|---|
| `memory.max` | Memory limit **shared by every process** in the group |
| `cpu.max` | CPU quota |
| `pids.max` | Maximum number of processes |
| `cgroup.procs` | **Write a PID here** to put that process in the group |

**How Kubernetes uses this:** "this container has a **512 MB** memory limit" means the **kubelet** writes that number into `memory.max`. If the process goes over, the kernel's **OOM (out-of-memory) killer** kills it, and you see the famous **`OOMKilled`** status.

> [!example] Demo (shown in the lesson)
> The demo showed the container's cgroup and its memory limit. A program kept allocating memory: the memory column **climbed up to the limit, then the process vanished**. The kernel had killed it, and the **kernel log** showed the exact reason.

---

## 18. Layered file systems and OverlayFS

The toy container chrooted into a folder holding about **100 MB** of Ubuntu files. Must every container **copy** 100 MB? **No.** Container file systems are built from **layers**.

- A **layer** is a **tarball of changes**, like a zip file saying "these files were added, these modified, these deleted".
- An **image** is a **stack of layers**.
- At run time, the kernel stacks the layers using **OverlayFS** (on Linux):
  - It takes several **lower directories (read-only)** and one **upper directory (writable)**.
  - It presents them as **one merged view**.
  - **Read:** the file comes from the **topmost layer** that has it.
  - **Write:** the file is first **copied up** into the upper layer, and the write happens there (**copy-on-write**). Lower layers **never change**.

**Consequences:**

- **10 containers from the same image share every read-only layer.** Each gets only a **thin writable layer** of its own.
- If a container writes a file and then stops, **the file is gone**, because the upper layer is discarded.
- So a container's file system is **disposable**. Anything that must survive goes **elsewhere**: a database, object storage, or a volume (see [factor 6](../27%20The%20Twelve-Factor%20App/27%20The%20Twelve-Factor%20App.md#11-factor-6-processes) and [lesson 23](../23%20Object%20Storage%20Part%201/23%20Object%20Storage%20Part%201.md#3-problem-1-the-servers-disk-is-ephemeral)).

---

## 19. What a container image really is

**What is a blob?** Roughly, a **blob** is a chunk of binary data treated as one opaque whole: a PDF, a video, a compressed layer. Unlike a text file, you can't meaningfully read or edit it piece by piece; it only makes sense as a whole.

A container image is **a few JSON documents plus a set of blobs**:

| Part | What it is |
|---|---|
| **Layer blobs** | The layer tarballs, each identified by the **SHA-256 hash** of its bytes (its **digest**) |
| **Config** | JSON listing the layers **in order** and the start settings: **command, environment variables, working directory, ports**. These are the things you write in a Dockerfile. |
| **Manifest** | JSON pointing to the **config and each layer** by size and digest |

The image's **identity** is the **hash of its manifest**.

**Why hashes everywhere?**

- **Sharing:** two images with the same base layer share it by hash. The **registry stores it once**, and machines download it once.
- **Caching:** change one Dockerfile line and only the layers **after** it change. Earlier layers keep the same hash.
- **Tags are pointers:** `ubuntu:24.04` or `myapp:v2.3.1` is a human-friendly name **pointing to a digest**.

**Analogy:** an image is like a **Git commit for a file system**.

> [!example] Demo (shown in the lesson)
> An image inspector showed the layers:
> - the **base** layer
> - a layer adding **certificates**
> - a layer adding the app **binary (11 MB)**
>
> Selecting a layer showed exactly which files it changed.

---

## 20. Dockerfiles and the build cache

A **Dockerfile** is the **recipe** that produces the layers. Each instruction that changes the file system creates **one layer**:

| Instruction | Does |
|---|---|
| `FROM` | Picks the **base image** |
| `COPY` | Adds files |
| `RUN` | Runs a command, e.g. installing packages |

**The cache:**

- The builder caches each layer by **its instruction and inputs**.
- Cache is reused **from the top down until the first instruction whose inputs changed**.
- **Everything after that is rebuilt.** So **instruction order matters a lot**.

| ❌ Slow order | ✅ Fast order |
|---|---|
| `COPY . .` (all source) → install dependencies | Copy **only the dependency manifest** (`package.json`, `go.mod`, `Cargo.toml`, `requirements.txt`) → install dependencies → `COPY . .` |
| Every code change invalidates the copy, so **all dependencies reinstall** on every build | Code changes **100 times a day**, but dependencies rarely change. Only the last layers rebuild, so builds are **much faster**. |

---

## 21. Multi-stage builds

For **compiled languages** (Go, Rust) you can go further with a **multi-stage build**:

- **Stage 1** has the **compiler** and builds the binary.
- **Stage 2** starts from a **tiny base image** and **copies in only the binary**.

The compiler and build-only dependencies never reach the final image, so it becomes **much smaller**. Everything the program needs at run time is already inside the binary.

```dockerfile
# illustrative
FROM golang:1.23 AS build
WORKDIR /src
COPY go.mod go.sum ./
RUN go mod download                 # cached unless dependencies change
COPY . .
RUN CGO_ENABLED=0 go build -o /app ./cmd/app

FROM gcr.io/distroless/static:nonroot
COPY --from=build /app /app
USER nonroot
ENTRYPOINT ["/app"]
```

---

## 22. Registries

A **registry** is where images live: you **push** after building and **pull** before running.

**Why is it needed?** The build stage and the run stage may happen on **different machines**. An artifact left on the build machine is invisible to the run machine. So: build → **push to the registry** → the run machine **pulls**.

A registry is an **HTTP server** holding two kinds of objects:

| Object | Fetched by |
|---|---|
| **Blobs** (layers, config) | Their **digest** |
| **Manifests** | A **tag** or a digest |

**Push:**

1. Upload every layer blob the registry **doesn't already have**. It knows by hash.
2. Upload the config.
3. Upload the manifest.

**Pull:**

1. Download the manifest.
2. Read the list of layer digests.
3. Fetch **only the layers missing locally**.

That's why pulling a new version after a small code change takes **seconds**: the base and dependency layers are already there, and only the last layer is new.

**Examples:**

- Docker Hub
- GitHub's container registry
- the registries of AWS, GCP and Azure
- your own registry (which can itself run in a container)

---

## 23. Who actually starts the container

When you type `docker run`, the `docker` command doesn't make the system calls. It's only a **client**:

```
docker (CLI)
   │  talks over a socket
   ▼
dockerd  (Docker daemon)
   ▼
containerd  (manages image & container life cycles: pulls layers, sets up the overlay mount,
   │          keeps the process running)
   ▼
runc  (reads a JSON description of the container, makes the clone/unshare calls,
       writes cgroup files, changes root, execs the process, then exits)
   │
   └── a tiny "shim" stays behind as the container's parent process
```

> [!example] Shown in the lesson
> runc's source code: the C file that creates namespaces in **three stages**. The parent clones a child, the child reads the flags, then it **unshares** into the new namespaces. These are the **same system calls** as the 76-line toy.

---

## 24. The OCI standards

Why so many separate programs instead of one? Because of a standard. The **Open Container Initiative (OCI)** defines three things:

1. **Image spec**: how an image is laid out
2. **Runtime spec**: how a runtime is told to run it
3. **Distribution spec**: how a registry serves it

**Result:** an image built with Docker runs on a cluster **with no Docker at all**. For example, Kubernetes talks **directly to containerd** through an interface called the **CRI** (Container Runtime Interface), and containerd uses runc.

---

## 25. What makes a good image

| Property | Why |
|---|---|
| **Small** | Fewer files to patch, less to download on each deploy |
| **One process** | The container starts **only your service**: no init system, no cron, nothing else |
| **Non-root** | The process runs as an **unprivileged user**, so a bug in your code is less likely to become a breach of the host |
| **Pinned** | A **specific base image version**, never `latest`, so builds are reproducible next week or next year |
| **Scanned** | Base images and packages get **new known vulnerabilities every week**. A **scanner** reads the image's package list and matches it against published vulnerabilities, telling you what to update or drop. This matters more than ever given recent supply-chain attacks (section 52). |

> [!example] Shown in the lesson
> A scanner read the image's package list and matched it against published vulnerabilities.

---

## 26. Buildpacks and Nixpacks

**Buildpacks**, and newer tools like **Nixpacks**, **build an image without a Dockerfile**:

1. They **detect the language** from files like `package.json`, `go.mod`, `requirements.txt` or `Cargo.toml`.
2. They apply an **optimised, ready-made recipe** for that runtime.

Platforms such as **Render** and **Railway** (platform-as-a-service hosts that deploy straight from a GitHub commit) use these, so you can focus on code rather than infrastructure.

---

## 27. Running on one machine

Start simple. On a Linux machine, **running a service** means three things:

1. **A process** that the OS starts at boot and **restarts whenever it dies**
2. **A reverse proxy** in front of it, on port **80** / **443** (HTTPS). It **terminates TLS** and forwards requests to the service's port.
3. **Logs** going somewhere you can read them

**1. systemd** is the **init system** on every mainstream Linux distribution. A **unit file** says what to run, as which user, and to **restart on failure**:

```ini
# illustrative: /etc/systemd/system/taskboard.service
[Unit]
Description=Task board API
After=network-online.target docker.service

[Service]
User=app
ExecStart=/usr/bin/docker run --rm --name taskboard -p 127.0.0.1:8080:8080 registry.example.com/taskboard:3f9c2ab
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
```

- With containers, the process in the unit file is the **`docker run` command** itself.
- The process's standard output goes to the **journal**. Read it with **`journalctl -u <unit>`** (compare [factor 11: logs as a stream](../27%20The%20Twelve-Factor%20App/27%20The%20Twelve-Factor%20App.md#17-factor-11-logs)).
- If the process exits, systemd starts it again after a short delay.

**2. The reverse proxy** is **Nginx** or **Caddy**. The request path is:

1. Your domain's DNS record points to the machine's IP.
2. The **firewall** allows only **80/443**.
3. The reverse proxy receives the request.
4. It forwards to your process.

---

## 28. Free HTTPS: ACME and Let's Encrypt

The reverse proxy needs a **certificate** to serve HTTPS (see [lesson 05](../05%20HTTP%20for%20Backend%20Engineers/05%20HTTP%20for%20Backend%20Engineers.md#14-ssl-tls-and-https)). Getting one used to be tedious. Now it is fully automated:

- **ACME** is a **protocol** for getting certificates without a human.
- **Let's Encrypt** is a **free certificate authority** that runs ACME at scale.

**The flow:**

1. Your server's **ACME client** generates a key and asks: "I want a certificate for `api.example.com`."
2. The authority answers with a **challenge**: "put this random token at this URL on **port 80**", or "publish it as this **DNS record**".
3. The client completes the challenge.
4. The authority **fetches the token from several places on the internet**. Then it believes you **control the domain**.
5. The client sends a **signing request**. The authority signs it and the **certificate** comes back.

**Short lifetimes on purpose:**

- Certificates are valid for **90 days**.
- Clients **renew automatically around day 60**.
- If a key is stolen, it is only useful for **a few weeks**.

**Caddy** has all of this built in: give it a domain, and it gets and renews certificates by itself.

> [!example] Demo (shown in the lesson)
> 1. A DNS record pointed to the machine's IP.
> 2. The Caddy config named the domain and the port to forward to.
> 3. When Caddy started, its logs showed it **requesting a certificate**, **answering the challenge on port 80**, and receiving the **issued certificate**.
> 4. Requests from outside then showed the certificate's **issuer and expiry date**.

---

## 29. Several machines with Kamal

As users grow, you scale **horizontally**: **more machines**, not a bigger one (see [lesson 21.1](../21.1%20Scaling%20and%20Performance%20Engineering%20Part%201/21.1%20Scaling%20and%20Performance%20Engineering%20Part%201.md#12-horizontal-scaling)).

With, say, **three machines**, deploying gets harder. On every machine you must:

1. build or pull the image
2. start the new version
3. stop the old version
4. do it all with **zero downtime**, so no user ever gets a `500`

**Kamal** automates this over **SSH** from your own machine:

1. It connects to each host over SSH and **installs Docker** if needed.
2. It logs in to the registry, **builds** the image and **pushes** it.
3. On each host it **pulls** the new image and **starts the new container while the old one is still running**.
4. It waits until the new container is **healthy**, checked through an **unauthenticated `/health` or `/status` endpoint** that returns `200`.
5. It tells the **reverse proxy** to send traffic to the new container.
6. It **stops the old container**.

---

## 30. Snowflakes vs immutable infrastructure

Everything so far treats each machine as **precious**: someone maintains it, patches it and repairs it. Over time it becomes **unique**, a **snowflake server** (see [lesson 27](../27%20The%20Twelve-Factor%20App/27%20The%20Twelve-Factor%20App.md#3-where-it-came-from-the-snowflake-server-era)).

- Only one or two people know how to fix it.
- When they're away or leave, the knowledge goes with them.

**The lessons:**

- **Never configure servers by hand.** Use automated, code-first setups.
- **Never SSH into one of four servers to "just change something".** Change the code or config and **redeploy everything**. Otherwise that server **drifts** from the others.

**Immutable infrastructure:** a server is **never modified after it starts**; it is only **replaced** by a new one.

**Containers made this cheap.** The unit you replace is no longer a whole machine with its OS and configuration, just a **container image**.

Everything from here on (clusters, orchestration) assumes **servers are cheap, replaceable and never modified after starting**.

---

## 31. Orchestration and Kubernetes' architecture

Now there are **40 containers on 10 machines**. New questions appear:

- **Which container runs on which machine?**
- **A machine dies.** Who notices and starts replacements elsewhere?
- **Traffic doubles.** Who starts more copies?
- **A new version.** Who replaces 40 old containers with 40 new ones, in the right order, with no downtime?

The program that answers these questions is an **orchestrator**. The best known is **Kubernetes**, the open-source descendant of the system Google ran internally for years (Borg), so many real-world problems were solved before it was ever public.

**Declarative, not imperative:**

- You don't tell Kubernetes **what to do**. You describe **the end state you want**, and it works out the steps.
- For example: "I want **three copies** of this image, listening on this port, with this much memory."

**The parts:**

| Component | Role |
|---|---|
| **API server** | The front door. It stores your desired state and is the **only** component that talks to the store. |
| **etcd** | The store: a well-known **distributed key-value store** |
| **Controllers** | Programs that **compare what you asked for with what exists** and fix the difference. You want 3 and only 2 run, so it starts one. A machine dies and you're back to 2, so it starts another. |
| **Scheduler** | A controller that **picks a machine** for each new pod |
| **Controller manager** | Runs the built-in controller loops |
| **kubelet** | The **agent on every machine (node)**. It asks the API server what should run there and makes it happen through the container runtime. |
| **kube-proxy** | Handles **networking for Services** on each node |

The first group is the **control plane**. The machines that run your containers are the **nodes**.

```
              you ──► kubectl apply ──► API server ◄──► etcd
                                           ▲
                    scheduler, controllers ┘   (watch & reconcile)
                                           │
              node 1: kubelet + kube-proxy + containerd ── pods
              node 2: kubelet + kube-proxy + containerd ── pods
```

---

## 32. Pods and labels

The basic unit in Kubernetes is the **pod**, not the container.

- A pod is **one or more containers** that run **together on one machine**, sharing a **network namespace** (the same `localhost`) and **volumes**.
- Most pods hold **one container: yours**.
- The extra layer exists because sometimes a process needs a **helper** (a "sidecar"), for example:
  - a **log shipper** reading the same files
  - a **proxy** sharing the same localhost

**Pod facts:**

- The pod is the unit that gets **scheduled**, gets an **IP address**, and gets **killed**.
- Every pod has **its own IP**, so two pods can both listen on port 80.
- Pods are **never created by hand**. Everything is declarative and lives in config files.
- When a pod's machine dies, the pod is **gone for good**. It is replaced, never revived.

**Labels** are key-value pairs such as `app=api` or `version=v2`. They are used to **group and select** pods.

---

## 33. ReplicaSets, Deployments, Services and Ingress

Three objects turn pods into a running service:

| Object | Job |
|---|---|
| **ReplicaSet** | A controller that keeps **N pods** running from a pod template |
| **Deployment** | **Owns** ReplicaSets. Change the template (e.g. a new image) and it **creates a new ReplicaSet** and **shifts the count** from old to new. **You write Deployments**; you never touch ReplicaSets directly. |
| **Service** | A **fixed name and address** for a group of pods. Pods are mortal and their IPs keep changing, but a Service has a **stable virtual IP and DNS name**. It forwards to the pods matching its **selector** (labels). Other services in the cluster call it by name. |

**Getting internet traffic in:**

- An **Ingress**, or its newer replacement the **Gateway API**, maps a **hostname + path** to a Service.
- A controller programs an actual **load balancer** to do it.

**The full picture:**

```
domain ──► load balancer ──► Service ──► pods
           (stable)          (stable)    (replaced on every deploy)
```

```yaml
# illustrative
apiVersion: apps/v1
kind: Deployment
metadata: { name: api }
spec:
  replicas: 3
  selector: { matchLabels: { app: api } }
  template:
    metadata: { labels: { app: api } }
    spec:
      containers:
        - name: api
          image: registry.example.com/api:3f9c2ab
          ports: [{ containerPort: 8080 }]
---
apiVersion: v1
kind: Service
metadata: { name: api }
spec:
  selector: { app: api }
  ports: [{ port: 80, targetPort: 8080 }]
```

---

## 34. ConfigMaps, Secrets and resource limits

**Configuration** (see [lesson 17](../17%20Configuration%20Management/17%20Configuration%20Management.md)):

- A **ConfigMap** is a set of key-value pairs that a pod mounts as **environment variables or files**. It is for **non-sensitive** values.
- A **Secret** has the same structure, but is meant for **credentials and API keys**. It is only given to pods that **explicitly ask** for it.

**Resources** are declared per container:

| Setting | Meaning |
|---|---|
| **request** | Amount **reserved** for you on a machine. The scheduler uses it to place pods. |
| **limit** | The **hard cap** you can't exceed |

**These are cgroups underneath** (section 17):

- A **512 MB memory limit** is written to **`memory.max`**. Exceed it and the kernel kills the container, and the pod shows **`OOMKilled`**. The kubelet then **restarts** it.
- A **CPU limit** becomes a **quota** in **`cpu.max`**.

---

## 35. Rolling updates

When you ship a new image:

1. The Deployment controller creates a **new ReplicaSet** for the new template.
2. It moves pods from old to new in steps, bounded by two settings:

| Setting | Meaning | Default |
|---|---|---|
| **maxSurge** | How many pods **above** the desired count may exist during the change | 25% |
| **maxUnavailable** | How many pods **below** the desired count are allowed during the change | 25% |

**With 3 replicas and the defaults:**

1. Scale the **new** set up by one and **wait until that pod is ready**.
2. Scale the **old** set down by one and wait.
3. Repeat until **new = 3, old = 0**.

**Two safety nets:**

- **Readiness gating.** A new pod gets **no traffic until it reports ready**. A broken image can only **stall the rollout**; it can't take the service down.
- **The old ReplicaSet is kept at 0 replicas, not deleted.** That makes **rollback** easy.

> [!example] Demo (shown in the lesson)
> Three pods of the old version were running when a new image was set.
> - One new pod was created and waited to become ready. Then one old pod started terminating. This repeated, with the pods changing **one at a time**.
> - There were **no errors**. Both versions were live together for about **30 seconds**. That overlap is what makes **zero downtime** possible.

---

## 36. Probes: readiness, liveness, startup

**"Ready"** comes from **your own code**, usually a `/health` or `/status` endpoint that returns `200` when the server can serve.

The kubelet checks it with **probes**: checks it runs on a schedule. A probe can:

- run a command
- `GET` a path
- open a TCP port

| Probe | Question | On failure |
|---|---|---|
| **Readiness** | Should this pod **receive traffic** right now? | The pod is **removed from the Service** (no restart). When it passes again, it is added back. |
| **Liveness** | Is the container **alive** (not stuck)? | After enough failures, the kubelet **kills and restarts** the container |
| **Startup** | Has a **slow-starting** process finished starting? | Holds the other two probes off until startup is done |

> [!warning] Don't put the database in your liveness probe
> Suppose liveness checks something that **calls the database**, and the database gets slow:
> 1. The probe times out, so the kubelet **restarts a perfectly healthy process**.
> 2. Every pod does the same, so you get a **wave of restarts**.
> 3. The restarts and reconnections make the **database even slower**.
>
> **Liveness** should check only "is this process stuck?". **Readiness** should check "can this pod serve right now?". (Compare health checks in [lesson 21.2](../21.2%20Scaling%20and%20Performance%20Engineering%20Part%202/21.2%20Scaling%20and%20Performance%20Engineering%20Part%202.md#4-health-checks) and graceful shutdown in [lesson 19](../19%20Graceful%20Shutdown/19%20Graceful%20Shutdown.md#6-step-1-connection-draining).)

---

## 37. Scaling and autoscaling

With an orchestrator, scaling out is **changing a number**:

1. Set `replicas: 10` in the file (you had 3).
2. The ReplicaSet controller starts **7 more pods**.

That's all.

The **Horizontal Pod Autoscaler (HPA)** changes the number for you:

- It watches **average CPU across the pods**.
- Above your **target**, it adds pods. Below it, it removes them.
- It stays within the **minimum and maximum** you set.

---

## 38. Do you need Kubernetes?

**The creator's opinion, shared by many:** **start small** and add complexity like Kubernetes **as you earn it**, as users and needs grow. Don't default to it from day one.

Starting small means:

- **one machine** with **systemd**, **Docker Compose**, or a **hosting platform**
- or, if you already have real traffic, **several machines with Kamal**

At this point you can **run** a service and **update** it.

---

## 39. Continuous delivery vs continuous deployment

The last stages of the pipeline involve two ideas that are easy to confuse:

| | **Continuous delivery** | **Continuous deployment** |
|---|---|---|
| Meaning | The software is **always in a deployable state**. Every merged change goes through the whole pipeline, and **anyone can press a button** to ship it safely at any moment. | **No button.** Every change that passes all checks **goes to production automatically**, many times a day. |
| Nature | A **technical property** | A **product or business decision** |

- A team can have continuous delivery yet still **choose weekly releases**, for example because customers want a weekly changelog or compliance needs a review.
- You **can't** have continuous deployment **without** continuous delivery.

---

## 40. Deployment strategies

How to replace the old version with the new one:

| Strategy | How | Pros | Cons |
|---|---|---|---|
| **Recreate** | Stop all old instances, then start the new ones | Simplest | A **gap with nothing running**, so **downtime**: errors, blank pages, odd behaviour for users |
| **Rolling update** (the Kubernetes default) | Replace instances **one at a time**, gated by readiness | Zero downtime | **Both versions run at once**, so a request may hit either. Use it only when that is acceptable. |
| **Blue-green** | Two full production environments. **Blue** is live; the new version deploys to **green**, which gets no users. Test green, then **switch the router** to it. If problems appear, **switch back instantly**. | Zero downtime **and** only one live version; instant rollback | **Double the infrastructure cost** while both exist |
| **Canary** | Deploy the new version to **one of 10 pods** and route **~10%** of traffic to it. **Compare metrics** (error rate, latency) with the old version. If they look normal, widen to 20% → 50% → 75% → 100%. If they get worse, route traffic back. | Limits the damage of a bad release | Needs good metrics and traffic routing |
| **Progressive delivery** | **Automated canary**: a controller widens the traffic on a schedule, compares the metrics at each step, and **rolls back automatically** if a check fails | No human watching graphs | More tooling |

The names "blue" and "green" are arbitrary; they're just the convention.

---

## 41. GitOps

So far, **the pipeline pushes to the cluster**. Many large teams use a different model, **GitOps**. It is a **practice**, best defined by its properties:

1. **Declarative desired state.** All Deployments, Services, ConfigMaps and so on are written as **end states** in files.
2. **Stored in Git** (GitHub, GitLab, Bitbucket…), so every change is **versioned, reviewed and reversible**.
3. **Pulled by an agent in the cluster.** The agent pulls the files from Git and keeps applying them.
4. **Self-correcting.** If someone changes the cluster **directly**, the agent **detects the drift and reverts it**. The files are the **single source of truth**.

**In practice:**

- **Every deploy is a pull request** that changes an **image digest**. Merging it **is** the deployment.
- The **pipeline holds no cluster credentials**. It never touches the cluster; it only pushes the image and opens the pull request.
- Common agents are **Argo CD** and **Flux**. They are controllers in their own right.

The creator calls this the **balanced middle ground** between simple setups (systemd, Kamal) and a hand-managed Kubernetes cluster.

---

## 42. Environments: preview environments and promotion

**Environments** are where pipeline stages live: development, staging, production. As in [lesson 27](../27%20The%20Twelve-Factor%20App/27%20The%20Twelve-Factor%20App.md#7-factor-3-config), each is **the same code and the same image with different configuration**.

- **Preview environment:** a temporary environment created **for each pull request**, so reviewers can **try the change live** instead of only reading code. It is **destroyed automatically** when the PR is merged or closed.
- **Promotion:** moving the **same artifact** from one environment to the next, e.g. staging → production. There is often an **approval gate** where a human decides whether it proceeds.

---

## 43. Infrastructure as code

Someone set up the cluster, the EC2 machines, the load balancer, the DNS records and the security groups **by hand**, in the AWS console or CLI. How do we make infrastructure as cheap as deployments?

**The test question:** could you rebuild everything **identically** in a **brand-new cloud account within one hour**?

- **With perfect step-by-step docs**, it's possible but error-prone.
- **Without docs**, it's much harder.
- **Without the person who built it**, it's nearly impossible to reproduce exactly, with every setting and edge case.

**Infrastructure as code (IaC):**

- Machines, networks, permissions and settings are written in **files**.
- The files are **version-controlled** and stored securely.
- Every change is **recorded**.
- A **tool** reads the files and creates that exact infrastructure in a cloud account. Run it any number of times and you get **the same result**.

**Three kinds of IaC tool:**

| Kind | What it does | Typical tool |
|---|---|---|
| **Provisioning** | **Creates** machines, networks and cloud services | **Terraform** (or its fully open-source fork **OpenTofu**) |
| **Configuration management** | **Installs and configures** software on an existing machine from a file or script | **Ansible** |
| **Image baking** | Builds a **machine image** with everything preinstalled, so new machines are ready at boot | **Packer**, with **cloud-init** for first-boot scripts |

**The Terraform workflow:**

1. Write resources as **blocks**.
2. Run **`plan`** to review exactly what will be created or changed.
3. **Approve** it, then run **`apply`**. Terraform calls the cloud's APIs (AWS, GCP, Azure) for you, so you only need to know Terraform.

Terraform went through **licensing changes**. **OpenTofu** is a community fork that does the same job, is fully open source, and isn't owned by one corporation.

```hcl
# illustrative
resource "aws_security_group" "api" {
  name = "api"
  ingress {
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
}
```

---

## 44. Terraform state

**State** is the confusing part:

- When Terraform creates a machine from a block, it must remember "**this block = that machine**". It records the cloud's **resource ID** in a **state file**.
- On each later run, Terraform:
  1. reads the state
  2. asks the cloud for the **current** state of those resources
  3. compares them with your files
  4. puts the **difference** in the **plan**

**Three warnings:**

1. **If you lose the state file**, Terraform forgets everything. It thinks nothing exists and plans to **create everything again**, even though it all already exists.
2. **If two people run Terraform at the same time** with different copies of the state, they **overwrite each other**. So keep state in a **central remote store with locking**, not on laptops.
3. **State contains every attribute the cloud returns, including secrets.** **Never commit it to Git**; store it **protected and encrypted**.

---

## 45. Drift

**Drift** is when the real infrastructure no longer matches the code.

**A typical story:**

1. Everything is deployed with Terraform.
2. During an incident, someone makes an **urgent change directly** in the AWS console or CLI, say to a security group.
3. The Terraform files still describe the **old** setup.
4. On the next `plan`, Terraform sees something that **isn't in the files**. To Terraform, **the code is the truth**, so it plans to **remove** the change.
5. Apply that plan and the console change is **undone**.

> [!example] Demo (shown in the lesson)
> 1. `terraform plan` on two machines and a security group showed **no changes**: the files and the AWS account agreed.
> 2. **Port 22 was opened** to the world directly through the AWS CLI.
> 3. `plan` now showed **one change**: Terraform wanted to **close port 22**, because the files didn't know about it.
> 4. After `apply`, the port was closed again.

---

## 46. SLIs, SLOs and SLAs

The service is running and changes flow. Now: **how do we know it's working, and how do we put a number on it?**

The practices above (CI/CD, cheap servers, IaC) are all **internal**. **Users only care about results.** These terms measure results:

| Term | Meaning | Example |
|---|---|---|
| **SLI** (service level **indicator**) | A **measurement** of something users care about | % of requests that succeed; % answered within **300 ms** |
| **SLO** (service level **objective**) | A **target for an SLI over a time window** (an SLO always has a window) | **99%** of requests succeed **over the last 30 days** |
| **SLA** (service level **agreement**) | A **contract** with customers that bets on the SLO, with **compensation** if you miss it | Miss 99.9% over 30 days and the customer gets a refund, credit or plan extension |

**What the nines mean** (compare the "11 nines" of durability in [lesson 23](../23%20Object%20Storage%20Part%201/23%20Object%20Storage%20Part%201.md)):

| Availability | Allowed downtime |
|---|---|
| **99.9%** over 30 days | ≈ **43 minutes per month** |
| **99.99%** | ≈ **52 minutes per year** ≈ **4.3 minutes per month** |

**Each extra nine promises ten times less downtime.**

---

## 47. Error budgets

If the objective is **99.9%**, then **0.1% failure is allowed**. Teams treat that allowance as an **error budget**: a number they actively track and **spend deliberately**, like money, on things like:

- deployments
- maintenance windows
- experiments
- risky migrations

The budget is **not permission to be careless**. It just accepts that some genuine failures will happen.

**How teams use it:**

- **While budget remains,** ship as fast as you like, many times a day.
- **When it runs out**, for example on the **23rd of the month** the 43 minutes are already gone because of yesterday's outage:
  - **freeze deployments** until the budget recovers (the end of the window)
  - spend all effort on **reliability**

---

## 48. On-call and paging

Once SLIs are numbers, a drop can be **detected**, and **someone must respond**: the **on-call** engineer.

**On-call rotation:**

- With a team of three, **one engineer is on call each week**.
- They respond to **pages**.
- A **second engineer is the backup** in case the first can't respond (an emergency, no network).

**Paging:**

- The name comes from old **pagers**, small devices used before mobile phones to alert people to emergencies.
- Today it's done by paid **incident-management/paging services** whose app sends an urgent alert to your phone or laptop.

Pages rely on your **observability setup and alerts** (see [lesson 18](../18%20Logging%2C%20Monitoring%20and%20Observability/18%20Logging%2C%20Monitoring%20and%20Observability.md)). For example: "if CPU > 90%, alert Slack", plus separate rules for **paging** alerts.

---

## 49. Incident response

When an alert becomes an **outage** (lots of errors, users can't reach the service, blank pages), teams follow a small structure called **incident response** (or incident management):

| Role | Job |
|---|---|
| **Incident commander** | Keeps the **high-level picture** (impact, symptoms, likely causes) and coordinates. **Doesn't do the fixing.** |
| **Responder(s)** | The engineers **actually fixing** it |
| **Communicator** | Updates the **public status page** and **internal management** |

**Why split the roles?** The fixers can spend **all their energy on fixing**, not on answering questions.

There is also an **incident document** with a running **timeline**: what happened when, the symptoms, what was tried, and the results.

**The first goal is to stop the damage, not to find the root cause.** For example:

- **roll back** the last deploy
- turn off a **feature flag**
- disable a feature

Get the service back to how it was an hour ago. **Then** find and fix the root cause properly.

---

## 50. Postmortems and blameless culture

After the outage, the team publishes a **postmortem**, which grows out of the incident document. It records:

- **what happened**, with a **minute-by-minute timeline** of symptoms, attempts and their effects
- the **impact on users** (who was affected and how much)
- the **root cause**, which should be known by publication time
- the **next steps** so it never happens again

> [!example] Shown in the lesson: Cloudflare's postmortem (November 2025)
> 1. A **permissions change in a database** made a query return **duplicate rows**.
> 2. That made a **configuration file double in size**.
> 3. The software reading the file had a **size limit**, so it **failed**.
>
> The document has a timeline, an impact table, the causes and the actions taken.

**No person is named or blamed** in it. This is a **blameless culture**. It's not about being nice; it's about **preventing future failures**:

- If the report says "X typed the wrong command", you never learn **why** that command seemed right to X.
- **Every software failure is ultimately a human failure.** If you don't understand it from that human's perspective, you can't prevent it.
- So **blame systems, never people**.

---

## 51. Operating principles and chaos engineering

**Principles that recur in postmortems:**

- **Design for failure.** Assume every machine and dependency **will fail** at some point, and build the service to **survive it**.
- **Keep deployment simple.** Use files and configuration, not manual steps.
- **Make one change at a time.** When something breaks you know what changed, so the fix is almost instant.

**Chaos engineering** goes further: **cause failure on purpose**, to prove your safety mechanisms really work **before** a real outage tests them. Examples:

- **Kill a pod in production during business hours.** Does the ReplicaSet replace it?
- **Take a machine out.** Do the pods get rescheduled?
- **Add latency to a dependency.** Do the timeouts fire?

> [!example] Demo (shown in the lesson)
> Three pods were running and one was deleted. It went to **Terminating**, a replacement appeared as **Pending**, then it became **Running**.

---

## 52. The software supply chain

Where does the code in your image come from?

- **Some is yours.**
- **Most isn't:**
  - the **base image**
  - the **language runtime**
  - **hundreds of packages** from `npm install` or `go mod download`

Each is a place where **someone else's mistake can hurt you**. This is the **software supply chain**.

**Two common failures:**

1. **A dependency disappears or changes** in the registry, breaking thousands of builds.
2. **A poisoned dependency.**
   - In **2024**, a **compression library** that most Linux systems depend on (**xz**) shipped a **backdoor**.
   - It was inserted into the **release tarball**, not the source repository, so reviewers reading the code **never saw it**.
   - Anyone building from the tarball got the backdoor.

**Defences:**

- **Pin** every dependency and base image to a **specific version**, in your Dockerfile and in your dependency manifests (`package.json`, `go.mod`, `requirements.txt`, …). Never use `latest`.
- **Scan** dependencies against public vulnerability databases (section 25).

---

## 53. Closing: a map, not the territory

DevOps can't be taught in one video, or even 50. The point here was a **mental model**: when an article or doc mentions one of these ideas, you have a rough idea of what it means and where it fits, and you can dig deeper yourself.

A backend engineer's understanding shouldn't stop at the backend code. It should extend into how that code is **built, shipped, run, scaled and kept alive**.

**The whole journey in one line:**

```
commit → CI (build + tests) → artifact → container image → registry
       → run (systemd/Kamal → Kubernetes / GitOps) on infrastructure-as-code
       → measured by SLIs/SLOs, protected by on-call, incidents, postmortems
```

---

## Key takeaways

- DevOps merges development and operations. Its core trick is making deployments **small, cheap and boring**.
- **DORA metrics**: lead time, deploy frequency, change failure rate, recovery time. Top teams are **both** faster and more stable.
- **CI** means merging into a shared branch at least daily with automated tests. **Trunk-based development** plus feature flags beats Git Flow for web services.
- A **build** should be reproducible: pinned toolchain, lock files, and the commit hash stamped in.
- Pipelines run **cheap, fast stages first**. Use **OIDC** short-lived credentials instead of long-lived repo secrets.
- A **container is a process** with kernel-provided isolation:
  - **namespaces** control what it sees
  - **cgroups** control what it uses
  - **OverlayFS layers** give it a file system
- An **image** is JSON (config, manifest) plus content-addressed layer blobs. Registries and caches work by hash. **Order your Dockerfile** for caching, and use **multi-stage builds**.
- `docker` → dockerd → containerd → runc. **OCI** standards let images run anywhere.
- Good images are **small, single-process, non-root, pinned and scanned**.
- **One machine:** systemd + a reverse proxy + logs, with HTTPS from **ACME/Let's Encrypt**. **Several machines:** Kamal. **Many machines:** Kubernetes.
- Kubernetes:
  - is **declarative** (controllers reconcile desired vs actual state)
  - runs **pods** behind **Services**
  - uses **Deployments** for **rolling updates**
  - uses **probes** to decide on traffic and restarts
  - scales by changing a number or with the **HPA**
- **Continuous delivery** = always deployable. **Continuous deployment** = automatically deployed.
- Strategies: recreate, rolling, blue-green, canary, progressive delivery.
- **GitOps** keeps the desired state in Git and has an in-cluster agent pull and enforce it.
- **IaC** (Terraform/OpenTofu, Ansible, Packer) makes infrastructure reproducible. Guard the **state file**, and remember that manual changes are **drift**.
- **SLIs → SLOs → SLAs**. Error budgets balance speed with reliability.
- On-call, incident roles and **blameless postmortems** handle failure. **Chaos engineering** tests your defences.
- Protect the **supply chain** by pinning and scanning.

---

## Review questions

1. What conflict of interest existed between traditional development and operations teams?
2. What does it mean to make deployments "small, cheap and boring", and why does it help?
3. Name the four DORA metrics and say which measure speed and which measure stability.
4. Compare DORA's 2024 top and bottom groups. What surprising conclusion follows?
5. Why does deploying one change at a time make failures easier to fix?
6. Define continuous integration. Why is the CI server not the same thing as CI?
7. Why do long-lived feature branches cause painful merges?
8. Why did Git Flow's own author recommend something simpler for web apps? What is trunk-based development?
9. How do you ship a three-week feature under trunk-based development?
10. What makes a build reproducible? Give the Go and Node.js examples.
11. How should pipeline stages be ordered, and why?
12. Define workflow, event, job, runner and step in GitHub Actions. Why does every workflow start with a checkout?
13. What's risky about repository secrets for cloud access? How does OIDC improve on them?
14. Why are deployed services versioned by commit hash rather than semver? Where does that hash appear?
15. Give two examples of "works on my machine" failures. How do containers fix them?
16. How is a container different from a virtual machine? Why does a container show up in the host's `ps`?
17. What does a namespace do? Name four namespace types and what each isolates.
18. What do `clone`, `unshare` and `setns` do?
19. Describe what the "Containers from Scratch" program does in its parent and child halves.
20. What do cgroups add that namespaces don't? What happens when a process exceeds `memory.max`?
21. How does OverlayFS present layers? What happens on a write? Why is a container's file system disposable?
22. What are an image's config, manifest and layer blobs? Why is everything identified by hash?
23. Why should you copy the dependency manifest and install dependencies before copying the source code?
24. What is a multi-stage build, and why does it shrink images?
25. Why is a registry needed between the build and run stages? Why are pulls after small changes fast?
26. Trace `docker run` through dockerd, containerd and runc.
27. What three things does the OCI standardise? How does that let Kubernetes run without Docker?
28. List five properties of a good container image.
29. What three things does "running a service" on one Linux machine involve? What does systemd do?
30. Walk through how ACME and Let's Encrypt issue a certificate. Why are certificates short-lived?
31. What steps does Kamal take for a zero-downtime deploy across several hosts?
32. What is a snowflake server, and what is immutable infrastructure? How did containers make the latter cheap?
33. What does "declarative" mean in Kubernetes? What do the API server, etcd, controllers, scheduler and kubelet do?
34. What is a pod, and why isn't it the same as a container?
35. How do ReplicaSets, Deployments and Services relate? Why do you need a Service if pods have IPs?
36. How do memory and CPU limits map to cgroups?
37. Explain maxSurge and maxUnavailable. Walk through a rolling update of 3 replicas.
38. What do readiness, liveness and startup probes each control? Why is a database check in a liveness probe dangerous?
39. How do you scale a Deployment, and what does the HPA watch?
40. When does the creator suggest adopting Kubernetes?
41. Distinguish continuous delivery from continuous deployment. Which can exist without the other?
42. Compare recreate, rolling, blue-green and canary deployments, with one downside of each.
43. List the properties of GitOps. Why does the pipeline need no cluster credentials?
44. What are preview environments and promotion?
45. What are the three categories of infrastructure-as-code tools? Name a tool for each.
46. What is Terraform state, and what goes wrong if it's lost, shared without locking, or committed to Git?
47. What is drift? What happened in the port-22 demo?
48. Define SLI, SLO and SLA with an example of each. How much downtime does 99.9% over 30 days allow?
49. What is an error budget, and what happens when it runs out?
50. Describe on-call rotation and the incident roles. What is the first goal during an outage?
51. What goes into a postmortem? Why should it be blameless?
52. What is chaos engineering? Give two example experiments.
53. What is the software supply chain? What happened with xz in 2024, and how do pinning and scanning help?

---

## Source

- [30. DevOps for backend engineers](https://www.youtube.com/watch?v=_E8X5RIJfQ4&list=PLui3EUkuMTPgZcV0QhQrOcwMPcBCcd_Q1)
- Written from the video's auto-generated transcript, following its teaching order. The transcript ends normally. This is the last lesson in the series.
- **Names corrected from the transcript:**
  - "PST" → `ps`
  - "the kubelet, the primary node" → the kubelet is the **agent running on each node**
  - "ArgoCD" → Argo CD
  - "end burst" → burst
- **Clarifications and corrections:**
  - **DORA:** the fourth metric used to be called "time to restore service". DORA's 2024 report put about 19% of teams in the top group.
  - **Git Flow:** the model is Vincent Driessen's "A successful Git branching model" (2010). The note for web apps was added in 2020.
  - **Toy container:** the Go program asks the kernel for new namespaces through `exec.Command` with `Cloneflags`, rather than calling `clone` by hand. Section 16's snippet is a simplified sketch.
  - **`unshare` and PID namespaces:** with `unshare`, a new PID namespace applies to the caller's *children*, not the caller itself.
  - **Image documents:** the transcript says an image is "three documents and a set of blobs" but only describes two (config and manifest). The third is most likely the optional **image index**, used for multi-platform images.
  - **Blobs:** the transcript's definition of "blob" is loose. In registries, a blob is any content-addressed chunk of bytes (a layer or a config).
  - **Kubernetes origins:** Kubernetes is inspired by Google's internal **Borg** system, rather than being literally its open-sourced code.
  - **Secrets:** Kubernetes Secrets are only base64-encoded by default. They are not encrypted unless encryption at rest is configured.
  - **Rolling update defaults:** with 3 replicas, 25% maxSurge rounds **up** to 1 and 25% maxUnavailable rounds **down** to 0. That's why the demo adds one new pod before removing an old one.
  - **HPA:** the HPA's CPU target is measured relative to each pod's CPU **request**.
  - **Terraform licence:** Terraform changed to the Business Source Licence in 2023. OpenTofu is the fork maintained under the Linux Foundation.
  - **Certificate lifetimes:** Let's Encrypt has announced plans to shorten certificate lifetimes further than 90 days.
  - **Cloudflare:** "last year November" refers to Cloudflare's outage of 18 November 2025.
  - **xz:** the 2024 compression-library backdoor is the xz Utils backdoor (CVE-2024-3094).
- **Illustrative vs observed:**
  - My illustrative examples:
    - all YAML, Dockerfile, HCL, INI, Go and diagram snippets
    - `registry.example.com`, `api.example.com` and the commit hash `3f9c2ab`
  - The 9:00/11:00 lead-time example, the 4-in-100 failure-rate example and the "200 commits a month" comparison are the lesson's own spoken examples.
  - Described as shown in the lesson:
    - the GitHub Actions run with test/build/image jobs
    - the namespaces toy and its host-side `ps`
    - the cgroup memory-limit kill
    - the image layer inspector (with the 11 MB binary layer)
    - runc's source code
    - the vulnerability scanner
    - the Caddy certificate issuance
    - the rolling update (both versions live about 30 s)
    - the Terraform drift demo (port 22)
    - the Cloudflare postmortem
    - the pod-deletion chaos demo
- **Creator's opinions:**
  - start small and adopt Kubernetes only as you earn it
  - GitOps is the balanced middle ground
  - the claim that speed and stability aren't a trade-off is presented as DORA's finding

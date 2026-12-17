---
tags:
  - ai-agents
  - computer-use
  - virtualization
  - cloud
  - linux
source: "How an AI agent's cloud computer works (video transcript supplied by the reader)"
created: 2026-12-10
status: evergreen
part: 3
---

# 03 — How an AI Agent's Cloud Computer Works

## Main idea

To our code, a rented computer for an agent is just **an address and a key**: send a click to the address, get a screenshot back. Everything between those two events happens on someone else's machine.

That machine is a **virtual machine** — a whole computer simulated on real hardware — running the same desktop parts built by hand in the first video: a display server drawing into memory, a window manager, input and capture tools, and a VNC server. Two parts are new because the machine is remote: a **control API** that accepts requests over the network, and a **supervisor** that starts everything without anyone logging in.

And the reason it *feels* instant is the most interesting part: **it is not booted for you.** A machine was booted once, frozen right after its desktop became ready, and saved. Your request resumes that snapshot — and its memory is not even read back up front, only page by page as it is touched.

The rest of this note follows the original talk: how far to move the agent from your own machine, what a container really is, what a virtual machine really is, then a request traced all the way from a laptop to a click, and finally the machinery that makes a fresh computer cheap: snapshots, templates, secrets, copy-on-write disks, and the machine's life cycle.

> The demonstrations use a commercial agent-computer provider (the video's sponsor). The mechanics described are general to this kind of infrastructure; product specifics are reported as demonstrated.

## 1. What the agent gets

From the previous two videos the agent's computer had five programs:

| Program | Job |
| --- | --- |
| **X server** | the display server; draws the screen into memory, since there is no monitor |
| **Window manager** | draws window frames, decides which window gets the keyboard |
| **`xdotool`** | turns a click into an input event |
| **Capture tool** | reads the screen's memory into a picture |
| **VNC server** | shares the screen over the network so we can watch |

A computer *someone else runs for us* needs two more:

- a program inside the machine that **accepts requests over the network** and runs tools — the **Control API**, the machine's own small server for clicks, keys, screenshots;
- a way to **start all of this and keep it running** with nobody physically logged in.

By the end of the talk, one request is followed end to end and both appear.

## 2. How far away should the computer be?

The location of the computer decides **the scope of the agent's actions**. Run the agent in your own browser on your own laptop and it can click anything you can click: every login, your email, your bank, your cloud console.

So the question is not "is the model nice?" but **"how far do we need to move the agent so that it cannot hurt us?"**

The ladder, each rung removing a class of access:

| Step | What it removes |
| --- | --- |
| **Same desktop** | nothing — full access to your session |
| **Separate browser profile** | your logins and cookies |
| **Container on a server** | your files and your personal programs |
| **Virtual machine on a server** | the shared kernel with everything else on that server |
| **Virtual machine in someone else's data centre** | your network, and your infrastructure entirely |

A **browser profile** is the browser's built-in separation for personal / work / side-project identities: its own cookies, bookmarks, history. An agent in its own profile has none of your logins — but it still runs **on your machine**, with access to every file and program you can reach. Not enough.

### The concrete attack

A page the agent visits contains a line of text telling it to send your email somewhere.

- **On your desktop:** your mail is already open and logged in. A couple of clicks and it is done.
- **In a separate profile:** no mail login. It cannot send the mail — but it still reaches your files, and anything it downloads **runs as your user**.
- **In a container on a server:** it cannot touch your laptop — but it shares something with every other container on that server (section 3).
- **In a virtual machine on a server:** to escape it must first break the guest OS, then break the program running the machine.
- **In someone else's data centre:** even a full escape lands in a server with none of your files, programs, or credentials. Keeping *other customers* separate is the provider's job, not yours.

> The rule: **always a separate computer** with none of your logins, programs, or files. A clean computer, given to the agent.

## 3. What a container actually is

From inside, a container looks like a small virtual machine: its own files, its own process list, its own hostname, and you can install anything in it.

That appearance is produced by the **kernel** — the core of the operating system, the program that hands out resources to every other program. Want a file, memory, or a new network connection? It goes through the kernel.

On a server, the kernel belongs to the **host**, the real physical machine. **A container's processes are ordinary processes running on the host's kernel** — the same kernel already running every other container.

The kernel gives each group a private **view**:

- **namespaces** — each group sees only its own files, its own processes, its own network;
- **cgroups** — each group may use memory and CPU only up to a limit set at creation;
- **system-call filtering** — which calls the group is allowed to make.

A **system call** is a request from an ordinary program to the kernel — "open this file" is one. There are a couple of hundred in a typical Linux system, and every one is kernel code the agent's program can reach.

> **The kernel is the wall.** A container's boundary is the kernel's own list of system calls, and one bug in any of them can be the way out.

### The measurements

- The host runs kernel **6.8.0**-something.
- A container on it, running only `sleep`, reports **the same kernel version** — because it is the same kernel, not a different operating system.
- Inside, `sleep` is **PID 1**, and almost nothing else exists.
- From the host, `docker top` shows the same `sleep` as **process 679753**, an ordinary process. Its status file carries both numbers: 679753 on the host, 1 inside.
- `lsns` shows six namespaces — mounts, hostname, IPC, PID, cgroups, network — containing only this process; two more (time, user) are **shared with the host** and with hundreds of other processes.
- The host has **391 processes**; the container's `sleep` is one of them.

### How wide the boundary really is

Run a real browser inside the container for ten seconds under `strace`, which counts every system call a program makes: the browser used **106 different system calls** in ten seconds, and **every one went straight into the host's kernel.**

### Views and limits are both kernel-enforced

Give a container 2 GB, and the kernel tracks every bit its processes use, counting against that 2 GB. When the group tries to exceed it, **the kernel kills one of them** — the group is not allowed to grow.

Both the private view and the hard limit are enforced by the one kernel everyone shares. That is precisely why it is the weak wall.

## 4. What a virtual machine actually is

A virtual machine is a whole computer simulated on top of a real one. Crucially, **it has its own kernel.**

- The machine inside is the **guest**.
- The host runs it with the processor's help; on Linux the kernel feature is **KVM** (Kernel-based Virtual Machine).
- The program that builds the machine around it — memory, devices — is the **virtual machine monitor** (also called a hypervisor).

The processor runs the guest's code **directly at full speed** and returns control to the host only when the guest does something the host must handle, typically touching a device. Each of those hand-backs is an **exit**.

The monitor simulates the devices, and a monitor built for this work needs only four: **a disk, a network card, a serial port** (the machine's text console), and **a keyboard controller** (there only so the guest can reboot).

> The wall here is **a handful of exit reasons and a few devices**, instead of hundreds of system calls.

### A disk write, traced through the wall

A program in the guest saves a file; the guest kernel wants to write a block.

1. The guest's disk driver does **not** touch real hardware. It puts the request — which block, which bytes — into a small **ring of memory shared** between guest and monitor.
2. It writes to a specific address — like **pressing a doorbell**.
3. That write is one of the few things the processor will not let the guest do alone, so it causes an **exit**.
4. Control goes to the monitor on the host.
5. The monitor reads the request from the shared ring.
6. It writes the bytes into the disk **file** on the host, with a normal system call — it is on the host now.
7. It puts a completion back into the ring; the guest continues.

This way of building devices is called **virtio**. A network card works the same way with packets instead of blocks.

**Guest programs never make a system call to the host's kernel. Only the monitor does** — and the monitor is itself constrained, with careful limits on how many system calls it may make.

### How often the guest crosses

The host kernel counts every exit by reason. Recorded over three seconds idle, and three seconds writing a 64 MB file:

| Scenario | Exits | Distinct reasons |
| --- | --- | --- |
| Idle, 3 s | **59** | 4 |
| Writing 64 MB | **18,438** | 8 |

Idle exits are mostly setting the next timer or halting when there is nothing to do. Almost all the write traffic — **17,173** — is a single reason, `npf`: the guest touched an address the host had not mapped for it yet. 64 MB is **16,384 pages of 4 KB**, so these are mostly fresh memory pages the guest touched for the first time and handed over one by one.

So the guest crosses the boundary thousands of times to write one file — but always **through the same few entry points**.

### The comparison that matters

| | Container | Virtual machine |
| --- | --- | --- |
| Kernel | shared with the host | its own |
| Entry points to the host | ~hundreds of system calls | ~8 exit reasons, 4 devices |
| Browser in 10 s | 106 system calls | — |
| Start time | a process start | a boot (or a resume) |

### Choosing

- **Internal testing:** a container is fine. The first video used one, because the only thing at risk was a test machine.
- **Once the agent reaches the open internet or personal data:** a virtual machine.
- **Middle path:** give the container a **small kernel of its own**, running as an ordinary program between the container and the real kernel, answering its system calls and allowing only a selected few. That narrows the wall without a full VM — worth considering only when a VM is too heavy, e.g. thousands of very short jobs each running a little untrusted user code. For a whole desktop with a browser inside, a VM is simpler and more convenient.

## 5. Why VMs used to be slow — and what changed

If VMs are safer, why did people put agents in containers first? Because VMs were slow to start and heavy to run.

A normal VM boots like a laptop:

1. **firmware** checks the hardware and finds the disk;
2. the **bootloader** finds the kernel on that disk and starts it;
3. the kernel starts **init**, the first program of every Linux system;
4. init starts everything else;
5. only then do the programs you care about — browser, spreadsheet, calculator — start.

A few seconds, and every simulated device costs memory and widens the separation layer. A container starts as fast as a process.

For years it was **safety versus speed**. Then people stopped booting VMs the way laptops boot:

- the monitor loads the **kernel straight into the guest's memory** and starts it — no bootloader (**direct kernel boot**);
- a monitor built for this skips the **firmware**;
- the kernel is small, with **no drivers for hardware you would find in a real desktop**;
- the first program is not a general init system but a **short script**.

Such a machine reaches its first program in a **fraction of a second**, keeping full VM separation.

The weight problem has the same answer: a small kernel with only the drivers it needs, plus a monitor with about four devices, comes to **a few megabytes on top of whatever programs you run** — so one server can hold **hundreds** of these VMs.

## 6. One request, from laptop to desktop

Our program sends a **POST** to the computer endpoint with the size it wants in the body. Behind the API, a server runs a VM for it. The response carries the computer's **ID**, its **status** (running), and everything needed to connect.

Measured: the request came back in **4.5 seconds**, computer running.

### What is inside a machine nobody has logged into

**The kernel command line** — the instructions the kernel was started with — has one entry per line:

- no network addresses;
- root disk `/dev/vda` (the machine's first virtual disk);
- first program `init.sh`;
- console on a **serial port**;
- screen size **1280×720**.

Two telling absences: **no bootloader entries at all** (the kernel was loaded directly by the monitor), and the kernel log reports a **"QEMU standard PC"** — QEMU being a general-purpose monitor that can also load a kernel directly.

**Process start times**, counted from kernel start:

| Process | Starts at |
| --- | --- |
| `init.sh` | 0.09 s |
| process supervisor | within the first second |
| control API | within the first second |
| Xtigervnc (X + VNC in one program) | within the first second |
| desktop (XFCE: window manager, panel, desktop) | 1.43 s |

The machine's own **startup log** ends with: desktop ready **574 ms** after the script started, the script having begun **0.85 s** after the kernel. Total: **1.43 s from kernel start to a working desktop.**

### The pieces, named

- **Process supervisor** — a small program that starts other programs and **restarts them if they crash**.
- **Control API** — the program that accepts our requests.
- **Xtigervnc** — an X server *with* a VNC server inside, so the screen and the way to watch it are one program.
- **websockify** — a small bridge, covered in section 9.
- **XFCE** — a very light desktop environment: window manager + panel + desktop.

Everything from the first video is here: the server drawing into memory, the window manager, the VNC server, the input and capture tools. The new parts are the request handler and the supervisor.

### Why not a normal init system?

Because a normal init is built for a machine that does **many jobs**: it starts dozens of services, each waiting on others — console logins, network drive mounts, clock synchronisation with other machines. Those services add startup time and memory, and most are irrelevant when the machine's only job is to show a desktop to an agent.

An agent's machine runs a couple of dozen processes, nearly all parts of the desktop, where a normal Linux desktop runs more than a hundred at startup. And a supervisor restarts anything that crashes, so the machine keeps working with **nobody logging in**.

### Why 1280×720

The model API has two limits: a longest edge of **1568 px** and about **1.15 million pixels** total. A 1280×720 screen has a longest edge of 1280 and about **920,000 pixels** — under both, so **no resize is needed**.

The screenshot the model sees *is* the screen, and the coordinates it returns can be used **directly**. The whole scaling bug from the first video — resizing, the scale factor, clicks drifting toward the top-left — **cannot happen here**.

## 7. A click, traced through every layer

In the first video the executor was split: an outer half in the loop, an inner half inside the machine running `xdotool`. **The control API is that inner half** — except someone else built it and it starts with the machine.

The agent decides to click at (640, 400):

1. the **loop** turns the coordinates into a request to the provider's API;
2. the **provider's API** parses it;
3. it passes it to the **control API** inside our computer;
4. the control API converts it into an input event the display server will trust — exactly what `xdotool` did by hand — using the **XTEST** extension, which lets a program hand pointer and key events *as if from a real device*;
5. the **X server** gives the click to whichever window is under that point, as it would for a real mouse;
6. the window reacts.

**Six steps, and only the last two touch the screen.** Nothing anywhere marks the action as fake or model-generated: every mechanism is the one a genuine input event would use.

### Where the pixels come from

The pixels live in the server's memory, because that is where it draws. "Capture" means taking a region of that memory and encoding it as a picture; the control API sends it back, and the loop hands it to the model.

### What the machine actually runs

Record every process the control API starts while our laptop sends one click and asks for one screenshot. The log grew to **312 lines**, almost all of them the control API's own periodic checks on the active window and the clipboard, about once a second.

Searching for the coordinate **640** finds exactly one line:

```
xdotool mousemove 640 400 --click 1
```

Same tool, essentially the same command typed by hand in the first video.

Searching for "screenshot" finds exactly one line: **`scrot`**, a small capture tool that writes a picture of the screen to a file.

So the control API is a **very thin layer**: take a request over the network, run the same familiar Linux tools, send the result back. Each request starts a small program and waits for it to finish.

Measured: click **1.1 s**, screenshot **1.15 s**, laptop to computer and back.

The control API's request list is almost the same as the loop's: screenshot, click, drag, type, scroll, wait — the same action set the model's API exposes. So **there is very little translation** in this flow. It can also run shell commands, and open a full terminal session over a long-lived connection.

> **The control API *is* the executor** from the first video, managed, tested, and started with the machine.

## 8. Who decides what is allowed?

Managed infrastructure also means someone else's hardening: more stable and scalable, tested across environments, users, and threat profiles. That is the trade: control and responsibility for less work.

## 9. Watching, and taking over

The screen's memory has a second reader: **people**. The X server is also a VNC server, and **VNC** is a protocol for sharing a screen over a network where the client asks for updates and the server answers with **only the rectangles that changed** since the last update.

- the agent types one letter → a few pixels change → one small rectangle is sent;
- a new page loads → almost the whole 1280×720 screen is sent.

A browser page is not allowed to open that kind of raw connection. It *can* open a **WebSocket** — the long-lived connection behind every real-time feature on the web. So **websockify** wraps the VNC stream in a WebSocket, and a small JavaScript viewer draws it in a browser tab.

Because the same stream carries **input**, the viewer can **take over**: move the mouse, type, solve a CAPTCHA, help when the agent is stuck.

### What the agent notices when a human intervenes

The agent takes a screenshot and starts thinking. A person's pointer arrives in the viewer, clicks the search field, types "Smith", presses Enter. The list of Smiths appears.

But the agent **never saw the person arrive**: its second turn was planned from the screenshot taken *before*. So it clicks the field, types again, clicks Search — and gets the same list, because the work was already done. Then it carries on.

Harmless here, but it is a **race**: a human and an agent sharing one screen edit the same state, and the agent's plan is always one screenshot behind. Useful to help; not a way to work together.

## 10. Second screen is not a second computer

One X display has one pointer. Two agents on one screen means two hands on one mouse.

The answer: a computer can start **another screen** — a second X server with its **own window manager, pointer, and keyboard focus**.

Measured: a second screen (display `:100`, same 1280×720) came back in **0.8 s**. Open the admin panel on it, start a second executor drawing on `:100`, start two loops — one with the Smith job on screen one, one with a different job (Leo Petrov's reviews and latest order) on screen two.

Both work at once, each pointer moving on its own screen. The second agent finished first: **20 turns, 1.4 minutes**, Leo's reviews accepted and order delivered. The first finished the Smith job in **39 turns, ~3.1 minutes**.

But each screen is a whole desktop with its own memory, so on a small machine memory fills fast — hence a cap of **at most four screens** per computer.

**And a second screen is not a second computer.** Both agents share everything except the screen: same files, same memory, same network, and — unless separated — the **same browser profile with all the logins**.

| Situation | Right tool |
| --- | --- |
| Two agents cooperating on one job (one fills a form, the other checks a report) | second screen |
| Two tasks that must not see each other's work | two computers |

## 11. The trick: it was never booted for you

Our program knows exactly when it asked for the computer. The machine keeps two independent records of time:

- **uptime** — how long its kernel has been running;
- **file dates** — from its calendar clock.

If it had been booted for us, both would point at our request. The measurements:

| Record | Value |
| --- | --- |
| X server log, websockify log | written **two days ago**, at 22:16 |
| startup log, control API log | written **today**, seconds before we looked |
| kernel uptime | **92 seconds** |
| our laptop's clock | the 25th, 14:41 |

The two records **disagree**. And the X server we saw starting 0.97 s after the kernel is itself the program that wrote that old log — so if the machine had booted today, the log would be dated today.

**Conclusion:** a machine that had already booted and started its desktop was **saved at that moment**, and our request got that saved machine and continued from there. That is **resuming a snapshot**. The boot happened once, long before; every request skips it.

### Why the two records only make sense together

Check each alone and you are misled:

- A machine **switched on days ago and waiting in a pool** would also have old logs — but its **uptime would be days**.
- Here the uptime is 92 seconds.

So the only story consistent with both: the machine **booted a few days ago, ran for a few seconds, and was frozen** until our request. On waking, its **calendar clock was corrected** — hence today's dates — while **uptime counts only the seconds it actually ran**.

### What is inside a snapshot of a running VM

1. the monitor **pauses the guest's processors** so nothing changes mid-write;
2. it writes the **guest's memory**;
3. it writes the **state of each virtual processor**, including the address of the **next instruction** it was about to run;
4. it writes the **state of every simulated device** — including any disk request in progress.

The **disk is kept separately**, because it is already a file on the host.

To resume, the monitor builds a new VM, gives it that memory and processor state, and runs it. The guest continues from the next instruction **as if nothing happened**: its programs still running, desktop still there, files still open, no boot.

**Saving is the slow direction** — every page of memory must be written, so 4 GB of memory means writing 4 GB, seconds even on a fast disk. That is why saving happens **once, ahead of time**, and resuming happens on every request.

### Measured: boot versus fast start versus resume

| Method | Time |
| --- | --- |
| Ubuntu + QEMU, normal boot (systemd: 2.893 s kernel + 2.305 s userspace) | **5.199 s** (excluding firmware and bootloader) |
| Small desktop, direct kernel boot, script as first program | desktop at **0.67 s** after kernel |
| Snapshot save (1 GB memory file + 26 KB state file) | **1.98 s** |
| Resume the snapshot in a fresh monitor process | **8.75 ms** |

So the fast start is about **8× sooner** than the ordinary boot, and the resume about **75× faster** than that — roughly **600× faster** than a normal boot.

The optimisation is **not making boot faster. It is removing booting entirely.**

And notice the guest clock: guest **13:35:54**, host **13:36:47** — **53 seconds behind**, because its clock stopped when it was saved and nothing put it back (a real provider corrects it).

## 12. Why resume is fast: memory on demand

If a machine has a couple of GB and the monitor had to read all of it back before continuing, every resume would wait on that I/O. Instead, memory is handled in **pages** — fixed-size blocks, **4 KB** here.

On resume, the monitor tells the host kernel that the guest's memory is **backed by the snapshot file**, and reads **nothing** at that moment.

The first time the guest touches a page, the processor finds it missing — a **page fault** — and the host kernel reads that page from the file, plus usually a few **adjacent** pages on the guess that whatever needed this one will soon need its neighbours. Writes get a **private copy**; the file is never modified.

So resume costs only the pages the guest actually touches **right after waking**.

Measured, with a 1 GB snapshot:

| Guest activity | Monitor's resident memory |
| --- | --- |
| idle desktop just resumed | **17,412 KB ≈ 17 MB** (guest believes 186 MB + 116 MB disk cache) |
| after a program allocates and fills 400 MB | **446,120 KB ≈ 436 MB** — the 400 MB plus the idle guest |

> **Resume cost is not the size of the snapshot. It is how much memory the guest touches after it wakes.**

That is exactly why a good template **saves an idle machine right after its desktop is ready** — the pages needed on wake are then very few, no matter how large the memory.

**The trade-off:** the snapshot's memory file must stay reachable for as long as any machine resumed from it is running, because untouched pages still live there.

A monitor can also **handle the faults itself**: on Linux a program can register a range of memory and be told about each fault, filling the page from wherever it likes. This matters when the saved machine lives elsewhere and the resuming server has never seen it — pages can then be streamed **over the network, one at a time, as they are requested**, so a server can resume a machine whose memory file it does not have.

## 13. The cloning problem: everything unique is now shared

Resume a snapshot ten times and you have ten fresh computers — all continuing from **the same memory**, with the same programs in the same state.

Anything generated before the snapshot and kept in memory is now **identical** across all ten: a random seed, a machine ID, a key, a token. Ten machines each believe they hold a value unique across the universe.

The kernel has mechanisms for its own randomness: the monitor gives the guest a small **random identifier that changes on every resume**, and recent Linux kernels watch it — when it changes, the kernel knows it was just resumed and **re-seeds its random number generator**.

But that only covers the kernel's randomness, **not programs holding their own random state in memory.**

Demonstrated with two machines resumed from one snapshot, each on its own disk copy:

- The **shell**, which was running before the snapshot, keeps its own generator: both print the **same** numbers — `10123` and `22697`.
- Asking each **kernel** for a fresh UUID gives **different** values (`ce827623…` vs `6ed53a91…`). The kernel log says: *crng reseeded due to virtual machine fork.*

The shell's generator lives in the shell's own memory; nothing changed that copy.

### The dangerous versions of this

- **SSH host key**, made on first boot, is the key a machine uses to prove its identity. Every copy has the **same** key — so a client that trusts one trusts all ten.
- A **machine identity** written to a file, or a **browser profile ID** created on first launch, has the same problem.
- Two copies connecting to the same server look like **one machine logged in twice**.

> **Rule:** anything that must be unique — a secret, an identity, a key — is written **after** the resume, never saved inside the snapshot. A good resume script regenerates every such value **before** the agent starts work, and a good template avoids putting them in the saved state at all.

## 14. Templates: deciding what a computer contains

Someone still has to decide what the saved machine holds: which programs are installed, which are already running, what secrets exist. That is a **template**: a single file describing a computer — its size, packages, files, services, secrets, and hooks.

### Without a template

Every new computer starts from a plain **base image** and installs everything again: minutes per launch, and **not deterministic** — a version change upstream can break the install.

### With a template

The work moves to **build time**: boot a computer, run the installation steps, then save that state. Every launch starts from the saved state, not from the base image.

**Why build on a real machine instead of writing files into a disk image?** Because installers need a **running system**: packages start services, write configuration, and download more. The only way to be sure it works is to actually run it.

The build is named by a **hash of the template file**: identical files share a build; change any field and it is a new build. So two teammates with the same file get the same build and nobody builds twice.

### The hooks

| Hook | Runs |
| --- | --- |
| **first boot** | the first time the machine starts |
| **every boot** | on every boot |
| **pre-snapshot** | just before the save — the place for cleanup, e.g. emptying package caches |
| **resume** | when waking from a saved memory — the place for anything unique |

### The example template

- **name and version** on top, so a launch can name exactly which build it wants;
- **one secret**, declared by name: the model key;
- **build section**: packages for the executor and the admin panel;
- **three services**: the panel, Chrome on the panel's page, the executor;
- **files**: the loop and the executor themselves — written only at build time;
- **pre-snapshot hook**: empties package caches so they are not saved;
- **resume hook**: writes the key's length to a log, so we can see whether it ran.

### Launch: resume or boot?

A launch either **boots the saved disk** (everything installed, services started from scratch) or **resumes** the saved memory. You can tell which by the **uptime and the logs**: a resumed machine keeps its old uptime and old logs; a booted one restarts both.

Measured:

| Phase | Time |
| --- | --- |
| build (start, build, verify, snapshot, distribute) | **80.2 s** |
| first launch after the build | **302 s** |
| second launch | **20 s** |
| third launch | **5.4 s** |

Inside the first launch: our loop's files were present, uptime 42 s, and the system's startup log listed two earlier starts the same day (15:34 and 16:18) — while the **resume hook's log did not exist**, and the key was in the environment, 108 characters.

So that launch **booted the saved disk and started services from scratch** — not resumed. The first launch was slow because the built image had to be moved to where it ran; later launches were 20 s and 5.4 s.

> That is the point of a template: minutes of installation happen **once**, at build time. Every launch after that merely boots — or, with memory resume, does not even boot.

### Templates freeze time

Everything installed during the build keeps the version current **on the day of the build**, for every launch afterwards. That is what makes it repeatable — and the trade-off: an agent automating a browser can end up on an **old browser with an old security bug**. So **pin versions on purpose**, and rebuild deliberately, like a container image. The version in the template's name is how a launch picks a build, and how the old build stays available while a new one is tested.

## 15. Secrets

Where should the agent's model API key live?

- **Not in the template file** — share the file with a colleague and they can spend your money.
- **Not in the saved state** — every launch from it would share one key.

So the template **names** the secret; the **value** lives in a per-user **vault of secrets**, and is written into the computer **while it starts**:

- into a file **readable only by the administrator**;
- into the **environment** of its shell and the programs it starts — which is how the loop finds it.

On a resumed machine, a program that started **before** the file existed must re-read it — that is the resume script's job.

> **The key is inside the same computer as the agent**, so anything the agent runs can read it. Give the agent's computer a **short-lived key with a spending limit** — never your main key. It exists for one computer, for as long as that computer is launched.

## 16. Copy-on-write disks: ten copies for the price of one

Launch ten computers from one template, each with a 40 GB disk. Do you pay for 400 GB?

No — **copy-on-write**: a copy is made only when something is written.

- The **base image** is a disk file that accepts **no writes**.
- Each copy is a **very thin file** meaning "base image + my changes".
- A read of a block the copy has never changed **falls through** to the base.
- The first **write** copies that block into the copy's own thin file; from then on it reads its own version.

The thin file is mostly a **table**: for each block, does this file hold its own version and where, or look in the base? A fresh copy's table is **empty**, so every read goes straight to the base.

Measured with a 40 GB disk whose file uses **1.79 GB** (the parts actually written):

| File | Disk used |
| --- | --- |
| base | 1.8 GB |
| each of 10 fresh copies | **196 KB** |
| the third copy, after booting and writing a 100 MB file | **107 MB** |
| the fourth copy, untouched | 196 KB |

Ten fresh computers therefore cost the base once plus under 2 MB in total, and each pays only for its own writes.

### Chains

Copies can be chained: a template's disk is a thin layer over the base image, and each launch is a thin layer over the template's disk. Containers work the same way — every image layer is read-only and shared, and each container gets a thin writable layer on top. QEMU calls the feature a **backing file**; the container overlay filesystem calls the parts **lower** and **upper**.

**The cost of chains:** reading a block a copy never wrote means walking down the chain, so deep chains slow reads, and every layer must stay around for the layers above it. Long-lived disks are therefore **flattened** occasionally (layers merged into one file). For a computer that lives for one task and is deleted, the chain never gets long.

## 17. Clones are not what they sound like

A **clone** sounds like a copy of the whole computer. It is not:

- the **disk is copied** — all installed software, all saved files, all browser sessions;
- the platform gives it a **new ID and a new network address**;
- **everything else on the disk is copied as is** — the machine's host key included, so the uniqueness rule applies here too;
- **the memory is not copied**. The clone **boots**, and the programs running on the original are **not** running on it.

Cloning exists to copy a computer that was set up **by hand** — say you logged into something instead of writing a template.

### The page cache trap

When a program saves a file, Linux does **not** write it to disk immediately. It keeps the data in memory for a while — the **page cache** — and writes it out later, typically after about **30 seconds** or a little more on a normal system.

So a copy of a running machine's disk contains what the disk holds **at that moment**, which may not include the file saved a moment ago.

Before copying a disk, **flush** memory to disk — on Linux, one command: **`sync`**. Copy without it and it is as if the machine lost power at that instant: the filesystem's journal keeps it readable, but unwritten data is lost.

Demonstrated: the machine writes `order 4471 shipped` to a file, and in the same moment the host copies the disk. Searching the copy for that line: **zero** matches. The machine itself can still show the file, because it reads from its own memory.

Then a new line, `order 4472 shipped`, then **`sync`**, then copy, then search: **found**.

> **Always run `sync`, then copy.** A backup that copies an agent's disk while it is saving work can miss the file it just saved.

## 18. The life cycle: what survives what

| Operation | Disk | Memory | Address | Cost |
| --- | --- | --- | --- | --- |
| **Stop** | saved to **object storage**; server released | **gone** | new on next start | no compute while stopped |
| **Start** | read back onto whatever server is free; boots | fresh | **new** | disk upload/download makes it slow |
| **Suspend** | kept | **kept**, because the server is still holding it | same | you keep paying for the server |
| **Restart** | kept | **gone** — it is a reboot | same server, same address | fast |
| **Clone** | copied | **not copied** (boots) | new | fast |
| **Delete** | nothing kept | gone | — | — |

**Object storage** is a separate store for large files, kept apart from the running servers.

Measured on a live machine:

| Operation | Time |
| --- | --- |
| clone | 3.78 s (note present, program gone, uptime 7.62 s) |
| restart | 3.15 s (note present, program gone, uptime 6.44 s) |
| stop | ~41 s |
| start | ~37 s (new instance ID, note present, program gone, uptime 10.27 s) |

The test wrote a note, ran `sync`, then left a program sleeping. **The note survived all three operations. The running program never did.**

> **A stop is not a pause.** The memory only lives as long as the server holding it. The only thing that survives stop, start, suspend, and restart is **the disk**.

That has a direct consequence for agents: stop a machine overnight to save money while it is halfway through a task, and in the morning the files are there but **the browser is closed and the half-filled form is gone**. The agent must restart the task from what it saved to disk. To keep the running state, keep the memory — suspend, which means keeping the server.

## 19. The pattern this enables: one fresh computer per task

Everything above points at a way of running agents that differs from how we use laptops. **Do not keep one computer and clean it between tasks.** Instead:

1. launch a **fresh computer from the template**, naming the exact version;
2. wait until it responds;
3. run the agent loop on it with the task;
4. **verify deterministically** — never trust the agent's final message;
5. **delete** the computer in a `finally` block, so a crash cannot leave a machine running and billing.

Why fresh each time:

- no cookies, files, or open windows to interfere with this task;
- a failed run can be **repeated from the same start**, and because the state is deterministic you can watch exactly where it fails;
- launching is cheap and fast, so throwing the computer away is affordable;
- ten copies of a task is just ten computers — **parallelism for free**.

Measured with three tasks launched simultaneously: all three were **running in under 4 s** (3.7 / 3.5 / 3.8 s), each on its own copy of the admin job. Results:

| Task | Turns | Time |
| --- | --- | --- |
| third | 28 | 133 s |
| second | 32 | — |
| first | 30 | 171 s |

All three verified by the panel's own deterministic check. Total wall time ≈ **the slowest one**, about 3 minutes. The same three tasks sequentially on one shared machine would take about **8 minutes**, and each would inherit whatever the last left behind.

**The one limitation:** a fresh computer cannot remember. Any login the agent made in one task is gone in the next. Sometimes that isolation is exactly what you want; sometimes the task must be logged in before it starts, and handling that without handing the agent your password is the next problem.

## 20. Rent or build?

Running all of this yourself means operating the monitor and its snapshots, the disks and their copies, the control API inside every machine, the bridge for live view — and fixing it whenever it breaks.

The advice: **rent unless forced otherwise.** Two legitimate exceptions:

1. your volume is so large that the infrastructure cost exceeds **an engineer's time** to maintain it;
2. the data **may not leave your own network**.

## 21. Summary

- An agent's computer is a **virtual machine**, not a container: it has **its own kernel**, where a container shares the host's.
- It starts from a **small kernel**, with **one script** as its first program; within a second a **supervisor**, the **control API**, and a **server that is also a VNC server** are running.
- Clicks and moves go **control API → display server**; the same screen can be **watched and taken over**.
- A new computer is **not booted from scratch** — it is **resumed from a pre-saved machine**, and its memory arrives **page by page** as it is touched.
- Anything **unique** — keys, credentials, identities — is written **after** it wakes and **before** it gets a task.
- A **template** decides what the saved machine contains.
- **Disk copies are almost free**, and **the disk is the only thing that survives** stop, start, suspend, restart, and clone.
- Two records reveal all of this from inside: **uptime** and **log dates**. Together they tell you whether a machine booted or resumed.

## Review questions

1. What two things does a rented computer look like to our code, and what happens between them?
2. Which five programs did the hand-built computer have, and which two are added when the machine is remote?
3. Rank the five levels of isolation and say exactly what each removes.
4. Walk through the prompt-injection example at each level. Where does it still succeed?
5. What is a kernel, and why is it the boundary between containers?
6. What do namespaces give a container, and what do cgroups?
7. How did the demo prove a container shares the host kernel? Give the three pieces of evidence.
8. How many system calls did the browser use in ten seconds, and what does that say about the container wall?
9. What is KVM, and what is a virtual machine monitor?
10. Why does the processor run guest code directly, and when does it return control?
11. Which four devices does a minimal monitor simulate, and why does each exist?
12. Trace a guest disk write from the driver to the host file. Where is the exit, and why is it needed?
13. Compare the walls: how many entry points does a container have versus a VM?
14. Idle for 3 s: how many exits? Writing 64 MB: how many, and what is the dominant reason?
15. Why is `npf` so common when writing a large file?
16. When is a container the right choice, and when is a VM? What is the middle path?
17. List the five stages of a normal boot, and the four changes that remove almost all of them.
18. How did the kernel command line prove the machine used direct kernel boot?
19. What does a process supervisor do that a normal init does not, for an agent machine?
20. Why 1280×720 specifically? Which two limits does it satisfy, and which bug does it prevent?
21. Name all six steps of a click, and say which touch the screen.
22. Which two tools did the control API actually run, and how do they compare with the hand-built executor?
23. How does VNC reduce bandwidth, and why is websockify needed?
24. What happens when a human takes over while the agent is mid-task, and why?
25. What does a second screen give you, what does it not, and when should you use a computer instead?
26. Which two records reveal boot history, and what combination proves a machine was frozen rather than idle?
27. What four things are inside a VM snapshot, and what is kept separate?
28. Why is a resume 600× faster than a normal boot in the measured comparison?
29. Explain lazy memory restore: page fault, readahead, private copy on write.
30. An idle 1 GB snapshot resumed into 17 MB of resident memory — why, and what makes this the right time to snapshot?
31. What breaks after resuming ten copies, and which part does the kernel fix for itself?
32. Why did two resumed machines print identical shell random numbers but different kernel UUIDs?
33. What happens with SSH host keys and browser profile IDs across copies, and what is the fix?
34. What is a template, what goes in it, and why is the build run on a real machine?
35. Name the four hooks and give one job for each.
36. Build 80 s, then launches of 302 s, 20 s, and 5.4 s. What explains each number, and how do you tell a boot from a resume?
37. Where do secrets live, and why is the key inside the machine a risk that limits its lifetime and spending?
38. How does copy-on-write make ten 40 GB copies cost almost nothing, and what does a chain cost you?
39. What is a clone missing compared with a suspend, and why does that matter for hand-configured machines?
40. What is the page cache, and what does `sync` prevent when copying a disk?
41. Compare stop, suspend, restart, clone, and delete on disk, memory, and address.
42. Why is a stop not a pause, in one agent scenario?
43. Describe the per-task pattern and the four reasons it beats reusing a machine.
44. What is the pattern's one limitation, and what does it set up for later?
45. When should you run this infrastructure yourself?

## Glossary

| Term | Meaning here |
| --- | --- |
| **Base image** | Read-only disk file that every copy is layered on |
| **Backing file** | QEMU's name for the read-only layer under a copy-on-write disk |
| **Cgroup** | Kernel mechanism limiting a process group's CPU and memory |
| **Clone** | Copy of a computer's disk (not memory), with a new ID and address |
| **Control API** | The small server inside the agent's computer that performs clicks, keys, screenshots |
| **Copy-on-write** | Copying a block only when it is first written |
| **Direct kernel boot** | Monitor loads the kernel straight into guest memory, skipping firmware and bootloader |
| **Exit** | Hand-back of control from guest to host, e.g. on device access |
| **Guest** | The virtual machine's own operating system instance |
| **Hook** | Short script run at a template life-cycle moment (first boot, every boot, pre-snapshot, resume) |
| **KVM** | Linux's kernel-based virtual machine support |
| **Namespace** | Kernel mechanism giving a process group a private view of files, processes, or network |
| **npf** | The exit reason for the guest touching a not-yet-mapped memory page |
| **Object storage** | Separate store for large files, where a stopped machine's disk is kept |
| **Page** | Fixed-size memory block, 4 KB here |
| **Page cache** | Kernel's in-memory copy of recent disk data, written out later |
| **Page fault** | Processor finding a page absent, and the kernel supplying it |
| **Process supervisor** | Program that starts other programs and restarts them if they crash |
| **Snapshot** | Saved memory, processor state, and device state of a paused VM |
| **System call** | A program's request to the kernel, e.g. to open a file |
| **Template** | One file describing a computer: size, packages, files, services, secrets, hooks |
| **Uptime** | Seconds the kernel has actually been running; excludes time frozen in a snapshot |
| **Virtio** | The ring-buffer scheme for guest/host device communication |
| **VNC** | Protocol sharing a screen as changed rectangles |
| **WebSocket** | Long-lived browser connection used to carry the VNC stream |
| **XTEST** | Display-server extension that injects input as if from real hardware |

## Related notes

- [01 — How an AI Model Uses a Computer](01%20-%20How%20an%20AI%20Model%20Uses%20a%20Computer.md) — the five desktop programs, the executor, and the screenshot pipeline this machine runs.
- [02 — How AI Agents Read the Desktop — The Accessibility Tree](02%20-%20How%20AI%20Agents%20Read%20the%20Desktop%20-%20The%20Accessibility%20Tree.md) — the structure-first reading that the control API of a managed computer may or may not expose.
- [04 — AI Harness: An In-Depth Explanation](04%20-%20AI%20Harness%20-%20An%20In-Depth%20Explanation.md) — the sandbox, permission, and verification layers this note shows in their concrete form.
- [05 — DeepSeek Harness: Agentic AI Crash Course](05%20-%20DeepSeek%20Harness%20-%20Agentic%20AI%20Crash%20Course.md) — the same containment advice applied: run the harness in a container rather than trusting a permission prompt.
- [06 — MCP Crash Course](06%20-%20MCP%20Crash%20Course%20-%20Everything%20You%20Need%20to%20Know.md) — the alternative to giving an agent a whole machine: give it named tools instead.
- [07 — Local AI: Getting Started with Local Models](07%20-%20Local%20AI%20-%20Getting%20Started%20with%20Local%20Models.md) — the opposite arrangement: no rented machine at all, with the model and everything else on your desk.
- Day 4 — Containers with Docker — the layering and isolation ideas reused by copy-on-write disks.

## Source

- Video: *How an AI agent's cloud computer works*, transcript supplied by the reader. The talk's teaching order is followed above. The video is sponsored by, and demonstrates, a commercial agent-computer provider; product claims are reported as demonstrated and not independently verified. Measurements come from the speaker's own server and from that provider. This note covers Linux only, as does the talk.

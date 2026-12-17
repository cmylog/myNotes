---
tags:
  - ai-agents
  - computer-use
  - llm
  - linux
  - automation
source: "How an AI model uses a computer (video transcript supplied by the reader)"
created: 2026-12-10
status: evergreen
part: 1
---

# 01 — How an AI Model Uses a Computer

## Main idea

A large language model cannot click, type, or scroll. It can only read text and write text. When we say an AI "uses a computer", we are describing a partnership: the model writes a small, fixed-format request describing an action, and **our program** performs that action on a real machine. The model is the brain that decides; our code is the hands that execute.

The model's whole world is whatever our program shows it. If we send an old screenshot, it reasons about an old screen. If our click misses the button, it believes the button was never pressed. So most of the difficulty in building a computer-using agent is not in the model at all — it is in the program around it.

This note follows the order of the original talk: the request/response loop, the machine the agent runs on, how input and screenshots work, how the model turns pixels into a click, and what it costs.

## 1. The model can only read and write

A **large language model (LLM)** is a system trained to predict the next piece of text given everything before it. That single skill is the whole interface. It has no hands, no eyes, no mouse driver.

So a phrase like "the AI opened a browser and clicked Submit" is shorthand, not a description of what happened. Something else did the opening and the clicking. Everything in this note is about that "something else".

A useful mental split:

| Part | What it does | Can it act? |
| --- | --- | --- |
| The model | Reads text and images, writes text | No |
| Our program | Performs actions, captures results | Yes |

## 2. Tool calls: how text becomes an action

The AI companies that train these models also define a **fixed list of actions** the model is allowed to ask for: take a screenshot, click at a position, type text, scroll, and so on. The model is trained with that list in mind, and when we call the model through an API we can enable the list for that call.

The model still cannot perform any of those actions. What it can do is write, in a fixed format, *which* action it wants and *with what values*. That message is sent back to us. We read it and run it ourselves.

That message is called a **tool call**. Our program's reply is called a **tool result**.

```mermaid
sequenceDiagram
    participant M as Model
    participant P as Our program (executor)
    participant C as Agent's computer

    P->>M: conversation so far (text + screenshots)
    M-->>P: tool call: click at (x, y)
    P->>C: perform the click
    C-->>P: screen has changed
    P->>M: tool result (new screenshot)
    M-->>P: next tool call ...
```

Two facts to keep in mind, because everything else follows from them:

1. **The model only writes.** Every "action" it takes is text.
2. **Our code is the executor.** It is the model's hands.

### What a tool call looks like

Tool calls arrive as a separate, structured block from the model service — we do not have to dig them out of prose ourselves. A simplified example:

```json
{
  "type": "tool_call",
  "id": "call_a71f3c",
  "name": "left_click",
  "input": { "x": 512, "y": 742 }
}
```

- `type` says this is a request to use a tool.
- `id` is a random string. It exists so that when we answer, our answer can be matched to this exact request.
- `name` is the tool, here `left_click`.
- `input` holds the arguments — in this case, the two screen coordinates.

Read plainly: "click the left mouse button at this position on the screen."

### What a tool result looks like

Our reply is equally small:

```json
{
  "type": "tool_result",
  "tool_call_id": "call_a71f3c",
  "content": "OK"
}
```

- `tool_call_id` repeats the request's `id` so the two can be paired.
- `content` is the result as text — or an image, if the model asked for a screenshot.

Why is the click result only "OK"? Because the model's next step will be another screenshot anyway. After clicking, it looks at the screen to see whether the click worked. It does not need us to describe the click's effect; it needs to *see* it.

### The model sees only what we show it

This is worth slowing down for. The model has no independent access to the machine. It sees exactly the screenshots we send and nothing else. If our program sends a stale or cropped or wrongly scaled image, the model has no way to know. It will reason confidently about a world that does not match the real screen.

That makes one requirement central: **the code we write must be as accurate a pair of hands and eyes as possible.**

## 3. The agent loop

The repeated cycle is:

1. Model writes a tool call.
2. Our program performs it.
3. Our program sends back a tool result.
4. Model reads the result and decides what to do next — usually another tool call.
5. Repeat.

Because no human is in the middle of this cycle, it is called an **agent loop**. Every time we call the model we resend the whole conversation so far — the instructions, every tool call, every tool result — with the newest item last.

A single task is therefore not one request and one answer. "Find this customer and approve all their reviews" is a loop that may run thirty or fifty times, each cycle doing one small action.

### How the loop stops

There are two stopping conditions, and a working agent needs both.

**The model decides it is done.** It stops writing tool calls and writes an ordinary text answer instead. Our program sees a response with no tool call in it, and that is the signal to stop.

**We decide.** Every turn of the loop is a paid API request. A confused model will not necessarily stop: it keeps clicking the same wrong spot, glances at the screen, clicks again. A concrete failure case from the talk — a cookie banner covers the button the model wants. The click lands on the banner, the page does not change, so the model concludes "the click did not go through" and clicks again. Forever.

So our program counts turns and refuses to continue past a configured **step limit**. That is the safety brake that stops us paying for a model that is going nowhere.

> A step limit is not a polish item. It is what makes the cost of a broken run predictable.

## 4. Which machine does the agent use?

Our program has to perform real clicks somewhere. The obvious answer is the computer in front of us — the program already runs there, the browser is already logged in, everything is reachable.

That is also the most dangerous choice. **The click action carries no permissions.** Wherever the pointer can go, the program can click — in any application on the screen. If your laptop's browser is logged into your mail, the agent can read your mail and send mail as you. If a terminal is open with access to production servers, the agent can type into it.

And the thing deciding those clicks is a model that reads *everything on the screen*, including text written by strangers on some random web page. That is the setup for **prompt injection** — instructions hidden in page content that hijack the agent — which deserves its own treatment later. The rule here is enough for now: the agent must work on **its own computer**, and that computer must hold nothing sensitive.

You do not need a second physical machine. A cheap, isolated Linux environment is enough on any host OS. The most efficient isolation is a **container**: a group of processes that the kernel keeps separate from the rest of the machine, with their own files and their own network, starting in about a second once configured.

### The catch: containers have no screen

The agent works from pictures of the screen, so it needs a display to capture. A container on a server has no monitor and, usually, no graphics card to drive one.

The resolution is to notice something about what a "screen" really is on Linux.

**Applications do not draw to the monitor.** They connect to a separate program and ask it to draw on their behalf. That program is the **display server**. The classic one is called **X**.

A browser that wants a window connects to the display server, asks for a window of a given size, and hands over its content. The display server composes all windows together and keeps the whole screen picture in memory. On a normal computer it then hands that picture to the graphics hardware, which is what puts it on the monitor.

The key detail: **the display server does not care where the picture goes.** There is a variant that keeps the picture in ordinary memory and gives it to nobody. That is a **virtual display**. It still has a width, a height, and a colour depth — a complete screen, minus the hardware.

```mermaid
flowchart LR
    A[Browser / app] -->|asks for a window| B[Display server]
    C[Other apps] -->|asks for a window| B
    B --> D[Whole screen picture<br/>in memory]
    D -->|normal computer| E[Graphics card → monitor]
    D -->|virtual display| F[Nobody. It just stays in memory]
```

So a server without a monitor can still run a full graphical desktop — invisibly.

### Why not just use a headless browser?

If you have done browser automation, you may know that browsers can run without a screen: a **headless browser** loads and renders pages without drawing a window.

But a headless browser is *only a browser*. We are building an agent that should work with **anything that draws a window**: a spreadsheet, an installer, a file dialogue, a legacy desktop program — or a browser. All of them draw through the display server, so a virtual display covers all of them. (For browsers alone there are better tools, which is a separate topic.)

### What the demo showed

Starting the virtual display with display number 1 and a 1280×720 screen produced nothing visible — there is no screen. Asking the display server for its status returned the screen size it is managing. Starting a browser with one special instruction — *which display to connect to* — also produced nothing visible.

How do we know it worked? We ask the display server for the list of windows it is currently holding. It reports one browser window with the page title, sized 1152×648. The browser had started, opened a window, and drawn a full page into memory on a machine with no monitor.

### Two more programs

**A window manager.** With more than one application on one screen, windows need title bars, positions, borders, and an answer to which window is in front. Without a window manager every window opens at the top-left corner on top of the others. The **window manager** is the program that owns that placement logic.

**A remote desktop viewer.** This one is for *us*, not the agent. It streams the screen to a browser so we can watch what the agent is seeing. Without it there is no way to look at that memory-only screen.

So the agent's computer is four processes:

1. the virtual display,
2. the window manager,
3. the application(s) the agent drives,
4. the viewer for us.

At this point the machine is safe to hand to an agent, and its screen exists only in memory.

## 5. Giving the machine hands: input injection

Our program runs outside the machine and wants to click at (512, 742). The screen lives in a block of memory. There is no mouse attached, no pointer at all. How does a program press a button on a screen that has no pointer?

The answer is another thing the display server does: **inputs also travel through the display server.**

On a normal computer, the kernel reports that the mouse moved or a button is pressed. The display server receives that report, works out which window is under the pointer, and delivers the event — click, scroll, key press — to the application that owns that window.

So to make an application believe a button was pressed, the only requirement is that the display server *tells* it a button was pressed. Nothing physical is needed.

### XTEST

The display server has an official way to send that: an extension called **XTEST**. It exists because people who write graphical applications need automated tests, and automated tests need to press buttons too.

A program can send one request: "pretend a button is pressed", "pretend this key was pressed", "pretend the pointer moved here".

The fake event does not go straight to the application. It is inserted into the display server's own input pipeline — the same place a real device feeds. The server then does everything it would do for hardware: finds the window under the pointer, handles focus, delivers the event.

There is a shortcut — one program can send an event message directly to another program's window, skipping the pipeline — but events delivered that way carry a **mark** saying they came from another program rather than from the server. Many applications and toolkits ignore marked events for security. XTEST-injected events carry no such mark, because the server generated them through the normal path.

**That is why the application cannot tell our click from a real person's click.**

### The demo that proves it

A small test program opened a window and printed every mouse event it received. A command-line tool using XTEST then moved the pointer into the window, waited for the move to finish, and clicked button 1.

The window reported a motion event, then a button press, then a button release, with the pointer position. Every line carried a field named `synthetic` — and the value was **no**. As far as the application could tell, real hardware did it.

Sending the same click directly to the window, bypassing the pipeline, produced the same press and release at the same position — but with `synthetic: yes` and an event time of zero. That is the mark.

### Splitting the program in two

The XTEST tool must run *inside* the agent's machine, next to the display server. But the agent loop runs *outside*. So the program splits:

- a **small server inside the machine** that accepts an action, runs the commands, and returns the result;
- the **agent loop outside**, sending each tool call over a local network connection.

The **executor** is that part which converts a tool call into actual commands on the machine.

### A click is not one command

For a click, it is two calls:

1. move the pointer to the position, and **wait for the move to finish**;
2. press and release the button.

The wait matters. If we send a click before the pointer has arrived, the click lands at the old position. A double click is the same cycle with a repeat count. A drag is press, move, release.

### Seventeen actions, four ideas

The model may ask for around seventeen actions, but they are variations of four:

| Family | What it covers |
| --- | --- |
| **Look** | screenshot, a closer look at one region, the pointer position |
| **Point** | clicks, double clicks, drag, move, scroll |
| **Type** | text, single keys, key combinations, a key held down |
| **Wait** | for a page that is still loading |

Each case in the executor is one or two calls to the same underlying tool. It is not much code — just variations of the same thing.

### Typing has a wrinkle

Typing goes through the same pipeline, but a fake key event does not say "this is the letter A". It names a **key code** — a physical key by number. It is then up to the display server, using the current **keyboard map**, to decide which character that key produces.

For ordinary text this is fine: the tool looks up which key makes each character, presses it, and leaves a few milliseconds between keys so even a slow application receives them in order.

But if a character has no key on the current map — an emoji, another script — there is no key code to press. The tool must take a spare key, **relabel it** for that one character, press it, and put it back. So typing plain English is fast, typing emoji or another language is slower, and in some applications it can produce the wrong characters.

When text must be exact, the reliable route is the **clipboard**: put the text there and paste.

## 6. Looking: screenshots and the wait

Capturing the screen is the easier half, because the screen *is* a block of memory inside the display server. A screenshot is a request for a copy of that memory; a small capture tool writes it to an image file, and our program reads the file and sends it as the tool result.

The subtlety is timing. **A click does not change the screen instantly.** The application has to receive the event, run its handler, maybe fetch something over the network, and only then draw. Take the screenshot immediately and you capture the screen *before* the click. The model sees no change, concludes the click did nothing, and clicks again.

So the executor waits after every action before capturing. Two seconds is a common starting value, but the right number varies wildly:

- a search box filtering a table as you type settles in a fraction of a second;
- a page that builds a report can take five seconds.

A fixed two seconds is too long for the first and too short for the second. Finding the right wait is genuinely important — and it is one of the reasons these agents feel slow.

## 7. Every operating system guards this differently

The job has three parts on any platform: **inject input**, **capture the screen**, and **get past whatever gate the system puts in front of those two**. The first two are the same everywhere; the gate is not.

### Linux with X

No gate. Any program that can connect to the display server can inject input into every window and read every pixel. On a dedicated agent machine with nothing to protect, that is exactly what we want.

### macOS

Two separate permissions, granted per application in the privacy settings, by the user:

- **Accessibility** — controlling the computer, including posting input events;
- **Screen Recording** — capturing what is on the screen.

A program can ask whether it has been granted a permission, and can trigger the system prompt. But granting is the user's action, not the program's. The reason for the gate is that a process able to post any event can operate every application you are logged into.

**The demo.** A test window with a button and a counter; a program that posts a mouse-down and mouse-up at the button, with no permission granted.

- The program asks the system whether it is trusted: **false**.
- It posts both events: both calls return **without any error**.
- The counter still says clicked zero times: the click did not work.

There was no error, no exception, no refusal — only silence. The person at the screen, however, saw a prompt, naming the *Terminal*, the application that launched our program. Granting it opened Accessibility settings, where the terminal was already listed but switched off; enabling it required a password. Running the same command again: trusted is **true**, the posts go through, the counter reads one.

Two consequences:

1. **Failure is silent.** You cannot detect a missing permission from the function's return value.
2. **The prompt appears once per application and never again.** Reset the permission and post another click, and no prompt appears — the click is simply dropped.

Consider the realistic setup: the agent runs as a background service on a Mac mini at home with no monitor attached. The prompt appears in that machine's display server, where nobody can see it. Every click after that is dropped. The model asks for a click, the executor reports success, the next screenshot is unchanged, the model tries again — until the step limit breaks the cycle.

So on a Mac, when clicks do nothing, the first thing to check is **which application the system thinks is asking**, and whether it is enabled.

### Windows

No toggles. Every process runs at a **trusted level** (Windows calls it an *integrity level*), and a process can only inject input into applications at the same level or lower.

Ordinary programs run at the ordinary level, so a script can click a browser or an editor with no setup at all. But anything started as administrator runs higher, and clicks into it are blocked.

Here too the block is **not reported**: the call returns as if the event went through. In practice this bites when the agent has to drive something like an installer that opened elevated.

### Linux with Wayland

Newer Linux desktops replace the classic display server with a design called **Wayland**, where an ordinary program cannot inject input or read other windows. The XTEST tool does nothing. All automation input goes through a channel the desktop controls, and it asks the user first.

That is the better design for a personal laptop. For the agent machine we built, the classic display server was chosen deliberately: it is a dedicated machine with nothing else on it and nothing to protect.

> **Debugging rule.** If the agent seems to click nothing while the click call keeps returning success, suspect a permission gate before suspecting the model.

## 8. What the model actually receives

A model does not look at a picture the way we do — all at once, in full detail, as a whole. Before it sees anything, the picture is cut into small squares, and each square becomes one unit of input, the same way a word becomes one unit of input.

- A **patch** is a 28×28 pixel block of image.
- A **visual token** is one position in the model's input that came from an image rather than from text.

So from the model's side, a screenshot is a row of visual tokens, one per patch. And tokens cost money.

### The arithmetic

For 1280×720:

- 1280 ÷ 28 ≈ 45.7 → **46** patches across
- 720 ÷ 28 ≈ 25.7 → **26** patches down
- 46 × 26 ≈ **1,200 tokens per screenshot**

For 1920×1080:

- 69 × 39 ≈ **2,700 tokens**

That looks like only about 1.5× more, but in practice the cost more than doubles, because **cost follows area, not width**. A bigger screen also makes every button and icon smaller in the image, so it does not even help the model aim. That is why the default is a small screen around a thousand pixels wide.

### Hard limits, and why we must resize

Every model has a largest picture it accepts, expressed as a **longest edge in pixels** and a **maximum number of visual tokens**. For most models the longest edge is around 1,500 px; some newer large models accept up to 2,500.

If you paste a normal oversized image into a chat, the service quietly resizes it. **It will not do that for screenshots returned by your executor.** An oversized screenshot is rejected with an error.

The reason matters: if the service resized silently, the model would receive a picture of a different size than you think you sent, and every coordinate it wrote back would no longer match your image. So resizing is our job.

### The scale factor

Take a 1920×1080 screen. Suppose the model accepts that size, but at 2,700 tokens per screenshot we do not want to pay for it — we want under 1,500. We must satisfy both limits; here the patch count is the binding one.

Resize to **1456×819**, which keeps the proportions and fits both limits. Now two pictures exist:

- the **real screen**, where clicks actually happen;
- the **smaller picture**, which is what the model sees.

The **scale factor** is the ratio: 1456 ÷ 1920 ≈ 0.76, roughly three-quarters.

The model has no idea about the real screen. It writes coordinates in the space of the picture it was given, because that is its only perspective.

### Following one click end to end

A Save button sits at the exact centre of the real screen: (960, 540). In the resized picture the same button is at (728, 410).

- The model answers **(728, 410)** — correct, for the picture it saw.
- The executor must **not** use those numbers directly. It divides by the scale factor: 728 ÷ 0.76 ≈ 960, and 410 ÷ 0.76 ≈ 540.
- The click lands on the centre of the button.

### The bug that always misses the same way

Skip the division, and the click lands at (728, 410) on the real screen — about 200 px left and 100 px above the button. For a button near the bottom-right corner the miss is about 400 px. For a button near the top-left, the click lands almost correctly.

That is the signature of this bug: **every click misses in the same direction — toward the top-left — and the miss grows with distance from that corner.**

In the demo, six buttons were laid out across a 1920×1080 screen with the scaling switch off. All six clicks crowded toward the top-left. The model then explained the failure as "the page probably moved the buttons after the first click", which was wrong; the fault was in the executor. With the switch on, all six hit.

Two more places the same mistake appears:

- **High-density (Retina) displays** produce a screenshot with twice as many pixels as the coordinate space in each direction — a second factor of two before any resizing.
- **The conversion runs both ways.** When the model asks where the pointer is, the executor must convert the real position *back* into picture space, or the model gets a location that does not match what it sees.

> Rule of thumb: give the agent a screen small enough that no resizing is needed at all.

### Models that answer on a grid

Not every model answers in pixels. Some are trained to answer on a fixed grid: coordinates between 0 and 999 in each direction, regardless of image size. The centre of any screen is (500, 500). Converting is the executor's job — divide by 1000, multiply by the real width or height.

### Looking, in four steps

1. Copy the screen.
2. Make sure the picture fits — and remember the scale factor if you resized.
3. The model receives patches, not pixels — about 1,200 of them for a 1280×720 screen.
4. Coordinates come back in picture space, so scale them before clicking.

## 9. Grounding: how a text model learned to point

A language model was given 1,200 squares of image and answered with two numbers that land on a button. How does a model trained to write text learn to point at a position?

It is not a special module inside the model. When it answers "728, 410" it produces those digits the same way it produces any text: one token after another, each chosen as the most likely continuation of everything before. Which means it **can be wrong the same way any text can be wrong**.

That skill — turning a description of where something is into a number — is called **grounding**.

Grounding does not come free with text ability. A model can be excellent at text and code and still fail at pointing. It can describe a screenshot perfectly — "a blue Save button under a form with four fields" — and still be unable to say where the button is, unless it was specifically trained for that.

### Where the training data came from

You would need millions of examples of the form: *this screenshot, this element's description, this element's position*. Hiring people to draw boxes is slow and expensive.

The trick: take a few hundred thousand real web pages, render each in a browser, and take a screenshot. Then ask the **browser engine** itself for every link, every button, every label, and the exact rectangle each one occupies. That is the training data, with no human involvement. For icons with no visible text, many icon libraries have a short description that appears on hover — that serves as the label.

A few hundred thousand pages yield roughly a million examples, usable in two directions:

1. given the picture and a description, write the position;
2. given the picture and a position, write the text found there.

### The irony worth noticing

We are building an agent that works from **pixels**, and to teach it we used **structure**. The thing the agent is meant to stop needing is exactly the thing that taught it. (The next step in the field is to read that structure at runtime instead of guessing from pixels — a separate topic.)

### Why a calculator teaches it a spreadsheet

Practising on a simple program — a calculator, a text editor — helps when it later meets complex software it has never seen. What it learns is not "how to use a calculator". It learns the skill of looking at an interface the way a human does, finding where a thing is, and driving it. That is why an agent can be pointed at an internal admin panel nobody trained it on and still drive it.

### The weakness: small targets

The model's smallest unit of vision is one patch, 28×28 px.

- An ordinary web button is bigger than a patch — it covers five or six patches, plenty of context to locate and aim at.
- A 16×16 toolbar icon covers about a third of one patch. The rest of that patch is filled with whatever surrounds the icon. Resizing to fit the context window shrinks it further.

So the difficulty of pointing depends on **the target's size relative to the whole picture**, and it degrades as the target shrinks. Once the target is smaller than a patch, positioning becomes very hard.

### The fix: zoom, not retraining

The solution is not a better model but a narrower search. First narrow to the right region of the screen, then ask the model to point inside that region. That is the **zoom** tool.

The model sends a rectangle; the executor cuts that rectangle out at full detail, scales it up to normal picture size, and returns it as a screenshot. The icon that was a third of a patch now covers several patches, and the model can tell it apart from its neighbours.

Two things to remember about zoom:

1. **Coordinates are still in full-screenshot space.** The zoomed image is for reading and understanding, not for answering. Overall actions are positioned on the full picture.
2. The rectangle's four numbers also arrive in picture space, so they need the same scale-factor treatment.

**The demo.** An editor with three toolbars of small icons on a 4K screen; the model receives a 1456 px wide picture, so a 16 px icon is about six pixels — a corner of one patch. The task: click the *strikethrough* icon.

- **Without zoom:** the model thinks for nearly 23 seconds and clicks correctly — but the reasoning shows it picked the fourth position after bold, italic, and underline because that is where most editors put strikethrough. Confidence: about 60%. It guessed from convention, it did not see the icon. Move the icon, or switch the application's language and reorder the toolbar, and the guess fails.
- **With zoom:** it asks for a closer look at the toolbars rectangle, then a closer look at one corner of it, then points at the same coordinates — this time by looking. Confidence: 95%.

Zoom converts a guess into a measurement. It also costs: two extra cycles and the tokens for the zoomed images. So use it for small targets, not for a button already large enough to hit from the full screenshot.

## 10. What else the model is trained for

Beyond pointing, these models are trained on:

- **Perception** — describing every element on a screen, and captioning the screen as a whole, so it knows which page it is on and not just which region.
- **One vocabulary of actions** across desktop, web, and phone, so "click" means the same idea everywhere and the model does not need a different mental model per platform.
- **Documenting its reasoning** before each action.
- **Splitting a job into steps and noticing when a step fails.**

There is a data problem here too: the internet does not contain enough recordings of people using computers the way they use them at work. To compensate, companies let the model practise on hundreds of virtual machines like the one we built, run it on many tasks, record every attempt, filter out the failures, correct them, and feed the corrected attempts back into training.

## 11. Putting it together: batching

With all the parts working individually, give an agent an end-to-end job of fifty or sixty actions and the first thing you notice is that **one action per cycle is slow**. Every cycle is a full API request, and each takes seconds because of reasoning.

Click a search bar, type a name, look at the result: three cycles, three API requests, three waits — for something a human does instantly.

So the model is allowed to write **several tool calls in one answer**: a **batch**, a short pre-planned sequence like click → type → screenshot. One request instead of three.

How often it batches depends on the task. If the next action depends on what appears on screen, it sends one action and looks first. If a few actions belong together, it sends them as a batch.

### Three rules the executor must follow

Because the model is making assumptions while planning the whole batch:

1. **Order.** Tool calls run one after another, in the order written. No reordering, no parallel execution. Typing only makes sense after the click focused the search box.
2. **Stop at the first failure** — where failure means something the executor can actually observe: a command returned an error, or the model's coordinates are not on the screen.
3. **Every call gets a response.** If call two fails, calls three onward still receive a status saying they were skipped because of the earlier failure. The model can then see exactly how far it got and replan from there.

### The approval trap

Many products ask a human to confirm irreversible things — a purchase, a deletion, sending a message. The natural place to put that check is in the loop, once per cycle, before running what the model asked.

With batches, that is the **wrong place**. One batch can contain both "click checkout" and "click pay". Approve per cycle and you have approved all of it.

The rule: **the approval check belongs inside the executor, in front of every individual action, evaluating each action on its own.**

## 12. A full run, measured

The demo task, on a small admin panel with customers, orders, and reviews:

> Find the customer named Smith with the most orders, accept all of that customer's pending reviews, then mark their most recent pending order as delivered.

Simple to say. For the agent it needs searching, comparing across rows, moving between three sections, paging through results, and two different kinds of change.

The log prints one line per cycle: cycle number, input tokens sent, and the actions requested. Results:

- the first request was about 4,700 tokens, mostly the initial screenshot;
- it clicked the search box, typed "Smith", read rows, scrolled;
- the token count climbed: 6,000 → 7,500 → 9,000 → 10,500 … past 22,000 by cycle 25, then dropping to about 11,500 at cycle 26;
- total: **31 cycles, 35 actions, 424,000 tokens, 2.2 minutes**;
- a separate check compared the database before and after: **4 of 4 reviews accepted, order 816 delivered**.

### Never trust the model's claim of success

The run summary shows cycles, tokens, and time. The fourth thing you need — *was the job actually done?* — cannot come from the model's message. A model that gave up, or hallucinated at the end, will still say it finished.

Verification must be **deterministic and programmatic**: here, open the database file from before the run and after, and count the accepted reviews and delivered orders. Not a sentence read from the model's output.

## 13. Context growth, caching, and the cost of forgetting

The token column only went up for a reason: the model has no memory between requests. Every cycle resends the whole conversation — instructions, tool descriptions, every call, every result, and **every screenshot taken so far**.

- Cycle 1 sends one picture.
- Cycle 2 sends the first picture plus a new one.
- By cycle 30 it is sending 30 pictures, and only the last is new.

At ~1,200 tokens per picture, cycle 30 alone carries ~36,000 tokens of images. Over a fifty-cycle run that is about **1.5 million tokens of pictures**, most of it showing screens that no longer exist.

### Prompt caching

The API feature that helps is **prompt caching**. The service keeps the *processed form* of the beginning of your request for a few minutes. When the next request begins with exactly the same content, that work is reused, and a cache read costs about **a tenth** of the normal price.

The shared beginning is the **cache prefix**. To enable it, you mark a point in the request — "keep everything up to here" — and can place a few such marks, moving the last one forward each cycle.

Two properties to remember:

- Stored work expires after a few minutes, but **each use resets the clock**. As long as the next request comes less than about five minutes later, the cache survives.
- Matching starts at the **first character** of the request. Change one character early on and everything after it must be reprocessed at full price.

### Why not just delete old screenshots every cycle?

The obvious cleanup — keep the last few screenshots and drop the oldest each time — breaks the cache. The oldest picture sits early in the request, right after the tool descriptions. Remove it and every later byte differs, so everything after that point is reprocessed at full price, every cycle.

The fix is counter-intuitive: **delete rarely, and in a block.** Leave the conversation alone for many cycles so each request is just the previous one plus a little at the end, letting the cache match. Then, on one cycle, remove a whole block of old screenshots and accept losing the cache once. The next cycle rebuilds it.

A good trade-off from the demo: **keep the last three screenshots, and do the cut once every 25 cycles.**

### The two runs compared

Two extra columns: **cache write** (tokens processed fresh and stored) and **cache read** (tokens taken from cache).

| | Cut every cycle | Cut in a block |
| --- | --- | --- |
| Cache read per cycle | 454 — only the tool descriptions | ~everything; ~1,300 new tokens written |
| After a cut (cycle 26) | — | falls to 454, back to normal at 27 |
| Cache read share of tokens | 73% | 93% |
| Tokens written to cache | 108,000 | under 30,000 |
| Cost in normal-token units | ~165,000 | ~78,000 |
| Cycles | ~38 | ~32 |
| Cost per cycle | ~4,300 | ~2,500 |

The second run sent **more** tokens and was still cheaper, because cached reads cost 10% of normal while cache writes cost 25% **more** than normal — so writing 108,000 tokens versus under 30,000 is where the money went. Per cycle, cutting every cycle costs about three-quarters more.

Scaled up to a job that runs 200 times a day: over **21 million** tokens written to cache per day for the naive version, under **6 million** for the block version. The tool descriptions still matched, so it was never a catastrophe — we simply paid for work we threw away.

There is also a hard ceiling regardless of price: the context has a maximum size, and **images have their own limit** — once a request holds more than twenty images, stricter size restrictions apply. Keeping every screenshot blows past twenty images in about twenty cycles.

## 14. Screen or shell? Use pixels only when you must

Tools that give a model a screen usually also give it a **shell** and a **file editor**. Through the shell, the model can write a command that the executor runs inside the agent's machine, and the output comes back as text — no images.

Rename 40 files to a pattern:

- **Through the screen**, using a file manager: select one, rename, screenshot, repeat — a hundred-plus actions.
- **Through the shell**: one command and a very short result.

The rule: **use the screen only for what can only be done through the screen.** Anything reachable by a command or an API should go that way — faster, more accurate, cheaper.

### The other side of the rule

Can a pixel-only agent work on software that was never built to be automated? The demo: a **desktop spreadsheet** (not a web page), with the task of building a chart from a table and saving it as a PDF. There is no page behind the window to read, and no ready-made command to build the chart.

So the agent looked at the screen, selected cells, opened the chart dialogue, kept looking and interacting, produced a chart with nine columns, then used File → Export as PDF, named it, and saved.

Result: **18 cycles, 29 actions, ~200,000 tokens, 1.2 minutes** — and `report.pdf` was verified by listing the home folder.

Not fast, but it worked, on an application nobody designed for automation. That is what pixels buy you.

## 15. The whole cycle in one pass

1. The model reads about 1,200 patches of the screen.
2. It writes a tool call with two numbers.
3. Our agent loop receives them, checks the step limit, and hands them to the executor.
4. The executor scales the numbers back to real screen space and runs a command.
5. The command uses XTEST; the display server inserts a fake button press at the front of its input pipeline.
6. The application receives a click indistinguishable from a human's, and accepts it.
7. The application redraws into a block of memory attached to no monitor.
8. We wait for the drawing to finish.
9. We copy that memory into an image file.
10. We send it back to the model, and the loop repeats.

That is the whole cycle, every time an AI uses a computer.

## 16. What is left open

These agents are slow, expensive, and can go in circles — and now the reasons are visible: one API round-trip per action, whole-conversation resends, screenshots priced per patch, and loops with no progress. Three things were deliberately left for later:

1. **Reading structure instead of pixels.** The web page we spent the whole talk automating already knows where each element is. Reading that structure and keeping pixels as a fallback is the next step.
2. **Keeping it safe** — prompt injection, permissions, what the agent may touch.
3. **Where it should run** — the production and scaling side of the machine.

## Review questions

1. Why is "the AI clicked the button" imprecise? What actually happened?
2. What are the two facts that the rest of the design follows from?
3. Why does a click's tool result contain only "OK" rather than a description of what changed?
4. Name both ways the agent loop stops, and explain why the model-only stop is not enough.
5. Why is running the agent on your own laptop dangerous, even if the model behaves well?
6. What is a display server, and why does a virtual display make a monitor optional?
7. Why is a headless browser not a substitute for a virtual display?
8. What is XTEST for, and why can the application not tell an injected click from a real one?
9. Why must the executor move the pointer and wait before clicking?
10. Why is typing an emoji slower and less reliable than typing English?
11. Why does the executor wait before taking a screenshot after an action, and why is no fixed wait correct?
12. On macOS, what happens when a click is posted without Accessibility permission? Why is that worse than an error?
13. A 1920×1080 screenshot is resized to 1456×819. A button the model places at (728, 410) must be clicked where, and why?
14. All clicks miss toward the top-left and the miss grows with distance from that corner. What is the bug?
15. Why can a model describe a screenshot perfectly and still fail to point at a button?
16. How were millions of grounding examples produced without hiring annotators?
17. When is zoom worth its extra cost, and which coordinate space does the model answer in afterwards?
18. In a batch, why must approval checks sit in front of each action rather than once per cycle?
19. Why is the model's own claim that it finished not evidence that the task is done?
20. Why is deleting one old screenshot per cycle more expensive than deleting a block every 25 cycles?

## Glossary

| Term | Meaning here |
| --- | --- |
| **Agent loop** | The repeating cycle of tool call → execute → tool result → next tool call, with no human in it |
| **Batch** | Several tool calls written in one answer and executed in order |
| **Cache prefix** | The shared beginning of a request that prompt caching can reuse |
| **Container** | Kernel-isolated group of processes with their own files and network |
| **Display server** | The program that composes windows and owns the screen picture |
| **Executor** | Our code that turns a tool call into real commands on the machine |
| **Grounding** | The trained skill of turning "where is this thing" into coordinates |
| **Key code** | The number naming a physical key, which the keyboard map turns into a character |
| **Patch** | A 28×28 pixel block of an image, the model's unit of vision |
| **Prompt caching** | Reusing the processed form of an earlier request's beginning to cut cost |
| **Scale factor** | Ratio between the resized picture the model sees and the real screen |
| **Step limit** | A configured maximum number of loop turns, to stop runaway cost |
| **Tool call** | The model's fixed-format written request to perform an action |
| **Tool result** | Our reply to a tool call: text or an image |
| **Virtual display** | A display server variant that keeps the screen in memory and shows it nowhere |
| **Visual token** | One input position that came from an image patch instead of text |
| **Window manager** | The program that positions windows, draws borders, and decides stacking |
| **XTEST** | The display server extension that injects fake input events into the normal pipeline |

## Related notes

- [02 — How AI Agents Read the Desktop — The Accessibility Tree](02%20-%20How%20AI%20Agents%20Read%20the%20Desktop%20-%20The%20Accessibility%20Tree.md) — the sequel: reading the application's own structure instead of guessing from pixels.
- [03 — How an AI Agent's Cloud Computer Works](03%20-%20How%20an%20AI%20Agent%27s%20Cloud%20Computer%20Works.md) — the machine these steps run on: virtual machines, resumed snapshots, templates, and copy-on-write disks.
- [04 — AI Harness: An In-Depth Explanation](04%20-%20AI%20Harness%20-%20An%20In-Depth%20Explanation.md) — the wider view: context, memory, tools, verification, and permissions around any model.
- [05 — DeepSeek Harness: Agentic AI Crash Course](05%20-%20DeepSeek%20Harness%20-%20Agentic%20AI%20Crash%20Course.md) — the practical counterpart: installing a harness, writing a spec, and turning trust into checks.
- [06 — MCP Crash Course](06%20-%20MCP%20Crash%20Course%20-%20Everything%20You%20Need%20to%20Know.md) — how the tools those agents call are exposed as a protocol, and how one malicious server abused it.
- [07 — Local AI: Getting Started with Local Models](07%20-%20Local%20AI%20-%20Getting%20Started%20with%20Local%20Models.md) — running the model behind this loop on your own hardware, and why memory sets the ceiling.
- Network Ports Explained — the local connection between the outside agent loop and the executor server inside the machine.

## Source

- Video: *How an AI model uses a computer*, transcript supplied by the reader. The talk's teaching order is followed above; the mid-video sponsor segment has been left out. All demonstrations, numbers, and behaviours described are the speaker's reported results, not independently verified here.

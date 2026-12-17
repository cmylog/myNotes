---
tags:
  - ai-agents
  - computer-use
  - accessibility
  - desktop-automation
  - linux
source: "How AI agents read the desktop: the accessibility tree (video transcript supplied by the reader)"
created: 2026-12-10
status: evergreen
part: 2
---

# 02 — How AI Agents Read the Desktop — The Accessibility Tree

## Main idea

A screenshot is a lossy copy of an interface. The application that drew it knows far more than the picture shows: every control's real name, whether it is enabled, its exact bounds, and what it can do. That knowledge exists for a different reason — screen readers needed it — and every major operating system exposes it through an **accessibility API**.

An agent that reads that tree stops guessing. It gets unique names for four identical-looking buttons, sees the options of a menu that is closed, knows a button is disabled, and presses controls **without moving the pointer at all**. Where the tree is weak — a canvas, a nameless icon, a browser that has not built its tree yet — the agent falls back to pixels.

The practical conclusion is a priority order: **structure first, pixels as the fallback.**

This note follows the original talk, which covers desktop applications on Linux, with the macOS and Windows equivalents sketched for comparison.

## 1. Where the previous pixel agent lost information

Recall the pixel agent: 31 turns on an admin task, each turn analysing about 1,200 patches of a screenshot and guessing where to click. Meanwhile the browser that rendered the page knew exactly what every element was — its name, whether it could be pressed, everything about the page. It never guessed. It had *authored* the screen.

The intuition that a human can do the job from the screenshot, so the screenshot must contain everything, is false. Three examples from one admin panel:

| What is on screen | What is hidden but real |
| --- | --- |
| Four identical `Accept` buttons in four rows | Each button's real name is `Accept Review: <review number>` |
| A `Status` filter showing only its current value | Its options — Pending, Accepted, Rejected — exist whether or not the list is open |
| A disabled button | Same shape as an enabled one, distinguished by a slightly different shade of grey |

The application turns all of that into pixels, and then the model has to reverse the process: guess the structure, guess the elements, guess each element's purpose. **The pixel agent's mistakes happened precisely in that reverse step.**

Two consequences: a target that looks identical to three others cannot be named, and a control that is not drawn cannot be reached at all.

## 2. This problem is older than AI: screen readers

Someone who cannot see the screen still has to use the same applications — click buttons, fill forms. What does such a user need from an application?

1. To know what is inside a window.
2. To know the name of everything, so it can be read aloud.
3. To know what can be done with it, if it can be operated.
4. To give the command to do it.

The helper program that provides this is a **screen reader**: it reads the interface aloud and takes commands from the keyboard.

It can do that because every major operating system provides a way to ask any application these questions. That mechanism is the **accessibility API**: the operating system's route for one program to read and operate another program's interface without looking at pixels.

The same API serves automated testing tools, password managers — and now agents.

## 3. The tree

The OS describes an application as a **tree**:

```mermaid
flowchart TD
    A[Application] --> B[Window]
    B --> C[Panel / toolbar]
    C --> D[Table]
    D --> E[Row]
    E --> F[Button<br/>Accept Review: 1042]
    E --> G[Text<br/>...]
```

Each item is a **node**, and the whole thing is the **accessibility tree**. Every control in every window has one.

### What one node contains

The first `Accept` button on the customer page:

| Field | Value | Meaning |
| --- | --- | --- |
| **Role** | `button` | The kind of node — button, checkbox, text field, table cell, menu item… |
| **Name** | `Accept Review: 1042` | What a screen reader reads aloud |
| **States** | a small set of flags | Showing? Enabled? Can take keyboard focus? |
| **Rectangle** | left, top, width, height | Exactly where it is on screen |
| **Actions** | `press` | What can be asked of it |

So a node is: **a role, a name, some states, a rectangle, and a list of actions.**

### The Tab demonstration

Pressing Tab on that page moves keyboard focus to the next control; the screen reader announces the name and then the role — "Accept Review 1042, button". That is the entire feedback loop a blind user relies on, and it is also exactly the information an agent needs.

### Reading a node that a screenshot cannot (a quiz)

The `Status` filter. Guess its role and what the tree tells you that the screen does not.

- **Role:** `combobox` — the accessibility API's name for a closed list you can open.
- **Name:** `Status`, taken from its label.
- **Children:** its options — Pending, Accepted, Rejected — **always in the tree, whether the list is open or not**.
- **One child has the state `Selected`:** that is the current value.

So the agent can read every option without opening anything, and pick one **without the open → scroll → click cycle a mouse would need**.

## 4. Where names come from

The name is the field an agent depends on most, and the application does not usually hard-code it. The **toolkit** computes it. A toolkit is the library an interface is built with: GTK or Qt on Linux, AppKit on macOS.

| Control | How its name is derived |
| --- | --- |
| Ordinary button | Its own visible label |
| Text field (no label of its own) | The label written beside it, through a link the author created |
| Icon-only button | Many toolkits fall back to the **tooltip** — the hint shown on hover |
| Web page element | A standardised algorithm, so every browser agrees — which the author can override |
| Icon with no label, no tooltip, no override | **Empty.** The tree still knows it is a button and can press it, but not what it is for |

That last row is exactly the editor with three toolbars of small icons from the previous video: pressable, unidentifiable. It is also why a screenshot fallback is not optional.

## 5. Where the tree lives on Linux

The obvious guess is the display server — it holds the screen and composes the windows, so surely it knows everything.

It does not. For a modern application the display server knows about **windows and the pixels inside them**, nothing finer. It does not know that a group of pixels is a button called Accept, because that knowledge lives inside the application and its toolkit.

So the tree must be *asked for*, over a channel.

### Message buses

A **message bus** is a daemon that carries method calls between programs on the same machine. The well-known one on Linux is **D-Bus**: every program has a name on it, every object inside a program has an **object path** that looks like a file path, and a client calls a method by naming the program and the object.

Most desktops already run one of these for general use — the **session bus**. Accessibility does not use it. It runs on its own **accessibility bus**, because the accessibility protocol is *chatty*: it produces a great many messages all the time and would crowd out everything else on the session bus.

A small launcher starts that second bus on demand, and any program can ask the session bus for its address with a method called `GetAddress`.

On the accessibility bus there is one extra process: the **registry**, the list of every application that has joined. Each application announces itself there when it starts.

A client then asks each application for a **private address** so it can talk to it directly instead of loading everything onto the daemon.

The protocol spoken over all of this is **AT-SPI** — *Assistive Technology Service Provider Interface*.

### The walk, and why it is slow

To read the File Manager's controls:

1. Ask the registry for the **desktop**; its children are the applications.
2. Each application is a pair: its bus name and the object path of its top node.
3. Pick the File Manager, call `GetChildren` on its windows object.
4. The daemon carries the call into the File Manager's process, where a **bridge library** hands it to the toolkit.
5. The toolkit inspects its real widgets and returns a list of pairs — **addresses only, not names**.

That last point is the cost model. To learn a child's name you send another call. For its role, another. For its states, another. **Every property the client does not already hold is a round trip through the bus.**

Mitigations: the client library **caches** what it has already asked for, and the protocol has a **bulk call** to fetch basic fields for many nodes at once where the application offers it. Even so, reading a whole desktop at once is very slow — so the executor reads **one window**, not the whole machine.

### Interfaces: asking only for what makes sense

A node on the bus is an object offering a set of **interfaces**. Every node has:

- **Accessible** — name, description, role, state set, parent, children;
- **Component** — its rectangle on screen, and a call to find which node is at a given point;
- **Action** — how many actions it has, a name for each, and `DoAction(number)` to execute one.

There are further interfaces for text, values, tables, selections. **A node only offers the interfaces that make sense for it**: a button offers Action; a text field offers Text and Editable Text. Deciding that is the toolkit's job.

### The bridge inside the application

Many toolkits had their own accessibility interface long before this protocol existed. Older ones — GTK3, Firefox, Chromium, LibreOffice — still describe their controls in that older form. A **bridge library** inside the same process translates each answer into the bus interfaces, and caches what it has translated. Newer toolkits such as GTK4 and Qt answer on the bus directly.

The demo's file manager is GTK3, so every call it received went through that translation.

### The executor's reader

A short Python program using **pyatspi** — the Python binding for AT-SPI — hides the bus behind ordinary objects, so reading a property *looks* like a property access but is still a round trip.

It:

1. asks the registry for the desktop;
2. picks the application by name;
3. walks depth-first from the window, **stopping at a depth limit** (some applications nest controls extremely deeply, and cutting a branch saves time);
4. reads roughly three things per node — **role, name, states**;
5. **skips any node whose states say it is not showing**, because a control that is hidden or scrolled out of view is also invisible to the model and should not be considered;
6. **except** the options of a closed list — hidden by default, and exactly the thing that screenshots also hide.

Each node prints as one line indented by its depth.

### Making it work on a fresh machine

The accessibility bus is not running by default on a minimal machine, and there is a hostile environment variable: `NO_AT_BRIDGE`, which tells every GTK application **not** to connect to the accessibility bus.

So the setup is: install the accessibility packages, and start the application **with that variable removed**. Then the launcher, a second bus daemon with its own configuration, and the registry all appear, started on demand.

Ask the session bus for the accessibility bus address, ask the registry for its children, and the answer is one bus name and one object path — the File Manager, the only application on screen. Reading its window then produces one line per node:

- the frame;
- the toolbar with buttons named **Back, Forward, Open Parent, Home** — even though on screen they are only icons;
- the sidebar of places;
- the **table of files**, with one cell for every name, size, type, and date.

No picture was taken. The same information arrived by round trips, and the measured time at the bottom is what one window of one application costs.

Because of that setup requirement, **the executor checks whether the accessibility bus exists before using it.**

## 6. macOS: the same tree, different names

Every control is an **element**, typed `AXUIElement`. The executor starts from an application's **process ID**, asks for that application's element, and reads attributes one call at a time:

| Attribute | Example |
| --- | --- |
| Role | `AXButton` |
| Title | the visible label |
| Description | where an icon-only button keeps its name |
| Value | a field's contents |
| Children | child elements |
| Rectangle | position on screen |
| Enabled | whether it can be used |

It also queries the **list of actions** a control has — the most used being `AXPress` — and makes one more call to run one.

Every one of those calls is a request **into the target application's process**, and that application is responsible for answering. The cost model is the same as Linux.

The macOS tree also flattens the way Windows does: a button the toolkit builds from a cell inside a control inside a view still appears as **one button in a window**.

Permissions: a reader that only reads the tree needs **one** switch — Accessibility. If it also takes screenshots, it needs Screen Recording as well.

macOS can also **report changes**: a client registers an observer on an element and is told whenever something happens — a window appears, a value changes.

### Demo: an application that was never built for automation

The Calculator. A small open-source driver reads the window's tree with these same calls and prints it as an outline. Every key is an `AXButton` with a name — Delete, All Clear, the digits, Add, Equals — plus an **index** and a press action. So any key can be handed to a model as a number.

The Calculator was not built for automation. It exposes the tree because it is built from the OS's own controls.

## 7. Windows: UI Automation

Windows has the same tree under different names. The current API is **UI Automation**. The root is the desktop; its children are top-level windows; **elements are built on demand** as the client walks down, so the full tree is almost never read at once.

Each element has properties: name, control type, **automation ID** (set by the developer), rectangle, enabled.

What an element *can do* is arranged differently from Linux and macOS. Windows groups behaviours into **control patterns**: one capability with its own methods, which an element may or may not support.

| Pattern | Does |
| --- | --- |
| `Invoke` | press a button |
| `Value` | read or write a text box's contents |
| `Toggle` | switch a checkbox |
| `ExpandCollapse` | open or close a menu or list |
| `Selection`, `Scroll` | pick an item, scroll a region |

A client asks which patterns an element supports before using one.

Windows offers the tree through **three views**:

- **Raw** — everything available;
- **Control** — only what a person perceives as a control or as structure;
- **Content** — only what carries information.

For an agent, the **control view** is usually what you want.

Invoking a control walks into the application's process; the part that answers is called a **provider**. An older accessibility API still exists, and UI Automation exposes it through a pattern called **LegacyIAccessible**, so old applications appear in the same tree and remain readable.

### Demo: Notepad, and a wall

Microsoft's own inspector, **Accessibility Insights**, shows the element under the pointer, its position in the tree, its properties and supported patterns, and can switch between the three views. For Notepad, raw and control look the same; in the content view the scroll bars and purely structural bars drop out.

Our own reader, in an ordinary console, walks the control view and prints each element with type and name: the window, an edit box called "Text editor", the status bar, the menu bar and its items. Pressing the `File` item, the reader looks for `Invoke`, finds only `ExpandCollapse`, expands it — and the File menu opens. No mouse and no keyboard were used.

Then a console is started **as administrator**. It reports running at **high integrity**. Point the same reader at it: **nothing. It cannot even see the window.**

Why: the console running the reader is at **medium integrity**, and a medium-integrity process cannot read or operate anything running as administrator.

> A caveat from the demo: the machine used runs every program as administrator by default, so it was reconfigured to run normal programs at medium integrity in order to show the boundary.

If you need to cross that boundary on Windows, the program must be **signed**, **installed under Program Files**, and carry **a special flag in its manifest**. That path exists for genuine assistive tools, not for agents.

## 8. Same design, three implementations

| | Linux | macOS | Windows |
| --- | --- | --- | --- |
| Node | accessible object | `AXUIElement` | UI Automation element |
| Act on it | `DoAction` | `AXPress` | control patterns |
| Change notices | bus signals | observers | events |
| Restriction | **none** | Accessibility permission | **integrity level** |

The differences are mostly names. Each system has nodes, each node can be operated, each can notify a client of change. **The only real difference is the gate.**

So an executor's *design* does not change across systems; only the *implementation* does. That is why the programs later in the series have one small function per OS — one for the Linux bus, one for Mac elements, one for Windows — all writing the same XML.

## 9. The token problem: a tree is bigger than a picture

A single window can produce hundreds of nodes, and the model has a context budget.

At 1280×720 a screenshot costs about **1,200 tokens** (1,200 patches, one token each). Now suppose a window's tree has **400 nodes**, written as one line of about **15 tokens** each: **6,000 tokens — nearly five times the picture.**

The raw tree, with every attribute and all its markup, is far larger, and a whole desktop can reach **millions of tokens**.

So the tree cannot be sent as it is. It must be **filtered**.

### The filter

Keep a node when:

- it is **showing on screen**, and
- it has **something of its own** — a name, text, a value, or an action;
- **plus** the options of a closed list, always.

Drop a **pure container** — a panel or layout box that holds only other nodes — and **promote its children to its parent**.

Keep the structural rows a person actually reads: **table rows and list items**. A row that contains a button and some text stays, because the model needs to know which button belongs to which record.

### The line format

```
[12] button "Accept Review: 1042"
     row "Review 1042 · Pending"
       text "Customer: Smith"
```

- indentation shows nesting;
- the **role** comes first, then the **name in quotes**, then any **state** such as `checked` or `disabled`;
- a node the model can act on carries a short **index** in square brackets;
- a **text-only node gets no index**, because there is nothing to do with it.

Note what is *absent*: **the rectangle**. The model does not need position or size to press a button — it needs the name. Four extra numbers on every line would inflate the text.

The executor keeps rectangles for itself in a **map from index → the node's bus address and its place on the screen**, because it may need the position later if it has to fall back to a click. **The model gets names and numbers; the executor keeps positions and addresses.**

### Which states are worth the characters

States are chosen for what they tell the model to do next:

| State | What the model learns |
| --- | --- |
| `focused` | where typed text will go right now |
| `checked` / not | a toggle's current setting |
| `expanded` | whether a menu or list is currently open |
| `disabled` | the control exists but will do nothing — saves a wasted cycle |
| `selected` | which option the list currently holds |
| `value` on a text field | the text already in it, so the model does not retype the customer's name into a field that already has it |

Nodes know much more than this; the rest is added only **if the model asks**.

## 10. The tools the model is given

The model only knows a tool exists because we list it in the request. Alongside the provider's computer tool from the previous video (screenshot, click), the executor adds:

| Tool | Input | Returns |
| --- | --- | --- |
| `read_window` | none | the filtered tree text |
| `press` | index | result of the node's action |
| `set_text` | index, text | writes into a text field |
| `choose` | index of a list, option name | selects that option |

The model can now act two ways in one request, so the **tool descriptions carry the preference**: *read the window first, take a screenshot only when the window's text is not enough.*

`choose` is the interesting one. It replaces the whole control the pixel agent struggled with: each option is its own node with an action named `Select`, so the executor finds the option by name among the list's children and runs that action — **no opening, no scrolling, no clicking**.

## 11. Does the tree actually save tokens?

The same admin panel, open in Chrome **on the agent's machine**, read through the accessibility bus.

Chrome needed two switches: the desktop's accessibility environment setting so it joins the bus, and a flag — `--force-renderer-accessibility` — so it builds the page's tree from the start.

| Observation | Size | Cost |
| --- | --- | --- |
| Tree, filter **off** | 227 lines | 2,890 tokens |
| Tree, filter **on** | 75 lines | 959 tokens |
| Screenshot of the same page | — | ~1,204 tokens |

So with the filter on, the page's text costs **less than the picture**; unfiltered it costs **more than twice**.

But the size of a tree depends on **how much is on the page, not how many pixels it has**. A screen full of imagery with little text yields a short, weak, nearly useless tree — there the screenshot is the only option.

## 12. Pressing a node is not clicking

It is tempting to assume a press reads the button's rectangle and clicks its centre. The demo shows otherwise.

The pointer is at (900, 600). A text editor window is stacked **on top of** the file manager, covering its toolbar and the Home button. The executor presses Home through its node; the report says the button's click action ran. The pointer is checked again: **still (900, 600)**. Nothing was clicked on screen, the pointer never moved — and the file manager still went to the home folder.

What happened: `DoAction` arrived in the file manager's own process, and **the toolkit ran the button's own handler — the same code a real click would have run**. No input event went through the display server, and no **hit test** (the display server's search for the window under the pointer) was needed, because we named the button directly.

Consequences, all of which fix previous problems:

- **A small target is as easy to press as a large one** — size no longer matters, only presence.
- **A partly covered button still works**, because we know its name.
- **`set_text` on an editable field goes straight in** — no keyboard map, no slow relabelling of spare keys for unusual characters.

Not every field offers that. A text box on a web page in Chrome on this machine only offers *reading*, so the executor has to focus it through the tree and then type keys.

Two more behaviours to know:

- **In browsers**, the action runs the browser's own default action for that control — a click, for a button — but the pointer never moves.
- **Some nodes offer no action at all**, for example text the page made clickable without exposing anything. Then the executor does not ask the model to aim: it **clicks the middle of the node's own rectangle**. That is a real pixel click, but the position came from the tree, not from picture analysis.

## 13. Indexes, snapshots, and going stale

The model cannot hold a bus address — it can only read and write text. So it writes `press 12`, and the executor looks up 12 in its address map and calls `do_action` on the result.

But **that index is valid for exactly one read of the window** — one **snapshot**. The moment the window changes, the numbering changes: accept one review and that row changes, the list of pending reviews shortens, and the button that was 12 may now be something else, or gone.

So:

- after **any action that changes the window**, the executor takes a **new snapshot** with completely new numbers;
- if the model sends an index from an old snapshot, the executor **refuses it with an error: "read the window again"**;
- the model never has to say which snapshot it means, because the executor holds **only one at a time** and **throws the whole map away** when the window changes.

The model is not allowed to guess what an old number meant — guessing could accept the **wrong** review.

### How the executor knows the window changed

The application tells it. The same bus carries **signals** in the other direction: a node's state changed, children were added, children were removed, a window was raised. Any listener receives them — screen readers rely on exactly this to know when to announce the control that just took focus.

This also explains a timing issue: **`do_action` can return before the window has finished changing.** So the executor listens for signals after every action and waits until they have been **quiet for a moment**, with an upper limit so a busy application cannot stall it forever.

If the children changed, the snapshot is **stale** and must be re-read. In a well-behaved application nothing changes, the old indexes are still good, and a whole round of reading is saved.

## 14. The tree is only as good as the application

The tree is built by the application, so its quality varies. Three groups:

**1. Applications built from toolkit controls** — the file manager, the Mac Calculator, Windows Notepad. They give a full tree almost for free, because the toolkit names every standard control.

**2. Applications that draw their own pixels at runtime** — a drawing canvas, a game, a 3D view. They give **one node: a rectangle with no children**, because inside there are no controls, only self-painted pixels.

The division can appear inside a single application. The file manager shows a folder as a grid of icons by default — and in that view the tree has **one empty pane**. Switch the same window to the details view and the same folder comes back as a **table with column headers and a cell for every file's name, size, type, and date.**

Same application, same files, one changed view: the tree went from nothing to everything.

**3. Browsers, and applications built on Chromium's engine.** They build the tree **only when something asks**, and for web pages there is an extra variable: the tree is only as accurate as the page author made it.

- A real `<button>` element comes with role `button` and a name from its text.
- A `<div>` or `<span>` with a click handler attached is, to the tree, **just a piece of text**. Chrome does attach an action that clicks whichever ancestor is listening, but the model still reads it as text, not as a button — so neither a screen-reader user nor the agent can tell it is clickable.

**A web page that is inaccessible to a screen reader is also hard for an agent.** Our admin panel worked well precisely because it uses real, semantic buttons with long names.

### Demo: three Chrome launches

1. **As usual:** Chrome is not in the tree at all. No application by that name, because it never joined the accessibility bus — nothing told it accessibility was on.
2. **With the environment switch:** the window appears, containing **four nodes with nothing readable inside**. Chrome keeps a page's tree off until something needs it, because once it is on, every change to the page must be copied into it immediately — a real cost.
3. **With the force flag too:** the page is there. The search box is named from the label beside it, the status list, the search button, and **every Accept button with its own name** — `Accept Review: <number>`.

That is the first trap of a structure-reading agent: **the first read of a browser can come back empty with no error reported.** An agent that trusts its input will conclude the window is empty.

Other routes exist: a Chromium-based application may have a setting of its own; on macOS a client can set an attribute called **`AXManualAccessibility`** on the application's element to ask for a tree; and some macOS apps **pause their tree while the window is hidden**, so a background agent must keep the window awake somehow.

The same curiosity, applied to the drawing program: menus and toolbar buttons come back fine with names — they are ordinary controls. But the **14 drawing tools on the left are list items with no names**, only icons, and the **canvas is one unnamed panel**: a rectangle with nothing inside. The circle and the square visible on screen **are not in the tree**, because they were painted as pixels.

## 15. Tree and pixels fail in opposite places

| | Tree only | Pixels only |
| --- | --- | --- |
| Exact names | yes | no |
| Hidden options of a closed list | yes | no |
| States (enabled, checked, selected) | yes | only as shades |
| Press without aiming | yes | no |
| Canvas, games, 3D views | blind | visible |
| Icon with no name | pressable but unknown | visible but unidentifiable |
| Tree not built yet | empty, silently | works normally |
| Four identical-looking buttons | distinguishable | ambiguous |

**Each fails exactly where the other works.** So the executor uses both, in order: read the tree first, add a screenshot when the tree is weak, when the model asks, or when the step needs to know where things are on screen.

Two useful hybrids:

- **Set-of-marks.** Draw a numbered box on the screenshot around each node from the tree, so the model can look at the picture and answer with the **number** instead of a coordinate. (It helps a lot on web pages; on dense screens it can bury the picture — see the benchmark below.)
- **Let the tree check the pixels.** When the model falls back to clicking a position, the executor can first ask the tree **which node sits at that point** — the component interface has a call for it, and macOS has an equivalent. The result goes back in the tool response: *"You clicked the exit button for this review."* The model learns what it actually pressed instead of inferring it from the next screenshot, or never learning it.

## 16. Does it work? OSWorld

**OSWorld** is the best-known desktop benchmark: real tasks on real applications, verified by the **final state of the machine**. Its authors ran the same models with four kinds of observation:

| Observation | Tasks completed |
| --- | --- |
| Tree only | ~12% |
| Screenshot only | ~5% |
| Tree + screenshot | about the same as tree alone (best for 2 of 3 models) |
| Screenshot with numbered boxes | **worse** on dense screens |

Humans who had never used the applications completed about **72%**.

Set-of-marks — a large help on web pages — lost here because dense screens such as spreadsheets end up covered by hundreds of boxes. Screenshot-only came **last for all three models**, and its authors expect it to win in the long run as frontier models improve, since a tree will never be available for every application and, where it is, costs a lot of text.

Note how the benchmark decides a task is done: **it does not ask the agent.** Each task starts from a predefined machine state, and a predefined script inspects the final state — is the file there, does the spreadsheet cell hold this value, did the setting change — deterministically.

## 17. The same job, both ways

The admin task again — find the customer Smith with the most orders, accept all their pending reviews, mark their latest pending order delivered — same model, same screen size, same prompt. One flag added: read the window's tree.

| | Pixel run | Tree run |
| --- | --- | --- |
| Turns | 31 | 39 |
| Actions | 35 | 38 |
| Tokens sent | 424,000 | 543,196 |
| Time | 2.2 min | 3.1 min |
| Job actually done | yes | yes (customer 36, 4/4 reviews, order 816 delivered) |

So the tree run did the job correctly but cost about **28% more tokens** and a minute more. Two reasons, both visible in the log:

1. **It read the window after almost every action.** The pixel agent grouped several clicks between screenshots. Every extra turn resends the whole history.
2. **The filter keeps only what is on screen**, so rows scrolled out of view were unreachable — the model fell back to the pixel tool to scroll through the long customer list.

Both are the *executor's* fault, and both are fixable: read after a **group** of actions instead of each one, and give the model a way to reach **off-screen rows**.

The cost breakdown also reads as a diagnosis: turns measure how much the model had to explore; tokens show what the exploration cost (growing with every turn because history is resent); minutes include tree round trips versus taking and sending a picture. The last row — did the database confirm it — is the only one that matters.

Crucially, the extra turns came from **reading, not guessing**: it accepted exactly the four reviews it was supposed to, and every press named its button.

## 18. One pointer, one focus: can an agent work while you work?

Apart from the scrolls and a few clicks, the tree run **pressed every button without moving the pointer** — which raises the question: could such an agent work on *your* machine while you use it?

A machine has **one pointer and one keyboard focus**. Every agent in the previous video moved the pointer and typed into the focused element. On its own virtual machine that is fine; on your laptop it means **only one of you can work at a time**.

A press through the tree never touches the pointer, so to that extent it is already out of the way. The problem remains for any step that needs a **pixel click** or a **key press**.

### macOS

- **Post the click into the system input stream** — the same stream the real mouse uses. But the WindowServer will also **move the real pointer** as a side effect, because that is what a real click does.
- **Send the click to one process, named by PID.** The pointer stays still, and for **keyboard shortcuts** this is enough — a key sent to a process arrives in that process. For **clicks** it is not straightforward: a click sent to a page inside Chrome, or any Chromium-based app, is **dropped**, because the browser only accepts clicks carrying the details the real input path adds. Open-source drivers work around this with **undocumented system calls**, and even then not everything is reachable — a 3D engine or a game reads only the real input stream, so its window must come to the front.

**The demo.** TextEdit in front, a calculator behind it, a log of the agent's activity below. The agent reads the calculator's tree and presses 7, +, 5, = through indexes. Every press goes by the accessibility route in the background: the calculator's own cursor moves over its keys and the display shows 12 — while **the typing in TextEdit never stops and the real pointer never moves**.

Two agents or one agent plus one human can work in different applications, on the same machine, at the same time.

**What is that second cursor?** It is not a mouse. It is a **painted indicator** in a transparent window placed above everything, showing where the agent is about to act. It is not connected to the system's input, and removing it breaks nothing. It exists so the human can see what the agent is doing and where — and so they can stop it.

### Linux with X11

X11 has something macOS does not: a **real second pointer**.

The machine lists one **master pointer** (the visible cursor) and one **master keyboard**, plus the devices feeding them, including the XTEST device. Create a second master named `agent`, and there is now an agent pointer and an agent keyboard, **each with its own test device**.

A program prints where the display server holds each pointer: ours at (900, 600), the agent's at the middle of the screen. A click program then moves the **agent's** pointer and clicks with the **agent's** device on the file manager's Back button — and the file manager goes back to the Reports folder. Ours is still at (900, 600); the agent's is at (90, 163), exactly on the button.

The agent's cursor is **not visible on screen**, even though the display server knows where it is — the remote desktop viewer only shows the **first** pointer. But it is real: a pointer the display server owns, with its own position and **its own keyboard focus**, fed by real or test devices.

So on one X11 display, a person and an agent can each have a pointer and work on different things simultaneously.

### Other systems

**Wayland** handles input through its compositor, so the second-pointer trick does not carry over. **Windows** routes input to **the one desktop in front of you**: a program's input goes to the foreground session, and it moves the pointer and takes the foreground. Most agents therefore cannot work in the background of the session you are using.

Advice: if you must automate Windows, run the agent in a **virtual machine**. The alternative is to open a **second desktop session** on the same machine through the system's remote-desktop loopback and show it in a window — inside that window the agent has its own pointer and focus, because it is a separate display session, while you keep your own desktop. Instead of a second pointer, Windows gives a second session.

## 19. Should an agent work in the background on your own machine?

A macOS assistant product called **Sky** could read the contents of any window — in front or in the background — through the Mac's accessibility tree, and act on it. OpenAI acquired the company, and months later its coding agent **Codex** gained a feature called *background computer use* on macOS: the agent works with its own cursor, several agents can work on one Mac at once, and none interfere with each other or with you.

The speaker has used it and rates it clearly better than screenshot-only agents on the market — because it reads the tree first and takes most actions through it, keeping screenshots and clicks **only as a fallback**, exactly like the executor designed in this series.

**Should we let an agent work in the background on our own machine?** The speaker's answer is no, and the reason is not the pointer. A background driver does solve the sharing problem. It does not change **what the agent can reach**: it is still inside *your* session, with *your* logins — your email, your bank, your cloud accounts, your password manager. The virtual cursor shows where it is working, but it cannot stop it working somewhere you did not expect.

Hence the rule: **the agent runs on a separate computer** — a virtual machine or a cloud machine — with none of your personal data or credentials. And even there, **the executor should decide which applications the agent may reach**, asking permission before using each new one, or working from a short allow-list of applications the task needs.

**An agent's workspace should be a whole computer of its own.** That is also the practical argument for one computer per agent: an agent that uses a computer needs the whole computer — the screen, the pointer, the keyboard focus, and whatever applications are open — and two agents sharing one machine will fight over exactly those things (and so will an agent and you).

## 20. Positioning is two skills, not one

One gap remains. When the tree is weak — a canvas, a nameless icon — we fall back to pixels, and something still has to look at the image and say **where** the target is. Does that need a frontier model behind an API, or can a small open model do it?

The realisation: **positioning is two different jobs.**

| Job | What it does | What it needs |
| --- | --- | --- |
| **Planner** | reads the task, the tree, and the history; decides the next step | a large, capable model |
| **Grounder** (grounding model) | takes a description plus a screenshot and returns a point | a small model trained for exactly that |

The planner writes a sentence — *"the exit button is in the second row"* — and the grounding model turns that sentence and a screenshot into two numbers. If the position is wrong, the planner only has to **write a better description** and ask again.

The practical benefit: the planner can stay behind a paid frontier API while the positioning part runs anywhere — a VPS, a rented cloud GPU — as long as it is **close to the agent's computer**, because every point costs a round trip.

The tree helps here too. The hardest part of writing a target description is saying **which** one you mean: four buttons all reading "Accept" cannot be described by their text. But the tree gives each a unique name — `Accept Review: 1042` — so a planner that read the tree can describe the target by its row, and the grounder can hit it precisely. **Even when the tree cannot do the pressing, it can still do the naming.**

### Demo: a 2-billion-parameter grounder

One rented GPU, a small open positioning model (~2B parameters) loaded from its published weights. The only change from the previous video is *which model does the positioning*. The executor sends screenshots of the same admin panel plus ten descriptions of the kinds of things the API model had clicked — the search box, the search button, the exit button in a given customer's row — and for each it prints the model's answer in its own grid, the position that becomes on the real screen, whether it landed inside the target's true rectangle, and how long it took.

Result: **8 of 10 hit.** One miss landed on the status column header instead of the status list; the other landed one row too low on the neighbouring order. **1.61 s per point**, and the model needed **4.5 GB** of the GPU's memory.

A model that size, fitting in one rented GPU, could do the job.

### Two practical lessons

**1. Every model answers in its own coordinate space.** Some answer in the pixels of the picture they were given; some on a fixed grid. The first thing to read about a positioning model is **which space its numbers are in**, then convert — the same scaling step as before, with a different divisor.

Example: a model answering on a 0–999 grid returns (512, 300) for a target. On a 1280×720 screen:

- X = 512/1000 × 1280 ≈ **655**
- Y = 300/1000 × 720 ≈ **216**

Forget that step and the click lands at (512, 300) — too far left and too low.

**2. Where it runs.** The model needs a GPU with room for its weights: 4 billion parameters × 2 bytes = **8 GB**, plus the picture and working memory. Keep it as near the agent's machine as possible, not on your laptop.

## 21. Summary and the rule to follow

- An application's **toolkit builds a tree of nodes**; each node has a role, a name, states, a rectangle, and actions — because screen readers needed that.
- On **Linux** the executor reads it over the **accessibility bus**, one round trip at a time; on **macOS** the same tree is a set of `AXUIElement`s; on **Windows** it is **UI Automation** with control patterns.
- The executor **filters** the tree, writes **one line per node with an index**, keeps the addresses and rectangles to itself, and **presses nodes without moving any pointer**.
- When the tree is empty or weak, it **adds a screenshot**, and a small positioning model can say where to click.
- **Structure first, pixels as the fallback.** Read the tree wherever an application has one: it is accurate, it names elements the picture cannot, and it does not break when the layout moves later. Use screenshots for canvases, games, remote desktops, and any application with an empty tree.

Known failure modes worth carrying forward:

- a browser's tree that stays **off** until something asks for it;
- a **canvas** whose contents have no children;
- an **icon with no name**;
- an **index from an old snapshot**;
- a **silent empty read** that looks like an empty window.

## Review questions

1. Why does a screenshot not contain everything a human uses when operating an interface? Give three concrete examples.
2. What problem did the accessibility API originally solve, and who else uses it?
3. List the five things a node contains, and say what each is for.
4. What is a `combobox`, and what can the tree tell you about one that the screen cannot?
5. Where does a text field's name come from when the field has no label of its own? Where does an icon button's come from?
6. Why can the display server not answer "what is this button called"?
7. What is a message bus, and why does accessibility use its own bus rather than the session bus?
8. Why does reading a tree cost a round trip per property, and what two things reduce that?
9. Which three interfaces does every meaningful node offer, and what does each provide?
10. Why does the reader stop at a depth limit, and why does it skip nodes that are not showing — with which exception?
11. What is `NO_AT_BRIDGE`, and why does the executor check for the bus before using it?
12. On macOS, which single permission does a tree-reading executor need, and when does it need a second?
13. How do Windows control patterns differ from Linux actions and macOS `AXPress`?
14. What are Windows' three views of the tree, and which one is usually right for an agent?
15. Why could a medium-integrity reader see nothing in an administrator console, and what would it take to cross that boundary?
16. A 400-node window written at 15 tokens per line costs how much, compared with a 1,280×720 screenshot? Why must the tree be filtered?
17. What is dropped by the filter, what is promoted, and why are table rows kept?
18. Why is the rectangle left out of the line the model sees, and where does it go instead?
19. Why is `focused` a useful state, and why is `disabled` worth its characters?
20. What does `choose` replace, and why is it cheaper than opening a list?
21. Why does the pointer stay still during a press, and what code actually runs?
22. What happens when a model sends an index from a stale snapshot, and why is guessing not allowed?
23. How does the executor know the window changed, and why must it wait after every action?
24. Name the three groups of applications by tree quality, and give an example of each.
25. Give the icon-view vs details-view example and explain why it matters.
26. Why can a `div` with a click handler be invisible to both a screen reader and an agent?
27. In the Chrome demo, what did each of the three launches show, and which failure is the most dangerous?
28. State the trade-off between tree-only and pixels-only observation in one sentence each.
29. On OSWorld, how did each observation mode score, and how does the benchmark decide a task is done?
30. The tree run used more turns and tokens than the pixel run. Why, and how would you fix both causes?
31. Why does a tree press not interfere with a human working on the same machine, and where does that guarantee stop?
32. On macOS, why does posting a click into the system stream move your pointer, and what breaks when you send a click to one process instead?
33. On X11, what exactly is a second master pointer, and why can you not see the agent's cursor in the remote desktop view?
34. Why does the speaker refuse to run a background agent inside his own session, and what does he do instead?
35. Which job belongs to the planner and which to the grounder, and why split them?
36. How does the tree still help when you have fallen back to pixels?
37. A grounder answers on a 0–999 grid with (512, 300) for a 1280×720 screen. What are the real coordinates, and what happens if you skip the conversion?

## Glossary

| Term | Meaning here |
| --- | --- |
| **Accessibility API** | The OS mechanism that lets one program read and operate another program's interface |
| **Accessibility bus** | A dedicated D-Bus instance carrying accessibility traffic, kept separate because it is chatty |
| **Accessibility tree** | The application's structure as nested nodes: application → windows → panels → controls |
| **AT-SPI** | Assistive Technology Service Provider Interface — the Linux accessibility protocol |
| **AXUIElement** | A macOS accessibility element |
| **Bridge library** | In-process translator between an older toolkit accessibility interface and the bus |
| **Combo box** | A closed list you can open; its options are children in the tree even when closed |
| **Control pattern** | A Windows grouping of one capability with its methods (Invoke, Value, Toggle…) |
| **D-Bus** | The Linux message bus that carries method calls between programs |
| **Grounder** | A small model that turns a description plus a screenshot into a point |
| **Hit test** | The display server finding which window is under the pointer |
| **Index** | A short number the model uses to name a node in the current snapshot |
| **Integrity level** | Windows' trust level for a process; input only flows to the same level or lower |
| **LegacyIAccessible** | Windows pattern exposing the older accessibility API inside UI Automation |
| **Master pointer** | An X11 pointer object with its own position and keyboard focus; can be second per display |
| **Node** | One item in the tree: role, name, states, rectangle, actions |
| **Planner** | The large model that reads the task, tree, and history and decides the next step |
| **Provider** | The part of a Windows application that answers UI Automation calls |
| **Registry** | The AT-SPI process listing every application that has joined the bus |
| **Screen reader** | A program that reads an interface aloud and takes keyboard commands |
| **Set-of-marks** | Drawing numbered boxes on a screenshot around each tree node |
| **Snapshot** | One read of a window; its indexes are valid only until the window changes |
| **Toolkit** | The library an interface is built with (GTK, Qt, AppKit) and which computes names |
| **UI Automation** | The current Windows accessibility API |

## Related notes

- [01 — How an AI Model Uses a Computer](01%20-%20How%20an%20AI%20Model%20Uses%20a%20Computer.md) — the pixel loop this note improves on: screenshots, patches, scaling, the executor, and why the pointer-based approach is slow.
- [03 — How an AI Agent's Cloud Computer Works](03%20-%20How%20an%20AI%20Agent%27s%20Cloud%20Computer%20Works.md) — the third part: the virtual machine, snapshot, and template machinery underneath the executor.
- [04 — AI Harness: An In-Depth Explanation](04%20-%20AI%20Harness%20-%20An%20In-Depth%20Explanation.md) — the harness view of the same problem: why a model needs context, memory, tools, verification, and permissions before it can act usefully.
- [05 — DeepSeek Harness: Agentic AI Crash Course](05%20-%20DeepSeek%20Harness%20-%20Agentic%20AI%20Crash%20Course.md) — one harness in practice, including what its verification sub agents are told to check.
- [06 — MCP Crash Course](06%20-%20MCP%20Crash%20Course%20-%20Everything%20You%20Need%20to%20Know.md) — the other half of the tool story: where a browser-reading tool can save tokens, and where it cannot go.
- [07 — Local AI: Getting Started with Local Models](07%20-%20Local%20AI%20-%20Getting%20Started%20with%20Local%20Models.md) — context as a memory budget, and what a 1,000-line file actually costs in tokens.
- Network Ports Explained — local connections between the agent loop, the executor, and a rented GPU.

## Source

- Video: *How AI agents read the desktop: the accessibility tree*, transcript supplied by the reader. The talk's teaching order is followed above; the mid-video sponsor segment has been left out. All demonstrations, measurements, and benchmark figures are the speaker's reported results, not independently verified here. The video covers desktop applications, with Linux implemented in full and macOS and Windows compared; browser-internal page reading and phones are explicitly out of scope for this talk.

---
tags:
  - backend
  - databases
  - postgres
  - sql
created: 2026-11-03
status: complete
---

# 12 Databases with Postgres

Part of [Backend from First Principles](../README.md) · Previous: [11 REST API Design](../11%20REST%20API%20Design/11%20REST%20API%20Design.md) · Next: [13 Caching](../13%20Caching/13%20Caching.md)

Reading and writing a database is one of the most common things a backend does. This lesson builds up from "why do we need a database at all?" to designing a real schema in **PostgreSQL**, writing the queries behind a set of API endpoints, and speeding them up with **indexes** and automating them with **triggers**.

> [!info] Prerequisite
> This lesson deliberately skips basic SQL (`CREATE TABLE`, `SELECT`, `ORDER BY`, `GROUP BY`…). If those are new to you, follow any "SQL basics" and "PostgreSQL basics" course first (they range from 1 hour to many hours), then come back.

## Contents

1. [Why we need databases: persistence](#1-why-we-need-databases-persistence)
2. [What counts as a database](#2-what-counts-as-a-database)
3. [Disk-based databases: RAM vs disk](#3-disk-based-databases-ram-vs-disk)
4. [Database management systems (DBMS)](#4-database-management-systems-dbms)
5. [Why not just use text files?](#5-why-not-just-use-text-files)
6. [Relational vs non-relational databases](#6-relational-vs-non-relational-databases)
7. [Why PostgreSQL](#7-why-postgresql)
8. [PostgreSQL data types](#8-postgresql-data-types)
9. [Migrations](#9-migrations)
10. [Designing the schema of a project management app](#10-designing-the-schema-of-a-project-management-app)
11. [Applying migrations and seeding test data](#11-applying-migrations-and-seeding-test-data)
12. [Queries behind the user endpoints](#12-queries-behind-the-user-endpoints)
13. [Parameterized queries and SQL injection](#13-parameterized-queries-and-sql-injection)
14. [Filtering, sorting and pagination in SQL](#14-filtering-sorting-and-pagination-in-sql)
15. [Creating and updating rows](#15-creating-and-updating-rows)
16. [Indexes](#16-indexes)
17. [Triggers: keeping updated_at correct automatically](#17-triggers-keeping-updated_at-correct-automatically)
18. [Wrap-up: what database work looks like day to day](#18-wrap-up-what-database-work-looks-like-day-to-day)

---

## 1. Why we need databases: persistence

At its core, a database is a way to **persist** information.

- **Persistence** means storing data so that it **survives after the program that created it stops**. You can come back later (or from another place) and find the data in the same state you left it.

**Example: a to-do app.** You add tasks and tick some off. You close the app. When you open it again tomorrow, the same tasks are there, with the same ones ticked. That is persistence. Without it, every time you opened the app you would start from an empty list and lose all your progress.

---

## 2. What counts as a database

The word "database" is surprisingly broad. In the loosest sense, **any structured storage** can be called a database:

- the **contact list** on your phone,
- the browser's **local storage**: in the developer tools (Application tab) you can see that a site such as Excalidraw has saved entries as **key–value pairs**; next to it are **session storage** and **cookies**, which are also storage mechanisms,
- even a plain **text file** where you jot notes to read later.

The common pattern: a persistent system that lets you **create, read, update and delete** data. These four operations are known as **CRUD**.

But when backend developers say "database", they usually mean something narrower: a **disk-based** database running on a server.

---

## 3. Disk-based databases: RAM vs disk

A computer has two main kinds of storage that the CPU can use:

| | **Primary memory (RAM)** | **Secondary storage (disk: HDD or SSD)** |
| --- | --- | --- |
| Speed | Very fast | Much slower, because of how data is physically stored and fetched |
| Cost | Expensive per GB | Cheap per GB |
| Typical laptop size | 8, 16, 32 GB (high end: 64–128 GB) | 512 GB to 2 TB |
| Survives power-off? | No | Yes |

So there is a **trade-off**: RAM is fast but small and costly; disk is slower but large and cheap.

- **Caching tools** such as **Redis** (and in-memory caches) keep data in **RAM**, because their whole point is speed. (See [lesson 13](../13%20Caching/13%20Caching.md).)
- **Traditional databases**, relational ones like **PostgreSQL** and non-relational ones like **MongoDB**, keep their data on **disk**, because what matters most for them is **capacity**, and they can accept being somewhat slower.

How a database lays out data on disk (file formats, algorithms) is a deep subject of its own and isn't needed at the application level. For the rest of this lesson, "database" means a **disk-based database used by a backend**.

---

## 4. Database management systems (DBMS)

Just putting bytes on a disk isn't enough. With hundreds or thousands of GB of data, you also need **efficient** ways to find, change and delete it.

A **database management system (DBMS)** is the software whose job is to:

1. **store** the data, and
2. give clients (your backend, or a person) efficient **CRUD** operations on it.

Its main responsibilities:

| Responsibility | Meaning |
| --- | --- |
| **Data organization** | Arrange data so that creating, reading and updating are efficient. |
| **Access** | Provide the operations to create, read, update and delete. |
| **Integrity** | Keep data **accurate, valid and consistent**. |
| **Security** | Protect data from unauthorized access, using users, roles and permissions. |

(A DBMS also deals with things like scaling and load balancing, but those four are the core.)

**Integrity example.** An e-commerce site stores the amount paid for each order as a **number**. If some code tries to save the text `"something"` into that field, the DBMS should **reject it**. Keeping the data correct is the DBMS's responsibility, not something you hope every piece of code remembers.

---

## 5. Why not just use text files?

Before DBMS software existed, people did store data in plain text files. Doing that today leads to the same problems once the data grows:

### Problem 1: Parsing is slow and error-prone

To find one customer in a text file, your backend code (Python, Java, JavaScript, Go, Rust…) must read the file, **split it into lines**, split each line into fields, and compare them one by one.

- This is **slow**, especially in languages like JavaScript, Python or Ruby (Rust is faster at this kind of work, but it's still a full scan).
- It is **error-prone**: a parsing bug can corrupt data or return wrong information to customers.

### Problem 2: No structure

A text file accepts **any text in any shape**. You can't enforce rules such as "this field must always be a number", so you can't guarantee **consistency**.

### Problem 3: Concurrency

**Concurrency** here means several users trying to change the same data **at the same time**. Illustrative example:

```
File contains: amount = 40

User A reads 40 ──► wants +20 ──► writes 60
User B reads 40 ──► wants −20 ──► writes 20
```

Both read `40` before either one saved. The correct final value should be **40** (40 + 20 − 20), but the file ends up as either **60** or **20**, depending on whose write happens last. Which one that is depends on CPU scheduling and many other factors you can't predict.

A DBMS includes **concurrency control** so that simultaneous changes produce a correct, consistent result. A text file can't do this.

These limitations are why DBMS software was created.

---

## 6. Relational vs non-relational databases

There are two major families of DBMS.

### Relational databases

- Organize data into **tables** made of **rows** and **columns**.
- Express relationships between tables with **foreign keys** (a column that points to a row in another table; explained in [section 10](#10-designing-the-schema-of-a-project-management-app)).
- Data must fit a **predefined schema**. A **schema** is the declared structure: every table, every column, and every column's data type, decided **in advance**. You can't push arbitrary data in on the fly.
- That strictness gives **data integrity**: at any moment you can rely on what type a column holds, how tables relate, and that the data is in a consistent, accurate state.
- You talk to them using **SQL** (Structured Query Language).
- Examples: **MySQL**, **PostgreSQL**, **SQL Server**, **SQLite**.

### Non-relational (NoSQL) databases

- Example: **MongoDB**, one of the best-known.
- Don't force a fixed schema. Two entries in the same group can have **completely different shapes**.

Rough vocabulary mapping:

| Relational | MongoDB |
| --- | --- |
| Table | **Collection** |
| Row | **Document** |
| Every row has the same structure | Each document can have its own structure |

### Which to choose? Two examples

| Use case | Good fit | Why |
| --- | --- | --- |
| **CRM** (customer relationship management): contacts, sales opportunities… | **Relational** (e.g. PostgreSQL) | The data is critical and must be accurate and consistent. You need strong integrity and complex queries across related data. |
| **CMS** (content management system), e.g. a blog whose articles are written in a tool like Sanity and pulled into the website | **Non-relational** (e.g. MongoDB) | Articles can contain images, code blocks, video embeds… You don't know every shape in advance and just want to store it all. |

### The cost of flexibility

A flexible schema is great when **prototyping** and moving fast. But because the database doesn't enforce structure or relationships, it's **easier for inconsistent data to creep in**. Integrity checks have to live in your **application code** instead, which:

- adds complexity, and
- is more error-prone, since application code changes often and it's easy to miss a case.

---

## 7. Why PostgreSQL

Many relational databases (MySQL, PostgreSQL, SQLite, SQL Server) offer similar features and can all scale in production. This series uses **PostgreSQL** ("Postgres") because:

1. **Open source and free.** Not proprietary. Companies can host it on their own servers.
2. **Follows the SQL standard closely.** Standard SQL you write for Postgres behaves the same in other SQL databases, so migrating to, say, MySQL later needs only small changes.
3. **Extensible and feature-rich.** Its documentation is enormous (the creator mentions about 1,400 pages) and covers almost every need a typical SaaS product has. It also has an **extension system** for adding features.
4. **Reliable and scalable.**
5. **Excellent JSON support.** This is the deciding point. The main reason to choose MongoDB is storing arbitrary JSON-like data. Postgres has JSON column types with good **indexing and querying** for them, so you can keep "anything goes" content (like the CMS example) in a JSON column. You don't need a separate database just for dynamic data.

In the creator's experience, many startups and large companies choose Postgres first. You'll find articles claiming MySQL is faster at certain things, but that only matters once you serve millions of users and are optimizing one specific bottleneck.

> **SQL vs PostgreSQL:** SQL is the **language** you write queries in. PostgreSQL is the **database system** (software) that runs those queries.

### The tool used in the demos

The demos use **TablePlus**, a graphical app for connecting to databases, browsing tables and running queries.

---

## 8. PostgreSQL data types

The demo creates a table called `data_types_demo` with one column of each common type. A shortened version (illustrative):

```sql
CREATE TABLE data_types_demo (
  id           SERIAL PRIMARY KEY,
  small_num    SMALLINT,
  normal_num   INTEGER,
  big_num      BIGINT,
  price        DECIMAL(10, 2),
  measurement  REAL,
  precise_val  DOUBLE PRECISION,
  fixed_code   CHAR(2),
  short_text   VARCHAR(255),
  long_text    TEXT,
  is_active    BOOLEAN,
  birth_date   DATE,
  start_time   TIME,
  created      TIMESTAMP,
  created_tz   TIMESTAMPTZ,
  duration     INTERVAL,
  external_id  UUID,
  raw_json     JSON,
  data         JSONB,
  tags         TEXT[]
);
```

### Auto-incrementing IDs: `SERIAL` / `BIGSERIAL`

- `SERIAL` is an integer that **counts up automatically**. If you leave the column out of an `INSERT`, the database fills in the next number: 1, 2, 3, …
- `BIGSERIAL` is the same but can reach much larger numbers. Production systems that use numeric IDs usually pick `BIGSERIAL`.
- These are often used for the **primary key**: a column whose value **uniquely identifies one row** in the table.

### Whole numbers: `SMALLINT`, `INTEGER`, `BIGINT`

All three store integers. They differ only in the **largest value** they can hold:

`SMALLINT` < `INTEGER` < `BIGINT`

Pick the smallest one that safely fits your data.

### Exact decimals: `DECIMAL` / `NUMERIC`

`DECIMAL` and `NUMERIC` are effectively the same type. `DECIMAL(10, 2)` means:

- **10** = the total number of digits allowed (both sides of the decimal point together),
- **2** = how many of those digits come **after** the decimal point.

So `12345678.90` fits (8 + 2 = 10 digits), but `123456789.90` doesn't (11 digits).

### Decimal vs floating point (`REAL`, `DOUBLE PRECISION`)

**Floating-point** types (`REAL`, `DOUBLE PRECISION`, often just called "floats") store numbers in a binary format that is **fast** but **not always exact**. Tiny rounding differences can appear.

| Use **`DECIMAL`** when… | Use **floats** when… |
| --- | --- |
| Accuracy is essential, e.g. **prices** and money, which feed into many calculations and must be identical everywhere. | Tiny inaccuracies don't matter, e.g. the size of an area like `567.8987`, where `567.899` would be fine. |
| | Speed matters, e.g. scientific computing. |

Rule of thumb: **money and anything critical → `DECIMAL`**. Otherwise floats are fine and faster.

### Text: `CHAR`, `VARCHAR`, `TEXT`

All three store text. The difference:

| Type | Behaviour |
| --- | --- |
| `CHAR(10)` | **Fixed length.** Storing `'ab'` pads it with 8 spaces to make 10 characters. |
| `VARCHAR(255)` | **Variable length with a maximum.** `'ab'` is stored as 2 characters, `'abcd'` as 4. Anything over 255 causes a database error. |
| `TEXT` | **Variable length with no declared maximum.** (There's a very large built-in upper limit you'll never hit in practice.) |

**Which to use?**

- **Avoid `CHAR`**, except when every value has the **same length**. Example: two-letter weekday codes (`Mo`, `Tu`, `We`…) fit `CHAR(2)`.
- For general text (names, product titles, descriptions), choose between `VARCHAR` and `TEXT`. The creator recommends **`TEXT`**:
  - The PostgreSQL documentation itself says there's essentially **no performance difference** between them, and `TEXT` columns can be indexed. Beliefs to the contrary come from other databases (MySQL, SQL Server, SQLite) that behave differently.
  - `VARCHAR(255)` is a **habit inherited from MySQL**, where 255 had a technical meaning. In Postgres it is an arbitrary number.
  - If you later need longer values, changing a `VARCHAR` limit requires a **database migration**, which is riskier than changing application code.
  - A random number like 255 confuses future teammates, who assume it must mean something and waste time investigating.
  - Backend engineers access the database through a **driver** (the library your language uses to talk to the database) and already validate input in application code (see [lesson 09](../09%20Validations%20and%20Transformations/09%20Validations%20and%20Transformations.md)). So enforce length limits **there**, and keep the schema simple.

### Other types

| Type | Stores |
| --- | --- |
| `BOOLEAN` | `true` / `false` |
| `DATE` | A date only |
| `TIME` | A time of day (hours:minutes:seconds) |
| `TIMESTAMP` | Date **and** time |
| `TIMESTAMPTZ` | Date, time **and time zone** ("timestamp with time zone") |
| `INTERVAL` | A length of time, e.g. "10 days" or "1 week" |
| `UUID` | A **universally unique identifier**, e.g. `a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11`. A popular choice for primary keys because they're unique and hard to guess. Postgres has a native type for it. |
| `JSON` | JSON stored as **plain text**, exactly as written |
| `JSONB` | JSON converted into Postgres's own **binary** format. Faster to query and index. A Postgres-specific feature (not standard SQL). **Usually the better choice.** |
| Arrays, e.g. `INTEGER[]`, `TEXT[]` | A list of values of any type |
| Network addresses, MAC addresses, geometric points, XML… | Specialised data, rarely used day to day. See the docs if you need them. |

The demo then inserts one row containing a sample value of each type, using `INSERT INTO table (columns…) VALUES (values…)`, with values listed in the same order as the columns. `JSON` and `JSONB` values look identical when you insert them; the difference is only in how Postgres stores them.

---

## 9. Migrations

In production, you **don't** open a tool like TablePlus and type schema changes by hand. If you did, there would be no record of **what changed, when, or who changed it**, and no way to manage the database's state over time.

### What migrations are

**Migrations** are SQL files kept in your project, usually in a folder like:

```
db/
└── migrations/
    ├── 1.sql
    ├── 2.sql
    └── 3.sql
```

- Each file holds ordinary SQL statements: `CREATE TABLE`, `CREATE INDEX`, `DROP TABLE`…
- File names are **in order**, either numbered (1, 2, 3) or prefixed with a **timestamp** (timestamps always increase, so they sort correctly).
- A **migration tool** (usually a command-line tool, e.g. **dbmate** or **golang-migrate**) reads the folder **in order** and runs each file's SQL against the database configured in your environment.

### Up and down migrations

| | Purpose |
| --- | --- |
| **Up migration** | Applies a change: create a table, create an enum type, add indexes… |
| **Down migration** | **Reverses** exactly what the up migration did, so you can **roll back** to the previous state if something breaks in production. |

Some modern approaches skip down migrations, but having both is the standard approach. Tools like dbmate put both in **one file**, separated by comments.

### How the tool remembers where it is

The tool creates a small table in your database (dbmate calls it `schema_migrations`) that records **which versions have already been applied**. Next time you run it, it only applies **newer** files. Re-running old files would fail anyway, since Postgres would complain that a table already exists.

### Why use migrations

1. **History of database changes.** The migration files live next to your code and are committed to version control (Git on GitHub, GitLab, Bitbucket…), so every schema change is recorded.
2. **Rollback.** Down migrations let you return to an earlier version.

Since relational databases have a strict schema, **every** schema change (new table, changed table, new index, new trigger) goes through a new migration.

### dbmate setup in the demo

1. Create a `.env` file with a `DATABASE_URL` variable holding the Postgres connection URL. dbmate reads it from there.
2. Run `dbmate new create_users_table`. This creates `db/migrations/<timestamp>_create_users_table.sql`, with an `-- migrate:up` section and a `-- migrate:down` section.
3. Write the SQL (next section).
4. Run `dbmate up` to apply it.

---

## 10. Designing the schema of a project management app

The demo models the database for the **project management platform** whose API was designed in [lesson 11](../11%20REST%20API%20Design/11%20REST%20API%20Design.md#6-designing-an-api-the-workflow). The code below is a **reconstruction** from the explanation, not a copy of the creator's file.

### Step 1: Enum types

An **enum** (enumerated type) is a type with a **fixed list of allowed values**.

```sql
-- migrate:up
CREATE TYPE project_status AS ENUM ('active', 'completed', 'archived');
CREATE TYPE task_status    AS ENUM ('pending', 'in_progress', 'completed', 'cancelled');
CREATE TYPE member_role    AS ENUM ('owner', 'admin', 'member');
```

Why use an enum instead of plain `TEXT`?

1. **Data integrity.** If anything tries to save `status = 'something'`, the **database** rejects it with an error. You can (and should) also check in application code, but the database check is a stronger safety net.
2. **Documentation (arguably the bigger benefit).** A new teammate reading the migrations instantly sees the only allowed values. With plain `TEXT`, they'd have to search the whole codebase to work out that only three values are ever used.

### Step 2: The `users` table

```sql
CREATE TABLE users (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  email         TEXT NOT NULL UNIQUE,
  full_name     TEXT NOT NULL,
  password_hash TEXT NOT NULL,
  created_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at    TIMESTAMPTZ NOT NULL DEFAULT now()
);
```

Key ideas:

- **`PRIMARY KEY`** marks the column that uniquely identifies each row. It **implies two constraints**:
  - **`NOT NULL`**: the value can never be empty,
  - **`UNIQUE`**: no two rows may have the same value.

  A **constraint** is a rule the database enforces on a column to stop data from becoming corrupt. Breaking one causes a database error.
- **`DEFAULT gen_random_uuid()`**: if the insert doesn't provide an `id`, Postgres generates a random UUID. Normally you leave this to the database.
- **`NOT NULL` everywhere it makes sense.** In Postgres, every column **allows `NULL` unless you say otherwise**. The creator suggests well over 70% of columns should be `NOT NULL`. Without it, a buggy script or app can quietly fill the table with `NULL`s, which makes everything harder. Only allow `NULL` when there's a real reason.
- **`UNIQUE` on `email`**: two users can't sign up with the same email. A duplicate insert fails with a "violates unique constraint" error.
- **`password_hash`**: the password is never stored as plain text. It is **hashed** first (see [lesson 08](../08%20Authentication%20and%20Authorization/08%20Authentication%20and%20Authorization.md)).
- **`created_at` / `updated_at`**: when the row was first created and last changed. Both default to the current time (`now()`). `updated_at` is useful, for example, to sort users by when they last edited their profile. These two, plus `id`, appear on almost every table.

### Naming conventions

- **Plural table names** (`users`, `projects`) are the common industry standard. Some teams prefer singular; just pick one and be consistent.
- **Lowercase `snake_case`** for tables and columns (`full_name`, `password_hash`), **not** camelCase.
  - Postgres treats unquoted names as **lowercase**: `fullName` silently becomes `fullname`.
  - To keep the capital letter you must write `"fullName"` in double quotes **every time**, which makes application code ugly and error-prone.

(Your **API's JSON** can still use camelCase, as recommended in [lesson 11](../11%20REST%20API%20Design/11%20REST%20API%20Design.md#9-demo-project-endpoints-and-consistency). Converting between the two is the backend's job.)

### Step 3: `user_profiles`, a one-to-one relationship

```sql
-- One-to-one with users
CREATE TABLE user_profiles (
  user_id    UUID PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
  avatar_url TEXT,
  bio        TEXT,
  phone      TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
```

**Why a separate table instead of more columns on `users`?** A profile tends to grow: social media links, website, portfolio projects… Putting all that on `users` would mean frequent migrations and constant rewrites of the core user row. A separate table can grow without touching `users`. The same pattern is common for user **preferences** and **metadata**.

**How the one-to-one link works:**

- A **foreign key** is a column that stores another table's primary key, linking the two rows. `REFERENCES users(id)` declares it. (If you leave out `(id)`, Postgres uses the referenced table's primary key, so `REFERENCES users` is enough.)
- Each user has **at most one** profile, so instead of giving the profile its own `id`, `user_id` is **both the primary key and the foreign key**. Being the primary key also makes it unique, so a separate `UNIQUE` isn't needed.
- `avatar_url`, `bio` and `phone` have **no `NOT NULL`** because they're optional.

(The cascade rule on `user_profiles` isn't stated explicitly in the lesson; `ON DELETE CASCADE` is the natural choice for profile data and is used here for illustration.)

### Step 4: `projects`, and referential integrity

```sql
CREATE TABLE projects (
  id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  name        TEXT NOT NULL,
  description TEXT,
  status      project_status NOT NULL DEFAULT 'active',
  owner_id    UUID NOT NULL REFERENCES users ON DELETE RESTRICT,
  created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
```

- `name` is required; `description` is optional.
- `status` uses the custom enum and **defaults to `'active'`**. Giving enum columns a sensible default saves the application from always sending one.
- `owner_id` is a foreign key to `users`.

**Referential integrity** means using the relationship between tables to protect data. The `ON DELETE …` rule says what happens to this row when the row it points to is deleted:

| Rule | What happens when the referenced user is deleted |
| --- | --- |
| **`RESTRICT`** | The delete is **refused** while any project still points to that user. Delete (or reassign) the projects first. |
| **`CASCADE`** | The user **and all their projects** are deleted together. |
| **`SET NULL`** | `owner_id` becomes `NULL`. Here that would **fail**, because `owner_id` is `NOT NULL`. |
| **`SET DEFAULT`** | `owner_id` is set to the column's default value, if one was defined. |

Illustration with `RESTRICT`: `users` has a row with `id = 1`; `projects` has a row with `owner_id = 1`. Running `DELETE FROM users WHERE id = 1` fails, because that user still owns a project.

### Step 5: `tasks`, a one-to-many relationship

```sql
CREATE TABLE tasks (
  id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  project_id  UUID NOT NULL REFERENCES projects ON DELETE CASCADE,
  title       TEXT NOT NULL,
  description TEXT,
  priority    INTEGER NOT NULL DEFAULT 1 CHECK (priority BETWEEN 1 AND 5),
  status      task_status NOT NULL DEFAULT 'pending',
  due_date    DATE,
  assigned_to UUID REFERENCES users ON DELETE SET NULL,
  created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);
```

- `project_id` is `UUID` because it stores values from `projects.id`, which is a UUID. It's `NOT NULL`, so there can be **no "orphan" tasks** without a project. With `ON DELETE CASCADE`, deleting a project deletes all of its tasks.
- **`CHECK` constraint**: a custom condition that must be true for an insert or update to succeed. Here `priority` must be 1 to 5, so nobody can save `55`. If no priority is given, it defaults to 1.
- `status` uses the `task_status` enum, defaulting to `'pending'`.
- `due_date` is a `DATE` (no time or time zone needed).
- `assigned_to` points to a user. With `ON DELETE SET NULL`, if that user is deleted, the task stays but becomes **unassigned**.

**Constraints seen so far:** `PRIMARY KEY`, `NOT NULL`, `UNIQUE`, `CHECK`, and foreign keys.

**The foreign key constraint itself** also protects data: you can't store just any UUID in `assigned_to`. Even a perfectly valid UUID is rejected unless a user with that `id` **actually exists**.

**One-to-many:** one project can have **many** tasks, and each task belongs to **one** project.

```
projects               tasks
id = 1  ◄──────────── project_id = 1  (task A)
        ◄──────────── project_id = 1  (task B)
        ◄──────────── project_id = 1  (task C)
```

### Step 6: `project_members`, a many-to-many relationship

A user can be in **many** projects, and a project can have **many** users. A quick test for **many-to-many**: the relationship makes sense when read **in both directions**.

You store such a relationship in a separate **linking table** (also called a junction table), whose rows each record one link:

```sql
CREATE TABLE project_members (
  project_id UUID NOT NULL REFERENCES projects ON DELETE CASCADE,
  user_id    UUID NOT NULL REFERENCES users    ON DELETE CASCADE,
  role       member_role NOT NULL DEFAULT 'member',
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  PRIMARY KEY (project_id, user_id)
);
```

- No separate `id` column. Instead, the two foreign keys **together** form a **composite primary key**: a primary key made of more than one column.
- Why? "User 1 is a member of project 2" is a **single fact**. It can't be true twice. The composite key guarantees **one row per (project, user) pair**, never `NULL`, and lets you identify that row exactly.
- `ON DELETE CASCADE` on both sides: delete a project or a user, and their membership rows disappear too.
- **`role`** lives here because a role only exists **in the context of one user in one project**. The same person could be owner of one project and a plain member of another. It defaults to `'member'`.

```
users          project_members              projects
id 1 ◄──────── (project_id 2, user_id 1) ──────► id 2
id 1 ◄──────── (project_id 3, user_id 1) ──────► id 3
id 2 ◄──────── (project_id 2, user_id 2) ──────► id 2
```

### Summary: implementing the three relationships

| Relationship | How |
| --- | --- |
| **One-to-one** | Second table's **primary key is also the foreign key** to the main table (e.g. `user_profiles.user_id`). |
| **One-to-many** | The "many" table has an ordinary **foreign key** column (not its primary key) pointing to the "one" table (e.g. `tasks.project_id`). |
| **Many-to-many** | A **linking table** with foreign keys to both tables, combined into a **composite primary key** (e.g. `project_members`). |

### Step 7: The down migration

Undo everything **in reverse order**: drop the tables first (children before the tables they reference), then the types.

```sql
-- migrate:down
DROP TABLE IF EXISTS project_members;
DROP TABLE IF EXISTS tasks;
DROP TABLE IF EXISTS projects;
DROP TABLE IF EXISTS user_profiles;
DROP TABLE IF EXISTS users;
DROP TYPE IF EXISTS member_role;
DROP TYPE IF EXISTS task_status;
DROP TYPE IF EXISTS project_status;
```

---

## 11. Applying migrations and seeding test data

### Applying

Running `dbmate up` applied the file in a few milliseconds. After refreshing TablePlus, the new tables appeared, all empty, with their columns in place. A `schema_migrations` table also appeared, with a single `version` column recording which migration was applied.

### Seeding

In production, data arrives through real user flows: people sign up, create projects, and so on. But while **developing**, you need test data to try your queries and endpoints before deploying.

**Seeding** means inserting **test data** into a development database. The best practice shown is to put it in its **own migration file**, not mixed into the schema migration:

```
dbmate new seed_data
```

The new file's timestamp is later than the first one, so it runs after it.

The seed file uses plain SQL with a **CTE (common table expression)**: a named, temporary result defined with `WITH`, which makes multi-step inserts readable. Simplified illustration:

```sql
WITH inserted_users AS (
  INSERT INTO users (email, full_name, password_hash)
  VALUES ('john@example.com', 'John Doe',    'hash1'),
         ('jane@example.com', 'Jane Smith',  'hash2'),
         ('alice@example.com','Alice Brown', 'hash3')
  RETURNING id, email
)
INSERT INTO user_profiles (user_id, avatar_url, bio, phone)
SELECT id,
       'https://example.com/avatar.png',
       CASE email
         WHEN 'john@example.com' THEN 'Backend developer'
         WHEN 'jane@example.com' THEN 'Designer'
         ELSE 'Team member'
       END,
       '+1-555-0100'
FROM inserted_users;
```

- `RETURNING id, email` hands back the new users' IDs and emails, so the next step can create matching profiles.
- `CASE … WHEN … THEN … ELSE … END` picks a different bio for each user.
- Projects, tasks and memberships are seeded the same way.

After another `dbmate up`, every table in TablePlus had rows: users with IDs, emails, names and password hashes; profiles with avatar URLs and different bios; projects; and so on.

(The names John Doe, Jane Smith and Alice Brown appear in the demo results. The other seed values above are illustrative.)

---

## 12. Queries behind the user endpoints

Now the database exists, the demo writes the SQL that the API endpoints would run. In a real backend, this SQL lives in the **repository** layer (see [lesson 10](../10%20Controllers%2C%20Services%2C%20Repositories%2C%20Middlewares%20and%20Request%20Context/10%20Controllers%2C%20Services%2C%20Repositories%2C%20Middlewares%20and%20Request%20Context.md#4-repositories)).

### `GET /v1/users`: list all users, each with their profile

Simplest version: `SELECT * FROM users;` returns every user. But the frontend also wants each user's **profile**, which lives in another table, and it should arrive in the **same response** so the client doesn't need a second request.

**Tip: write the `FROM` part first.** Decide where the data comes from, then decide what to select.

```sql
SELECT u.*,
       to_jsonb(up.*) AS profile
FROM users u
LEFT JOIN user_profiles up ON u.id = up.user_id
ORDER BY u.created_at DESC;
```

Piece by piece:

- **Alias:** `users u` gives the table a short name, so you can write `u.id` instead of `users.id`.
- **Join:** combines rows from two tables using a condition. The condition here is `u.id = up.user_id`, the foreign key relationship.
- **Why `LEFT JOIN` and not `INNER JOIN`?**

  | Join | Returns |
  | --- | --- |
  | `INNER JOIN` | Only rows that have a match in **both** tables. A user who has never edited their profile (so has no profile row) would be **dropped**. |
  | `LEFT JOIN` | **Every** row from the left table (`users`), with the profile columns empty when there's no match. |

  We want every user regardless, so `LEFT JOIN`. In everyday work, **inner and left joins** are the ones you'll use most.
- **`to_jsonb(up.*) AS profile`**: a built-in Postgres function that turns the whole matching profile row into a JSON object, returned in a column called `profile`.

**Result shape:** every column from `users` (`id`, `email`, `full_name`, `password_hash`, `created_at`, `updated_at`) plus a `profile` column containing a JSON object with the profile fields. So one database call gives everything one API call needs.

(A real API response would of course **not** include `password_hash`. The demo selects `u.*` for simplicity.)

**Always sort lists.** A relational database **doesn't guarantee any order** unless you ask for one. For list endpoints, sort by default, usually by `created_at DESC` so the newest come first.

After this, the backend **deserializes** the rows into its own types (e.g. a Go struct; in JavaScript there's little overhead) and **serializes** them to JSON for the response (see [lesson 07](../07%20Serialization%20and%20Deserialization/07%20Serialization%20and%20Deserialization.md)).

---

## 13. Parameterized queries and SQL injection

### `GET /v1/users/:userId`: one user

The user ID arrives as a **dynamic path parameter** (see [lesson 06](../06%20Routing/06%20Routing.md)). The query is the same as before, plus a `WHERE` clause:

```sql
SELECT u.*,
       to_jsonb(up.*) AS profile
FROM users u
LEFT JOIN user_profiles up ON u.id = up.user_id
WHERE u.id = $1;
```

### What is a parameterized query?

A **parameterized query** sends the SQL with an empty **slot** (a placeholder such as `$1`), and sends the actual value **separately**.

- The database treats whatever goes in the slot **purely as a value**, never as part of the SQL command. (The technical term for neutralising special characters is **escaping**.)
- So if an attacker sends `DELETE FROM users` as the "user ID", it's treated as a strange string that doesn't match any ID, **not** executed.

This protects against **SQL injection**: an attack where malicious input becomes part of a SQL command. It happens when you build queries by **concatenating strings**:

```js
// ✗ DANGEROUS: user input pasted into the SQL text
db.query("SELECT * FROM users WHERE id = '" + userId + "'");

// ✓ SAFE: value sent separately from the SQL
db.query("SELECT * FROM users WHERE id = $1", [userId]);
```

(Illustrative code. The exact syntax depends on your driver.)

**Rule: whenever a query contains a value that came from outside, use a parameter.** Database drivers and ORMs in every language (Node.js, Go, Rust, Python…) support this. An **ORM** (object–relational mapper) is a library that maps database rows to objects in your language and builds queries for you. SQL injection is covered further in [lesson 20](../20%20Backend%20Security/20%20Backend%20Security.md).

### In the demo

TablePlus supports named parameters, so the demo wrote `WHERE u.id = :user_id`. On running it, a dialog asked for the value. String values in SQL go in **single quotes**, so the UUID was entered as `'…uuid…'`. The query returned that single user with their profile.

In a real backend, the flow is: the router sends `/v1/users/:userId` to the **handler**, which passes the ID to the **service**, then the **repository**, which runs this query with the ID in the parameter slot. The result is serialized to JSON and sent back.

---

## 14. Filtering, sorting and pagination in SQL

List endpoints usually support dynamic **filtering**, **sorting** and **pagination** (see [lesson 11](../11%20REST%20API%20Design/11%20REST%20API%20Design.md#8-list-endpoints-pagination-sorting-filtering)). In a real backend, the SQL is **built dynamically** in code based on which query parameters arrived. A SQL editor can't show that building step, so the demo focuses on what the **final** SQL looks like.

### Query parameters and defaults

| Query parameter | Meaning | Default if missing |
| --- | --- | --- |
| `page` | Which page | `1` |
| `limit` | Items per page | e.g. `10` or `20` |
| `letter` (filter) | First letter of the user's name | **None.** The condition is left out of the query entirely. |
| `sortBy` | Field to sort by: only `full_name`, `email` or `created_at` are **allowed** | `created_at` |
| `sortOrder` | `asc` or `desc` | `desc` |

- **Filters are optional.** If the client didn't send `letter`, the code simply doesn't add that `WHERE` condition.
- **Sorting is restricted to a list of allowed fields.** The client can't sort by any column it likes.
- **Paginate list endpoints by default**, unless a particular screen genuinely needs everything.

### Filtering by first letter

```sql
WHERE u.full_name ILIKE :letter || '%'
```

- `LIKE` matches text against a pattern. **`ILIKE`** does the same but **ignores upper/lower case**.
- `%` means "any characters (or none)". `||` joins two strings.
- So with `letter = 'J'`, the pattern becomes `'J%'`: "starts with J, anything after".

Demo results: `J` returned **two users** (John Doe and Jane Smith); `X` returned **none**; `A` returned **Alice Brown**.

### Sorting

```sql
ORDER BY <sort column> <sort direction>
```

In the demo, sort field and direction were passed as TablePlus parameters. The sort field had to match the query's alias, so it was given as `u.email`. Sorting by email **descending** listed John before Jane; **ascending** put Jane first.

> [!warning] Column names can't be real bind parameters
> In real code, `$1`-style parameters can only stand in for **values**, not for column names or keywords like `ASC`/`DESC`. TablePlus fills its parameters in as text, which is why the demo worked. In a backend, you **check `sortBy` and `sortOrder` against the allowed list**, then insert the approved column name and direction into the SQL text yourself. That allow-list is also what keeps this safe from SQL injection.

### Pagination with `LIMIT` and `OFFSET`

```sql
LIMIT :limit OFFSET :offset
```

- **`LIMIT`**: the maximum number of rows to return.
- **`OFFSET`**: how many rows to **skip** first.
- The API's pages start at **1**, but offsets start at **0**. The backend converts: `offset = (page − 1) × limit`.

| API request | `LIMIT` | `OFFSET` |
| --- | --- | --- |
| `page=1&limit=1` | 1 | 0 |
| `page=2&limit=1` | 1 | 1 |
| `page=3&limit=10` | 10 | 20 |

The demo used limit 1 with the "J" filter (2 matching users): offset 0 returned one user, offset 1 returned the other, confirming pagination worked.

### Putting it together (illustrative final query)

```sql
SELECT u.*, to_jsonb(up.*) AS profile
FROM users u
LEFT JOIN user_profiles up ON u.id = up.user_id
WHERE u.full_name ILIKE $1 || '%'
ORDER BY u.email ASC          -- inserted from an allow-list, not a parameter
LIMIT $2 OFFSET $3;
```

---

## 15. Creating and updating rows

### `POST /v1/users`: create a user

```sql
INSERT INTO users (email, full_name, password_hash)
VALUES ($1, $2, $3)
RETURNING *;
```

- The backend computes the password hash before this step. The demo just passed a placeholder string.
- **`RETURNING *`** makes the insert also return the new row(s), so the API can send the created user back in its response without a second query.
- `id`, `created_at` and `updated_at` are filled in by their defaults.

The demo inserted a user with email `test@gmail.com`; the query returned one row, and the user appeared in the `users` table.

### `PATCH`: update part of a profile

The UI offers a form to edit `bio`, `phone` and `avatar_url`. The update is **partial**: the client may send one, two or all three fields, and **only the fields sent** are changed. The others stay untouched.

In code, you check which **allowed** fields are present and build the `SET` list from them. If the client sent only `bio` and `phone`, the final query is:

```sql
UPDATE user_profiles
SET bio = $1,
    phone = $2
WHERE user_id = $3
RETURNING *;
```

`user_id` comes from the URL's path parameter. After running it, the profile showed the new bio and phone number.

**But `updated_at` didn't change.** It still showed the original creation time, even though the row had just been updated. Two ways to fix that:

1. **Manually:** add `updated_at = now()` (or a parameter) to every `UPDATE` in your application code. Easy to forget.
2. **Automatically with a trigger:** see [section 17](#17-triggers-keeping-updated_at-correct-automatically).

Before that, the lesson introduces indexes, because both changes go into the same new migration.

---

## 16. Indexes

An **index** is one of the most important database concepts. It can make queries dramatically faster.

### The book analogy

A book's index page says "Chapter 1 starts on page 1, Chapter 2 on page 29, Chapter 3 on page 35…". To reach Chapter 4 in a 100-page book, you don't flip through 50 pages one by one; you look it up and jump straight to its page.

### Without an index: a sequential scan

On screen, TablePlus shows rows in a neat list. But on disk, rows are **scattered** in different places, according to the database's own storage algorithms.

To find the task with a given ID **without an index**, the database must visit **every row** in turn, checking "is this the ID? no… is this? no…" until it finds a match. This is a **sequential scan**. With 6 rows it's instant; with thousands, millions or billions of rows spread across the disk, it becomes very slow.

### With an index: a lookup table

An index on a column works like a separate **lookup table**:

```
Index on tasks.id                 Disk
┌──────────────┬───────────┐
│ id           │ location  │
├──────────────┼───────────┤
│ 3f2a…        │ ──────────┼──►  row for task 3f2a…
│ 7b91…        │ ──────────┼──►  row for task 7b91…
│ c04e…        │ ──────────┼──►  row for task c04e…
└──────────────┴───────────┘
```

- It stores each value of the indexed column with the **location** of its row.
- It's kept **in one place and in order**, so searching it is very fast. (Real indexes use a data structure called a **B-tree**; that's a topic for your own deeper research.)
- The database finds the value in the index, reads the location, and goes **straight to the row**.

### Index order

Indexes are also **sorted**, ascending or descending. If the most common query is "list users, newest first" (`ORDER BY created_at DESC`), an index on `created_at` in **descending** order lets the database read rows already in the right order instead of sorting them each time. You can create ascending, descending or both, depending on your queries.

### When to create an index: the rule of thumb

Consider indexing a column if it's used in:

1. a **`WHERE`** clause,
2. a **`JOIN`** condition, or
3. an **`ORDER BY`** (sort),

**and** that query runs **frequently**.

You **don't** need to index:

- **primary keys**: Postgres indexes them automatically. (It also automatically indexes columns with a `UNIQUE` constraint.)

### The cost of an index

An index isn't free. **Every insert and update** on the table must also update the index, so writes get a little slower (more so on large tables). So:

- Don't create an index the moment a column appears in a `WHERE`.
- Weigh how often the query runs and what user experience you need.
- A practical approach: create the index, **monitor performance**, and **drop it later** if the query turns out to be rare.

### The index migration

The demo created a third migration with these indexes (reconstructed):

```sql
-- migrate:up
CREATE INDEX idx_users_email           ON users (email);
CREATE INDEX idx_users_created_at      ON users (created_at DESC);
CREATE INDEX idx_tasks_project_id      ON tasks (project_id);
CREATE INDEX idx_tasks_assigned_to     ON tasks (assigned_to);
CREATE INDEX idx_tasks_created_at      ON tasks (created_at DESC);
CREATE INDEX idx_tasks_status          ON tasks (status);
CREATE INDEX idx_project_members_project_id ON project_members (project_id);
CREATE INDEX idx_project_members_user_id    ON project_members (user_id);
```

The reasoning behind each:

| Index | Reason |
| --- | --- |
| `users(email)` | Finding a user by email, or joining on email. |
| `users(created_at DESC)` | The frequently called "list users, newest first" query. |
| `tasks(project_id)` | "All tasks of a project" joins `projects.id = tasks.project_id`. `projects.id` is a primary key (already indexed), but the foreign key `tasks.project_id` is **not** indexed automatically. |
| `tasks(assigned_to)` | "All tasks of a user" joins `users.id = tasks.assigned_to`. Same reasoning. |
| `tasks(created_at DESC)` | Default "newest tasks first" list. |
| `tasks(status)` | Filtering tasks by status, e.g. `WHERE status = 'pending'`. |
| `project_members(project_id)`, `project_members(user_id)` | Same join reasoning for the linking table. |

> [!note] Possible duplicates
> Because Postgres already indexes `UNIQUE` columns, the `email` column already has an index from its `UNIQUE` constraint, so `idx_users_email` may be redundant. Similarly, the composite primary key `(project_id, user_id)` already provides an index that starts with `project_id`. Neither causes errors; they just add write overhead.

---

## 17. Triggers: keeping updated_at correct automatically

A **trigger** tells the database: "when **this event** happens, automatically run **this action**."

Goal: whenever **any row** in our tables is updated, set its `updated_at` to the current time, without the application having to remember.

### Step 1: A function

Postgres lets you write custom functions. This one is declared to `RETURNS TRIGGER`:

```sql
CREATE OR REPLACE FUNCTION set_updated_at()
RETURNS TRIGGER AS $$
BEGIN
  NEW.updated_at = now();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;
```

- **`NEW`** is the version of the row **about to be saved**.
- The function sets its `updated_at` to now and returns the modified row.

### Step 2: A trigger on each table

```sql
CREATE TRIGGER trg_users_updated_at
BEFORE UPDATE ON users
FOR EACH ROW EXECUTE FUNCTION set_updated_at();

-- …and the same for user_profiles, projects, tasks
```

- "Before any `UPDATE` on this table, for each affected row, run `set_updated_at()`."
- Each trigger gets a **name** so the down migration can drop it easily.

### Step 3: The down migration

Drop all the triggers, then the function, then all the indexes created in the up section.

### Result

After `dbmate up`, the demo re-ran the profile update (`bio = 'updated bio 3'`). This time the row's `updated_at` showed the **current date and time**. The trigger worked.

---

## 18. Wrap-up: what database work looks like day to day

Writing queries for every endpoint from lesson 11 would take hours more, so that's left as practice. Using the reasoning here, plus your SQL and Postgres basics, write the queries for the remaining endpoints (projects, tasks, members) and watch how the joins, indexes and triggers come into play.

This lesson isn't **everything** about databases, but it covers roughly **80%** of what a backend engineer does with them:

1. Look at an API and the **payload** the client sends.
2. **Build a dynamic query** based on it (optional filters, allowed sort fields, pagination).
3. Pass user values through **parameterized queries**.
4. **Execute** the query and **return** the data.
5. Keep the schema healthy with **migrations**, **constraints**, **indexes** and **triggers**.

---

## Key takeaways

- **Persistence** = data survives after the program stops. Databases provide it with **CRUD** operations.
- Backend databases are **disk-based**: cheaper and larger, but slower than RAM. Caches (e.g. Redis) use **RAM** for speed.
- A **DBMS** organizes data, provides access, enforces **integrity**, and handles **security** and **concurrency**, which text files can't.
- **Relational** = tables, fixed schema, SQL, strong integrity. **Non-relational** = flexible documents, but integrity checks move into your code.
- **PostgreSQL**: open source, standards-compliant, feature-rich, reliable, and with great **JSONB** support for dynamic data.
- Use `DECIMAL` for money, floats where tiny errors don't matter, `TEXT` for strings, `TIMESTAMPTZ` for times, `UUID` for IDs, `JSONB` for JSON.
- Every schema change goes through a **migration**, with **up** and **down** parts, tracked in a `schema_migrations` table.
- Use **enums**, **`NOT NULL`**, **`UNIQUE`**, **`CHECK`** and **foreign keys** so the database protects your data. `ON DELETE` rules (`RESTRICT`, `CASCADE`, `SET NULL`, `SET DEFAULT`) give **referential integrity**.
- One-to-one: shared primary key. One-to-many: foreign key. Many-to-many: **linking table** with a **composite primary key**.
- Name tables and columns in plural, lowercase **snake_case**.
- **Always parameterize** external values to prevent **SQL injection**. For sort columns, use an **allow-list**.
- **Always sort** list results; paginate with `LIMIT` / `OFFSET`.
- **Index** columns used in `WHERE`, `JOIN` and `ORDER BY` for frequent queries, but remember each index slows writes.
- **Triggers** can keep `updated_at` correct automatically.

## Review questions

1. What does "persistence" mean? Give an everyday example.
2. Why do traditional databases store data on disk, while caches like Redis use RAM?
3. Name four responsibilities of a DBMS and explain "integrity" with an example.
4. Describe the three problems with storing application data in plain text files. Walk through the concurrency example: why might the result be 60 or 20 instead of 40?
5. Compare relational and non-relational databases. When might MongoDB be a better fit, and what's the risk?
6. Give five reasons the series chooses PostgreSQL. Why does its JSON support matter?
7. What does `DECIMAL(10, 2)` mean? Would `123456789.50` fit?
8. When should you use `DECIMAL` rather than `REAL` or `DOUBLE PRECISION`?
9. Why does the creator recommend `TEXT` over `VARCHAR(255)` in Postgres? When is `CHAR` acceptable?
10. What's the difference between `JSON` and `JSONB`, and which should you usually pick?
11. What is a migration? What's the difference between an up and a down migration, and how does the tool know which ones have already run?
12. Give two reasons to use an enum type instead of a plain `TEXT` column.
13. Which two constraints does `PRIMARY KEY` imply? Why should most columns be `NOT NULL`?
14. Why should Postgres column names be `snake_case` rather than camelCase?
15. Explain `ON DELETE RESTRICT`, `CASCADE` and `SET NULL`. Which one is used for `tasks.assigned_to`, and why does it make sense?
16. How do you implement one-to-one, one-to-many and many-to-many relationships? Why does `project_members` use a composite primary key, and why is `role` stored there?
17. What is seeding, and where should seed data go?
18. Why use `LEFT JOIN` instead of `INNER JOIN` when listing users with their profiles?
19. What is SQL injection, and how do parameterized queries prevent it? Why can't the sort column be passed as a normal parameter?
20. For `page=4&limit=25`, what are `LIMIT` and `OFFSET`?
21. Explain how an index speeds up a lookup. What three kinds of clauses suggest a column might need one, and what's the cost?
22. Why doesn't `projects.id` need a manual index, while `tasks.project_id` does?
23. What problem does the `updated_at` trigger solve, and how does it work?

---

## Source

- [12. Mastering Databases with Postgres](https://www.youtube.com/watch?v=F7Vwp2Xo5Do&list=PLui3EUkuMTPgZcV0QhQrOcwMPcBCcd_Q1). Written from the video's auto-generated transcript, following its teaching order.
- **Code is reconstructed.** The creator pasted prepared SQL into the editor and explained it, and the transcript doesn't contain the code itself. All SQL above (the data-types table, the schema, seed file, queries, indexes and trigger) is rebuilt from the explanation. Table and column names (`users`, `user_profiles`, `projects`, `tasks`, `project_members`, `avatar_url`, `password_hash`, etc.) follow what is described; exact names, index names and seed values may differ. The `ON DELETE CASCADE` on `user_profiles` is my assumption. The JavaScript injection snippet is illustrative.
- **Observed demo results** recorded here: the J / X / A filter results (John Doe, Jane Smith, Alice Brown), the email sort order, pagination with limit 1, the `test@gmail.com` insert, `updated_at` not changing before the trigger and showing the current time after it.
- **Corrections to the transcript:**
  - Integer sizes were said as "integer < smallint < bigint"; the correct order is `SMALLINT` < `INTEGER` < `BIGINT`.
  - `SERIAL` was said to start at zero; it starts at **1** by default.
  - Mis-transcribed names were corrected: Postgres/PostgreSQL, MongoDB, Excalidraw, TablePlus, dbmate, golang-migrate ("go migrate"), `ILIKE`, `to_jsonb`, `JSONB`, "archived" (not "achieved"), CTE.
  - The transcript doesn't say which Postgres page made the "always use text" recommendation; the documentation's character-types page states there's no performance difference between these types.
- **Additions for clarity:** the warning that column names and sort direction can't be bind parameters (with the allow-list approach), the `offset = (page − 1) × limit` formula, the note that Postgres auto-indexes `UNIQUE` columns (so the `email` and `project_members(project_id)` indexes may be redundant), the reminder not to return `password_hash` from the API, and the camelCase-in-JSON vs snake_case-in-database note.
- **Opinions and estimates:** "70%+ of columns should be NOT NULL", "about 1,400 pages" of Postgres docs, "80% of database work", preferring `TEXT` over `VARCHAR`, and Postgres being most companies' first choice are the creator's views or rough figures.

---
tags:
  - backend
  - validation
  - security
created: 2026-11-03
status: complete
---

# 09 Validations and Transformations

Part of [Backend from First Principles](../README.md) · Previous: [08 Authentication and Authorization](../08%20Authentication%20and%20Authorization/08%20Authentication%20and%20Authorization.md) · Next: [10 Controllers, Services, Repositories, Middlewares and Request Context](../10%20Controllers%2C%20Services%2C%20Repositories%2C%20Middlewares%20and%20Request%20Context/10%20Controllers%2C%20Services%2C%20Repositories%2C%20Middlewares%20and%20Request%20Context.md)

This lesson isn't a large or complex topic. It's a **set of rules and guidelines** to keep in mind when designing APIs. Validation and transformation are mostly about two things: **data integrity** (keeping data correct and consistent) and **security**.

---

## 1. Where validation fits in a backend

A typical backend is split into **layers**. A request travels down through them and the result travels back up:

```
Client (JSON body, query params, path params, headers)
   │
   ▼
Route matching ──► finds the controller method for this route
   │
   ▼
┌────────────────────────────────────────────┐
│ ★ VALIDATION + TRANSFORMATION PIPELINE ★   │  ← happens HERE, first
└────────────────────────────────────────────┘
   │
   ▼
Controller layer   – HTTP stuff: reads input, picks status codes, shapes the response
   │
   ▼
Service layer      – business logic: calls repositories, sends emails/notifications, webhooks…
   │
   ▼
Repository layer   – talks to the database (queries, inserts, deletes) – Postgres, Redis, etc.
```

| Layer | Responsibility |
| --- | --- |
| **Repository** (bottom) | Database connections and queries: inserting, deleting, reading data from any **persistent storage** (a relational database, Redis…). |
| **Service** | The **business logic** of an API call: may call one or more repository methods, send notifications or emails, store data, call webhooks, etc. |
| **Controller** (top) | Calls the right service method and returns its result to the client over HTTP. |

**Why separate controller and service?** To keep **HTTP-related concerns** in one place: which status code to return, what format the response has, and **what validation to run**. The controller deals with everything coming **in from** and going **out to** the client; the service focuses on the actual logic. (These layers are covered fully in [lesson 10](../10%20Controllers%2C%20Services%2C%20Repositories%2C%20Middlewares%20and%20Request%20Context/10%20Controllers%2C%20Services%2C%20Repositories%2C%20Middlewares%20and%20Request%20Context.md).)

### Exactly where validation happens

1. The request arrives and the **route is matched** (see [lesson 06](../06%20Routing/06%20Routing.md)).
2. The matching controller method is called.
3. **Before anything significant runs** (before calling services, before business logic, before touching the database), the data goes through the **validation and transformation pipeline**.

---

## 2. What validation means

Many clients around the world send requests to your server. **All** incoming data must be checked before it enters your logic:

- the **JSON body**,
- **query parameters**,
- **path parameters**,
- **headers**,
- …any data from the client.

**Validation** = making sure that data is in **exactly the format the API expects**.

### Example: a `name` field

Requirement: the request body must be JSON with a field `name` that is a **string** between **5 and 100 characters**.

The validation pipeline (usually a reusable **middleware** or utility function, given a **schema**, a description of the expected shape) checks step by step:

```
Is "name" present?           no  → error: "name is required"
        │ yes
Is it a string?              no  → error: "expected string, received boolean"
        │ yes
Is its length 5–100?         no  → error: "too short" / "too long"
        │ yes
✅ valid → continue to the controller logic
```

You can make the rules as specific as you need.

### Why validate at the entry point?

To avoid **unexpected states**, situations where the system breaks in ways you didn't plan for.

**What happens without validation:**

1. A client sends `{ "name": 0 }` (a number, not a string) to create a book.
2. No validation, so the controller calls the service, which calls the repository.
3. The repository runs an **insert** into the `books` table. In PostgreSQL, the column was created with a type constraint, e.g.:

   ```sql
   CREATE TABLE books (
     name TEXT NOT NULL
     -- ...
   );
   ```

4. The database checks the type, sees a number where `TEXT` is expected, and the **query fails**.
5. Depending on error handling, the client gets **`500 Internal Server Error`**: "something unexpected went wrong on the server."

That's a **poor user experience** for a simple form, and the real problem was the **client's** data.

**With validation:** the bad data is caught immediately, and the server returns **`400 Bad Request`**: "the data you sent doesn't meet our requirements; please retry with the correct format." (See the status codes in [lesson 05](../05%20HTTP%20for%20Backend%20Engineers/05%20HTTP%20for%20Backend%20Engineers.md#8-status-codes).)

| | Without validation | With validation |
| --- | --- | --- |
| Where it fails | Deep inside, at the database | At the entry point |
| Status code | `500` (looks like a server bug) | `400` (correctly blames the request) |
| Message | Vague | Clear and fixable |
| Wasted work | Controller, service, and DB all ran | Nothing ran |

### What the first demo showed

Using **Insomnia** (an API client, a tool for sending requests manually, like Postman) to send `POST /api/valid/syntactic`:

1. **Empty body `{}`** → an **array of errors**: `email`, `phone`, and `date` are all **required**.
2. **Random values** (a random string for email, a **number** for phone, a date) → two errors: **invalid email format**, and phone **expected a string but received a number**.
3. **Fix the email** to something like `...@test.com` → only the phone error remains.
4. **Send phone as a string** → **`200` success**.

---

## 3. Three types of validation

These aren't the only types, but they're the ones you'll meet most often.

### 3.1 Syntactic validation: is it the right *structure*?

Checks whether a value follows a required **pattern or format**.

| Data | Expected structure |
| --- | --- |
| **Email** | `something` + `@` + domain name + top-level domain (`.com`, `.org`, `.co.in`… there are thousands) |
| **Phone number** | Country code followed by the right number of digits for that country (e.g. 10 digits) |
| **Date** | A specific format the API expects, e.g. `YYYY-MM-DD` |

The validation library (depending on your language) checks the string against the structure and throws an error if it doesn't match.

### 3.2 Semantic validation: does it *make sense*?

The value may have the right format but be **logically impossible**.

| Field | Rule | Rejected example |
| --- | --- | --- |
| Date of birth | Can't be in the **future** | A birth date later than today |
| Age | Must be within a sensible range, e.g. **1–120** | `365` (doesn't make sense, at least not yet) |

### 3.3 Type validation: is it the right *data type*?

The most basic check: is each value the expected type?

- string, number, boolean, array, object (a nested JSON object, which can itself contain strings, numbers, booleans, arrays…)

### Summary

| Type | Question | Example |
| --- | --- | --- |
| **Syntactic** | Right **structure/format**? | Is `ana@x.com` a valid email? |
| **Semantic** | Does it **make sense**? | Is the birth date in the past? |
| **Type** | Right **data type**? | Is `age` a number? |

These aren't things to memorize. Keep them in mind when designing APIs, and decide **how strict and how specific** your validation should be.

---

## 4. Transformation

The full pipeline is called the **validation and transformation pipeline**.

- **Validation** = confirming the data matches the expected structure (as strict or loose as you need).
- **Transformation** = **changing** the data into the form the server needs, before or after validation.

### Example: query parameters arrive as strings

A paginated endpoint:

```
GET /bookmarks?page=2&limit=20
```

Validation rules:

| Param | Rule |
| --- | --- |
| `page` | a **number**, `> 0` and `< 500` |
| `limit` | a **number**, `> 0` and `< 10,000` (at most 10,000 items per request) |

**The problem:** **all query parameter values are strings** when they reach the server (see [lesson 06](../06%20Routing/06%20Routing.md)). They may *look* like numbers, but the server receives:

```
page  = "2"     (string)
limit = "20"    (string)
```

So the very first rule, "must be a number", **fails**, and the user gets an error like "page should be a number, received string", even though **the client did nothing wrong**.

**The fix:** it's the **server's job** to convert the data first. This is called **casting**: forcing a value of one type to become another type.

```
"2"  ──cast──► 2     then validate: 2 > 0 and 2 < 500  ✅
"20" ──cast──► 20    then validate: 20 > 0 and 20 < 10000 ✅
```

### Definition

> **Transformation = converting incoming data into the format the server needs.** It can happen **before** validation (e.g. casting strings to numbers) or **after** it (e.g. reshaping valid data for the service layer).

### Why keep them together?

Validation and transformation are usually combined in **one pipeline**, so all the input-handling rules and operations live **in one place**. You don't have to search through different files to find out what an API requires and what's done to the data before the business logic runs.

---

## 5. Demos of each kind

### 5.1 Validation errors as documentation

Sending an **empty payload** to an endpoint returns errors listing **every expected field** and its rules. If the API docs are missing, the validation errors themselves tell the client what the API needs.

### 5.2 Semantic validation demo

1. Empty body → errors: `dateOfBirth` is **required**; `age` expected a **number** but got nothing.
2. `dateOfBirth: 1995-06-12` → satisfied. Then `age: 43` → **success**; the API echoes the values back.
3. Change the birth year to **2026** (in the future) → error: **"date of birth cannot be in the future"**.
4. Change `age` to **430** → error: **"number must be less than or equal to 120"**. The API accepts ages from 1 to 120.

### 5.3 Complex validation demo

The endpoint expects `password`, `passwordConfirmation`, and `married`.

**Relationship validation:** two fields must relate correctly.

- `password` and `passwordConfirmation` set to **different** strings → error on `passwordConfirmation`: **"passwords don't match"**.
- `password` too short → error: **"must contain at least 8 characters"**.
- Fix both (8+ characters, identical) → **success**.

**Conditional validation:** one field's rules depend on another.

- `married: false` → `partner` is **optional**.
- `married: true` with no `partner` → error: **"partner name is required when married is true"**.
- Add `partner: "<name>"` → **success**.

Rules like these can be as complex as the service layer requires.

### 5.4 Transformation demo

Sending email, phone, and date in "messy" formats:

| Field | Sent | Returned after transformation |
| --- | --- | --- |
| Email | Mixed upper/lower case, e.g. `TeSt@Gmail.com` | All **lowercase**: `test@gmail.com` |
| Phone | Digits **without** a leading `+` | `+` **added** in front |
| Date | One date format | Converted to a **different format** |

The server transformed the data in the pipeline, **before** any business logic, to fit the needs of the service layer.

(Changing data into a consistent standard form like this, e.g. lowercasing emails, is often called **normalization**; see the roadmap in [lesson 01](../01%20Roadmap%20for%20Backend%20from%20First%20Principles/01%20Roadmap%20for%20Backend%20from%20First%20Principles.md).)

### 5.5 Type validation demo

The endpoint expects `stringField`, `numberField`, `arrayField`, and `booleanField`.

1. All four sent as **strings** → errors: number field **"expected number, received string"**, array field **"expected array, received string"**, boolean field the same.
2. `numberField: 10` → fixed.
3. `arrayField: [1, 2]` and `booleanField: false` → new error: **element 0 of the array** is expected to be a **string**, not a number. Rules can apply to **each element** of an array.
4. `arrayField: ["1", "2"]` → **success**: every field has the correct type.

---

## 6. Frontend validation vs backend validation

A common mistake: relying on **frontend** validation **instead of** backend validation.

On the frontend, forms often check input before submitting:

- Input invalid → show an error **in the form**; **no API call**.
- Input valid → click **Submit** → call the API.

That's useful, but it has a **different purpose**:

| | Frontend (client-side) validation | Backend (server-side) validation |
| --- | --- | --- |
| Purpose | **User experience (UX)**: instant feedback | **Security** and **data integrity** |
| Required? | Nice to have | **Mandatory, always** |
| Can it be bypassed? | **Yes** | No (it's your server's gatekeeper) |

**Why the backend can't trust the frontend:** your server may have many clients:

- a polished web app with nice form validation,
- but also **API clients** like **Postman** or **Insomnia**, which send requests **directly**, with **no frontend at all**, and therefore **no frontend validation**.

If the backend relied on the frontend for security or data integrity, it would **break the moment a different client is used**.

> **Rule:** design server-side validation to be **as strict and specific as possible**, **without assuming anything** about what the client validates. Client validation is for UX; server validation is for security and data integrity.

### What the demo showed

A frontend form (email, phone, date picker) for the same API:

1. Invalid email → click Submit → **no API call is made**. The **frontend** caught the error and showed it in the form.
2. Fix the email (e.g. `...@gmail.com`) → Submit → the API is called with the payload → **`200`** success.

Both layers worked together: the client gave **immediate feedback**; the server did the **mandatory** checks.

---

## Key takeaways

- Validate and transform **all** incoming data (body, query params, path params, headers) **at the entry point**, right after route matching and **before** any business logic.
- Validating early avoids **unexpected states** and turns confusing `500` errors into clear **`400 Bad Request`** errors.
- Three common types: **syntactic** (structure), **semantic** (makes sense), **type** (data type). Also **relationship** and **conditional** rules.
- **Transformation** converts data into the needed form: casting query-param strings to numbers, lowercasing emails, adding `+` to phone numbers, reformatting dates.
- Keep validation and transformation in **one pipeline** for clarity.
- Validation errors can act as **documentation** of what an API expects.
- **Frontend validation = UX. Backend validation = security and data integrity, always required.**

## Review questions

1. Name the three backend layers and what each is responsible for. Why separate controllers from services?
2. At what exact point in a request should validation and transformation happen?
3. What kinds of client data need validating?
4. Describe the step-by-step checks for a required `name` string of 5–100 characters.
5. What goes wrong if a client sends `{ "name": 0 }` and there's no validation? Which status code results, and which should it be?
6. Define syntactic, semantic, and type validation, with one example each.
7. Why would `?page=2` fail a "must be a number" rule, and how does transformation fix it?
8. What is casting?
9. Can transformation happen before validation, after it, or both? Give an example.
10. Give an example of relationship validation and of conditional validation.
11. In the transformation demo, what happened to the email, phone, and date?
12. How can validation errors help a developer when API documentation is missing?
13. Why must the backend validate even if the frontend already does?
14. What tools let someone bypass a frontend entirely?

---

## Source

- [9. Validations and transformations for backend engineers](https://www.youtube.com/watch?v=qedj_JjjL-U&list=PLui3EUkuMTPgZcV0QhQrOcwMPcBCcd_Q1). Written from the video's auto-generated transcript, following its teaching order. The demos used the API client Insomnia.
- The SQL snippet, the error messages, the `TeSt@Gmail.com` example, and the field names (`stringField` etc.) are illustrative or paraphrased; the demo's exact strings weren't all clear in the transcript. The limits (page < 500, limit < 10,000, age 1–120, password ≥ 8 characters) come from the lesson's examples. The mention of "normalization" in the transformation demo links to the roadmap's terminology.

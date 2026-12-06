---
tags:
  - backend
  - search
  - elasticsearch
created: 2026-11-03
status: complete
---

# 15 Full-Text Search with Elasticsearch

Part of [Backend from First Principles](../README.md) · Previous: [14 Task Queues and Background Jobs](../14%20Task%20Queues%20and%20Background%20Jobs/14%20Task%20Queues%20and%20Background%20Jobs.md) · Next: [16 Error Handling and Fault-Tolerant Systems](../16%20Error%20Handling%20and%20Fault-Tolerant%20Systems/16%20Error%20Handling%20and%20Fault-Tolerant%20Systems.md)

Why does a simple `LIKE` search fall apart once you have millions of rows, and how do search engines return relevant results in milliseconds, even when the user makes a typo? This lesson tells that story and introduces **full-text search**, the **inverted index**, **relevance scoring** and **Elasticsearch**, then ends with a speed comparison against PostgreSQL.

---

## 1. The problem: a search that stops scaling

**A story (illustrative).** It's 2005. You're a software engineer at a fast-growing e-commerce company with about 5,000 products. Your task: build an API that searches the products for whatever the user types.

The obvious relational-database query:

```sql
SELECT * FROM products
WHERE name        ILIKE '%laptop%'
   OR description ILIKE '%laptop%';
```

- `ILIKE` is a **case-insensitive** pattern match (see [lesson 12](../12%20Databases%20with%20Postgres/12%20Databases%20with%20Postgres.md#14-filtering-sorting-and-pagination-in-sql)).
- `%` before and after means "any characters may come before or after the word".

It works, and life is simple. Then the company grows to **millions of products**. The same query that took about 50 ms now takes **30 seconds**. Customers and your manager are frustrated, and the requirements grow too:

1. **Faster:** results in milliseconds.
2. **Smarter (relevance):** a search for "laptop" should show a **MacBook Pro** before a **laptop bag**.
3. **Typo-tolerant:** shoppers in a hurry during a sale type things like "labtop", and should still get laptops.

These needs are why **search engines** like Elasticsearch exist.

---

## 2. The librarian analogy

Think of your relational database as a **librarian** who knows exactly where every book is, but has a **fatal flaw**.

You ask: "I'm looking for books about **machine learning**."

The librarian checks **every book on every shelf, one by one**:

- *Harry Potter and the Philosopher's Stone*: no match. Next.
- *Game of Thrones*: no match. Next.
- *Introduction to Machine Learning*: match!
- …and keeps going through the whole library.

Two problems:

| Problem | What it means |
| --- | --- |
| **Speed** | With 10 million or a billion books, this takes hours or days. |
| **No sense of relevance** | Suppose one book is *titled* "Introduction to Machine Learning" and another only mentions "machine learning" once on its last page. The librarian returns both **in any order**, maybe with the irrelevant one first. We want the first book on top, and might not want the second at all. |

That's exactly what `ILIKE '%…%'` does:

- The database must **scan every row**, look at every text field, and **pattern-match character by character**. It's thorough but painfully slow.
- It has **no idea which results matter most**. A very relevant row might come back in position 1,000 or 10,000.

(A normal database index, like the B-tree indexes in [lesson 12](../12%20Databases%20with%20Postgres/12%20Databases%20with%20Postgres.md#16-indexes), can't help a pattern with a leading `%`, because the match could start anywhere in the text.)

---

## 3. Why this became urgent

Around the mid-2000s came an **information explosion**: huge numbers of new websites, servers and databases.

- **Google** was crawling and indexing billions of web pages.
- **Amazon** was cataloguing millions of products.
- **LinkedIn** was indexing millions of profiles.

These companies couldn't make users wait 30 seconds; they'd simply leave. By today's standards even **2 seconds** is a huge delay for search, which is expected in **milliseconds**. Slow search directly hurts conversions and user numbers.

The solution wasn't new. Computer scientists had been researching **information retrieval** (finding relevant text quickly) since the **1960s**.

---

## 4. The key idea: the inverted index

**The breakthrough: flip the problem.** Instead of searching through every document to find the words, build an index **from the words to the documents**.

When a book first arrives at the library, before shelving it, record **every word** in it: which books use that word, and **where**.

Illustrative inverted index:

| Term | Books (and pages) where it appears |
| --- | --- |
| **machine** | *Introduction to Machine Learning* (p. 1, 15, 23) · *The Machine Age* (p. 5, 89) · *Coffee Machine Manual* (p. 1) |
| **learning** | *Introduction to Machine Learning* (p. 1, 16, 24) · *Learning to Cook* (2 places) · *Deep Learning Fundamentals* (3 places) |

(In a real book, "machine" would appear hundreds of times. A few pages are shown to keep the example small.)

- **Normal ("forward") direction:** document → which words it contains.
- **Inverted direction:** word → which documents contain it.

Now a search for "machine learning" doesn't scan anything. The librarian looks up **machine** and **learning** in the index and immediately has the list of books.

### Apache Lucene

This is the technology that powers **Elasticsearch**. Elasticsearch is built on **Apache Lucene**, a library that implements inverted-index text search. Many other full-text search tools are built on Lucene too.

Elasticsearch isn't the only option: modern relational databases like **PostgreSQL** also offer **full-text search**.

---

## 5. Relevance scoring

The inverted index makes search **fast**. The second big win is **relevance**: results are **ranked**, not just matched.

From the example index, for the term **machine**:

1. *Introduction to Machine Learning* has the term **in its title** (a big boost) **and** uses it often. → **First.**
2. *The Machine Age* has it in the title, but uses it less often. → **Second.**
3. *Coffee Machine Manual* has it in the title, but rarely uses it. → **Third.**

The same reasoning applies to **learning**.

### BM25

Elasticsearch ranks results with an algorithm called **BM25**. Its main ingredients:

| Factor | Question it answers |
| --- | --- |
| **Term frequency** | How often does the term appear **in this document**? More often usually means more relevant. |
| **Document frequency** | How common is the term **across all documents**? A term that appears almost everywhere tells you little, so **rarer** terms count for more. |
| **Document length** | How long is the document? A match in a short document weighs more than one match in a very long book. |

Elasticsearch calls each stored item (a book here) a **document**: a JSON object, similar to a MongoDB document.

### Field boosting

**Field boosting** means telling the search that a match in some fields matters more than in others. A common setup:

**title** > **description** > **content**

A match in the title counts more than one in the description, which counts more than one in the content. This is **your choice** when writing the query; you could equally boost content above title if that suits your use case.

Queries are written in the **Elasticsearch Query DSL** (a **DSL**, domain-specific language, is a small language built for one job). It's **JSON-based** and offers many parameters for different kinds of search.

### How deep do you need to go?

You **don't** need to understand how the scoring maths or the index internals work to use Elasticsearch well, unless you're building a search library yourself. Know **when** to reach for it, follow the docs and examples, apply the best practices, and move on. If you're curious, the Elasticsearch documentation explains the theory well.

---

## 6. What else full-text search enables

### Typo tolerance and type-ahead

**Type-ahead** (or autocomplete) is the search box that suggests completions as you type, like on Amazon or Google.

**Observed in the demo:** typing "what is **trading** today" into Google (an intentional typo) still brought up suggestions for "what is **trending** today". The engine worked out from context that "trending" was the likely intended word.

(It isn't known whether Google uses Elasticsearch or something proprietary. The point is that tools like Elasticsearch let you build this kind of experience.)

### Postgres or Elasticsearch?

If you need search in your backend, you have two main options:

| Option | When it makes sense |
| --- | --- |
| **PostgreSQL full-text search** | You already use Postgres and want to avoid running another system. |
| **Elasticsearch** | Especially if your company **already runs it**, for example as part of the **ELK stack**. |

The **ELK stack** (**E**lasticsearch, **L**ogstash, **K**ibana) is a popular combination for **log management**: collecting logs, searching them fast, deriving statistics and visualising them. If Elasticsearch is already there for logs, using it for search too is sensible. (Logging is covered in [lesson 18](../18%20Logging%2C%20Monitoring%20and%20Observability/18%20Logging%2C%20Monitoring%20and%20Observability.md).)

---

## 7. Demo: Postgres `ILIKE` vs Elasticsearch

### Setup

- A **Next.js** app with a search box. A query is run against both databases and the results are shown side by side. (Next.js was chosen only because AI assistants generate prototypes in it easily.)
- **Postgres:** a serverless instance on **Neon**.
- **Elasticsearch:** an instance on **Elastic Cloud**.
- Both in the **US West** region, so distance shouldn't skew the comparison.

### The data

- A Postgres table `reviews` with three columns: `id`, `review` (text) and `sentiment` (positive or negative).
- A CSV file of about **50,000 reviews**, each with a review and a sentiment.

### The populate script (Node.js)

1. Read the database URL, the Elasticsearch address and the Elasticsearch API key from **environment variables**; throw an error if any is missing.
2. Create a **Neon client** and an **Elasticsearch client**.
3. Read the CSV file.
4. **Postgres:**
   - create the `reviews` table if it doesn't exist (it already did),
   - reset the ID counter to start fresh,
   - drop records missing a review or sentiment,
   - insert in **batches of 1,000** with normal `INSERT INTO reviews (review, sentiment) VALUES …`, because Neon limits how much can be inserted at once.
5. **Elasticsearch:**
   - if an index named `reviews` exists, **delete it** to start fresh,
   - **create the index** with a **mapping** (the Elasticsearch equivalent of a schema): `review` as type **`text`**, `sentiment` as type **`keyword`**,
   - filter out incomplete records,
   - **bulk insert** all records.

**`text` vs `keyword`:**

| Type | Meaning | Good for |
| --- | --- | --- |
| `text` | **Analysed**: broken into individual words (terms), usually lowercased, and stored in the inverted index | Full-text search on free text like reviews |
| `keyword` | Stored as **one exact value** | Exact matching, filtering, grouping, e.g. `sentiment = positive` |

After running it: Elastic Cloud showed **50,000 documents**, and `SELECT COUNT(*) FROM reviews;` in Neon's SQL editor returned **50,000**.

### The search API

The endpoint:

1. Reads the search term from the JSON body; if it's invalid, returns **400 Bad Request**.
2. Opens a **stream** to the frontend, so whichever database answers first is shown immediately, without waiting for the other (see [lesson 05](../05%20HTTP%20for%20Backend%20Engineers/05%20HTTP%20for%20Backend%20Engineers.md#13-large-requests-and-responses) on streaming responses).
3. **Postgres search:** start a timer and run
   ```sql
   SELECT id, review, sentiment FROM reviews WHERE review ILIKE '%' || $1 || '%';
   ```
   then stream the results and the time taken.
4. **Elasticsearch search:** start a timer, run a **query string** search on the `reviews` index with the term **lowercased** and **wildcards** before and after it, then stream the results and the time.

To keep the comparison fair, both searches used the **same matching rule**: case-insensitive, any characters before or after. The goal was to compare **speed**, not relevance.

### Observed results

| Search term | Elasticsearch | Postgres (`ILIKE`) |
| --- | --- | --- |
| `laptop` | ≈ 1 second | ≈ 3–4 seconds |
| `only` | ≈ 500 ms, about 8,000 results | Same number of results; on a re-run Elasticsearch again took ≈ 500 ms and Postgres ≈ 7.5 seconds |

Same results, but the `ILIKE` search was **many times slower**.

---

## 8. How much should you learn?

- **Know that full-text search exists** and reach for it (Postgres full-text search or Elasticsearch) whenever you build search or type-ahead.
- You **don't need to master** Elasticsearch. Docs examples and snippets cover most search use cases; read deeper only when you need to optimise.
- **Databases are different.** In the creator's words, they're involved in almost all of a backend codebase, so you **must master** them: how to work with them, optimise them and use indexes.

---

## Key takeaways

- `ILIKE '%term%'` **scans every row** and matches character by character: fine for thousands of rows, painfully slow for millions, with **no relevance ranking** and **no typo tolerance**.
- **Full-text search** solves this with an **inverted index**: a map from each **term** to the documents (and positions) where it appears.
- **Apache Lucene** implements inverted-index search; **Elasticsearch** is built on it. **PostgreSQL** also has full-text search.
- **Relevance scoring (BM25)** uses **term frequency**, **document frequency** and **document length**; **field boosting** weights matches in some fields (e.g. title) above others.
- Elasticsearch stores **JSON documents** and is queried with a **JSON-based DSL**. In mappings, **`text`** is analysed for full-text search; **`keyword`** is for exact values.
- It enables **typo tolerance** and **type-ahead**, and is also the "E" in the **ELK** logging stack.
- In the demo, Elasticsearch returned the same results as `ILIKE` **several times faster**.

## Review questions

1. Why does `ILIKE '%laptop%'` get slower as a table grows? Why can't a normal index help?
2. Using the librarian analogy, name the two weaknesses of plain database search.
3. What is an inverted index? Why is it called "inverted"?
4. Build a tiny inverted index for these titles: "Learning Go", "Go for Beginners", "Cooking for Beginners".
5. What is the relationship between Apache Lucene and Elasticsearch?
6. Name the three BM25 factors. Why does a rare term count for more than a common one?
7. What is field boosting? Give an example where you'd boost title above content.
8. What is type-ahead, and how did the "trading/trending" example show typo tolerance?
9. When might you choose Postgres full-text search, and when Elasticsearch? What is the ELK stack?
10. In an Elasticsearch mapping, what is the difference between `text` and `keyword`? Which type suits a `sentiment` field, and why?
11. Why did the demo API stream its results?
12. Why did the demo use the same case-insensitive wildcard matching on both sides? What did that mean the test was measuring?
13. Why does the creator say you must master databases but needn't master Elasticsearch?

---

## Source

- [15. Full text search using Elasticsearch for blazingly fast search](https://www.youtube.com/watch?v=7_sovzAhRSM&list=PLui3EUkuMTPgZcV0QhQrOcwMPcBCcd_Q1). Written from the video's auto-generated transcript, following its teaching order.
- **Illustrative, not real:** the 2005 e-commerce story with its numbers (5,000 products, 50 ms → 30 s) and the library books and page numbers. The typo was lost in the transcript ("laptop instead of laptop"), so "labtop" is my example. The SQL in section 1 is reconstructed from the description.
- **Observed demo output:** the Google "trading/trending" suggestion, the 50,000-document and 50,000-row counts, and the timings and result counts in section 7. The timings came from one run each over the internet to cloud services, so treat them as rough. The transcript doesn't mention any special index on the Postgres `review` column, so the comparison was most likely against a full table scan.
- **Clarifications added:** the meaning of `text` vs `keyword` (the transcript's explanation was garbled), the direction of the document-frequency effect (rarer terms score higher), and why a leading-`%` pattern can't use a normal B-tree index. Field boosting is applied when you write the query rather than being part of BM25 itself.
- **Corrected names:** Elasticsearch, Apache Lucene, BM25, Neon, Elastic Cloud, Kibana, Logstash, Next.js.
- **The creator's opinions:** "treat Elasticsearch as a tool, follow the docs", and that databases make up almost all ("99%") of backend work.

---
tags:
  - it-careers
  - programming
  - beginner
source: "I Bet Nobody Explained Real Developer Life in IT Like This (3-Hour Course)"
created: 2026-11-11
status: evergreen
---

# 04 — Programming Basics

Part of [Real Developer Life in IT](README.md). Previous: [03 — How a Website Works](03%20How%20a%20Website%20Works.md). Next: [05 — How a Team Works on Code](05%20How%20a%20Team%20Works%20on%20Code.md).

## Summary

Programming means **breaking a problem into steps a computer can follow**. The syntax changes between languages, but the ideas don't. **Variables, conditions and loops** let a program store data, make decisions and repeat work. **Functions** let you write logic once and reuse it. Errors come in three kinds, and **logic errors** are the hardest because the code runs but the result is wrong. Real projects rely on **libraries, frameworks and dependencies** that other people wrote.

## What programming really is

Programming is giving a computer a set of instructions. It isn't magic. It means breaking a problem into steps a machine can carry out.

Example: a user clicks **Buy Now** in a shopping app. Behind the button, the code must:

1. check the product exists
2. check it's in stock
3. calculate the price
4. create the order
5. save the order
6. return a response

The language might be Python, Java, C#, JavaScript or something else. The **syntax** (the exact way you write things) changes, but the idea stays the same: **take a problem, split it into logical steps, and tell the computer exactly what to do.**

Big mindset shift: **programming is not mainly about memorizing syntax. It's about turning a problem into a sequence of instructions.**

## Three ideas you'll see everywhere

### Variables: store data

A **variable** is a name that points to some data, such as a username, an order total, a product ID, or whether a user is logged in. You can store a value, use it later and change it as the program runs. For example, when a customer adds another item, you update the variable that holds the number of items.

### Conditions: make decisions

A **condition** lets the program choose what to do. For example, *if* the user is logged in, show the dashboard, *otherwise* show the login page. Conditions can be combined: *if* the user is logged in **and** has permission, show the page.

### Loops: repeat work

A **loop** repeats a block of code. If you get 100 products from a database, you don't write the same code 100 times. You write it once and loop. Loops can also run *until* a condition is met, which helps when you don't know in advance how many repetitions you need. Example: add up the price of every item in a cart.

Practice example (Python) combining all three:

```python
cart = [12.99, 5.00, 3.50]   # variable holding item prices
logged_in = True              # variable holding a true/false value

if logged_in:                 # condition
    total = 0
    for price in cart:        # loop
        total = total + price
    print("Total:", total)
else:
    print("Please log in")
```

**Store data, make decisions, repeat work.** These three ideas show up in every language.

## Functions: don't repeat yourself

A **function** is a named, reusable block of logic. You **call** it whenever you need it.

Problem: you write the order-total calculation inside the checkout code. Then another part of the app needs the same calculation, so you copy it. Now the same logic lives in two places.

Solution: put it in a function, for example `calculate_total`, which takes a price and a quantity and **returns** price × quantity.

```python
def calculate_total(price, quantity):
    return price * quantity
```

Benefits:

- **Reuse**: call it anywhere, as often as you like.
- **Change in one place**: if you later need a discount, update the function, and every caller gets the new logic.
- **Easier testing**: you can check one piece of logic on its own.
- **Easier to understand**: large problems are split into small, manageable pieces.

In real projects, functions are grouped into bigger units: **components, services, classes, modules** and finally whole applications. That's what developers mean by "writing reusable code."

## Errors are normal

Your code *will* break. There are three kinds of errors:

| Type | What happens | Example |
|---|---|---|
| **Syntax error** | the code is written incorrectly and won't run | a missing bracket |
| **Runtime error** | something goes wrong *while* the program runs | trying to read a file that doesn't exist |
| **Logic error** | the code runs fine but gives the **wrong result** | a discount applied twice |

The logic error is the dangerous one: **a program can be completely valid to the computer and still wrong for the user.** That's why developers spend so much time debugging.

The right mindset:

- **Fix the actual cause.** Don't change code at random until the error disappears.
- **Read error messages carefully.** Sometimes they point straight at the problem. Other times you need to trace what the code is actually doing.
- You're not trying to write perfect code that never breaks. You're learning to **understand and fix** problems when it does.

(Module 5 onward shows how this works in a real team.)

## Code someone else wrote

Developers rarely build everything from scratch. If your app needs to send email, you could spend weeks building an email system, or use an existing tool.

- **Library**: a package of reusable functionality you call from your code (for example, one that formats emails).
- **Framework**: a larger structure your application is built *inside* (for example React or Django).
- **Dependencies**: all the outside packages your project relies on. Projects often depend on many packages, and those packages depend on others.

Using them saves time so you can focus on what's specific to your app. But you still need to understand what each dependency does and whether it fits your requirements.

Each ecosystem has a file that lists a project's dependencies:

| Ecosystem | Dependency file |
|---|---|
| JavaScript | `package.json` |
| Python | `requirements.txt` |
| Java | `pom.xml` |
| .NET | a project file ending in `.csproj` |

These files tell other developers (and tools) what to install to get the project running on their machine.

So when you join a real project, you don't start with an empty folder. You join an **existing codebase** with its own frameworks, libraries, dependencies and **conventions** (agreed ways of doing things).

## Review questions

1. In your own words, what is programming? Why isn't it mainly about syntax?
2. Write the steps behind a "Buy Now" button.
3. What are variables, conditions and loops for? Give one example of each.
4. Why would you put the order-total logic in a function instead of copying it?
5. Name the three types of errors. Why is a logic error the hardest to catch?
6. Why is "change code until the error goes away" a bad habit?
7. What's the difference between a library and a framework? What is a dependency?
8. Which file lists dependencies in a JavaScript project? In a Python project?

## Source

- *I Bet Nobody Explained Real Developer Life in IT Like This*, Module 4, about 26:39–35:10. Written from the transcript you provided. The Python code samples and the example errors in the table are practice examples added to these notes.

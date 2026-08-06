# Chapter 3 — Reading a Node

⏱️ **Time: ~30 minutes** · 🎯 **Goal: read `struct Node { int data; struct Node *next; };` without flinching**

[← Chapter 2: Structs](02-understanding-structs.md) · [Back to README](README.md) · [Next: Chapter 4 → How malloc Works](04-how-malloc-works.md)

---

> **This chapter is short but it is the pivot point of the whole guide.** Everything from here on is
> a variation of what you learn in the next 30 minutes.

---

## 🧠 The Intuition

Here is the line that makes people close the file and go do something else:

```c
struct Node {
    int data;
    struct Node *next;   /* ← "wait, it contains ITSELF?!" */
};
```

The panic reaction is: *"A box that contains a box that contains a box... forever? That's infinite!
That can't work!"*

**It's not infinite, because `next` is a pointer.**

Think about a scavenger hunt again. Each clue card says:

```
   ┌──────────────────────────────────┐
   │  PRIZE: a chocolate bar          │  ← the data
   │                                  │
   │  NEXT CLUE IS AT: the library    │  ← the pointer
   └──────────────────────────────────┘
```

Does the card *contain* the next card? No. It contains **the location of** the next card. The card
stays card-sized. You could chain a million of them and every single card is still the same size.

If `next` were a whole `struct Node` instead of a pointer, *then* it would be infinite — and the
compiler would reject it, which is exactly what happens:

```c
struct Node {
    int data;
    struct Node next;    /* 💀 error: field has incomplete type */
};
```

> 🔑 **The one-sentence answer to "how is this not infinite?":**
> A node doesn't contain another node. It contains **an address**, and an address is just a number
> — always the same size, no matter what lives there.

That's the whole chapter's insight. The rest is practice.

---

## 🔑 New Words in This Chapter

| Word | Say it as | What it means |
|---|---|---|
| **node** | "node" | One box in the linked list. A struct holding data + a pointer to the next box. |
| **self-referential struct** | "self-referential" | A struct with a *pointer* to its own type inside it. Legal and normal. |
| **head** | "head" | A pointer to the **first** node. Your only handle on the whole list. |
| **NULL terminator** (of a list) | "the null at the end" | The last node's `next` is `NULL`, meaning "list ends here." |
| **empty list** | "empty list" | `head == NULL`. No nodes exist at all. |
| **incomplete type** | "incomplete type" | Compiler-speak for *"you used a type before I knew its size."* The error you get from `struct Node next;`. |
| **link** | "link" | The `next` pointer of a node; the arrow in the diagram. |
| **field** / **member** | "field" | `data` and `next` are the two fields of a node. (Same word as Chapter 2.) |

---

## 🔬 The node definition, character by character

```c
struct Node {
    int data;
    struct Node *next;
};
```

| Piece | Plain English | Why it's there |
|---|---|---|
| `struct` | "I'm defining a group of related values" | Chapter 2's keyword. |
| `Node` | "...and I'm calling this shape `Node`" | A name so we can say `struct Node` elsewhere. Could be `Student`, `Employee`, anything. |
| `{` | "here come the members" | |
| `int data;` | "member 1: an integer called `data`" | **The payload** — the thing you actually care about storing. Could be `float`, `char`, another struct. |
| `struct Node *next;` | "member 2: **a pointer to a struct Node**, called `next`" | **The link** — where the next box is. |
| `}` | "end of members" | |
| `;` | end of definition | ⚠️ Required. Forgetting it → confusing errors (Chapter 2, Mistake 1). |

### Reading `struct Node *next;` slowly

```
   struct Node   *   next  ;
   └────┬────┘   │   └─┬─┘
        │        │     │
        │        │     └── the member's name
        │        │
        │        └──────── "is a pointer to"   (Chapter 1!)
        │
        └───────────────── the type being pointed at
```

Read out loud: **"next is a pointer to a struct Node."** Not "struct node star next." Say the
sentence. It's the whole trick.

### 🗺️ What one node looks like in memory

```
            ONE NODE  (typically 16 bytes on a 64-bit machine)
        ┌──────────────────┬──────────────────────────────┐
        │      data        │            next              │
        │      (int)       │   (address of another node)   │
        │        10        │          0x2000               │
        └──────────────────┴──────────────────────────────┘
              4 bytes                   8 bytes
                                     (+ padding)
```

The `next` field is 8 bytes on a 64-bit machine **whether the list has 2 nodes or 2 million**,
because it's just an address. That's why the definition isn't infinite.

### The shorthand every textbook draws

```
     ┌──────┬──────┐
     │  10  │  ●───┼───►
     └──────┴──────┘
      data   next
```

The `●` with an arrow means *"this field holds an address, and it points over there."* Get used to
this drawing — you'll produce hundreds of them.

---

## 🔬 Program 1: one node, by hand (no malloc yet)

Let's build a single node without any scary functions, so nothing is hidden.

```c
#include <stdio.h>

struct Node {
    int data;
    struct Node *next;
};

int main(void)
{
    struct Node n1;          /* a real node, in memory */

    n1.data = 10;            /* fill the payload  */
    n1.next = NULL;          /* no next node yet  */

    printf("data = %d\n", n1.data);

    if (n1.next == NULL) {
        printf("This is the last node.\n");
    }

    return 0;
}
```

### Line by line

| Line | Code | Plain English | Why |
|---|---|---|---|
| 10 | `struct Node n1;` | "Make an actual node called `n1`." | Real memory. Both fields exist but hold garbage. |
| 12 | `n1.data = 10;` | "n1's data becomes 10." | `.` because `n1` is a struct, not a pointer (Chapter 2). |
| 13 | `n1.next = NULL;` | "n1's next points at nothing." | **Critical.** Without this, `next` holds garbage and any traversal crashes. |
| 16 | `if (n1.next == NULL)` | "If there's no next node..." | The standard end-of-list test. |

### 🗺️ Memory

```
   0x1000 ┌──────┬──────┐
       n1 │  10  │ NULL │──►  ✗
          └──────┴──────┘
```

A one-node list. `data` is 10, and `next` says *"road ends here."*

> ⚠️ **Note what happens if you skip line 13.** `n1.next` contains a random leftover number. Your
> `if` would be false, your traversal would follow that random number into memory you don't own,
> and you'd get a segfault. **Always set `next` when you create a node.** This is the #1 rule of
> linked lists.

---

## 🔬 Program 2: three nodes, linked by hand

This program builds the classic textbook picture using only what you already know.

```c
#include <stdio.h>

struct Node {
    int data;
    struct Node *next;
};

int main(void)
{
    struct Node n1, n2, n3;         /* three real nodes  */
    struct Node *head;              /* a pointer, no node */

    n1.data = 10;
    n2.data = 20;
    n3.data = 30;

    n1.next = &n2;                  /* n1 points to n2 */
    n2.next = &n3;                  /* n2 points to n3 */
    n3.next = NULL;                 /* n3 is the last  */

    head = &n1;                     /* head points to the first node */

    printf("%d\n", head->data);              /* 10 */
    printf("%d\n", head->next->data);        /* 20 */
    printf("%d\n", head->next->next->data);  /* 30 */

    return 0;
}
```

### Line by line

| Line | Code | Plain English | Why this line exists |
|---|---|---|---|
| 10 | `struct Node n1, n2, n3;` | "Make three real node folders." | Three actual chunks of memory. |
| 11 | `struct Node *head;` | "**head is a pointer to a struct Node.**" | ⚠️ This creates **no node** — only a note with nothing written on it yet. |
| 13–15 | `n1.data = 10;` etc. | "Fill each payload." | `.` because these are structs. |
| 17 | `n1.next = &n2;` | "n1's next holds **the address of** n2." | **This is the link being made.** `&` from Chapter 1. |
| 18 | `n2.next = &n3;` | Same, one step along. | |
| 19 | `n3.next = NULL;` | "n3 is the end." | Without this, traversal runs off the end. |
| 21 | `head = &n1;` | "head holds the address of the first node." | **This is what makes it a *list* rather than three loose nodes.** |
| 23 | `head->data` | "The data of the node head points to." | `->` because `head` is a pointer. |
| 24 | `head->next->data` | "The data of the node that (the node head points to) points to." | Read it left to right, one hop at a time. |

### 🗺️ Memory, built step by step

**After line 11** — three nodes with garbage, and an empty note:

```
   0x1000 ┌──────┬──────┐  0x1010 ┌──────┬──────┐  0x1020 ┌──────┬──────┐
       n1 │  ??  │  ??  │      n2 │  ??  │  ??  │      n3 │  ??  │  ??  │
          └──────┴──────┘         └──────┴──────┘         └──────┴──────┘

     head ┌──────────┐
          │   ????   │       ← a pointer with nothing useful in it
          └──────────┘
```

**After lines 13–15** — payloads filled, links still garbage:

```
   0x1000 ┌──────┬──────┐  0x1010 ┌──────┬──────┐  0x1020 ┌──────┬──────┐
       n1 │  10  │  ??  │      n2 │  20  │  ??  │      n3 │  30  │  ??  │
          └──────┴──────┘         └──────┴──────┘         └──────┴──────┘
```

**After lines 17–19** — the links exist. **Now it's a chain:**

```
   0x1000 ┌──────┬────────┐  0x1010 ┌──────┬────────┐  0x1020 ┌──────┬──────┐
       n1 │  10  │ 0x1010 │──┐   n2 │  20  │ 0x1020 │──┐   n3 │  30  │ NULL │──► ✗
          └──────┴────────┘  │      └──────┴────────┘  │      └──────┴──────┘
                             │  ▲                      │  ▲
                             └──┘                      └──┘
```

**After line 21** — `head` gives us a handle on the whole thing:

```
   head
    │
    ▼
 ┌──────┬──────┐   ┌──────┬──────┐   ┌──────┬──────┐
 │  10  │  ●───┼──►│  20  │  ●───┼──►│  30  │ NULL │
 └──────┴──────┘   └──────┴──────┘   └──────┴──────┘
      n1                 n2                n3
```

**That last diagram is a linked list.** You just built one with nothing but Chapter 1 and Chapter 2.

---

## 🔬 Chaining arrows: how to read `head->next->next->data`

This looks like a wall of symbols. It's actually a sentence read left to right, one hop per arrow.

```c
head->next->next->data
```

```
  head                head->next          head->next->next
   │                       │                      │
   ▼                       ▼                      ▼
┌──────┬──────┐      ┌──────┬──────┐      ┌──────┬──────┐
│  10  │  ●───┼─────►│  20  │  ●───┼─────►│  30  │ NULL │
└──────┴──────┘      └──────┴──────┘      └──────┴──────┘
       ▲                    ▲                    ▲
   head->data          head->next->data    head->next->next->data
      = 10                  = 20                  = 30
```

Read it as a chain of hops:

| Expression | Plain English | Value |
|---|---|---|
| `head` | the first node's address | `0x1000` |
| `head->data` | the first node's data | `10` |
| `head->next` | the second node's address | `0x1010` |
| `head->next->data` | the second node's data | `20` |
| `head->next->next` | the third node's address | `0x1020` |
| `head->next->next->data` | the third node's data | `30` |
| `head->next->next->next` | the third node's next | `NULL` |
| `head->next->next->next->data` | 💀 **CRASH** | dereferencing NULL |

> 🎯 **The pattern:** every `->next` moves you **one node to the right**. Every `->data` stops and
> **looks inside** the node you're currently at. Count the `->next`s to know which node you're at.

### ✅ Think Before Reading the Answer

Given the three-node list above, what does `head->next->next->next` evaluate to? And what happens if
you write `head->next->next->next->data`?

<details>
<summary><b>▶ Show answer</b></summary>

- `head->next->next->next` is **`NULL`**. Three hops right lands on `n3`'s `next` field, which is `NULL`.
- `head->next->next->next->data` is a **segmentation fault**. You're saying *"go to the node at
  address NULL and read its data."* There is no node there.

This is the crash Chapter 5's `while (temp != NULL)` loop exists to prevent. Every traversal loop
you'll ever read is built around never taking that one hop too far.
</details>

---

## 🔬 The empty list: `head == NULL`

```c
struct Node *head = NULL;
```

This one line is worth its own section, because beginners misread it constantly.

| What people think it does | What it actually does |
|---|---|
| "Creates an empty node" ❌ | Creates a **pointer** and sets it to *"points at nothing"* ✅ |
| "Makes a list with one node whose data is 0" ❌ | Makes a list with **zero nodes** ✅ |

### 🗺️ Diagram

```
   head ┌──────────┐
        │   NULL   │────► ✗
        └──────────┘

   Zero nodes exist. This is an EMPTY LIST.
```

Compare with a one-node list:

```
   head ┌──────────┐      ┌──────┬──────┐
        │  0x1000  │─────►│  10  │ NULL │
        └──────────┘      └──────┴──────┘
```

> 🔑 **`head == NULL` is *the* test for "is my list empty?"** Almost every function you'll read
> starts with some version of:
>
> ```c
> if (head == NULL) {
>     printf("List is empty\n");
>     return;
> }
> ```
>
> This isn't defensive paranoia — it's the difference between a program that prints "List is empty"
> and a program that segfaults.

---

## 🧩 Where nodes come from (a teaser for Chapter 4)

Program 2 worked, but it has a fatal limitation. Look at the declaration:

```c
struct Node n1, n2, n3;
```

You had to know *at compile time* that you wanted exactly three nodes. But the whole point of a
linked list is that it grows and shrinks while the program is running. You can't write
`struct Node n1, n2, ..., nWhateverTheUserTypes;`.

Also, these nodes are **local variables**. When `main` ends they vanish — and if you created them
inside a helper function, they'd vanish when *that* function returned, leaving `head` pointing at
dead memory.

```
   What we need:                      What we have:
   ┌─────────────────────────┐        ┌─────────────────────────┐
   │ create a node ON DEMAND │        │ nodes fixed at compile  │
   │ that survives the       │        │ time, destroyed when the│
   │ function that made it   │        │ function returns        │
   └─────────────────────────┘        └─────────────────────────┘
                    │
                    ▼
              malloc()  ← Chapter 4
```

That's what `malloc` is for, and it's the next chapter.

---

<a id="mistakes"></a>

## ⚠️ Common Beginner Mistakes

### Mistake 1 — Making `next` a struct instead of a pointer

```c
struct Node {
    int data;
    struct Node next;    /* 💀 error: field 'next' has incomplete type */
};
```

**Why it fails:** to know how big `struct Node` is, the compiler would need to know how big
`struct Node` is. Infinite regress. A pointer breaks the cycle because a pointer's size is known
before the struct is finished.

```c
struct Node *next;       /* ✅ */
```

### Mistake 2 — Thinking `struct Node *head;` creates a node

```c
struct Node *head;
head->data = 10;        /* 💀 head points at garbage. Crash. */
```

`head` is a *note*, and nobody wrote a room number on it yet. You need a real node first:

```c
struct Node *head = NULL;                              /* ✅ honest: no node yet */
/* ...or, after Chapter 4: */
struct Node *head = malloc(sizeof(struct Node));       /* ✅ now a node exists */
```

### Mistake 3 — Forgetting to set `next = NULL` on the last node

```c
n3.data = 30;
/* forgot n3.next = NULL; */
```

Your list now has no end. Traversal follows `n3.next`'s garbage value into unowned memory. Symptoms:
random numbers printed forever, then a segfault. **Every node you create must have its `next` set to
something — a real node or `NULL`.**

### Mistake 4 — Using `.` on `head`

```c
struct Node *head = &n1;
head.data = 10;          /* 💀 head is a pointer */
head->data = 10;         /* ✅ */
```

The compiler catches this. Remember Chapter 2's rule: **struct → dot, pointer → arrow.**

### Mistake 5 — Going one hop too far

```c
printf("%d\n", head->next->next->next->data);   /* 💀 if the list has 3 nodes */
```

The third node's `next` is `NULL`, so this dereferences NULL. Always ask: *"how many nodes do I
actually have, and how many hops am I taking?"* **N nodes means at most N−1 `->next` hops before you
hit NULL.**

### Mistake 6 — Losing `head`

```c
head = head->next;       /* ⚠️ the first node is now unreachable FOREVER */
```

This isn't always a bug — deleting the first node looks exactly like this on purpose. But if you
meant to *walk* the list, you just destroyed your only handle on the front of it. **That's why
traversal uses a separate `temp` pointer** ([Chapter 5](05-traversing-a-linked-list.md)).

---

## 🎓 Quiz Time

<details>
<summary><b>▶ Q1. Why is <code>struct Node *next;</code> legal but <code>struct Node next;</code> is not?</b></summary>

Because of **size**.

`struct Node next;` would require the compiler to know `sizeof(struct Node)` while it is still in
the middle of *defining* `struct Node`. That's circular and infinite.

`struct Node *next;` only needs the size of a **pointer** — always 8 bytes on a 64-bit machine,
regardless of what it points to. The compiler knows that before it knows anything about `Node`. No
circularity.
</details>

<details>
<summary><b>▶ Q2. How many nodes does <code>struct Node *head = NULL;</code> create?</b></summary>

**Zero.** It creates one *pointer variable*, and that pointer points at nothing.

This is an empty list. Reading `head->data` here is an instant segfault.
</details>

<details>
<summary><b>▶ Q3. Draw the memory picture for this code.</b>

```c
struct Node a, b;
a.data = 5;  b.data = 7;
a.next = &b; b.next = NULL;
struct Node *h = &a;
```
</summary>

```
    h
    │
    ▼
 ┌──────┬──────┐   ┌──────┬──────┐
 │  5   │  ●───┼──►│  7   │ NULL │──► ✗
 └──────┴──────┘   └──────┴──────┘
       a                 b
```

Checks:
- `h->data` → `5`
- `h->next->data` → `7`
- `h->next->next` → `NULL`
- `h->next->next->data` → 💀 crash
</details>

<details>
<summary><b>▶ Q4. In the list <code>10 → 20 → 30 → NULL</code>, what is <code>head->next->data</code>?</b></summary>

**`20`.**

One `->next` hop moves you to the second node; `->data` then reads its payload.

Quick rule: `head->data` is node 1. `head->next->data` is node 2. `head->next->next->data` is
node 3. **The number of `->next`s tells you how many nodes past the front you are.**
</details>

<details>
<summary><b>▶ Q5. What's the difference between these two lines?</b>

```c
struct Node n;
struct Node *p;
```
</summary>

| Line | Creates | Size | Can you use `n.data` / `p->data` right away? |
|---|---|---|---|
| `struct Node n;` | a **real node** | ~16 bytes | Yes — `n.data` is valid memory (holding garbage until you set it) |
| `struct Node *p;` | a **pointer only** | 8 bytes | **No** — `p` points at garbage; `p->data` is a crash |

Same struct type, completely different things. The `*` changes everything.
</details>

<details>
<summary><b>▶ Q6. Is this a valid linked list? What's wrong?</b>

```c
struct Node a, b;
a.data = 1; b.data = 2;
a.next = &b;
b.next = &a;
struct Node *h = &a;
```
</summary>

It's **valid C** — it compiles and runs. But it's a **circular list**, and if you traverse it with a
normal `while (temp != NULL)` loop it will **never stop**:

```
        ┌───────────────────────────┐
        ▼                           │
 ┌──────┬──────┐   ┌──────┬─────────┴┐
 │  1   │  ●───┼──►│  2   │    ●     │
 └──────┴──────┘   └──────┴──────────┘
```

There's no `NULL` anywhere, so the exit condition never becomes true. Sometimes this is created on
purpose (circular linked lists are a real data structure); usually it's an accidental bug. Detecting
it is a classic interview question — [Floyd's cycle detection in Chapter 8](08-common-interview-programs.md#-program-4-detect-a-cycle-floyds-tortoise-and-hare).
</details>

---

## 🏆 Challenge Problems

### Challenge 1 — Build a 4-node list by hand (⭐ easy)

Without using `malloc`, build the list `1 → 2 → 3 → 4 → NULL` and print all four values using only
`head` and arrows.

<details>
<summary><b>▶ Show answer</b></summary>

```c
#include <stdio.h>

struct Node {
    int data;
    struct Node *next;
};

int main(void)
{
    struct Node n1, n2, n3, n4;
    struct Node *head;

    n1.data = 1;  n2.data = 2;  n3.data = 3;  n4.data = 4;

    n1.next = &n2;
    n2.next = &n3;
    n3.next = &n4;
    n4.next = NULL;      /* the end — don't forget this */

    head = &n1;

    printf("%d\n", head->data);
    printf("%d\n", head->next->data);
    printf("%d\n", head->next->next->data);
    printf("%d\n", head->next->next->next->data);

    return 0;
}
```

Notice how ugly the last `printf` is. Four nodes is already annoying; forty would be impossible.
**That's the motivation for the loop in [Chapter 5](05-traversing-a-linked-list.md).**
</details>

### Challenge 2 — Read the expression (⭐⭐ medium)

For the list `5 → 10 → 15 → 20 → NULL`, fill in the table without running anything.

| Expression | Value |
|---|---|
| `head->data` | ? |
| `head->next->next->data` | ? |
| `head->next->next->next->data` | ? |
| `head->next->next->next->next` | ? |
| `head->next->next->next->next->data` | ? |

<details>
<summary><b>▶ Show answer</b></summary>

| Expression | Value | Reasoning |
|---|---|---|
| `head->data` | `5` | node 1 |
| `head->next->next->data` | `15` | 2 hops → node 3 |
| `head->next->next->next->data` | `20` | 3 hops → node 4 |
| `head->next->next->next->next` | `NULL` | 4 hops → past the end |
| `head->next->next->next->next->data` | 💀 **segfault** | dereferencing NULL |

```
 head    hop1     hop2     hop3     hop4
   │       │        │        │        │
   ▼       ▼        ▼        ▼        ▼
  [5]───► [10]───► [15]───► [20]───► NULL
```
</details>

### Challenge 3 — Spot the three bugs (⭐⭐⭐ hard)

This code compiles (with warnings) and then crashes. Find all three problems.

```c
#include <stdio.h>

struct Node {
    int data;
    struct Node *next;
}

int main(void)
{
    struct Node *head;
    head.data = 10;
    printf("%d\n", head->data);
    return 0;
}
```

<details>
<summary><b>▶ Show answer</b></summary>

**Bug 1 — missing semicolon after the struct definition (line 6).**

```c
};        /* ✅ */
```

Without it you get a bewildering error about `main`. (Chapter 2, Mistake 1.)

**Bug 2 — `head` is an uninitialized pointer (line 10).**

`struct Node *head;` creates a note with garbage on it. It points at no node. Fix by pointing it at
something real:

```c
struct Node n;                  /* a real node */
struct Node *head = &n;         /* ✅ now head points somewhere valid */
```

**Bug 3 — `head.data` uses the dot on a pointer (line 11).**

```c
head->data = 10;      /* ✅ head is a pointer, so use the arrow */
```

**The corrected program:**

```c
#include <stdio.h>

struct Node {
    int data;
    struct Node *next;
};                              /* fix 1 */

int main(void)
{
    struct Node n;
    struct Node *head = &n;     /* fix 2 */

    head->data = 10;            /* fix 3 */
    head->next = NULL;          /* bonus: always set next! */

    printf("%d\n", head->data);
    return 0;
}
```

If you found all three, you can genuinely read node code now. 🎉
</details>

---

## 📌 Chapter 3 Summary

| Concept | One-line version |
|---|---|
| node | a struct holding `data` (payload) + `next` (link) |
| self-referential | a struct can hold a **pointer** to its own type — that's not infinite |
| why not `struct Node next;` | the compiler couldn't compute its size — infinite regress |
| `head` | a pointer to the first node; **your only handle on the list** |
| `head == NULL` | the list is **empty** — zero nodes |
| last node | its `next` is `NULL` |
| `->next` | move one node right |
| `->data` | look inside the current node |
| N nodes | at most N−1 `->next` hops before NULL |
| golden rule | **every new node's `next` must be set — to a node or to NULL** |

### ✅ Before moving on, you should be able to:

- [ ] Explain in one sentence why a self-referential struct isn't infinite
- [ ] Say what `struct Node *head = NULL;` creates (and what it doesn't)
- [ ] Read `head->next->next->data` out loud in English
- [ ] Draw a 3-node list from code, from memory
- [ ] Predict exactly which expression will segfault, and why

---

**Next up:** nodes that appear on demand and survive the function that made them. Time for `malloc`.

[← Chapter 2: Structs](02-understanding-structs.md) · [Back to README](README.md) · [Next: Chapter 4 → How malloc Works](04-how-malloc-works.md)

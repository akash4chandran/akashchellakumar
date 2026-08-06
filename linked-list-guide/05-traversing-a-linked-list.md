# Chapter 5 — Traversing a Linked List

⏱️ **Time: ~35 minutes** · 🎯 **Goal: read any `while (temp != NULL)` loop instantly**

[← Chapter 4: malloc](04-how-malloc-works.md) · [Back to README](README.md) · [Next: Chapter 6 → Inserting](06-inserting-a-node.md)

---

> **Reward time.** You did the hard work in Chapters 1–4. Traversal is the easiest of the three core
> operations, and it's the pattern that every other operation is built on. Learn these six lines
> properly and Chapters 6, 7, and 8 become variations rather than new material.

---

## 🧠 The Intuition

You're on a treasure hunt. You have the first clue in your hand. What do you do?

```
   1. Look at the clue you're holding.        →  print the data
   2. Read where the next clue is.            →  temp = temp->next
   3. Walk there.                             →  (that's the same step)
   4. Is there a next clue?                   →  temp != NULL
      Yes → go back to step 1
      No  → you're done
```

That's traversal. Look, move, repeat, stop at the end. In C:

```c
struct Node *temp = head;        /* 1. stand at the first clue */

while (temp != NULL) {           /* 4. while there IS a clue here */
    printf("%d ", temp->data);   /* 1. look at it */
    temp = temp->next;           /* 2-3. walk to the next one */
}
```

**Four lines.** That's the entire loop, and you'll see it — or a slight variation of it — in every
linked list program for the rest of your life.

### The critical rule: never walk with `head`

```
   ❌ WRONG                              ✅ RIGHT
   ─────────                             ────────
   while (head != NULL) {                struct Node *temp = head;
       printf(head->data);               while (temp != NULL) {
       head = head->next;                    printf(temp->data);
   }                                         temp = temp->next;
                                         }
   After the loop, head is NULL.         head still points at node 1.
   YOUR ENTIRE LIST IS LOST.             Nothing was harmed.
```

`head` is the *only* handle you have on the list. If you use it as your walking foot, when you reach
the end you've walked off the edge and there's no way back.

> 🔑 **Say it like this:** *`head` is a bookmark. `temp` is your finger. You move your finger down
> the page; you don't move the bookmark.*

---

## 🔑 New Words in This Chapter

| Word | Say it as | What it means |
|---|---|---|
| **traverse** / **traversal** | "traverse" | Visiting every node once, in order, from front to back. |
| `while (cond) { ... }` | "while" | Repeat the block as long as `cond` is true. |
| `temp` / `curr` / `ptr` | "temp" | Conventional names for the *walking* pointer. All mean the same thing. |
| `!=` | "not equal to" | `temp != NULL` → *"temp is not null."* |
| `==` | "equal to" | ⚠️ Two equals signs. One `=` is assignment, and using it here is a classic bug. |
| `for (a; b; c)` | "for" | Same as `while`, with init/condition/step gathered on one line. |
| **O(n)** | "big oh of n" | "Time grows in proportion to list length." Traversal reads every node once. |
| **iteration** | "iteration" | One trip through the loop body. |
| **recursion** | "recursion" | A function calling itself. An alternative way to traverse. |
| `void` | "void" | A function that returns nothing. |

---

## 🔬 Program 1: `printList` — the canonical traversal

```c
#include <stdio.h>
#include <stdlib.h>

struct Node {
    int data;
    struct Node *next;
};

void printList(struct Node *head)
{
    struct Node *temp = head;       /* 1. start at the front */

    while (temp != NULL) {          /* 2. while there's a node here */
        printf("%d -> ", temp->data);   /* 3. look at it */
        temp = temp->next;              /* 4. move right */
    }

    printf("NULL\n");               /* 5. mark the end */
}
```

### Line by line — every single line, and why it exists

| Line | Code | Plain English | Why this line exists |
|---|---|---|---|
| 9 | `void printList(struct Node *head)` | "A function that takes a pointer to the first node and returns nothing." | We only need to *read*, so a plain pointer (not `**`) is enough. |
| 11 | `struct Node *temp = head;` | "Make a walking pointer, starting at the front." | ⚠️ **The most important line.** Protects `head` from being destroyed. |
| 13 | `while (temp != NULL)` | "As long as `temp` points at a real node..." | **The guard.** Stops us from dereferencing `NULL` (Chapter 1's crash). |
| 14 | `printf("%d -> ", temp->data);` | "Print the data of the node temp is standing on." | `->` because `temp` is a pointer (Chapter 2). |
| 15 | `temp = temp->next;` | "temp now points to whatever this node's `next` points to." | **The step.** Without this, infinite loop. |
| 18 | `printf("NULL\n");` | "Print NULL to show the list ended." | Cosmetic, but it makes output match the diagrams. |

### 🗺️ Memory, iteration by iteration

List: `10 → 20 → 30 → NULL`

```
   ── BEFORE THE LOOP ────────────────────────────────────────────
   head ──┐
          ▼
       ┌──────┬───┐   ┌──────┬───┐   ┌──────┬──────┐
       │  10  │ ●─┼──►│  20  │ ●─┼──►│  30  │ NULL │
       └──────┴───┘   └──────┴───┘   └──────┴──────┘
          ▲
   temp ──┘                        temp == head. Both at node 1.


   ── ITERATION 1 ────────────────────────────────────────────────
   temp != NULL? YES → print 10
   temp = temp->next

   head ──┐
          ▼
       ┌──────┬───┐   ┌──────┬───┐   ┌──────┬──────┐
       │  10  │ ●─┼──►│  20  │ ●─┼──►│  30  │ NULL │
       └──────┴───┘   └──────┴───┘   └──────┴──────┘
                         ▲
   temp ─────────────────┘          output so far:  10 ->


   ── ITERATION 2 ────────────────────────────────────────────────
   temp != NULL? YES → print 20
   temp = temp->next

   head ──┐
          ▼
       ┌──────┬───┐   ┌──────┬───┐   ┌──────┬──────┐
       │  10  │ ●─┼──►│  20  │ ●─┼──►│  30  │ NULL │
       └──────┴───┘   └──────┴───┘   └──────┴──────┘
                                        ▲
   temp ────────────────────────────────┘   output:  10 -> 20 ->


   ── ITERATION 3 ────────────────────────────────────────────────
   temp != NULL? YES → print 30
   temp = temp->next     (node 3's next is NULL)

   head ──┐
          ▼
       ┌──────┬───┐   ┌──────┬───┐   ┌──────┬──────┐
       │  10  │ ●─┼──►│  20  │ ●─┼──►│  30  │ NULL │
       └──────┴───┘   └──────┴───┘   └──────┴──────┘

   temp ──► NULL ✗                   output:  10 -> 20 -> 30 ->


   ── LOOP EXIT ──────────────────────────────────────────────────
   temp != NULL? NO → exit loop, print "NULL"

   FINAL OUTPUT:  10 -> 20 -> 30 -> NULL
   AND head still points at node 1. ✅ Nothing was damaged.
```

> 🎯 **Notice the shape of the loop.** The condition is checked *before* every look. That's why an
> empty list (`head == NULL`) prints just `NULL` and doesn't crash — the body never runs even once.
> The correctness of the empty case is **free**, and that's not an accident; it's why this loop shape
> is the standard.

---

## 🔬 Program 2: complete runnable program

Let's see the whole thing so you can compile and play.

```c
#include <stdio.h>
#include <stdlib.h>

struct Node {
    int data;
    struct Node *next;
};

struct Node *createNode(int value)
{
    struct Node *newNode = malloc(sizeof(struct Node));
    if (newNode == NULL) { printf("out of memory\n"); exit(1); }
    newNode->data = value;
    newNode->next = NULL;
    return newNode;
}

void printList(struct Node *head)
{
    struct Node *temp = head;
    while (temp != NULL) {
        printf("%d -> ", temp->data);
        temp = temp->next;
    }
    printf("NULL\n");
}

int countNodes(struct Node *head)
{
    int count = 0;                  /* start the tally at zero */
    struct Node *temp = head;

    while (temp != NULL) {
        count++;                    /* one more node seen */
        temp = temp->next;
    }
    return count;
}

int sumList(struct Node *head)
{
    int sum = 0;
    struct Node *temp = head;

    while (temp != NULL) {
        sum += temp->data;          /* sum = sum + temp->data */
        temp = temp->next;
    }
    return sum;
}

int search(struct Node *head, int key)
{
    struct Node *temp = head;
    int position = 1;               /* 1-based, like a human counts */

    while (temp != NULL) {
        if (temp->data == key) {
            return position;        /* found it — leave immediately */
        }
        temp = temp->next;
        position++;
    }
    return -1;                      /* -1 means "not found" */
}

void freeList(struct Node *head)
{
    struct Node *temp = head;
    while (temp != NULL) {
        struct Node *nextNode = temp->next;   /* save FIRST */
        free(temp);                           /* then destroy */
        temp = nextNode;                      /* then move */
    }
}

int main(void)
{
    struct Node *head = createNode(10);
    head->next        = createNode(20);
    head->next->next  = createNode(30);

    printList(head);                              /* 10 -> 20 -> 30 -> NULL */
    printf("Count : %d\n", countNodes(head));     /* 3  */
    printf("Sum   : %d\n", sumList(head));        /* 60 */
    printf("Find 20 at position: %d\n", search(head, 20));   /*  2 */
    printf("Find 99 at position: %d\n", search(head, 99));   /* -1 */

    freeList(head);
    head = NULL;                                  /* good hygiene */

    return 0;
}
```

**Compile and run:**

```bash
gcc -g -Wall -Wextra -fsanitize=address traverse.c -o traverse
./traverse
```

Expected output:

```
10 -> 20 -> 30 -> NULL
Count : 3
Sum   : 60
Find 20 at position: 2
Find 99 at position: -1
```

### 🔍 Notice the pattern

Look at `printList`, `countNodes`, `sumList`, and `search` side by side. They are **the same
function** with one line changed:

```c
struct Node *temp = head;      /* ← identical    */
while (temp != NULL) {         /* ← identical    */
    /* ★★★  DO SOMETHING WITH temp->data  ★★★ */
    temp = temp->next;         /* ← identical    */
}
```

| Function | What goes in the ★ slot |
|---|---|
| `printList` | `printf("%d -> ", temp->data);` |
| `countNodes` | `count++;` |
| `sumList` | `sum += temp->data;` |
| `search` | `if (temp->data == key) return position;` |
| find max | `if (temp->data > max) max = temp->data;` |
| count evens | `if (temp->data % 2 == 0) count++;` |

> 🎯 **This is the single biggest realization in the whole guide.** Traversal is a **template**. When
> an exam asks "count nodes with even data" or "find the largest value," you're not inventing an
> algorithm — you're filling in one slot in a loop you already know. Memorize the skeleton, not the
> variations.

---

## 🔬 Program 3: the `for` loop version

Some textbooks write traversal as a `for` loop. It's identical — just rearranged.

```c
void printList(struct Node *head)
{
    struct Node *temp;

    for (temp = head; temp != NULL; temp = temp->next) {
        printf("%d -> ", temp->data);
    }
    printf("NULL\n");
}
```

### How `for` maps onto `while`

```
   for (  temp = head  ;  temp != NULL  ;  temp = temp->next  ) { body }
          └─────┬────┘     └──────┬───┘     └────────┬──────┘
                │                 │                  │
             INITIALIZE        CONDITION            STEP
             (runs once)     (before each          (after each
                              iteration)            iteration)

   Exactly equivalent to:

   temp = head;                 ← initialize
   while (temp != NULL) {       ← condition
       body
       temp = temp->next;       ← step
   }
```

**Which should you use?** Whichever your course uses. The `for` version keeps all three loop parts on
one line (harder to forget the step); the `while` version is easier to read when the body is long.
**Neither is more correct.** Recognize both.

---

## 🔬 Program 4: traversal by recursion (for recognition)

Exams love this because it's four lines and looks clever.

```c
void printListRecursive(struct Node *head)
{
    if (head == NULL) {           /* BASE CASE: nothing left to print */
        printf("NULL\n");
        return;
    }

    printf("%d -> ", head->data);      /* handle THIS node   */
    printListRecursive(head->next);    /* let the function handle the rest */
}
```

### Line by line

| Line | Code | Plain English | Why |
|---|---|---|---|
| 3 | `if (head == NULL)` | "If there's no node here, we're done." | **The base case.** Without it, infinite recursion → stack overflow crash. |
| 4–5 | `printf("NULL\n"); return;` | "Print the end marker and stop." | Ends this branch. |
| 8 | `printf("%d -> ", head->data);` | "Print my own node." | Do the work for one node. |
| 9 | `printListRecursive(head->next);` | "Now solve the same problem for the shorter list starting at my next." | **The recursive step.** Each call gets a list one node shorter. |

### 🗺️ How the calls stack up

For `10 → 20 → 30 → NULL`:

```
   printListRecursive(→10)   prints "10 -> "  then calls...
     printListRecursive(→20) prints "20 -> "  then calls...
       printListRecursive(→30) prints "30 -> " then calls...
         printListRecursive(NULL)  prints "NULL\n"  →  returns
       returns
     returns
   returns

   Output: 10 -> 20 -> 30 -> NULL
```

### ⚠️ Recursion is elegant but not free

| | Iterative (`while`) | Recursive |
|---|---|---|
| Extra memory | O(1) — just `temp` | **O(n)** — one stack frame per node |
| 10,000-node list | fine | **stack overflow crash** |
| Readability | very clear | clever, sometimes clearer |
| Exam frequency | high | high |

**Use iteration for real work.** Know recursion because you'll be asked about it — and because
reversing a list recursively ([Chapter 8](08-common-interview-programs.md)) is a genuinely common
interview question.

### ✅ Think Before Reading the Answer

What does this print for the list `10 → 20 → 30`? Look carefully — the two lines are swapped.

```c
void mystery(struct Node *head)
{
    if (head == NULL) return;
    mystery(head->next);              /* recurse FIRST */
    printf("%d ", head->data);        /* print AFTER */
}
```

<details>
<summary><b>▶ Show answer</b></summary>

It prints **`30 20 10`** — the list **backwards!**

Why: each call dives all the way to the end *before* printing anything. Only when the deepest call
returns does the printing begin, and it happens on the way back **up** the call stack — which is the
reverse order.

```
   mystery(→10)  ─┐ dive
     mystery(→20) ─┐ dive
       mystery(→30) ─┐ dive
         mystery(NULL) → return
       print 30  ◄─┘  unwinding
     print 20  ◄─┘
   print 10  ◄─┘

   Output: 30 20 10
```

This is a classic exam question: **"print a linked list in reverse without reversing it."** The
answer is *"move the `printf` after the recursive call."* Note it doesn't modify the list at all —
that's what makes it a nice trick.
</details>

---

<a id="mistakes"></a>

## ⚠️ Common Beginner Mistakes

### Mistake 1 — Walking with `head` instead of `temp`

```c
void printList(struct Node *head)
{
    while (head != NULL) {
        printf("%d ", head->data);
        head = head->next;          /* ⚠️ */
    }
}
```

**Here's the subtle part:** this specific function actually *works*, because `head` is a **parameter**
— a copy of the caller's pointer. The caller's `head` is untouched.

But do it inside `main`, or in any function that keeps using `head` afterwards, and you've destroyed
your list:

```c
int main(void) {
    /* ... build list ... */
    while (head != NULL) { printf("%d ", head->data); head = head->next; }
    printList(head);      /* 💀 prints nothing — head is NULL now */
    freeList(head);       /* 💀 frees nothing — every node LEAKED */
}
```

**Always use a separate `temp`.** It costs one line, it's never wrong, and it makes the intent
obvious to whoever reads your code.

### Mistake 2 — Forgetting the step, causing an infinite loop

```c
while (temp != NULL) {
    printf("%d ", temp->data);
    /* forgot: temp = temp->next; */
}
```

`temp` never changes, the condition never becomes false, and you print the same number until you
press Ctrl-C. **Symptom → cause:** infinite identical output means a missing step.

### Mistake 3 — Wrong condition: `temp->next != NULL`

```c
while (temp->next != NULL) {        /* ⚠️ two separate problems */
    printf("%d ", temp->data);
    temp = temp->next;
}
```

| Problem | Effect |
|---|---|
| Stops one node early | Prints `10 20` for a 3-node list — **the last node is skipped** |
| Crashes on an empty list | `temp` is `NULL`, so `temp->next` dereferences NULL immediately |

```
   while (temp != NULL)          while (temp->next != NULL)
   visits: 10, 20, 30 ✅         visits: 10, 20   ← misses 30 ❌
```

> 📝 **But sometimes `temp->next != NULL` is exactly right!** When you deliberately want to *stop at
> the last node* — e.g. to append to the end, or to delete the last node — that's the correct
> condition. It's not a "bad" condition; it answers a different question:
>
> | Condition | Means | Use it when |
> |---|---|---|
> | `temp != NULL` | "am I standing on a node?" | visiting every node |
> | `temp->next != NULL` | "is there a node after me?" | stopping at the last node |
>
> Knowing which question a loop is asking is most of reading linked list code.

### Mistake 4 — Using `=` instead of `==`

```c
while (temp = NULL) { ... }        /* ⚠️ assignment! */
```

This **assigns** `NULL` to `temp`, evaluates to `NULL` (false), and the loop body never runs. Worse,
you just destroyed `temp`. `-Wall` warns about this — **read your warnings.**

```c
while (temp != NULL) { ... }       /* ✅ */
```

### Mistake 5 — Not handling the empty list

Actually — **good news.** The standard loop handles it for free:

```c
struct Node *head = NULL;
printList(head);       /* ✅ prints just "NULL". No crash. */
```

`temp` starts as `NULL`, the condition is false immediately, the body never runs. But your *own*
functions may need explicit handling:

```c
int findMax(struct Node *head)
{
    if (head == NULL) {
        printf("List is empty\n");
        return -1;               /* what else can you return? */
    }
    int max = head->data;        /* safe now: we know a node exists */
    /* ... */
}
```

**Rule: any function that must look at `head->data` before the loop needs an empty-list check first.**

### Mistake 6 — Dereferencing after the loop

```c
while (temp != NULL) {
    temp = temp->next;
}
printf("%d\n", temp->data);      /* 💀 temp is NULL here, by definition */
```

The loop's *exit condition* is that `temp` is `NULL`. So after any `while (temp != NULL)` loop,
`temp` is **guaranteed** to be NULL. Never dereference it there.

---

## 🎓 Quiz Time

<details>
<summary><b>▶ Q1. Why do we copy <code>head</code> into <code>temp</code>?</b></summary>

Because `head` is your **only handle** on the list. Using it as the walking pointer moves it to
`NULL` by the end of the loop, and then:

- you can't print the list again
- you can't insert or delete
- you can't `free` anything → every node leaks
- the list is **permanently unreachable**

`temp` is disposable; `head` is not. One extra line buys total safety.
</details>

<details>
<summary><b>▶ Q2. What does <code>printList(NULL)</code> print?</b></summary>

Just **`NULL`** followed by a newline. No crash.

`temp = head` makes `temp` NULL, so `while (temp != NULL)` is false on the very first check and the
body never executes. Then line 18 prints `"NULL\n"`.

This is a real strength of the standard loop shape: **the empty case is handled for free**, with no
special-case code.
</details>

<details>
<summary><b>▶ Q3. Predict the output for <code>1 → 2 → 3 → 4 → NULL</code>.</b>

```c
struct Node *temp = head;
while (temp != NULL) {
    printf("%d ", temp->data);
    temp = temp->next->next;
}
```
</summary>

For **this** list it prints **`1 3`** and exits cleanly. But the code is a landmine.

Trace it:

| Iteration | temp at | prints | `temp = temp->next->next` |
|---|---|---|---|
| 1 | node 1 | `1` | node 1 → node 2 → node 3 ✅ |
| 2 | node 3 | `3` | node 3 → node 4 → `NULL` ✅ |
| 3 | NULL | — | condition false, loop exits |

So with **4** nodes we got lucky — the double-step landed exactly on NULL.

Now give it **5** nodes (`1 2 3 4 5`). Iteration 3 stands on node 5, where `temp->next` is `NULL`,
so `temp->next->next` dereferences NULL → **segfault.**

**Even-length list → works. Odd-length list → crashes.** That is the worst kind of bug: it passes
your test and fails the grader's.

**The lesson:** double-stepping is only safe if you check *both* hops:

```c
while (temp != NULL && temp->next != NULL) {
    printf("%d ", temp->data);
    temp = temp->next->next;
}
```

That guard — checking `temp` *and* `temp->next` — is exactly what makes Floyd's cycle detection and
find-the-middle work in [Chapter 8](08-common-interview-programs.md). This is one of the most
important idioms in linked list code.
</details>

<details>
<summary><b>▶ Q4. What's wrong with this count function?</b>

```c
int countNodes(struct Node *head)
{
    int count = 0;
    struct Node *temp = head;
    while (temp->next != NULL) {
        count++;
        temp = temp->next;
    }
    return count;
}
```
</summary>

**Two bugs:**

1. **Off by one.** It counts *links*, not nodes. For `10 → 20 → 30` it returns **2**, not 3, because
   it stops when standing on the last node without counting it.
2. **Crashes on an empty list.** If `head == NULL`, then `temp->next` dereferences NULL.

Fix: change the condition.

```c
while (temp != NULL) {       /* ✅ counts 3, and returns 0 for an empty list */
    count++;
    temp = temp->next;
}
```
</details>

<details>
<summary><b>▶ Q5. Fill in the ★ slot: find the largest value in the list.</b></summary>

```c
int findMax(struct Node *head)
{
    if (head == NULL) {
        printf("List is empty\n");
        return -1;                 /* or use a flag / return status */
    }

    int max = head->data;          /* assume the first is the biggest */
    struct Node *temp = head->next;    /* we already looked at node 1 */

    while (temp != NULL) {
        if (temp->data > max) {    /* ★ the only custom line */
            max = temp->data;
        }
        temp = temp->next;
    }
    return max;
}
```

Two details worth noticing:
- The empty-list check is **required**, because line 8 reads `head->data`.
- Starting `temp` at `head->next` avoids pointlessly comparing node 1 against itself. Starting at
  `head` would also be correct, just one redundant comparison.
</details>

<details>
<summary><b>▶ Q6. Rewrite this <code>while</code> as a <code>for</code>.</b>

```c
struct Node *temp = head;
while (temp != NULL) {
    printf("%d ", temp->data);
    temp = temp->next;
}
```
</summary>

```c
for (struct Node *temp = head; temp != NULL; temp = temp->next) {
    printf("%d ", temp->data);
}
```

The three parts map directly: **init** `temp = head`, **condition** `temp != NULL`, **step**
`temp = temp->next`.

(Declaring the variable inside the `for` requires C99 or later — standard on any modern compiler. If
your course insists on old C, declare `temp` above the loop.)
</details>

<details>
<summary><b>▶ Q7. Why is traversal O(n) and not O(1)?</b></summary>

Because to reach node *k*, you have **no choice** but to walk through nodes 1 through *k−1* — each
node only knows where the *next* one is. There's no formula that jumps you straight there.

Contrast with an array: `arr[500]` is a single multiply-and-add, because array elements sit at
predictable addresses. Linked list nodes are scattered wherever `malloc` put them.

```
   ARRAY:        arr[500]  →  base + 500*4  →  ONE step.        O(1)
   LINKED LIST:  node 500  →  hop, hop, hop... × 499.           O(n)
```

**This is the fundamental trade-off:** linked lists give you cheap insertion/deletion in the middle
and pay for it with expensive random access. Arrays do the reverse. Neither is "better" — they're
different tools.
</details>

---

## 🏆 Challenge Problems

### Challenge 1 — Count even values (⭐ easy)

Write `int countEven(struct Node *head)` that returns how many nodes hold an even number.

<details>
<summary><b>▶ Show answer</b></summary>

```c
int countEven(struct Node *head)
{
    int count = 0;
    struct Node *temp = head;

    while (temp != NULL) {
        if (temp->data % 2 == 0) {     /* ★ remainder 0 → even */
            count++;
        }
        temp = temp->next;
    }
    return count;
}
```

`%` is the **modulo** operator — the remainder after division. `x % 2 == 0` is the standard "is x
even?" test.

No empty-list check needed: an empty list correctly returns 0. That's the loop shape working for you
again.
</details>

### Challenge 2 — Print every second node (⭐⭐ medium)

For `10 → 20 → 30 → 40 → 50`, print `10 30 50`. Make it safe for *any* list length, including 0 and 1.

<details>
<summary><b>▶ Show answer</b></summary>

**Approach A — double-step with a full guard:**

```c
void printAlternate(struct Node *head)
{
    struct Node *temp = head;

    while (temp != NULL) {
        printf("%d ", temp->data);

        if (temp->next == NULL) {      /* only one hop available */
            break;
        }
        temp = temp->next->next;       /* now safe: two hops exist */
    }
    printf("\n");
}
```

**Approach B — a counter (arguably clearer):**

```c
void printAlternate(struct Node *head)
{
    struct Node *temp = head;
    int position = 0;

    while (temp != NULL) {
        if (position % 2 == 0) {       /* positions 0, 2, 4, ... */
            printf("%d ", temp->data);
        }
        temp = temp->next;
        position++;
    }
    printf("\n");
}
```

**Test both against the edge cases:**

| List | Expected |
|---|---|
| empty | (nothing) |
| `10` | `10` |
| `10 20` | `10` |
| `10 20 30` | `10 30` |
| `10 20 30 40` | `10 30` |

Approach B is harder to get wrong because it never takes two hops at once. When two solutions are
equally correct, **prefer the one with fewer chances to dereference NULL.**
</details>

### Challenge 3 — Find the second largest value (⭐⭐⭐ hard)

Return the second largest value in one single pass. Handle lists with fewer than 2 nodes sensibly.

<details>
<summary><b>▶ Show answer</b></summary>

```c
#include <limits.h>       /* for INT_MIN */

/* Returns 1 on success (result written to *out), 0 if the list is too short. */
int secondLargest(struct Node *head, int *out)
{
    if (head == NULL || head->next == NULL) {
        return 0;                          /* need at least 2 nodes */
    }

    int largest = INT_MIN;
    int second  = INT_MIN;
    struct Node *temp = head;

    while (temp != NULL) {
        if (temp->data > largest) {
            second  = largest;             /* old champion is now runner-up */
            largest = temp->data;          /* new champion */
        } else if (temp->data > second && temp->data != largest) {
            second  = temp->data;          /* new runner-up */
        }
        temp = temp->next;
    }

    if (second == INT_MIN) return 0;       /* all values were identical */

    *out = second;
    return 1;
}
```

**Usage:**

```c
int result;
if (secondLargest(head, &result)) {
    printf("Second largest: %d\n", result);
} else {
    printf("No second largest exists\n");
}
```

**Three things worth studying here:**

1. **The two-variable update dance.** When a new maximum arrives, the *old* maximum becomes the
   second largest. Getting this order right is the whole problem — if you write
   `largest = temp->data;` before `second = largest;`, you lose the old value.

2. **`temp->data != largest` handles duplicates.** For `5 → 5 → 3`, without that check you'd report
   `5` as the second largest. With it, you correctly get `3`.

3. **Returning success separately from the value.** `-1` is a bad "not found" marker when the list
   could legitimately contain `-1`. Writing the answer through an out-pointer (`int *out`) and
   returning a status is the standard C solution — and notice it's Chapter 1's "let a function change
   the caller's variable" trick, doing real work.

**Trace it on `10 → 20 → 5 → 20`:**

| node | largest | second | note |
|---|---|---|---|
| start | INT_MIN | INT_MIN | |
| 10 | 10 | INT_MIN | new champion |
| 20 | 20 | 10 | new champion, 10 demoted |
| 5 | 20 | 10 | 5 beats neither |
| 20 | 20 | 10 | equals largest → skipped by the duplicate check |

Result: **10** ✅
</details>

---

## 📌 Chapter 5 Summary

### The template — memorize this

```c
struct Node *temp = head;        /* 1. never walk with head    */
while (temp != NULL) {           /* 2. guard against NULL      */
    /* ★ do something with temp->data */
    temp = temp->next;           /* 3. always step, or hang    */
}
```

| Concept | One-line version |
|---|---|
| traversal | visit every node once, front to back — O(n) |
| `temp = head` | your walking finger; `head` is the bookmark |
| `while (temp != NULL)` | "am I standing on a real node?" |
| `while (temp->next != NULL)` | "is there a node after me?" — use to stop at the last node |
| `temp = temp->next` | the step. Forget it → infinite loop |
| after the loop | `temp` is **always** NULL — don't dereference it |
| empty list | handled for free by the standard loop |
| `for` version | same thing, three parts on one line |
| recursion | elegant, O(n) stack, crashes on huge lists |
| print in reverse | move the `printf` **after** the recursive call |
| double-stepping | needs `temp != NULL && temp->next != NULL` |

### ✅ Before moving on, you should be able to:

- [ ] Write the traversal template from memory, no reference
- [ ] Explain why `temp` exists instead of using `head`
- [ ] Say what happens when the loop condition is `temp->next != NULL` instead
- [ ] Name the two symptoms of a missing `temp = temp->next`
- [ ] Fill in the ★ slot for: count, sum, max, search, count-evens
- [ ] Explain why traversal is O(n) but `arr[500]` is O(1)

---

**Next up:** we start *changing* the list. Insertion is where pointer manipulation gets real — and
where the order of two lines decides whether your program works or destroys the entire list.

[← Chapter 4: malloc](04-how-malloc-works.md) · [Back to README](README.md) · [Next: Chapter 6 → Inserting](06-inserting-a-node.md)

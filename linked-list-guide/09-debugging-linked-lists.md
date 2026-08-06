# Chapter 9 — Debugging Linked Lists

⏱️ **Time: ~40 minutes** · 🎯 **Goal: turn "it crashed" into "I know which line and why"**

[← Chapter 8: Interview Programs](08-common-interview-programs.md) · [Back to README](README.md) · [Next: Chapter 10 → Cheat Sheet](10-cheat-sheet.md)

---

> **The mindset shift this chapter is trying to cause:**
> "Segmentation fault" is not a punishment. It's the computer telling you *"you followed a pointer to
> somewhere you don't own."* That's a **specific, findable** mistake — and there are only about six of
> them in all of linked-list programming.

---

## 🧠 The Intuition

When a linked list program misbehaves, there are only four symptoms. Each one points at a small set of
causes.

```
   ┌─────────────────────────────────────────────────────────────────────┐
   │  SYMPTOM                     →  ALMOST ALWAYS MEANS                 │
   ├─────────────────────────────────────────────────────────────────────┤
   │  💥 Segmentation fault       →  you dereferenced NULL or freed junk  │
   │  ♾️  Program never ends       →  missing step, or a cycle in the list │
   │  🎲 Prints garbage numbers    →  uninitialized field, or use-after-  │
   │                                  free                               │
   │  📉 Wrong count / off by one  →  wrong loop condition                │
   └─────────────────────────────────────────────────────────────────────┘
```

That's the whole diagnostic tree. Four symptoms, six causes. **You are not debugging an infinite space
of possibilities.**

---

## 🔑 New Words in This Chapter

| Word | Say it as | What it means |
|---|---|---|
| **segmentation fault** / **segfault** | "seg fault" | Your program touched memory it doesn't own. The OS killed it. |
| **core dumped** | "core dumped" | The OS saved a snapshot of the crash. Usually you can ignore this word. |
| **undefined behaviour** (UB) | "you bee" | The C standard says *anything* may happen — including working correctly by accident. |
| `gdb` | "gee dee bee" | The GNU debugger. Lets you pause a program and inspect variables. |
| `valgrind` | "val-grind" | A tool that reports memory leaks and invalid accesses. |
| **AddressSanitizer** / ASan | "address sanitizer" | A compiler flag (`-fsanitize=address`) that catches memory bugs *with line numbers*. |
| **breakpoint** | "breakpoint" | A line where the debugger pauses so you can look around. |
| **backtrace** | "backtrace" | The list of function calls that led to the current line. `bt` in gdb. |
| **printf debugging** | "printf debugging" | Adding print statements to see what's happening. Unglamorous and extremely effective. |

---

## 🧰 Part 1: Set yourself up to win

**Before you debug anything, compile like this:**

```bash
gcc -g -Wall -Wextra -fsanitize=address -fsanitize=undefined program.c -o program
./program
```

| Flag | What it buys you |
|---|---|
| `-g` | Debug info, so tools can name your lines and variables |
| `-Wall` | The standard warnings. **Most of your bugs are already in here.** |
| `-Wextra` | More warnings, including unused variables and sign mistakes |
| `-fsanitize=address` | **The single most valuable flag in this list.** Catches use-after-free, double-free, buffer overruns, and leaks — and reports the exact line |
| `-fsanitize=undefined` | Catches things like integer overflow and misaligned pointers |

### What that turns a mystery into

Without the flags:

```
Segmentation fault (core dumped)
```

Total information: zero.

With the flags:

```
==12345==ERROR: AddressSanitizer: heap-use-after-free on address 0x602000000010
READ of size 8 at 0x602000000010 thread T0
    #0 0x4008f2 in freeList /home/you/list.c:42
    #1 0x400a1b in main /home/you/list.c:67

0x602000000010 is located 0 bytes inside of 16-byte region
freed by thread T0 here:
    #0 0x7f2b in free
    #1 0x4008e5 in freeList /home/you/list.c:41
```

**Line 42 read memory that line 41 freed.** That's not a mystery — that's a bug report with an
address, a line number, and a diagnosis. It takes ten seconds to fix.

> 🚨 **If you take one thing from this chapter, take this:** add `-fsanitize=address` to every compile
> command for the rest of your degree. It will save you more time than any other single habit.

### Read your warnings — they *are* the bugs

```
warning: 'temp' is used uninitialized in this function
warning: passing argument 1 of 'insert' from incompatible pointer type
warning: function returns address of local variable
warning: suggest parentheses around assignment used as truth value
```

Each of those four warnings corresponds to a bug in this chapter. **A warning is a free bug report
that you asked the compiler to produce. Do not ignore it.**

---

## 💥 Part 2: Segmentation Fault

### What it actually means

You dereferenced a pointer that doesn't point at memory you own. There are exactly **four** ways this
happens in linked list code.

### Cause 1 — Dereferencing NULL

```c
struct Node *head = NULL;
printf("%d\n", head->data);          /* 💀 there's no node at address 0 */
```

```
   head ──► NULL ──► ✗          "go to address 0 and read an int"
                                 The OS says no. Program dies.
```

**Where it hides in real code:**

```c
while (temp != NULL) {
    temp = temp->next;
}
printf("%d\n", temp->data);          /* 💀 temp is NULL BY DEFINITION here */
```

**Fix:** check before you dereference.

```c
if (temp != NULL) {
    printf("%d\n", temp->data);
}
```

### Cause 2 — Going one hop too far

```c
/* list has 3 nodes */
head->next->next->next->data          /* 💀 the 3rd hop lands on NULL */
```

**Fix:** count your nodes and count your hops. **N nodes → at most N−1 safe `->next` hops.**

### Cause 3 — Uninitialized pointer

```c
struct Node *temp;                    /* holds garbage */
temp->data = 5;                       /* 💀 writing to a random address */
```

**Fix:** always initialize. `= NULL` if you have nothing better.

### Cause 4 — Use after free

```c
free(node);
printf("%d\n", node->data);           /* 💀 */
```

**Fix:** `node = NULL;` immediately after freeing, and never read a freed pointer.

### 🔍 How to find *which* line

**Method A — AddressSanitizer (fastest):**

```bash
gcc -g -fsanitize=address list.c -o list && ./list
```

It prints the exact file and line. Usually you're done in seconds.

**Method B — gdb:**

```bash
gcc -g list.c -o list
gdb ./list
```

```
(gdb) run
Program received signal SIGSEGV, Segmentation fault.
0x0000000000400596 in printList (head=0x0) at list.c:23
23          printf("%d ", temp->data);

(gdb) print temp
$1 = (struct Node *) 0x0          ← THERE IT IS. temp is NULL.

(gdb) backtrace
#0  printList (head=0x0) at list.c:23
#1  main () at list.c:45           ← called from line 45

(gdb) quit
```

**Three gdb commands cover 90% of what you need:**

| Command | What it does |
|---|---|
| `run` | start the program (it'll stop at the crash) |
| `print x` (or `p x`) | show a variable's value — `p temp`, `p temp->data`, `p *temp` |
| `backtrace` (or `bt`) | show which functions led here |

**Method C — printf bisection (works everywhere, no tools):**

```c
void printList(struct Node *head)
{
    printf("DEBUG: entering printList, head=%p\n", (void *)head);

    struct Node *temp = head;
    while (temp != NULL) {
        printf("DEBUG: temp=%p\n", (void *)temp);
        printf("%d ", temp->data);
        temp = temp->next;
    }
    printf("DEBUG: loop finished\n");
}
```

The last `DEBUG` line that prints tells you where you died. Crude, unbeatable, and available in every
exam lab where nothing else is installed.

> 💡 **Use `fflush(stdout)` after debug prints** (or print to `stderr` with `fprintf(stderr, ...)`).
> `printf` output is buffered, so when a program crashes, the last few lines may never appear —
> making it look like the crash happened *earlier* than it did. `stderr` is unbuffered, so it always
> shows up.

---

<a id="infinite-loop"></a>

## ♾️ Part 3: Infinite Loop

### Symptom

The program prints forever, or prints nothing and hangs. Press **Ctrl+C** to stop it.

### Cause 1 — Missing the step

```c
while (temp != NULL) {
    printf("%d ", temp->data);
    /* forgot temp = temp->next; */
}
```

**Diagnostic clue:** the output is the **same value repeated**.

```
10 10 10 10 10 10 10 10 10 ...
```

**Fix:** add the step.

### Cause 2 — A cycle in the list

```c
node3->next = node1;         /* accidentally created a loop */
```

**Diagnostic clue:** the output **repeats a pattern**.

```
10 20 30 10 20 30 10 20 30 ...
```

```
        ┌─────────────────────────────┐
        ▼                             │
       [10] ──► [20] ──► [30] ────────┘

   No NULL anywhere. while (temp != NULL) is true forever.
```

**How a cycle gets created accidentally:**

```c
/* Golden Rule violated in Chapter 6 */
prev->next = newNode;
newNode->next = prev->next;      /* 💀 newNode->next = newNode → self-loop */
```

**Fix:** find the wrong assignment. Then **add a cycle detector to your debug toolkit:**

```c
int hasCycle(struct Node *head)          /* Chapter 8, Program 4 */
{
    struct Node *slow = head, *fast = head;
    while (fast != NULL && fast->next != NULL) {
        slow = slow->next;
        fast = fast->next->next;
        if (slow == fast) return 1;
    }
    return 0;
}
```

Call it after every operation while debugging. It's O(n) and O(1) space — cheap enough to leave in
during development.

### Cause 3 — A safety-net print function

When you suspect a cycle, this version won't hang:

```c
void printListSafe(struct Node *head, int maxNodes)
{
    struct Node *temp = head;
    int count = 0;

    while (temp != NULL && count < maxNodes) {
        printf("%d -> ", temp->data);
        temp = temp->next;
        count++;
    }

    if (temp != NULL) {
        printf("... (stopped after %d nodes — CYCLE SUSPECTED)\n", maxNodes);
    } else {
        printf("NULL\n");
    }
}
```

Call it as `printListSafe(head, 50)`. **This is the single most useful debugging helper for linked
lists** — it turns an infinite hang into a clear diagnosis.

---

## 🎲 Part 4: Garbage Values

### Symptom

```
10 20 32767 -1094795586 4198400 ...
```

Real values, then nonsense. **Nonsense numbers mean you're reading memory that was never set, or that
was freed.**

### Cause 1 — `next` never initialized

```c
struct Node *n = malloc(sizeof(struct Node));
n->data = 10;
/* forgot n->next = NULL; */
```

`malloc` doesn't clear memory. `n->next` holds whatever bytes were lying there, so traversal jumps to
a random address, prints whatever it finds, and eventually segfaults.

```
   after malloc:   [ 10 | 0x4a3f9c21 ]      ← this is not a node address.
                          ▲                    It's leftover garbage.
                          └── traversal will "follow" it. 💀
```

**Fix:** set both fields, always.

```c
n->data = 10;
n->next = NULL;      /* ✅ */
```

### Cause 2 — `data` never initialized

```c
struct Node *n = malloc(sizeof(struct Node));
n->next = NULL;
/* forgot n->data = value; */
printList(head);     /* prints a random number */
```

### Cause 3 — Use after free

```c
free(node);
printf("%d\n", node->data);      /* sometimes prints the old value,
                                    sometimes garbage. UB. */
```

**The insidious part:** freed memory often keeps its old contents for a while, so this "works" during
testing and fails later. `-fsanitize=address` catches it every time.

### 🔍 A useful diagnostic technique: poison your nodes

While debugging, deliberately mark nodes before freeing:

```c
node->data = -99999;         /* an obviously bogus sentinel */
node->next = NULL;
free(node);
```

Now if `-99999` ever appears in your output, you know instantly you're reading a freed node. It turns
an invisible bug into a visible one.

---

## 📉 Part 5: Wrong Count / Off-By-One

### Symptom

Your count is one too high or one too low. Or the first/last node is missing from the output.

### Cause: the wrong loop condition

| Condition | Visits | Common bug |
|---|---|---|
| `while (temp != NULL)` | all N nodes | ✅ correct for counting |
| `while (temp->next != NULL)` | N−1 nodes | ❌ misses the last node, crashes on empty lists |

```
   list: [10] [20] [30]

   temp != NULL          →  visits 10, 20, 30   → count = 3  ✅
   temp->next != NULL    →  visits 10, 20       → count = 2  ❌
```

### Cause: 0-based vs 1-based confusion

```c
/* Is "position 1" the first node, or the second? */
for (i = 0; i < pos - 1; i++)      /* 1-based: pos 1 = first node */
for (i = 0; i < pos;     i++)      /* 0-based: pos 0 = first node */
```

**Fix:** pick a convention, **write it in a comment**, and draw the tiny table:

```
   /* Positions are 1-based: position 1 is the head. */

   pos:       1        2        3
            [10] ──► [20] ──► [30]

   To insert AT pos 3, I must hold the node at pos 2 = pos-1.
   Starting at pos 1, that's pos-2 = 1 step.
```

Twenty seconds of drawing prevents the most commonly lost marks in the entire subject.

---

## 🔦 Part 6: The `dumpList` function — build this once, use it forever

Add this to every linked list program you write. It has saved more student grades than any other
single function.

```c
#include <stdio.h>

/* Print everything about the list: values, addresses, and links.
   Stops after `limit` nodes so it can't hang on a cycle. */
void dumpList(const char *label, struct Node *head, int limit)
{
    struct Node *temp = head;
    int i = 0;

    printf("\n=== %s ===\n", label);
    printf("head = %p\n", (void *)head);

    if (head == NULL) {
        printf("  (list is EMPTY)\n");
        return;
    }

    while (temp != NULL && i < limit) {
        printf("  [%d] addr=%p  data=%-6d  next=%p\n",
               i, (void *)temp, temp->data, (void *)temp->next);
        temp = temp->next;
        i++;
    }

    if (temp != NULL) {
        printf("  !!! stopped after %d nodes — CYCLE SUSPECTED !!!\n", limit);
    } else {
        printf("  (ends properly at NULL)\n");
    }
    printf("\n");
}
```

### Sample output on a healthy list

```
=== after inserting 30 ===
head = 0x5566f2a0
  [0] addr=0x5566f2a0  data=10      next=0x5566f2d0
  [1] addr=0x5566f2d0  data=20      next=0x5566f300
  [2] addr=0x5566f300  data=30      next=(nil)
  (ends properly at NULL)
```

**Read it like a diagram.** Each node's `next` should equal the *next* line's `addr`. When it doesn't,
you've found your broken link — instantly and visually.

### Sample output on a cyclic list

```
=== after buggy insert ===
head = 0x5566f2a0
  [0] addr=0x5566f2a0  data=10      next=0x5566f2d0
  [1] addr=0x5566f2d0  data=20      next=0x5566f2d0     ← points at ITSELF
  [2] addr=0x5566f2d0  data=20      next=0x5566f2d0
  [3] addr=0x5566f2d0  data=20      next=0x5566f2d0
  ...
  !!! stopped after 20 nodes — CYCLE SUSPECTED !!!
```

The self-loop is immediately obvious: `next` equals `addr` on the same line. **You just diagnosed a
Golden Rule violation by reading a table.**

### How to use it

```c
dumpList("start", head, 20);
insertAtBeginning(&head, 5);
dumpList("after insert 5", head, 20);
deleteByValue(&head, 20);
dumpList("after delete 20", head, 20);
```

Now you can see *exactly* which operation broke the list, rather than guessing.

---

## 🧪 Part 7: The edge cases you must always test

**This table is the most practical thing in this chapter.** Almost every linked list bug that survives
casual testing lives in one of these rows.

| # | Test case | What it catches |
|---|---|---|
| 1 | **Empty list** (`head == NULL`) | missing NULL guards — the #1 untested case |
| 2 | **One node** | missing "the head is also the tail" logic |
| 3 | **Two nodes** | off-by-one in `prev`/`curr` walks |
| 4 | **Operating on the first node** | missing head special case in delete/insert |
| 5 | **Operating on the last node** | wrong loop condition |
| 6 | **Value not present** | missing "not found" branch |
| 7 | **Position 0 / negative** | missing input validation |
| 8 | **Position > length** | walking off the end |
| 9 | **Position == length + 1** | append boundary |
| 10 | **All values identical** | duplicate handling |
| 11 | **Odd vs even length** | slow/fast pointer parity bugs |
| 12 | **Delete everything, then use the list** | dangling `head` after `freeList` |

### A reusable test harness

```c
int main(void)
{
    struct Node *head = NULL;

    /* CASE 1: empty list — nothing here may crash */
    printf("--- empty list ---\n");
    printList(head);
    printf("count = %d\n", countNodes(head));
    deleteFirst(&head);
    deleteLast(&head);
    deleteByValue(&head, 10);

    /* CASE 2: one node */
    printf("--- one node ---\n");
    insertAtEnd(&head, 10);
    printList(head);
    deleteLast(&head);              /* head must become NULL */
    printList(head);

    /* CASE 3: two nodes */
    printf("--- two nodes ---\n");
    insertAtEnd(&head, 10);
    insertAtEnd(&head, 20);
    printList(head);
    deleteByValue(&head, 10);       /* delete the HEAD */
    printList(head);
    deleteByValue(&head, 20);       /* delete the only node */
    printList(head);

    /* CASE 4: normal list, all operations */
    printf("--- five nodes ---\n");
    int i;
    for (i = 1; i <= 5; i++) insertAtEnd(&head, i * 10);
    printList(head);
    deleteByValue(&head, 99);       /* not present */
    deleteByValue(&head, 10);       /* first */
    deleteByValue(&head, 50);       /* last */
    deleteByValue(&head, 30);       /* middle */
    printList(head);

    freeList(&head);
    printList(head);                /* must print NULL, not crash */

    return 0;
}
```

**Run it under `-fsanitize=address`.** If this passes with zero errors and zero leaks, your
implementation is in genuinely good shape.

---

## 🩺 Part 8: The diagnostic flowchart

```
   ┌─────────────────────────────────────────────────────────────────────┐
   │  MY PROGRAM IS BROKEN                                               │
   └──────────────────────────────┬──────────────────────────────────────┘
                                  │
          ┌───────────────────────┼───────────────────────┐
          │                       │                       │
     Does it CRASH?         Does it HANG?          Does it print
          │                       │                 WRONG values?
          ▼                       ▼                       ▼
   ┌──────────────┐        ┌──────────────┐        ┌──────────────┐
   │ Recompile    │        │ Ctrl+C.      │        │ Are they     │
   │ with         │        │ Look at the  │        │ GARBAGE      │
   │ -fsanitize=  │        │ output:      │        │ (huge/random)│
   │ address      │        │              │        │ or just      │
   │              │        │ same value?  │        │ WRONG?       │
   │ It names the │        │  → missing   │        │              │
   │ exact line.  │        │    step      │        │ garbage →    │
   │              │        │              │        │  uninit or   │
   │ Then ask:    │        │ repeating    │        │  use-after-  │
   │ which        │        │ pattern?     │        │  free        │
   │ pointer was  │        │  → CYCLE     │        │              │
   │ NULL or      │        │              │        │ wrong →      │
   │ freed?       │        │ Run          │        │  loop cond.  │
   │              │        │ hasCycle()   │        │  or off-by-1 │
   └──────┬───────┘        └──────┬───────┘        └──────┬───────┘
          │                       │                       │
          └───────────────────────┴───────────────────────┘
                                  │
                                  ▼
                   ┌──────────────────────────────┐
                   │  Add dumpList() before AND   │
                   │  after the suspect operation.│
                   │  Compare the tables.         │
                   │  The broken link is visible. │
                   └──────────────────────────────┘
```

---

## 🧰 Part 9: valgrind, for leaks

`-fsanitize=address` finds leaks too, but `valgrind` gives a nicer leak report and needs no
recompilation.

```bash
gcc -g list.c -o list
valgrind --leak-check=full ./list
```

### A clean report

```
==12345== HEAP SUMMARY:
==12345==     in use at exit: 0 bytes in 0 blocks
==12345==   total heap usage: 5 allocs, 5 frees, 80 bytes allocated
==12345==
==12345== All heap blocks were freed -- no leaks are possible
```

**`5 allocs, 5 frees`** — the numbers match. That's what you want to see.

### A leaky report

```
==12345== HEAP SUMMARY:
==12345==     in use at exit: 32 bytes in 2 blocks
==12345==   total heap usage: 5 allocs, 3 frees, 80 bytes allocated
==12345==
==12345== 32 bytes in 2 blocks are definitely lost in loss record 1 of 1
==12345==    at 0x4C2FB0F: malloc
==12345==    by 0x400637: createNode (list.c:15)      ← allocated here
==12345==    by 0x4006A8: main (list.c:34)            ← called from here
```

**Read it as:** *"two nodes created at line 15 (called from line 34) were never freed."*

### How to read any leak report

| The report says | It means |
|---|---|
| `definitely lost` | a real leak — nothing points to this memory |
| `indirectly lost` | leaked because its parent leaked (common with linked lists — leak the head, lose the chain) |
| `still reachable` | not freed, but a pointer still exists at exit. Sloppy, not fatal |
| `Invalid read of size 8` | use-after-free or out-of-bounds |
| `Invalid free()` | double free |

> 💡 **`indirectly lost` is the linked-list signature.** If you forget to free the head of a 10-node
> list, valgrind reports 1 directly-lost block and 9 indirectly-lost ones. Seeing that pattern tells
> you instantly: *"I forgot to free an entire list, not just one node."*

---

## ⚠️ The Complete Bug Catalogue

Everything that can go wrong, in one table. Bookmark this.

| # | Bug | Symptom | Fix |
|---|---|---|---|
| 1 | Dereference NULL | segfault | check `if (p != NULL)` before `p->` |
| 2 | Uninitialized pointer | segfault / garbage | initialize to `NULL` or a real node |
| 3 | `next` not set after `malloc` | garbage then segfault | `newNode->next = NULL;` |
| 4 | Missing `temp = temp->next` | same value forever | add the step |
| 5 | Cycle in the list | repeating pattern forever | fix the wrong assignment; run `hasCycle()` |
| 6 | `temp->next != NULL` used for traversal | last node missing; crash if empty | use `temp != NULL` |
| 7 | `temp != NULL` used for append | segfault on `temp->next = ...` | use `temp->next != NULL` |
| 8 | Free before unlink | use-after-free | unlink first, free second |
| 9 | Unlink without free | memory leak | `free` the removed node |
| 10 | Use after free | garbage / crash / UB | `p = NULL` after `free(p)` |
| 11 | Double free | heap corruption | `p = NULL` after `free(p)` |
| 12 | Forgot the head special case | segfault on `prev->next` | give position 1 / head its own branch |
| 13 | `&&` in the wrong order | segfault at end of list | NULL check **first** |
| 14 | `curr` moved before `prev` | deletes nothing, frees a linked node | `prev = curr;` then `curr = curr->next;` |
| 15 | Discarded return value | new node leaked, list unchanged | `head = insertAtBeginning(head, x);` |
| 16 | Missing `&` with `**head_ref` | compiler warning, then chaos | pass `&head` |
| 17 | `sizeof(struct Node *)` | corruption later | `sizeof(struct Node)` |
| 18 | Missing `*head_ref = NULL` in `freeList` | dangling head, double free | add it |
| 19 | `*p.field` instead of `(*p).field` | compile error | use `p->field` |
| 20 | `=` instead of `==` in a condition | loop never runs; variable clobbered | `==`. Heed `-Wall`. |

---

## 🎓 Quiz Time

<details>
<summary><b>▶ Q1. Your program prints <code>10 10 10 10 ...</code> forever. What's the bug?</b></summary>

**A missing `temp = temp->next;`**

The *same value repeating* is the signature. `temp` never advances, so the condition never becomes
false and the same node is printed forever.

Contrast with a **repeating pattern** (`10 20 30 10 20 30 ...`) — that's a **cycle** in the list, a
completely different bug. **The output pattern tells you which one you have.**
</details>

<details>
<summary><b>▶ Q2. Which flag would have caught this, and what would it have said?</b>

```c
free(node);
printf("%d\n", node->data);
```
</summary>

**`-fsanitize=address`**, and it reports:

```
ERROR: AddressSanitizer: heap-use-after-free on address 0x...
READ of size 4 at 0x... thread T0
    #0 in main /path/list.c:23           ← the read
freed by thread T0 here:
    #0 in free
    #1 in main /path/list.c:22           ← the free
```

It gives you **both** line numbers: where you read, and where you freed. Without the flag, this code
often prints the correct value and you never learn there's a bug — until it breaks somewhere else
entirely.
</details>

<details>
<summary><b>▶ Q3. Diagnose from the <code>dumpList</code> output.</b>

```
head = 0x1000
  [0] addr=0x1000  data=10   next=0x2000
  [1] addr=0x2000  data=20   next=0x1000
  [2] addr=0x1000  data=10   next=0x2000
  ...
  !!! stopped after 20 nodes — CYCLE SUSPECTED !!!
```
</summary>

**A two-node cycle.** Node `0x2000`'s `next` points back to `0x1000`, which is the head.

```
        ┌──────────────────┐
        ▼                  │
       [10] ──────► [20] ──┘
      0x1000        0x2000
```

**How this happens:** someone wrote `secondNode->next = head;` where they meant
`secondNode->next = NULL;`. Very common when hand-building a test list.

**How you spot it in the dump:** an `addr` value repeats. In a healthy list every address appears
exactly once, and each `next` equals the following line's `addr`.
</details>

<details>
<summary><b>▶ Q4. valgrind says "8 allocs, 5 frees." What does that tell you?</b></summary>

**Three nodes were leaked.** You allocated 8 blocks and released only 5.

Look for:
- a `free` you forgot on an error path (Chapter 6, Mistake 7)
- a pointer you overwrote before freeing what it pointed at
- a `freeList` you never called before `return 0`
- nodes unlinked from the list but never freed (Chapter 7, Mistake 2)

The report's stack trace tells you *which line* allocated the leaked blocks, which usually identifies
the culprit immediately.
</details>

<details>
<summary><b>▶ Q5. Why does this "work" sometimes and crash other times?</b>

```c
struct Node *n = malloc(sizeof(struct Node));
n->data = 10;
printList(n);        /* n->next never set */
```
</summary>

Because `n->next` holds **whatever bytes happened to be in that heap block already.**

| What the garbage happens to be | What you see |
|---|---|
| coincidentally `0` (fresh memory from the OS is often zeroed) | works perfectly ✅ |
| a small number like `0x10` | segfault 💀 |
| a valid-looking address from an earlier allocation | prints garbage, maybe loops, maybe crashes 🎲 |

**This is the defining property of undefined behaviour: it is allowed to work.** That's what makes it
so dangerous — your program passes your tests and fails the grader's, on a machine where the heap
happens to be dirty. `-fsanitize=address` and `-fsanitize=undefined` make it fail loudly and
consistently.
</details>

<details>
<summary><b>▶ Q6. What are the three most valuable debugging habits from this chapter?</b></summary>

1. **Always compile with `-g -Wall -Wextra -fsanitize=address`.** This alone catches most memory bugs
   automatically, with line numbers.

2. **Keep a `dumpList` function in every program.** Call it before and after each operation. Broken
   links become visible instead of hypothetical.

3. **Test the empty list, the one-node list, and the two-node list — every time.** These three cases
   contain the majority of surviving linked list bugs, and they take thirty seconds to check.

*(A fourth, honourable mention: read your compiler warnings. They're free bug reports.)*
</details>

---

## 🏆 Challenge Problems

### Challenge 1 — Find all five bugs (⭐⭐ medium)

```c
#include <stdio.h>

struct Node { int data; struct Node *next; };

void insertAtEnd(struct Node *head, int value)
{
    struct Node *newNode = malloc(sizeof(struct Node *));
    newNode->data = value;

    struct Node *temp = head;
    while (temp != NULL) {
        temp = temp->next;
    }
    temp->next = newNode;
}

int main(void)
{
    struct Node *head;
    insertAtEnd(head, 10);
    return 0;
}
```

<details>
<summary><b>▶ Show answer</b></summary>

| # | Line | Bug | Fix |
|---|---|---|---|
| 1 | 1 | `#include <stdlib.h>` missing | add it for `malloc` |
| 2 | 7 | `sizeof(struct Node *)` — 8 bytes, not a node | `sizeof(struct Node)` |
| 3 | 8 | `newNode->next` never set | `newNode->next = NULL;` |
| 4 | 11 | `while (temp != NULL)` walks **past** the end; `temp->next` on line 14 segfaults | `while (temp->next != NULL)` |
| 5 | 5 | `struct Node *head` can't change the caller's head; appending to an empty list is impossible | use `struct Node **head_ref` |
| 6 | 19 | `head` is uninitialized garbage | `struct Node *head = NULL;` |
| 7 | — | no `malloc` NULL check | add one |
| 8 | — | nothing is ever freed | add `freeList` |

*(The challenge said five; there are eight. Finding extras is the point — real code doesn't come with a
count.)*

**The corrected version:**

```c
#include <stdio.h>
#include <stdlib.h>

struct Node { int data; struct Node *next; };

void insertAtEnd(struct Node **head_ref, int value)
{
    struct Node *newNode = malloc(sizeof(struct Node));
    if (newNode == NULL) return;

    newNode->data = value;
    newNode->next = NULL;

    if (*head_ref == NULL) {
        *head_ref = newNode;
        return;
    }

    struct Node *temp = *head_ref;
    while (temp->next != NULL) {
        temp = temp->next;
    }
    temp->next = newNode;
}

void freeList(struct Node **head_ref)
{
    struct Node *curr = *head_ref;
    while (curr != NULL) {
        struct Node *nextNode = curr->next;
        free(curr);
        curr = nextNode;
    }
    *head_ref = NULL;
}

int main(void)
{
    struct Node *head = NULL;
    insertAtEnd(&head, 10);
    printf("%d\n", head->data);
    freeList(&head);
    return 0;
}
```
</details>

### Challenge 2 — Write a list validator (⭐⭐ medium)

Write `int validateList(struct Node *head, int maxNodes)` that returns:
- `1` if the list is well-formed (terminates at NULL within `maxNodes`)
- `0` if a cycle is detected
- `-1` if it exceeds `maxNodes` without either

<details>
<summary><b>▶ Show answer</b></summary>

```c
int validateList(struct Node *head, int maxNodes)
{
    struct Node *slow = head;
    struct Node *fast = head;
    int count = 0;

    /* Floyd's cycle detection with a hard node limit */
    while (fast != NULL && fast->next != NULL) {
        slow = slow->next;
        fast = fast->next->next;
        count++;

        if (slow == fast) {
            printf("VALIDATE: cycle detected after %d steps\n", count);
            return 0;
        }
        if (count > maxNodes) {
            printf("VALIDATE: exceeded %d nodes without terminating\n", maxNodes);
            return -1;
        }
    }

    return 1;       /* fast found NULL → the list terminates properly */
}
```

**Why both a cycle check and a node limit?** The cycle check catches the normal case cleanly and in
O(1) space. The node limit is a safety net for a corrupted list where `next` points at random garbage
that happens to form a very long chain — Floyd's might not detect a "cycle" there, but the limit
stops you hanging.

**Use it as an assertion during development:**

```c
insertAtBeginning(&head, 5);
if (validateList(head, 1000) != 1) {
    printf("!!! list corrupted by insertAtBeginning !!!\n");
    dumpList("corrupt", head, 20);
}
```

Sprinkle that after every operation and you'll catch corruption **at the moment it happens**, rather
than three functions later where the symptom appears.
</details>

### Challenge 3 — Debug this real program (⭐⭐⭐ hard)

This compiles cleanly with no warnings, runs, prints *plausible-looking* output, and is still wrong.
Find the bug without running it.

```c
#include <stdio.h>
#include <stdlib.h>

struct Node { int data; struct Node *next; };

void deleteByValue(struct Node **head_ref, int key)
{
    struct Node *curr = *head_ref;
    struct Node *prev = NULL;

    while (curr != NULL) {
        if (curr->data == key) {
            if (prev == NULL) {
                *head_ref = curr->next;
            } else {
                prev->next = curr->next;
            }
            free(curr);
        }
        prev = curr;
        curr = curr->next;
    }
}

int main(void)
{
    struct Node *head = NULL;
    int i;
    for (i = 3; i >= 1; i--) {
        struct Node *n = malloc(sizeof(struct Node));
        n->data = i;
        n->next = head;
        head = n;
    }
    deleteByValue(&head, 2);

    struct Node *t = head;
    while (t != NULL) { printf("%d ", t->data); t = t->next; }
    printf("\n");
    return 0;
}
```

<details>
<summary><b>▶ Show answer</b></summary>

**The bug: `prev = curr; curr = curr->next;` runs *after* `free(curr)`.**

That's a **use-after-free**, twice over: `prev` is set to a freed pointer, and `curr->next` is read
from freed memory.

```c
if (curr->data == key) {
    ...
    free(curr);              /* curr is now DEAD */
}
prev = curr;                 /* 💀 prev = a freed pointer  */
curr = curr->next;           /* 💀 reading freed memory    */
```

**Why it prints `1 3` anyway:** the freed 16 bytes usually still contain the old `next` value, so
`curr->next` returns the right address by luck. The program appears correct. Under
`-fsanitize=address` it fails instantly with `heap-use-after-free`.

**There's a second, related bug:** after deleting, `prev` should **not** advance (Chapter 7,
Challenge 1). With consecutive matches this skips nodes.

**The fix:**

```c
void deleteByValue(struct Node **head_ref, int key)
{
    struct Node *curr = *head_ref;
    struct Node *prev = NULL;

    while (curr != NULL) {
        if (curr->data == key) {
            struct Node *nextNode = curr->next;    /* SAVE before freeing */

            if (prev == NULL) {
                *head_ref = nextNode;
            } else {
                prev->next = nextNode;
            }

            free(curr);
            curr = nextNode;          /* advance curr, leave prev alone */
        } else {
            prev = curr;
            curr = curr->next;
        }
    }
}
```

**The lessons:**

1. **"It compiles with no warnings and prints the right answer" is not evidence of correctness.**
   Use-after-free is invisible without tooling.
2. **Save what you need before `free`.** Always.
3. **The advance step belongs in the `else` branch**, because a deletion already moved you forward.

*(`main` also never frees the list — a leak valgrind would report immediately.)*
</details>

---

## 📌 Chapter 9 Summary

### The compile command to use forever

```bash
gcc -g -Wall -Wextra -fsanitize=address -fsanitize=undefined prog.c -o prog
```

### The four symptoms

| Symptom | Almost always means |
|---|---|
| 💥 Segfault | dereferenced NULL, or used freed/uninitialized memory |
| ♾️ Hangs — same value repeating | missing `temp = temp->next` |
| ♾️ Hangs — pattern repeating | a **cycle** in the list |
| 🎲 Garbage values | uninitialized field, or use-after-free |
| 📉 Off by one | wrong loop condition, or 0/1-based confusion |

### The three habits

1. **Compile with sanitizers.** Every time. No exceptions.
2. **Keep `dumpList` and `hasCycle` in every program.** Call them around suspicious operations.
3. **Test empty / one node / two nodes.** Every single function, every time.

### The tools, ranked by value per minute spent

| Tool | Use it for |
|---|---|
| `-fsanitize=address` | 🥇 almost everything. Exact lines, no setup. |
| `dumpList()` | 🥈 seeing the *shape* of your list. Broken links become obvious. |
| `-Wall -Wextra` | 🥉 free bug reports before you even run |
| `valgrind --leak-check=full` | best leak report; reads `indirectly lost` well for lists |
| `gdb` | when you need to pause and poke at variables |
| `printf` | always available, never fails, works in every exam lab |

### ✅ Before moving on, you should be able to:

- [ ] Write the full compile command from memory
- [ ] Name the four symptoms and their likely causes
- [ ] Distinguish "same value repeating" from "pattern repeating"
- [ ] Read an AddressSanitizer report and find the two line numbers
- [ ] Read a valgrind leak report and explain `indirectly lost`
- [ ] List the 12 edge cases every function should be tested against
- [ ] Explain why "it prints the right answer" doesn't prove correctness

---

**Next up:** all five cheat sheets, designed to be printed and kept next to your keyboard.

[← Chapter 8: Interview Programs](08-common-interview-programs.md) · [Back to README](README.md) · [Next: Chapter 10 → Cheat Sheet](10-cheat-sheet.md)

# Chapter 10 — The Cheat Sheets

⏱️ **Time: ~15 minutes to read, a lifetime to use** · 🎯 **Goal: five printable references**

[← Chapter 9: Debugging](09-debugging-linked-lists.md) · [Back to README](README.md) · [Next: Practice → exercises/easy.md](exercises/easy.md)

---

## 📑 Contents

1. [📄 **The One-Page Cheat Sheet**](#-cheat-sheet-1--the-one-page-cheat-sheet) — everything, one page
2. [👉 **The Pointer Cheat Sheet**](#-cheat-sheet-2--the-pointer-cheat-sheet) — `*` vs `&` vs `->`, settled forever
3. [🧱 **The malloc / free Cheat Sheet**](#-cheat-sheet-3--the-mallocfree-cheat-sheet) — allocation without fear
4. [🎨 **The Linked List Visualization Cheat Sheet**](#-cheat-sheet-4--the-linked-list-visualization-cheat-sheet) — how to draw any operation
5. [✅ **"How to Read Any C Program" Checklist**](#-cheat-sheet-5--how-to-read-any-c-program-checklist) — a repeatable 7-step method

> 🖨️ **Printing tip:** each cheat sheet is designed to fit roughly one side of A4 when printed from
> your browser. Print sheets 2 and 5 first — they're the ones you'll reach for most.

---
---

# 📄 Cheat Sheet 1 — The One-Page Cheat Sheet

## The node

```c
struct Node {
    int data;               /* the payload */
    struct Node *next;      /* the link — a POINTER, so it's not infinite */
};
```

## The four essential idioms

```c
/* CREATE a node */
struct Node *n = malloc(sizeof(struct Node));
if (n == NULL) return;          /* always check */
n->data = value;
n->next = NULL;                 /* NEVER forget this */

/* TRAVERSE */
struct Node *temp = head;
while (temp != NULL) {
    /* use temp->data */
    temp = temp->next;
}

/* INSERT at front */
newNode->next = head;           /* 1. point outward */
head = newNode;                 /* 2. attach       */

/* DELETE (given prev and curr) */
prev->next = curr->next;        /* 1. unlink */
free(curr);                     /* 2. free   */
```

## The two Golden Rules

| Operation | Rule |
|---|---|
| **Insert** | Point the new node **outward** first, attach it second |
| **Delete** | **Unlink** first, `free` second |

Both say the same thing: **never destroy your only path to something you still need.**

## Loop conditions — pick by where you must be standing

| Condition | Ends with `temp` on | Use for |
|---|---|---|
| `temp != NULL` | past the end (NULL) | visit every node — print, count, sum, search |
| `temp->next != NULL` | the **last** node | append, read/modify the last node |
| `temp->next->next != NULL` | the **second-to-last** node | delete the last node |
| `fast != NULL && fast->next != NULL` | end (double-stepping) | find middle, detect cycle |

## Complexity

| Operation | Time |
|---|---|
| insert at front / delete first | **O(1)** |
| insert at end (with `tail`) | **O(1)** |
| insert at end (without `tail`) | O(n) |
| delete last | O(n) |
| search / traverse / count | O(n) |
| access the kth node | O(k) |
| reverse | O(n) time, O(1) space |
| sort (merge sort) | O(n log n) |

## The function signatures, and what they tell you

| Signature | Meaning |
|---|---|
| `void f(struct Node *head)` | read-only — cannot change the front of the list |
| `struct Node *f(struct Node *head)` | returns the new head → **you must assign the result** |
| `void f(struct Node **head_ref)` | can change the caller's `head` → **pass `&head`** |

## Edge cases to test, every time

```
   1. empty list (head == NULL)      7. position 0 or negative
   2. one node                       8. position > length
   3. two nodes                      9. value not present
   4. operating on the first node   10. all values identical
   5. operating on the last node    11. odd vs even length
   6. operating in the middle       12. use the list after freeList
```

## Compile like this. Always.

```bash
gcc -g -Wall -Wextra -fsanitize=address prog.c -o prog && ./prog
```

## The 8 most common bugs

| Bug | Symptom |
|---|---|
| `next` not set after `malloc` | garbage, then segfault |
| missing `temp = temp->next` | same value forever |
| `temp->next != NULL` used to traverse | last node missing |
| free before unlink | use-after-free |
| unlink without free | memory leak |
| forgot the head special case | segfault on `prev->next` |
| `&&` in the wrong order | segfault at end of list |
| discarded return value | node leaked, list unchanged |

---
---

# 👉 Cheat Sheet 2 — The Pointer Cheat Sheet

## The two operators, and nothing else

```
   ┌───────────────────────────────────────────────────────────────┐
   │                                                               │
   │     &x       "the ADDRESS OF x"        get the note           │
   │     *p       "the THING AT p"          follow the note        │
   │                                                               │
   └───────────────────────────────────────────────────────────────┘
```

## `*` means two different things — this is the whole confusion

| Where it appears | Meaning | Example |
|---|---|---|
| **In a declaration** (a type name is present) | "is a pointer to" | `int *p;` → *"p is a pointer to an int"* |
| **In an expression** (no type name) | "the thing at" | `*p = 5;` → *"put 5 in the box p points to"* |

**The test:** *is there a type name on this line?* (`int`, `char`, `struct Node`)
**Yes** → declaration. **No** → dereference.

## The core distinction — 80% of all pointer bugs

| You write | You change | Analogy |
|---|---|---|
| `p = something;` | **the note** — where p points | cross out "204", write "301" |
| `*p = something;` | **the room** — the value there | walk to 204, replace the shoes |

## Reference table

Given `int x = 5;  int *p = &x;  int **pp = &p;`

| Expression | Value | Type | Say it as |
|---|---|---|---|
| `x` | `5` | `int` | "x" |
| `&x` | `0x1000` | `int *` | "address of x" |
| `p` | `0x1000` | `int *` | "p" |
| `*p` | `5` | `int` | "the thing at p" |
| `&p` | `0x2000` | `int **` | "address of p" |
| `pp` | `0x2000` | `int **` | "pp" |
| `*pp` | `0x1000` | `int *` | "the thing at pp" = p |
| `**pp` | `5` | `int` | "the thing at the thing at pp" = x |

```
    x ┌──────┐◄──── p ┌────────┐◄──── pp ┌────────┐
      │  5   │        │ 0x1000 │         │ 0x2000 │
      └──────┘        └────────┘         └────────┘
       0x1000           0x2000             0x3000
         ▲                 ▲                  ▲
       **pp               *pp                 pp
```

**Counting stars is the whole skill:** `x` needs 0, `p` needs 1, `pp` needs 2.

## Struct access — dot vs arrow

| You have | Use | Example |
|---|---|---|
| the struct itself | `.` | `s.data` |
| a **pointer** to the struct | `->` | `p->data` |

```c
p->data      is EXACTLY the same as      (*p).data
```

⚠️ **`*p.data` does not work** — `.` binds tighter than `*`, so it parses as `*(p.data)`. That's why
`->` exists.

**Mnemonic:** *an arrow travels. Use it when you have to travel to the struct.*

## Why functions need pointers

```c
void f(int x)   { x = 100; }      /* ❌ x is a COPY. Caller unchanged. */
void f(int *x)  { *x = 100; }     /* ✅ call as f(&a) — changes the real a */
```

**One level up, for linked lists:**

| To change a... | Take a... | Pass |
|---|---|---|
| `int` | `int *` | `&myInt` |
| `struct Node` | `struct Node *` | `&myNode` |
| **`struct Node *`** | **`struct Node **`** | **`&head`** |

## `**head_ref` decoded

```c
void insertAtBeginning(struct Node **head_ref, int value)
{
    ...
    newNode->next = *head_ref;      /* read as: newNode->next = head */
    *head_ref     = newNode;        /* read as: head = newNode       */
}
/* called as: insertAtBeginning(&head, 5); */
```

> 🔑 **The reading trick: substitute the word "head" for `*head_ref`.** Every `**head_ref` function
> instantly becomes readable.

| Expression | Means |
|---|---|
| `head_ref` | the address of the caller's `head` variable |
| `*head_ref` | **the caller's `head` pointer** |
| `*head_ref = newNode;` | ✅ changes the caller's head |
| `head_ref = newNode;` | 💀 changes a local copy — no effect outside |
| `(*head_ref)->data` | the first node's data — **parentheses required** |

## NULL

| Fact | Detail |
|---|---|
| What it is | a pointer value meaning "points at nothing" (address 0) |
| Test it | `if (p == NULL)` or `if (p != NULL)` |
| Dereference it | 💀 **segmentation fault** |
| `free(NULL)` | ✅ legal, does nothing |
| For a list | `head == NULL` means the list is **empty** |
| Best habit | set a pointer to NULL right after freeing it |

## The `&&` short-circuit rule

C evaluates `&&` **left to right** and stops at the first false. So:

```c
if (p != NULL && p->data == x)      /* ✅ safe — NULL check first */
if (p->data == x && p != NULL)      /* 💀 crashes when p is NULL */
```

**Safety check always goes on the left.** For the rest of your C life.

## Precedence traps

| Wrong | Right | Why |
|---|---|---|
| `*p.field` | `p->field` or `(*p).field` | `.` binds tighter than `*` |
| `*tail_ref->next` | `(*tail_ref)->next` | `->` binds tighter than `*` |
| `int *p, q;` | `int *p, *q;` | `*` attaches to the variable, not the type |

## The three questions that decode any pointer line

```
   1. Is there a TYPE NAME on this line?
        YES → declaration.  * means "is a pointer to"
        NO  → expression.   * means "the thing at"

   2. Is the LEFT side a note or a room?
        p  = ...   → moving a note (repointing)
        *p = ...   → changing a room (editing a value)

   3. DRAW IT. Boxes for variables, arrows for pointers.
```

---
---

# 🧱 Cheat Sheet 3 — The malloc/free Cheat Sheet

## The one line, decoded

```c
struct Node *newNode = (struct Node *)malloc(sizeof(struct Node));
```

```
   Read INSIDE-OUT:

   ① sizeof(struct Node)     "how many bytes is one node?"        → 16
   ② malloc(16)              "heap, give me 16 bytes"             → an address
   ③ (struct Node *)         "treat that address as a node ptr"   → a cast
   ④ struct Node *newNode =  "store it in newNode"
```

**In English:** *"Ask the heap for exactly enough bytes to hold one Node, treat the returned address as
a pointer to a Node, and store it in `newNode`."*

## Stack vs heap

| | Stack | Heap |
|---|---|---|
| Created by | declaring a local variable | `malloc` / `calloc` |
| Destroyed by | the function returning | `free` — **only you** |
| Size decided | at compile time | while running |
| Survives a function return? | ❌ **no** | ✅ **yes** |
| Where linked list nodes live | — | ✅ **here, always** |

```c
struct Node *bad(void)  { struct Node n;  return &n; }   /* 💀 dangling */
struct Node *good(void) { return malloc(sizeof(struct Node)); }  /* ✅ */
```

## The safe allocation pattern — memorize it

```c
struct Node *n = malloc(sizeof(struct Node));   /* 1. allocate      */
if (n == NULL) {                                /* 2. CHECK         */
    printf("out of memory\n");
    return;                  /* or exit(1) */
}
n->data = value;                                /* 3. set every     */
n->next = NULL;                                 /*    field         */
```

**All four steps. Every time. No exceptions.**

## The safe free pattern

```c
free(p);        /* 1. release the memory   */
p = NULL;       /* 2. blank out the note   */
```

**Why step 2?** `free` changes the heap, not your pointer. Nulling it converts three silent bugs
(use-after-free, double-free, false non-empty check) into an immediate, obvious crash.

## The free-a-whole-list loop — memorize this too

```c
struct Node *curr = head;
while (curr != NULL) {
    struct Node *nextNode = curr->next;   /* 1. SAVE first  */
    free(curr);                           /* 2. then free   */
    curr = nextNode;                      /* 3. then move   */
}
head = NULL;                              /* 4. list is empty */
```

💀 **The bug everyone writes once:**

```c
free(curr);
curr = curr->next;      /* reading a node you just destroyed */
```

## `sizeof` — the traps

| Code | Bytes | Verdict |
|---|---|---|
| `malloc(sizeof(struct Node))` | 16 | ✅ correct |
| `malloc(sizeof(struct Node *))` | 8 | 💀 **too small** — silent corruption |
| `malloc(16)` | 16 | ⚠️ works today, breaks when the struct changes |
| `malloc(sizeof *n)` | 16 | ✅ bulletproof pro idiom — "sizeof what n points to" |

**Never hardcode a size. Look for a `*` inside your `sizeof`.**

## The four fatal memory bugs

| Bug | Code | Result |
|---|---|---|
| **Leak** | `malloc` with no matching `free` | memory grows until the program dies |
| **Double free** | `free(p); free(p);` | heap corruption, crash |
| **Use after free** | `free(p); p->data;` | UB — *often appears to work* 💀 |
| **Dangling pointer** | `free(p);` and keep using `p` | same as above |

**All four are prevented by two habits:** one `malloc` ⇄ one `free`, and `p = NULL` after every `free`.

## The allocation family

| Function | Does | Notes |
|---|---|---|
| `malloc(n)` | n bytes, **uninitialized** | what linked lists use |
| `calloc(count, size)` | zeroed bytes | `calloc(1, sizeof(struct Node))` gives `data=0, next=NULL` free |
| `realloc(p, n)` | resize a block | for dynamic **arrays**, not lists |
| `free(p)` | release a block | exactly once per `malloc`. `free(NULL)` is legal. |

## Verify your memory is clean

```bash
gcc -g -fsanitize=address prog.c -o prog && ./prog     # exact lines
valgrind --leak-check=full ./prog                      # best leak report
```

**What you want to see:**

```
All heap blocks were freed -- no leaks are possible
total heap usage: 5 allocs, 5 frees      ← the numbers MATCH
```

**Reading a valgrind leak report:**

| Phrase | Means |
|---|---|
| `definitely lost` | a real leak — nothing points to it |
| `indirectly lost` | leaked because its parent leaked — **the linked-list signature** |
| `still reachable` | not freed, but a pointer exists at exit. Sloppy, not fatal |
| `Invalid read of size 8` | use-after-free or out-of-bounds |

## Required include

```c
#include <stdlib.h>      /* malloc, calloc, realloc, free, exit */
```

Forget it and you get warnings and, on some systems, genuinely broken behaviour.

---
---

# 🎨 Cheat Sheet 4 — The Linked List Visualization Cheat Sheet

> **How to draw any operation in 20 seconds, on paper, in an exam.** This is the single highest-value
> exam skill in this guide: **draw first, then write the code from the drawing.**

## The basic vocabulary

```
   A NODE
   ┌──────┬──────┐
   │  10  │  ●───┼──►        data on the left, next on the right
   └──────┴──────┘           ● with an arrow = "this holds an address"
    data   next


   THE END OF A LIST
   ┌──────┬──────┐
   │  30  │ NULL │──► ✗      NULL / 0 / ⏚ / ✗ all mean the same thing
   └──────┴──────┘


   A FULL LIST
   head
    │
    ▼
 ┌──────┬───┐   ┌──────┬───┐   ┌──────┬──────┐
 │  10  │ ●─┼──►│  20  │ ●─┼──►│  30  │ NULL │
 └──────┴───┘   └──────┴───┘   └──────┴──────┘


   AN EMPTY LIST
   head ──► NULL ──► ✗        head == NULL. ZERO nodes.


   A WALKING POINTER
   head ──► [10] ──► [20] ──► [30] ──► NULL
                      ▲
                     temp                label pointers UNDER the node
```

## Shorthand for speed

When drawing fast, drop the boxes:

```
   head ──► [10] ──► [20] ──► [30] ──► NULL

   or even:      10 → 20 → 30 → NULL
                       ↑
                      temp
```

Use the full boxes only when you need to show *which field* you're changing.

## Insert at the beginning

```
   BEFORE:   head ──► [10] ──► [20] ──► NULL

   ① newNode->next = head
                     [5] ──┐
                           ▼
             head ──► [10] ──► [20] ──► NULL
             (two arrows reach [10] — nothing lost ✅)

   ② head = newNode
             head ──► [5] ──► [10] ──► [20] ──► NULL      ✅
```

## Insert in the middle (after `prev`)

```
   BEFORE:   [10] ──► [20] ──► [30] ──► NULL
                       ▲
                      prev

   ① newNode->next = prev->next
             [10] ──► [20] ──► [30] ──► NULL
                       ▲         ▲
                      prev       │
                     [25] ───────┘        both reach [30] ✅

   ② prev->next = newNode
             [10] ──► [20] ──► [25] ──► [30] ──► NULL     ✅
```

**💀 Wrong order:**

```
   ① prev->next = newNode      [10] → [20] → [25|??]     [30] orphaned 💀
   ② newNode->next = prev->next → newNode points at ITSELF → cycle 💀
```

## Insert at the end

```
   BEFORE:   head ──► [10] ──► [20] ──► NULL

   ① walk with  while (temp->next != NULL)
             head ──► [10] ──► [20] ──► NULL
                                ▲
                               temp      stops ON the last node ✅

   ② temp->next = newNode
             head ──► [10] ──► [20] ──► [30] ──► NULL     ✅
```

## Delete the first node

```
   ① temp = head            head ──► [10] ──► [20] ──► NULL
                                      ▲
                                     temp

   ② head = head->next      head ─────────► [20] ──► NULL
                                [10] ──────►┘
                                 ▲
                                temp  (out of the list, still held ✅)

   ③ free(temp)             head ──► [20] ──► NULL      ✅
                            🗑️
```

## Delete the middle (`prev`/`curr`)

```
   ① find it, with prev->next == curr ALWAYS
             [10] ──► [20] ──► [30] ──► [40] ──► NULL
                       ▲        ▲
                      prev     curr

   ② prev->next = curr->next
             [10] ──► [20] ─────────► [40] ──► NULL
                                ▲
                               curr    [30] bypassed, still held ✅

   ③ free(curr)
             [10] ──► [20] ──► [40] ──► NULL      ✅
```

## Reverse (the three-pointer walk)

```
   START:   prev=NULL   curr ──► [1] ──► [2] ──► [3] ──► NULL

   step 1:  NULL ◄── [1]      curr ──► [2] ──► [3]
                      ▲
                     prev

   step 2:  NULL ◄── [1] ◄── [2]      curr ──► [3]
                              ▲
                             prev

   step 3:  NULL ◄── [1] ◄── [2] ◄── [3]      curr = NULL
                                      ▲
                                     prev  ← RETURN THIS

   Redrawn:  head ──► [3] ──► [2] ──► [1] ──► NULL     ✅
```

## Slow / fast pointers

```
   [10] [20] [30] [40] [50]
    SF                          both start at head

   [10] [20] [30] [40] [50]
         S         F            slow +1, fast +2

   [10] [20] [30] [40] [50]
              S         F       fast->next->next == NULL → stop

   slow is the MIDDLE ✅
```

## A cycle

```
        ┌─────────────────────────────┐
        ▼                             │
       [10] ──► [20] ──► [30] ────────┘

   No NULL anywhere. while (temp != NULL) never exits.
   Detect with slow/fast: they will MEET.
```

## The `**head_ref` three-box diagram

```
        ─── the function ───          ─── main ───          ─── heap ───

    head_ref ┌────────┐        head ┌────────┐        ┌──────┬──────┐
             │ 0x9000 ├─────────────►│ 0x1000 ├───────►│  10  │ NULL │
             └────────┘        └────────┘        └──────┴──────┘
                                 0x9000              0x1000

   head_ref   → 0x9000   the address of main's head
   *head_ref  → 0x1000   MAIN'S HEAD ITSELF     ← the one that matters
   **head_ref → the node
```

## The three-column exam trace table

**Use this on every trace question.** It catches off-by-one errors that pure code-reading misses.

| Step | `prev` | `curr` | List state |
|---|---|---|---|
| start | NULL | 10 | `10 → 20 → 30` |
| iter 1 | 10 | 20 | `10 → 20 → 30` |
| iter 2 | 20 | 30 | `10 → 20 → 30` |
| found | 20 | 30 | — |
| unlink | 20 | 30 | `10 → 20` (30 held) |
| free | 20 | 🗑️ | `10 → 20` ✅ |

## The drawing checklist

```
   ☐ Draw head as a separate box, not as a node
   ☐ Every node gets exactly two compartments: data | next
   ☐ Label every pointer variable UNDER the node it points to
   ☐ Mark the last node's next as NULL explicitly
   ☐ Draw the state AFTER EVERY LINE, not just at the end
   ☐ At each intermediate step, ask: "is anything unreachable right now?"
   ☐ For every free, draw 🗑️ so you don't reuse the pointer
```

> 🎯 **The single most useful exam habit:** before writing any code, draw the *before* and *after*
> pictures. Then write the lines that turn one into the other. Code written from a drawing is almost
> always correct; code written from memory almost never is.

---
---

# ✅ Cheat Sheet 5 — "How to Read Any C Program" Checklist

> A repeatable 7-step procedure. It works on linked lists, and it works on any C program you'll ever be
> handed. **Do the steps in order and do not skip step 1.**

---

## Step 1 — Find `main`, and read only its shape

**Don't read any function bodies yet.** Find `main` and list the function calls in order.

```c
int main(void) {
    struct Node *head = NULL;
    insertAtEnd(&head, 10);
    insertAtEnd(&head, 20);
    printList(head);
    freeList(&head);
    return 0;
}
```

**What you now know without reading a single implementation:** *build an empty list, add two things,
print it, clean up.* That's the program's story. Everything else is detail.

**Ask:**
- What does this program *do*, in one sentence?
- What order do things happen in?
- Which functions matter, and which are helpers?

---

## Step 2 — Find the data structures

Look for `struct` definitions **before** any function.

```c
struct Node {
    int data;
    struct Node *next;
};
```

**Ask:**
- What are the fields, and what does each one *mean*?
- Does any field point to the same type? → **it's a linked structure**
- One self-pointer (`next`) → singly linked list
- Two self-pointers (`next` and `prev`) → doubly linked list
- A self-pointer named `left`/`right` → **a tree, not a list**

**Draw one node** with its compartments. Right now, on paper.

---

## Step 3 — Read the function signatures only

Ignore bodies. The signature tells you the contract.

| Signature | What it tells you |
|---|---|
| `void f(struct Node *head)` | reads the list; **cannot** change the front |
| `struct Node *f(struct Node *head)` | returns a new head → **the caller must assign it** |
| `void f(struct Node **head_ref)` | **can** change the caller's head → called with `&head` |
| `int f(struct Node *head)` | asks a question — count, search, or a yes/no |
| `void f(struct Node *node)` | operates on one specific node |

**Ask:**
- Which functions can modify the list, and which only read it?
- Which return something I must not throw away?

---

## Step 4 — For each function, find the loop and name its condition

Almost every list function has exactly one loop. **Find it and identify where it leaves you standing.**

| Condition | Ends with the pointer on | So the function is probably |
|---|---|---|
| `while (temp != NULL)` | past the end | visiting every node |
| `while (temp->next != NULL)` | the **last** node | appending or reading the tail |
| `while (temp->next->next != NULL)` | the **second-to-last** node | deleting the tail |
| `while (curr != NULL && curr->data != key)` | the match, or NULL | searching |
| `while (fast != NULL && fast->next != NULL)` | the end, double-stepping | middle / cycle detection |

**This single step identifies most functions before you read their bodies.**

---

## Step 5 — Translate every line into English, out loud

Use the pointer cheat sheet. Say each line as a sentence.

| Code | Say |
|---|---|
| `temp = head;` | "temp starts at the first node" |
| `temp = temp->next;` | "move temp one node to the right" |
| `newNode->next = head;` | "the new node points to the current first node" |
| `head = newNode;` | "the new node is now the first node" |
| `prev->next = curr->next;` | "prev now skips over curr" |
| `free(curr);` | "give curr's memory back" |
| `*head_ref = newNode;` | "**the caller's head** now points to newNode" |
| `(*head_ref)->data` | "the first node's data" |

**If you cannot say a line in English, you have not read it.** Go back to the cheat sheet.

---

## Step 6 — Trace it on paper with 3 nodes

**Not in your head. On paper.** Use exactly three nodes — enough to have a front, a middle, and an
end; small enough to finish.

```
   ┌──────────────────────────────────────────────────────────────┐
   │  1. Draw the starting list, with head as a separate box.     │
   │  2. Draw every pointer variable the function declares.       │
   │  3. Execute ONE LINE. Redraw. Repeat.                        │
   │  4. After each line, ask:                                    │
   │       • Is any node now unreachable?  → LEAK                 │
   │       • Does any pointer point backwards?  → CYCLE           │
   │       • Am I about to dereference NULL?  → CRASH             │
   │  5. Compare your final drawing to what the function claims.  │
   └──────────────────────────────────────────────────────────────┘
```

Use the three-column table from Cheat Sheet 4 for anything involving `prev`/`curr`.

---

## Step 7 — Attack the edge cases

The function "works" on 3 nodes. Now break it.

| Try | Look for |
|---|---|
| **empty list** — `head == NULL` | any `head->` before a NULL check → **crash** |
| **one node** | is the head also the tail? Does `head` get set to NULL correctly? |
| **two nodes** | do `prev` and `curr` stay one apart? |
| **the first node is the target** | is there a head special case? If `prev` is still NULL → **crash** |
| **the last node is the target** | does the loop condition leave you in the right place? |
| **the target isn't present** | is there a "not found" branch? |
| **odd vs even length** | slow/fast pointer parity |

**If a function survives all seven, it's correct.** If it fails one, you've found the bug — and you
found it by reading, without running anything.

---

## 🗒️ The checklist, in one block (copy this to your notes)

```
   ┌──────────────────────────────────────────────────────────────────┐
   │  HOW TO READ ANY C PROGRAM                                       │
   │                                                                  │
   │  1. □ Read main only. What's the story, in one sentence?          │
   │  2. □ Find the structs. Draw one node.                            │
   │  3. □ Read signatures only. Who can modify? Who returns?          │
   │  4. □ Find each loop. What's its condition? Where does it stop?   │
   │  5. □ Translate every line into English, out loud.                │
   │  6. □ Trace on paper with 3 nodes. Redraw after EVERY line.       │
   │  7. □ Attack: empty, one node, two nodes, first, last, missing.   │
   │                                                                  │
   │  WHEN STUCK ON ONE LINE:                                         │
   │     • Type name on this line?  YES → declaration. NO → expression│
   │     • Left side  p = ...   → moving a note                       │
   │                  *p = ...  → changing a room                     │
   │     • DRAW IT. Boxes for variables, arrows for pointers.          │
   └──────────────────────────────────────────────────────────────────┘
```

---
---

## 🎓 You've finished the guide

Look at what you can do now that you couldn't at the start:

```c
struct Node *newNode = (struct Node *)malloc(sizeof(struct Node));
newNode->next = *head_ref;
*head_ref = newNode;
```

At the start of Chapter 1, that was noise. Now you can say it out loud:

> *"Ask the heap for enough bytes to hold one node and point `newNode` at it. Make the new node's
> `next` field point to whatever the caller's head currently points to. Then make the caller's head
> point to the new node."*

**That's the whole skill.** Not memorizing algorithms — **reading C**.

### Where to go next

| Next step | Why |
|---|---|
| 🟣 [**exercises/easy.md**](exercises/easy.md) | 20 predict-the-output questions. Do these before you believe you've learned it. |
| 🟣 [**exercises/medium.md**](exercises/medium.md) | 15 trace-and-fix problems. Harder, more rewarding. |
| 📖 Re-read [Chapter 8](08-common-interview-programs.md) | Before any interview |
| 🖨️ Print Cheat Sheets 2 and 5 | Keep them next to your keyboard |
| 🔬 Doubly linked lists | Same skills + a `prev` field. You're ready. |
| 🌳 Binary trees | A node with **two** self-pointers. Genuinely the same idea. |

> **The transferable insight:** a linked list is just *"a struct with a pointer to itself."* A tree is
> a struct with **two**. A graph is a struct with **many**. You didn't learn linked lists — you learned
> how to read pointer-based data structures. Everything after this is a variation.

---

[← Chapter 9: Debugging](09-debugging-linked-lists.md) · [Back to README](README.md) · [Practice → exercises/easy.md](exercises/easy.md)

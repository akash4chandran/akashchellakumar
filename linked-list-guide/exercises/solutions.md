# Solutions — Fully Explained

⏱️ **Reference document** · 🎯 **Every answer, with the reasoning, not just the result**

[← easy.md](easy.md) · [← medium.md](medium.md) · [Back to README](../README.md)

---

> **Read the *why*, not just the answer.** If you got a question right by luck, the explanation is what
> converts luck into knowledge. If you got it wrong, the explanation names the exact chapter to
> revisit.

---
---

# 🟢 Part 1 — Easy Exercises (Q1–Q20)

## Section A — Pointers

### Q1

```c
int a = 10;
int *p = &a;
*p = 20;
printf("%d %d\n", a, *p);
```

<details open><summary><b>Answer: <code>20 20</code></b></summary>

`*p = 20` means *"put 20 in the box that `p` points at."* `p` points at `a`, so `a` becomes 20.

```
   before:  a ┌────┐◄─── p     after:  a ┌────┐◄─── p
              │ 10 │                     │ 20 │
              └────┘                     └────┘
```

Both `a` and `*p` are names for the same box, so they print the same value.

📖 [Chapter 1](../01-understanding-pointers.md#-program-3-changing-a-value-through-a-pointer)
</details>

---

### Q2

```c
int a = 1, b = 2;
int *p = &a;
p = &b;
*p = 9;
printf("%d %d\n", a, b);
```

<details open><summary><b>Answer: <code>1 9</code></b></summary>

| Line | What happens | a | b | p points at |
|---|---|---|---|---|
| `int a = 1, b = 2;` | | 1 | 2 | — |
| `int *p = &a;` | p points at a | 1 | 2 | **a** |
| `p = &b;` | **the note is rewritten** | 1 | 2 | **b** |
| `*p = 9;` | the room p points at gets 9 | 1 | **9** | b |

**The trap:** line 3 uses `p = ` (moving the note), so `a` is never touched. Only `b` changes.

> 🔑 `p = ...` moves the note. `*p = ...` changes the room. This single distinction is ~80% of pointer
> bugs.

📖 [Chapter 1 — the core distinction](../01-understanding-pointers.md#-program-3-changing-a-value-through-a-pointer)
</details>

---

### Q3

```c
void mystery(int x)   { x = x * 2; }
void mystery2(int *x) { *x = *x * 2; }
/* n = 5; mystery(n); print; mystery2(&n); print; */
```

<details open><summary><b>Answer: <code>5 10</code></b></summary>

- **`mystery(n)`** takes an `int` **by value** — it receives a photocopy. It doubles the copy (to 10),
  then the copy is destroyed. `n` is still **5**.
- **`mystery2(&n)`** takes an `int *` — it receives `n`'s **address**. `*x = *x * 2` walks to that
  address and doubles what's there. `n` becomes **10**.

```
   mystery:      main's n [5]  ──copy──►  x [5 → 10]  ← destroyed
   mystery2:     main's n [5 → 10] ◄────  x holds &n
```

**This is the entire reason linked list functions take pointers.** Same idea, one level deeper, is
`struct Node **head_ref`.

📖 [Chapter 1 — why pointers exist](../01-understanding-pointers.md#-program-4-why-pointers-exist-at-all-functions)
</details>

---

### Q4

```c
struct Node n;
n.data = 7;
n.next = NULL;
struct Node *p = &n;
printf("%d %d\n", n.data, p->data);
```

<details open><summary><b>Answer: <code>7 7</code>. And <code>p.data</code> is a compile error.</b></summary>

`n` is the struct itself → use `.`
`p` is a pointer to the struct → use `->`

Both reach the same field, so both print 7. `p->data` is exactly `(*p).data`.

`p.data` fails to compile with something like:

```
error: request for member 'data' in something not a structure or union
```

...because `p` is a pointer, not a struct. **This is the one mistake the compiler always catches for
you**, which is why it's a minor problem in practice.

| You have | Use |
|---|---|
| the struct | `.` |
| a pointer to it | `->` |

📖 [Chapter 2 — dot vs arrow](../02-understanding-structs.md#-the-rule-that-removes-all-doubt)
</details>

---

### Q5

```c
struct Node *head = NULL;
printf("%d\n", head == NULL);
```

<details open><summary><b>Answer: prints <code>1</code>. <b>Zero</b> nodes exist.</b></summary>

In C, a true comparison evaluates to `1` and false to `0`. `head` *is* NULL, so it prints `1`.

**The important part is the second question.** `struct Node *head = NULL;` creates:

- ✅ one **pointer** variable (8 bytes on the stack)
- ❌ **zero** nodes

```
   head ┌────────┐
        │  NULL  │────► ✗       an EMPTY LIST
        └────────┘
```

This is the most misread line in beginner linked list code. People think it creates an empty node; it
creates a pointer to nothing. `head->data` here is an immediate segfault.

📖 [Chapter 3 — the empty list](../03-reading-a-node.md#-the-empty-list-head--null)
</details>

---

## Section B — Reading a Node

**List: `10 → 20 → 30 → 40 → NULL`**

### Q6

<details open><summary><b>Answer</b></summary>

| # | Expression | Value | Hops taken |
|---|---|---|---|
| a | `head->data` | **10** | 0 — node 1 |
| b | `head->next->data` | **20** | 1 — node 2 |
| c | `head->next->next->data` | **30** | 2 — node 3 |
| d | `head->next->next->next->data` | **40** | 3 — node 4 |
| e | `head->next->next->next->next` | **NULL** | 4 — past the end |

```
 head    hop1     hop2     hop3     hop4
   │       │        │        │        │
   ▼       ▼        ▼        ▼        ▼
  [10]───►[20]───►[30]───►[40]───► NULL
```

**The rule:** each `->next` moves one node right. Each `->data` stops and looks inside.
**N nodes → at most N−1 safe hops.**

📖 [Chapter 3 — chaining arrows](../03-reading-a-node.md#-chaining-arrows-how-to-read-head-next-next-data)
</details>

---

### Q7

<details open><summary><b>Answer: segmentation fault</b></summary>

`head->next->next->next->next` is `NULL` (Q6e). Adding `->data` says *"go to the node at address NULL
and read its `data` field."* There is no node there. The OS kills the program.

```
   head->next->next->next->next        →  NULL       ✅ fine, just a value
   head->next->next->next->next->data  →  💥 SEGFAULT
```

**This is the crash that `while (temp != NULL)` exists to prevent.** Every traversal loop in the guide
is built around never taking that one hop too far.

📖 [Chapter 3 — Mistake 5](../03-reading-a-node.md#mistakes) · [Chapter 9 — segfaults](../09-debugging-linked-lists.md#-part-2-segmentation-fault)
</details>

---

### Q8

```c
struct Node *t = head->next;
t->data = 99;
printf("%d\n", head->next->data);
```

<details open><summary><b>Answer: <code>99</code></b></summary>

`t` holds the **address** of node 2, not a copy of it. So `t->data = 99` modifies the *actual* node.
`head->next` reaches that same node, and sees 99.

```
   head ──► [10] ──► [99] ──► [30] ──► [40] ──► NULL
                      ▲
                      t          both head->next and t name this node
```

> 🔑 **Copying a pointer does not copy the node.** Two pointers to one node means either can change it.
> This is the *whole point* of pointers, and also the source of aliasing bugs (see M9).

📖 [Chapter 2 — shallow copy](../02-understanding-structs.md#mistakes)
</details>

---

### Q9

```c
struct Node *t = head;
t = t->next;
printf("%d\n", head->data);
```

<details open><summary><b>Answer: <code>10</code></b></summary>

`t = t->next` moves **`t`**, not `head`. They're two separate pointer variables that happened to hold
the same address for one line.

```
   head ──► [10] ──► [20] ──► ...
                      ▲
                      t     ← only t moved
```

**This is exactly why traversal uses `temp` instead of walking with `head`.** Moving `temp` is free;
moving `head` destroys your only handle on the list.

Compare with Q8: there we modified *through* a pointer (the node changed). Here we modified *the
pointer itself* (nothing in the list changed). Same distinction as Q2.

📖 [Chapter 5 — never walk with head](../05-traversing-a-linked-list.md#the-critical-rule-never-walk-with-head)
</details>

---

## Section C — Traversal

### Q10

<details open><summary><b>Answer: <code>5 10 15</code></b></summary>

The standard traversal. `temp` visits every node; the loop stops when `temp` becomes NULL.

```
   iter 1: temp=[5]   print 5    temp → [10]
   iter 2: temp=[10]  print 10   temp → [15]
   iter 3: temp=[15]  print 15   temp → NULL
   check:  temp == NULL → exit
```

Memorize this shape — it's the template for count, sum, search, max, and everything else.

📖 [Chapter 5](../05-traversing-a-linked-list.md#-program-1-printlist--the-canonical-traversal)
</details>

---

### Q11

<details open><summary><b>Answer: prints <code>5 10</code> — the last node is missing. On an empty list it <b>segfaults</b>.</b></summary>

**Two separate problems from one wrong condition:**

**1. Off by one.** `while (temp->next != NULL)` stops when `temp` is *on* the last node — before
printing it.

```
   temp != NULL         →  visits 5, 10, 15    ✅
   temp->next != NULL   →  visits 5, 10        ❌ 15 skipped
```

**2. Crashes on an empty list.** If `head == NULL`, then `temp` is NULL and `temp->next` dereferences
NULL on the very first check.

> ⚠️ **But `temp->next != NULL` is not a "bad" condition** — it's the *right* condition when you need
> to stop **on** the last node (appending, deleting the tail). It answers a different question:
>
> | Condition | Asks |
> |---|---|
> | `temp != NULL` | "am I standing on a node?" |
> | `temp->next != NULL` | "is there a node after me?" |

📖 [Chapter 5 — Mistake 3](../05-traversing-a-linked-list.md#mistakes)
</details>

---

### Q12

<details open><summary><b>Answer: infinite loop, printing <code>5 5 5 5 5 ...</code></b></summary>

`temp = temp->next;` is missing. `temp` never changes, so `temp != NULL` is true forever.

**The diagnostic signature matters:**

| Output pattern | Cause |
|---|---|
| `5 5 5 5 5 ...` — **same value** | missing step |
| `5 10 15 5 10 15 ...` — **repeating pattern** | a **cycle** in the list |

Those are two completely different bugs, and the output tells you which one you have. Press
**Ctrl+C** to stop it.

📖 [Chapter 9 — infinite loops](../09-debugging-linked-lists.md#infinite-loop)
</details>

---

### Q13

<details open><summary><b>Answer: <code>2</code></b></summary>

List `1 → 2 → 3 → 4 → 5`. The even values are `2` and `4`, so `count` ends at 2.

`x % 2 == 0` is the standard "is x even?" test (`%` is the remainder operator).

**Notice the shape:** this is the traversal template with one custom line in the ★ slot.

```c
struct Node *temp = head;          /* identical */
while (temp != NULL) {             /* identical */
    if (temp->data % 2 == 0) count++;    /* ★ the only custom line */
    temp = temp->next;             /* identical */
}
```

Count, sum, max, search, count-evens — **all the same function with one line swapped.** That
realization is worth more than memorizing any individual one.

📖 [Chapter 5 — the pattern](../05-traversing-a-linked-list.md#-notice-the-pattern)
</details>

---

### Q14

```c
void f(struct Node *head) {
    if (head == NULL) return;
    f(head->next);              /* recurse FIRST */
    printf("%d ", head->data);  /* print AFTER   */
}
```

<details open><summary><b>Answer: <code>3 2 1</code> — the list backwards</b></summary>

Because the `printf` comes **after** the recursive call, nothing prints until the recursion hits the
base case at the very end. Then printing happens on the way back **up** — which is reverse order.

```
   f(→1)  ─┐ dive (no print yet)
     f(→2) ─┐ dive
       f(→3) ─┐ dive
         f(NULL) → return
       print 3  ◄─┘   unwinding
     print 2  ◄─┘
   print 1  ◄─┘

   Output: 3 2 1
```

**Swap the two lines** and you get `1 2 3` — the normal order.

This is a classic exam question: *"print a linked list in reverse without reversing it."* The answer
is one line move. Note that it doesn't modify the list at all — which is what makes it elegant.

⚠️ It uses O(n) **stack** space (one frame per node), so it overflows on very large lists.

📖 [Chapter 5 — recursion](../05-traversing-a-linked-list.md#-program-4-traversal-by-recursion-for-recognition)
</details>

---

## Section D — malloc

### Q15

```c
struct Node *p = malloc(sizeof(struct Node));
p->data = 10;
printf("%d\n", p->next == NULL);
```

<details open><summary><b>Answer: the premise is broken — <code>p->next</code> was never set.</b></summary>

**`malloc` does not clear memory.** It hands you raw bytes containing whatever was there before. So
`p->next` holds **garbage**, and `p->next == NULL` is comparing garbage against NULL.

| What the garbage happens to be | What prints |
|---|---|
| coincidentally 0 (fresh OS memory often is) | `1` — and you wrongly conclude it works |
| anything else | `0` |

Either way you learned nothing about your program — and if you now *traverse* from `p`, it follows that
garbage address into memory you don't own.

**The fix, and the rule:**

```c
struct Node *p = malloc(sizeof(struct Node));
if (p == NULL) return;      /* always check */
p->data = 10;
p->next = NULL;             /* ✅ THE MISSING LINE */
```

> 🔑 **Every node you allocate must have every field set, immediately.** This is the single most common
> `malloc`-related linked list bug.

📖 [Chapter 4 — Mistake 2](../04-how-malloc-works.md#mistakes)
</details>

---

### Q16

```c
struct Node *p = malloc(sizeof(struct Node *));
```

<details open><summary><b>Answer: 8 bytes instead of 16. Silent heap corruption.</b></summary>

Look inside the `sizeof`. There's a `*`:

| Code | Asks for | Bytes |
|---|---|---|
| `sizeof(struct Node)` | the size of a whole **node** | 16 ✅ |
| `sizeof(struct Node *)` | the size of a **pointer to** a node | 8 💀 |

You got 8 bytes but a node needs 16. Writing `p->next` scribbles 8 bytes **past the end of your
block**, corrupting whatever the heap put there.

**Why this bug is nasty:** it compiles cleanly, runs, and often appears to work. The crash shows up
later, somewhere unrelated, in code that's perfectly correct. That's the worst debugging experience in
C.

**The bulletproof alternative professionals use:**

```c
struct Node *p = malloc(sizeof *p);    /* "enough bytes for whatever p points to" */
```

This literally cannot be wrong, because it derives the size from `p` itself. Recognize it; use
`sizeof(struct Node)` in exams unless told otherwise.

📖 [Chapter 4 — Mistake 3](../04-how-malloc-works.md#mistakes)
</details>

---

### Q17

```c
struct Node *makeNode(int v) {
    struct Node n;
    n.data = v;
    n.next = NULL;
    return &n;
}
```

<details open><summary><b>Answer: it returns a dangling pointer. Warning: <i>"function returns address of local variable."</i></b></summary>

`struct Node n;` is a **local variable** — it lives on the **stack**. The stack frame is destroyed the
moment the function returns, so `&n` points at memory that no longer belongs to you.

```
   inside makeNode:     [stack frame]  n = {5, NULL}     &n is valid
   after returning:     [frame wiped]  ???              &n is DANGLING 💀
```

The caller gets an address to reclaimed memory. Reading it is undefined behaviour — and it will
frequently *appear* to work, because the bytes survive until the next function call overwrites them.

**The fix — put the node on the heap:**

```c
struct Node *makeNode(int v) {
    struct Node *n = malloc(sizeof(struct Node));
    if (n == NULL) return NULL;
    n->data = v;
    n->next = NULL;
    return n;                     /* ✅ safe — the heap survives the return */
}
```

> 🎯 **This is the clearest single demonstration of why linked lists need `malloc`.** Nodes must
> outlive the function that created them, and only the heap can do that.

Your compiler warns about this. **Listen to it.**

📖 [Chapter 4 — Mistake 7](../04-how-malloc-works.md#mistakes)
</details>

---

## Section E — Insert and Delete

### Q18

```c
struct Node *head = NULL;
insertAtBeginning(&head, 1);
insertAtBeginning(&head, 2);
insertAtBeginning(&head, 3);
```

<details open><summary><b>Answer: <code>3 → 2 → 1 → NULL</code></b></summary>

Each new node goes at the **front**, so the insertion order comes out **reversed**.

| After | List |
|---|---|
| start | `NULL` (empty) |
| insert 1 | `1 → NULL` |
| insert 2 | `2 → 1 → NULL` |
| insert 3 | `3 → 2 → 1 → NULL` |

This is why front-insertion is sometimes called **push** — it behaves exactly like a stack (last in,
first out).

**It's also a useful trick:** to build a list in the *same* order as an array, walk the array
**backwards** and front-insert. Two reversals cancel out. ([Chapter 6, Challenge 2](../06-inserting-a-node.md#challenge-build-from-array)).

📖 [Chapter 6 — Q4](../06-inserting-a-node.md#-quiz-time)
</details>

---

### Q19

<details open><summary><b>Answer: the second version creates a self-loop and orphans the whole list.</b></summary>

```c
head = newNode;             /* head now points at newNode */
newNode->next = head;       /* head IS newNode, so: newNode->next = newNode */
```

**Result:** `newNode` points at itself. The old list is unreachable.

```
   ✅ CORRECT ORDER
   newNode->next = head;    [5] ──► [10] ──► [20]     nothing lost
   head = newNode;          head ──► [5] ──► [10] ──► [20]   ✅

   💀 WRONG ORDER
   head = newNode;          head ──► [5]     [10] ──► [20]  ← orphaned
   newNode->next = head;         ┌───┐
                            head ──► [5]─┘   self-loop 💀
                                   printList() hangs forever
```

**Two catastrophic bugs from swapping two lines:** the entire list is leaked, *and* traversal never
terminates.

> 🔑 **The Golden Rule of Insertion:** point the new node **outward** first, attach it second. Every
> insert function in every textbook obeys this.

📖 [Chapter 6 — the Golden Rule](../06-inserting-a-node.md#-the-intuition)
</details>

---

### Q20

```c
struct Node *curr = head;
while (curr != NULL) {
    free(curr);
    curr = curr->next;
}
```

<details open><summary><b>Answer: <b>use after free</b> (heap-use-after-free)</b></summary>

Line 4 reads `curr->next` from a node that line 3 just destroyed.

**Why it often "works":** `free` returns the block to the heap's free-list but doesn't scrub the bytes.
So `curr->next` usually still holds the right address — until the heap reuses that memory between the
two lines, at which point you follow a garbage address into oblivion.

**That's what makes it dangerous: undefined behaviour is allowed to work.** It passes your test and
fails the grader's.

**The correct version — save before you destroy:**

```c
struct Node *curr = head;
while (curr != NULL) {
    struct Node *nextNode = curr->next;   /* 1. SAVE */
    free(curr);                           /* 2. FREE */
    curr = nextNode;                      /* 3. MOVE */
}
head = NULL;                              /* 4. the list is empty */
```

`-fsanitize=address` catches the buggy version instantly and prints both line numbers — the read and
the free.

📖 [Chapter 7 — freeList](../07-deleting-a-node.md#-part-5-delete-the-entire-list-freelist) · [Chapter 4](../04-how-malloc-works.md#-program-3-free-and-the-order-you-must-free-in)
</details>

---
---

# 🟡 Part 2 — Medium Exercises (M1–M15)

## M1 🔍 Trace

<details open><summary><b>Answer: <code>20 → 10 → 30 → NULL</code></b></summary>

| # | Operation | List after |
|---|---|---|
| — | start | `NULL` (empty) |
| 1 | `insertAtEnd(10)` | `10 → NULL` |
| 2 | `insertAtBeginning(20)` | `20 → 10 → NULL` |
| 3 | `insertAtEnd(30)` | `20 → 10 → 30 → NULL` |
| 4 | `insertAtBeginning(40)` | `40 → 20 → 10 → 30 → NULL` |
| 5 | `deleteFirst()` | `20 → 10 → 30 → NULL` |
| 6 | `insertAtEnd(50)` | `20 → 10 → 30 → 50 → NULL` |
| 7 | `deleteLast()` | **`20 → 10 → 30 → NULL`** ✅ |

**What to notice:** operations 5 and 7 undo operations 4 and 6, so the final list matches step 3. If
your answer was right but your intermediate steps were wrong, you got lucky — the intermediate states
are the actual skill being tested.

**Edge cases exercised here:** step 1 inserts into an **empty** list (the `*head_ref == NULL` branch of
`insertAtEnd`), and step 7's `deleteLast` runs on a 4-node list (the walk-to-second-to-last branch).

📖 [Chapter 6](../06-inserting-a-node.md) · [Chapter 7](../07-deleting-a-node.md)
</details>

---

## M2 🐛 Debug

<details open><summary><b>Answer: two bugs — no empty-list check, no <code>malloc</code> check</b></summary>

### Bug 1 — crashes on an empty list

```c
struct Node *temp = *head_ref;
while (temp->next != NULL) {      /* 💀 if the list is empty, temp is NULL */
```

**Trigger:** the very first insertion into a new list. `*head_ref` is NULL, so `temp` is NULL, and
`temp->next` dereferences NULL → **segfault**.

This means the function crashes on **the first thing anyone does with it.**

### Bug 2 — no `malloc` NULL check

```c
struct Node *newNode = malloc(sizeof(struct Node));
newNode->data = value;            /* 💀 if malloc returned NULL, this crashes */
```

Rare in practice, but exams award marks for it and it's free to add.

### The fix

```c
void insertAtEnd(struct Node **head_ref, int value)
{
    struct Node *newNode = malloc(sizeof(struct Node));
    if (newNode == NULL) return;             /* fix 2 */

    newNode->data = value;
    newNode->next = NULL;

    if (*head_ref == NULL) {                 /* fix 1 */
        *head_ref = newNode;
        return;
    }

    struct Node *temp = *head_ref;
    while (temp->next != NULL) {
        temp = temp->next;
    }
    temp->next = newNode;
}
```

> 🔑 **Any function that starts by dereferencing `head` needs an empty-list guard.** The empty list is
> the #1 untested case in student code.

📖 [Chapter 6 — Mistake 5](../06-inserting-a-node.md#mistakes)
</details>

---

## M3 🐛 Debug

<details open><summary><b>Answer: one bug — <code>prev</code> is NULL when the head is the match</b></summary>

**Trigger:** `deleteByValue(&head, 10)` on a list starting with `10`.

The loop condition `curr->data != key` is **false immediately**, so the loop body never runs and `prev`
stays `NULL`. Then:

```c
prev->next = curr->next;      /* 💀 NULL->next → segfault */
```

Deleting the *first* node — a completely normal thing to want — crashes.

```
   list: [10] → [20] → [30],  key = 10

   prev = NULL      curr ──► [10]
     ▲
     └── nothing before the head. prev->next is meaningless.
```

### Fix A — handle `prev == NULL` inline (compact, common in real code)

```c
if (prev == NULL) {
    *head_ref = curr->next;       /* curr WAS the head */
} else {
    prev->next = curr->next;
}
free(curr);
```

### Fix B — give the head its own branch before the loop (what this guide's Chapter 7 does)

```c
if (*head_ref != NULL && (*head_ref)->data == key) {
    struct Node *temp = *head_ref;
    *head_ref = (*head_ref)->next;
    free(temp);
    return;
}
/* now we know the head isn't the match, so prev can safely start at the head */
struct Node *prev = *head_ref;
struct Node *curr = (*head_ref)->next;
...
```

**Both are correct.** Fix A is shorter; Fix B is easier to reason about. Know both — your exam may show
either.

> 🔑 **The head always needs special handling in deletion**, because it's the one node with no
> predecessor. That's also *why* the function needs `**head_ref`: the head might change.

📖 [Chapter 7 — Mistake 3](../07-deleting-a-node.md#mistakes)
</details>

---

## M4 🔍 Trace — reverse

<details open><summary><b>Answer: <code>4 → 3 → 2 → 1 → NULL</code></b></summary>

| Iteration | `prev` | `curr` | `next` | State |
|---|---|---|---|---|
| before | NULL | 1 | NULL | `1 → 2 → 3 → 4` |
| 1 | **1** | **2** | 2 | `1 → NULL` ; `2 → 3 → 4` |
| 2 | **2** | **3** | 3 | `2 → 1 → NULL` ; `3 → 4` |
| 3 | **3** | **4** | 4 | `3 → 2 → 1 → NULL` ; `4` |
| 4 | **4** | **NULL** | NULL | `4 → 3 → 2 → 1 → NULL` |
| after | 4 | NULL | — | `head = prev = 4` |

**Output:** `4 -> 3 -> 2 -> 1 -> NULL`

### The two things this trace teaches

**1. Why `next` must be saved first.** Line `curr->next = prev` destroys the forward link. Without the
save on the previous line, you'd reverse one link and lose everything after it.

**2. Why we return `prev`, not `curr`.** The loop exits *because* `curr` is NULL. `prev` trails one
behind, so it ends up on the last node processed — which is now the front.

```
   final:  NULL ◄── [1] ◄── [2] ◄── [3] ◄── [4]      curr = NULL
                                              ▲
                                             prev  ← the new head
```

**Returning `curr` returns NULL and destroys the list.** This is the #1 way people get reverse wrong.

📖 [Chapter 8, Program 1](../08-common-interview-programs.md#-program-1-reverse-a-linked-list)
</details>

---

## M5 🐛 Debug — broken reverse

<details open><summary><b>Answer: fails on <b>iteration 1</b>. Returns a 1-node list and leaks the rest.</b></summary>

```c
while (curr != NULL) {
    curr->next = prev;        /* line 7: destroys the forward link */
    prev = curr;
    curr = curr->next;        /* line 9: reads the link line 7 destroyed */
}
```

**Trace on `1 → 2 → 3`:**

| Step | What happens |
|---|---|
| `curr->next = prev` | `1->next = NULL`. **Nodes 2 and 3 are now unreachable.** |
| `prev = curr` | `prev` = node 1 |
| `curr = curr->next` | `curr` = `1->next` = **NULL** (the value we just wrote!) |
| loop check | `curr == NULL` → **exit after one iteration** |
| `return prev` | returns node 1 |

**Result:** the caller gets `1 → NULL`. Nodes 2 and 3 are leaked — allocated, unreachable, unfreeable.

```
   returned:  head ──► [1] ──► NULL

   leaked:            [2] ──► [3] ──► NULL
                       ▲
                      nobody points here 💀
```

**The fix is one line, in the right place:**

```c
while (curr != NULL) {
    next = curr->next;        /* ✅ SAVE before destroying */
    curr->next = prev;
    prev = curr;
    curr = next;              /* ✅ use the saved value */
}
```

> 🔑 **Same principle as both Golden Rules:** never overwrite your only path to something you still
> need. Insert, delete, and reverse are all applications of that one idea.

📖 [Chapter 8, Program 1](../08-common-interview-programs.md#-program-1-reverse-a-linked-list)
</details>

---

## M6 🔧 Complete — countGreater

<details open><summary><b>Answer</b></summary>

```c
int countGreater(struct Node *head, int limit)
{
    int count = 0;                         /* start the tally at zero */
    struct Node *temp = head;              /* walking pointer         */

    while (temp != NULL) {                 /* visit every node        */
        if (temp->data > limit) {          /* the ★ custom line       */
            count++;
        }
        temp = temp->next;                 /* the step                */
    }
    return count;
}
```

**Why each blank is what it is:**

| Blank | Why |
|---|---|
| `count = 0` | Not 1 — an empty list must return 0 |
| `temp = head` | Never walk with `head` |
| `temp != NULL` | Visit **every** node, including the last. `temp->next != NULL` would skip it and crash on an empty list |
| `temp->data > limit` | The actual question being asked |
| `count++` | Tally it |
| `temp = temp->next` | Forget this → infinite loop |

**No empty-list guard is needed** — the loop body simply never runs and 0 is correctly returned. That's
the standard loop shape working for you.

📖 [Chapter 5 — the pattern](../05-traversing-a-linked-list.md#-notice-the-pattern)
</details>

---

## M7 🔍 Trace — slow/fast

<details open><summary><b>Answer: prints <code>30</code>. With 4 nodes it also prints <code>30</code>.</b></summary>

### Five nodes: `10 → 20 → 30 → 40 → 50`

| Iteration | `slow->data` | `fast->data` | Guard: `fast != NULL && fast->next != NULL`? |
|---|---|---|---|
| before | 10 | 10 | ✅ (10 exists, 20 exists) → enter |
| 1 | **20** | **30** | ✅ (30 exists, 40 exists) → enter |
| 2 | **30** | **50** | ❌ 50 exists but `50->next` is NULL → **exit** |

**Output: `30`** — the exact middle of 5 nodes. ✅

```
   [10] [20] [30] [40] [50]
     SF                          start
          S         F            after iter 1
               S         F       after iter 2 → exit
               ▲
             MIDDLE
```

### Four nodes: `10 → 20 → 30 → 40`

| Iteration | `slow` | `fast` | Guard? |
|---|---|---|---|
| before | 10 | 10 | ✅ → enter |
| 1 | **20** | **30** | ✅ (30 exists, 40 exists) → enter |
| 2 | **30** | **NULL** (`30→40→NULL`) | ❌ `fast == NULL` → **exit** |

**Output: `30`** — the **second** of the two middles.

> 📝 Even-length lists have two middles. This version returns the second (standard convention, and what
> LeetCode expects). For the *first* middle, use
> `while (fast->next != NULL && fast->next->next != NULL)`. **Know which convention your course
> wants.**

### Why both guard checks are needed

| Check | Catches | Which parity |
|---|---|---|
| `fast != NULL` | fast already walked off the end | **even** lengths |
| `fast->next != NULL` | no second hop available | **odd** lengths |

Drop either one and you segfault on half your test cases. This is the exact trap from
[Chapter 5's Q3](../05-traversing-a-linked-list.md#-quiz-time).

📖 [Chapter 8, Program 2](../08-common-interview-programs.md#-program-2-find-the-middle-node)
</details>

---

## M8 🐛 Debug — insertAfter

<details open><summary><b>Answer: a self-loop plus a leaked node. Golden Rule violated.</b></summary>

```c
prevNode->next = newNode;              /* line 6 */
newNode->next = prevNode->next;        /* line 7 */
```

**By the time line 7 runs, `prevNode->next` is already `newNode`.** So line 7 becomes
`newNode->next = newNode` — a self-loop.

### The resulting state

```
   BEFORE:  [10] ──► [20] ──► [30] ──► NULL
                      ▲
                   prevNode

   AFTER line 6:
            [10] ──► [20] ──► [25 | ??]        [30] ──► NULL
                                                ▲
                                          NOBODY points here — LEAKED 💀

   AFTER line 7:
                            ┌────┐
            [10] ──► [20] ──► [25]┘           [30] ──► NULL

            25's next points at 25. SELF-LOOP 💀
```

**Two catastrophic consequences:**
1. Node 30 (and anything after it) is **permanently unreachable** — leaked.
2. `printList` prints `10 20 25 25 25 25 ...` **forever**.

### Bug 2 — no NULL checks

```c
struct Node *newNode = malloc(sizeof(struct Node));
newNode->data = value;        /* 💀 if malloc failed */
```

Also missing: `if (prevNode == NULL) return;` — passing NULL would segfault on line 6.

### The fix

```c
void insertAfter(struct Node *prevNode, int value)
{
    if (prevNode == NULL) return;                    /* fix 2a */

    struct Node *newNode = malloc(sizeof(struct Node));
    if (newNode == NULL) return;                     /* fix 2b */

    newNode->data  = value;
    newNode->next  = prevNode->next;                 /* ✅ point OUTWARD first */
    prevNode->next = newNode;                        /* ✅ then attach         */
}
```

> 🔑 **The Golden Rule of Insertion.** In the correct order, node 30 briefly has *two* pointers to it
> (`prevNode->next` and `newNode->next`) — and losing one of two is harmless. In the wrong order it
> briefly has *zero*, and zero is fatal.

📖 [Chapter 6 — the Golden Rule](../06-inserting-a-node.md#-the-intuition)
</details>

---

## M9 🔍 Trace — merge

<details open><summary><b>Answer: <code>1 → 2 → 3 → 4 → 5 → NULL</code>. And <code>a</code>/<code>b</code> become dangerous aliases.</b></summary>

### The comparison trace

`a = 1 → 3 → 5`, `b = 2 → 4`

| Step | Compare | Take | `a` now | `b` now | Result so far |
|---|---|---|---|---|---|
| head | 1 vs 2 | **1** | `3 → 5` | `2 → 4` | `1` |
| iter 1 | 3 vs 2 | **2** | `3 → 5` | `4` | `1 2` |
| iter 2 | 3 vs 4 | **3** | `5` | `4` | `1 2 3` |
| iter 3 | 5 vs 4 | **4** | `5` | `NULL` | `1 2 3 4` |
| exit | `b == NULL` → loop ends | | | | |
| final | `tail->next = (a != NULL) ? a : b` → attaches `a` | | | | **`1 2 3 4 5`** ✅ |

Notice the last step attached the entire remainder of `a` — here just node 5, but if `a` had been
`5 → 6 → 7`, all three would come along in one pointer write, already sorted and already linked.

### The second question — and it's the important one

**`a` still points at the node holding 1. `b` still points at the node holding 2.**

`mergeSorted(a, b)` received **copies** of the pointers, so `main`'s `a` and `b` were never modified.
But the *nodes* were rewired.

```
   merged ──► [1] ──► [2] ──► [3] ──► [4] ──► [5] ──► NULL
               ▲       ▲
               a       b        both now point INTO the merged list
```

**Is `printList(a)` safe?** It won't crash — it prints `1 2 3 4 5`, the whole merged list. But `a` and
`b` are now **aliases** into one shared structure, which is genuinely dangerous:

```c
freeList(&a);        /* frees all 5 nodes */
freeList(&b);        /* 💀 DOUBLE FREE of nodes 2,3,4,5 */
```

> 🔑 **The lesson:** after a merge, the input lists no longer exist as independent lists. Set them to
> NULL immediately so you can't misuse them:
>
> ```c
> struct Node *merged = mergeSorted(a, b);
> a = NULL;
> b = NULL;                /* only `merged` owns the nodes now */
> ```
>
> This "who owns the memory?" question is what C programming is really about, and it's why the merge
> functions in Chapter 8 return a new head rather than pretending both inputs survive.

📖 [Chapter 8, Program 5](../08-common-interview-programs.md#-program-5-merge-two-sorted-lists)
</details>

---

## M10 🐛 Debug — freeList

<details open><summary><b>Answer: the first node is never freed (leak), and every <code>curr->next</code> is a use-after-free.</b></summary>

```c
struct Node *curr = *head_ref;
while (curr != NULL) {
    curr = curr->next;        /* move FIRST */
    free(curr);               /* then free — the WRONG node */
}
```

### Bug 1 — the first node is never freed

`curr` starts at node 1, but the very first thing the loop does is move past it. Node 1 is **never
passed to `free`**.

```
   curr = [10]
   loop: curr = [20];  free([20])       ← [10] skipped forever
```

`valgrind` reports: **`16 bytes in 1 block are definitely lost`** — plus everything after it as
`indirectly lost` on the first pass. That `indirectly lost` pattern is the linked-list signature.

### Bug 2 — use after free

After `free(curr)`, `curr` is a dangling pointer. The next loop iteration evaluates `curr != NULL`
(reading the pointer variable itself — harmless) and then `curr = curr->next`, which **reads the freed
node's memory**. That's `heap-use-after-free`.

It typically "works" because the bytes survive briefly — right up until it doesn't.

### The fix

```c
void freeList(struct Node **head_ref)
{
    struct Node *curr = *head_ref;
    while (curr != NULL) {
        struct Node *nextNode = curr->next;   /* 1. SAVE  */
        free(curr);                           /* 2. FREE  */
        curr = nextNode;                      /* 3. MOVE  */
    }
    *head_ref = NULL;                         /* 4. empty */
}
```

**Save → free → move.** Never any other order. Memorize this loop; you'll write it in every program.

📖 [Chapter 7 — freeList](../07-deleting-a-node.md#-part-5-delete-the-entire-list-freelist)
</details>

---

## M11 🔧 Complete — deleteAtPosition

<details open><summary><b>Answer</b></summary>

```c
void deleteAtPosition(struct Node **head_ref, int pos)
{
    if (*head_ref == NULL || pos < 1) {          /* empty list, or bad position */
        printf("Invalid\n");
        return;
    }

    if (pos == 1) {                              /* the head is the victim */
        struct Node *victim = *head_ref;
        *head_ref = (*head_ref)->next;
        free(victim);
        return;
    }

    struct Node *prev = *head_ref;               /* walk to pos-1 */
    int i;
    for (i = 1; i < pos - 1 && prev != NULL; i++) {
        prev = prev->next;
    }

    if (prev == NULL || prev->next == NULL) {    /* out of range */
        printf("Out of range\n");
        return;
    }

    struct Node *victim = prev->next;
    prev->next = victim->next;                   /* UNLINK */
    free(victim);                                /* FREE   */
}
```

### Why each blank is what it is

| Blank | Value | Reason |
|---|---|---|
| guard 1 | `*head_ref == NULL` | can't delete from an empty list |
| guard 2 | `pos < 1` | positions are 1-based; 0 and negatives are nonsense |
| `pos == 1` branch | `victim = *head_ref`, `*head_ref = (*head_ref)->next` | ⚠️ the head has **no predecessor**, so it needs its own path. This is *why* the function needs `**head_ref` |
| `prev = *head_ref` | start at node 1 | |
| loop condition | `i < pos - 1 && prev != NULL` | we need the node **before** the victim (`pos-1`); the `&& prev != NULL` stops us walking off the end |
| range check 1 | `prev == NULL` | the list is shorter than `pos-1` |
| range check 2 | `prev->next == NULL` | `prev` is the last node → position `pos` doesn't exist. **Order matters** — `&&` short-circuits, so `prev->next` is only evaluated when `prev` is valid |
| `victim = prev->next` | the node to remove | |
| `prev->next = victim->next` | unlink | Golden Rule of Deletion, step 1 |
| `free(victim)` | free | step 2 |

### Verify against every case

| Input | Path taken | Result |
|---|---|---|
| empty list, any pos | guard 1 | "Invalid" ✅ |
| `pos = 0` or `-3` | guard 2 | "Invalid" ✅ |
| `pos = 1` | head branch | head removed, `head` updated ✅ |
| `pos = 2` in `10 → 20 → 30` | loop takes 0 steps, `prev` = node 1 | `10 → 30` ✅ |
| `pos = 3` in `10 → 20 → 30` | loop takes 1 step, `prev` = node 2 | `10 → 20` ✅ |
| `pos = 4` in `10 → 20 → 30` | `prev` = node 3, `prev->next == NULL` | "Out of range" ✅ |
| `pos = 99` in `10 → 20 → 30` | loop hits NULL | "Out of range" ✅ |

**Note there's nothing to `free` on the error paths** — we never allocated anything. That's a nice
property of deletion versus insertion.

📖 [Chapter 7, Part 4](../07-deleting-a-node.md#-part-4-delete-at-position)
</details>

---

## M12 🔍 Trace — remove duplicates

<details open><summary><b>Answer: <code>1 → 2 → 3 → NULL</code></b></summary>

Starting list: `1 → 2 → 2 → 3 → 3 → 3 → NULL`

| Step | `curr->data` | `curr->next->data` | Equal? | Action | List after |
|---|---|---|---|---|---|
| 1 | 1 | 2 | no | advance `curr` | `1 2 2 3 3 3` |
| 2 | 2 (#1) | 2 (#2) | **yes** | free #2, **stay** | `1 2 3 3 3` |
| 3 | 2 | 3 (#1) | no | advance `curr` | `1 2 3 3 3` |
| 4 | 3 (#1) | 3 (#2) | **yes** | free #2, **stay** | `1 2 3 3` |
| 5 | 3 (#1) | 3 (#3) | **yes** | free #3, **stay** | `1 2 3` |
| 6 | 3 | — | `curr->next == NULL` | **loop exits** | **`1 2 3`** ✅ |

### Why `curr` is not advanced inside the `if`

Because **the new `curr->next` might also be a duplicate.**

Look at steps 4 and 5. After deleting the second `3`, `curr` is still on the first `3` and its *new*
next is the third `3` — another duplicate. Advancing `curr` would have skipped it and left `1 2 3 3`.

```
   curr on [3#1],  next = [3#2]   →  delete #2
   curr STAYS on [3#1], next = [3#3]  →  delete #3   ✅
   curr ADVANCES to [3#2]... which no longer exists  💀
```

> 🔑 **General rule for delete-while-traversing:** after a deletion, **do not advance**. The current
> position is still valid and the node in front of it is new. Advance only in the `else` branch. The
> same rule appears in [Chapter 7, Challenge 1](../07-deleting-a-node.md#challenge-delete-all).

**Bonus observations:**
- No `**head_ref` needed — the head can never be removed, since we only ever delete `curr->next`.
- The `free(dup)` happens *after* `curr->next = dup->next`, obeying the Golden Rule of Deletion.
- This only works because the list is **sorted**, so duplicates are adjacent.

📖 [Chapter 7, Challenge 3](../07-deleting-a-node.md#challenge-remove-duplicates)
</details>

---

## M13 🐛 Debug — countNodes

<details open><summary><b>Answer: correct for every non-empty list, but it <b>crashes</b> on an empty one.</b></summary>

```c
int count = 1;
struct Node *temp = head;
while (temp->next != NULL) { count++; temp = temp->next; }
```

| Input | Returns | Should return | Correct? |
|---|---|---|---|
| empty list | 💥 **SEGFAULT** | 0 | ❌ **crashes** |
| `10` | 1 | 1 | ✅ |
| `10 → 20` | 2 | 2 | ✅ |
| `10 → 20 → 30` | 3 | 3 | ✅ |

### Why this is a *good* trick question

The obvious guess is "off by one" — but it isn't. Starting `count` at 1 exactly compensates for a loop
that visits N−1 nodes. **The arithmetic is fine.**

The bug is that the function is **undefined on the empty list**: `temp` is NULL, so `temp->next`
dereferences NULL on the first check.

```
   head == NULL  →  temp == NULL  →  temp->next  →  💥
```

**This is why "I tested it and it works" is not evidence.** Anyone who tested with 1, 2, and 3 nodes
would ship this.

### The fix

```c
int countNodes(struct Node *head)
{
    int count = 0;                    /* ✅ an empty list is 0 */
    struct Node *temp = head;

    while (temp != NULL) {            /* ✅ safe when head is NULL */
        count++;
        temp = temp->next;
    }
    return count;
}
```

> 🔑 The standard loop shape handles the empty list **for free** — the body simply never runs. That's
> not luck; it's why `temp != NULL` is the default condition. Deviating from it means taking on the
> responsibility of an explicit guard.

📖 [Chapter 5 — Q4](../05-traversing-a-linked-list.md#-quiz-time) · [Chapter 9 — edge cases](../09-debugging-linked-lists.md#-part-7-the-edge-cases-you-must-always-test)
</details>

---

## M14 🔍 Trace — removeNthFromEnd

<details open><summary><b>Answer: <code>10 → 20 → 30 → 50 → NULL</code></b></summary>

Starting list: `10 → 20 → 30 → 40 → 50 → NULL`, `n = 2`

### 1. Where is `front` after phase 1?

Two steps from the head → `front` is on the node holding **30**.

```
   [10] [20] [30] [40] [50]
     B         F                  gap = 2
```

Since `front != NULL`, the victim is **not** the head — we skip the special case.

### 2. Where do `front` and `back` end up?

`back` starts at the head, and both move while `front->next != NULL`:

| Step | `front` | `back` | `front->next != NULL`? |
|---|---|---|---|
| start | 30 | 10 | ✅ (40) → move |
| 1 | 40 | 20 | ✅ (50) → move |
| 2 | 50 | **30** | ❌ NULL → **stop** |

`front` is on the **last** node (50); `back` is on **30**.

### 3. Which node is freed?

`victim = back->next` = the node holding **40** — the 2nd from the end. ✅

### 4. Final list

```
   back->next = victim->next     →  30 ──► 50
   free(victim)                  →  🗑️ 40

   10 → 20 → 30 → 50 → NULL      ✅
```

### 5. What about `removeNthFromEnd(&head, 5)`?

`n == length`, so the victim is the **head** — and the special case runs.

Phase 1 takes 5 steps: `10→20→30→40→50→NULL`. The `if (front == NULL)` guard inside the loop never
fires (it's checked *before* each step, and `front` is still valid each time), so the loop completes
with `front == NULL`.

Then:

```c
if (front == NULL) {                    /* ✅ this branch runs */
    struct Node *victim = *head_ref;    /* node 10 */
    *head_ref = (*head_ref)->next;      /* head → node 20 */
    free(victim);
    return;
}
```

**Result: `20 → 30 → 40 → 50 → NULL`** ✅

> 🔑 **`n == length` always means the victim is the head.** That's the case students forget, and it's
> the entire reason this function needs `**head_ref` — the head might change.

Also worth noting: `n == length + 1` returns without doing anything, because the `if (front == NULL)`
guard *inside* the phase-1 loop fires. The placement of that check — before the step, not after the
loop — is what makes both cases work.

📖 [Chapter 8, Program 8](../08-common-interview-programs.md#program-8)
</details>

---

## M15 🐛 Debug — the hard one

<details open><summary><b>Answer: three bugs (plus a fourth). What it <i>does</i> depends on your C library — that's the point.</b></summary>

### Bug 1 — use after free (in `deleteAll`)

```c
if (curr->data == key) {
    prev->next = curr->next;
    free(curr);                  /* curr is now DEAD */
}
prev = curr;                     /* 💀 prev = a freed pointer */
curr = curr->next;               /* 💀 reading freed memory   */
```

Both lines run **after** `free(curr)`. That's `heap-use-after-free`, twice.

#### ⚠️ What actually happens at runtime — and why it's worse than "it works anyway"

You might expect the freed bytes to still hold the old `next` value, so the program limps along
printing the right answer. **On modern glibc it doesn't — it segfaults immediately and prints
nothing.** Here's why, and it's worth understanding once:

When you `free()` a small block, glibc puts it on a **tcache** free-list and stores the bookkeeping
*inside the block you just handed back* — a `next` pointer at offset 0 and a `key` at offset 8.

```
   struct Node layout:        data @ offset 0  (4 bytes + 4 padding)
                              next @ offset 8

   after free(), glibc writes: tcache next @ offset 0
                               tcache key  @ offset 8   ← lands exactly on node->next
```

So `free(curr)` **overwrites `curr->next`** with allocator metadata. The very next line,
`curr = curr->next`, reads that metadata as if it were a node address, and dereferencing it dies.

**On a C library that doesn't scribble on freed blocks, `node->next` survives and the program prints
`1 2 4 5` — perfectly correct output.**

> 🔑 **That's the real lesson.** Same source, zero warnings, *opposite* symptoms depending on the
> machine: a hard crash here, a clean pass there. This is what "undefined behaviour" means in
> practice, and it's why you cannot find this class of bug by running the program and reading the
> output. You need a tool.

Under `-fsanitize=address` there's no ambiguity, on any platform:

```
ERROR: AddressSanitizer: heap-use-after-free on address 0x502000000058
READ of size 8 at 0x502000000058 thread T0
    #0 in deleteAll assets/buggy-m15.c:72       ← the read  (curr = curr->next)
    #1 in main      assets/buggy-m15.c:80

0x502000000058 is located 8 bytes inside of 16-byte region
freed by thread T0 here:
    #0 in free
    #1 in deleteAll assets/buggy-m15.c:69       ← the free  (free(curr))
```

Note `8 bytes inside of 16-byte region` — that's the sanitizer telling you the bad read was at
**offset 8** of a node, i.e. the `next` field. It even localizes *which member* you touched.

**Both line numbers, named.** That's the difference between twenty minutes of guessing and ten seconds
of fixing.

### Bug 2 — the head case is broken (in `deleteAll`)

```c
struct Node *prev = *head_ref;
struct Node *curr = *head_ref;      /* 💀 both start on the SAME node */
```

If the **first** node matches, then `prev == curr`, and `prev->next = curr->next` writes into the very
node about to be freed. **`*head_ref` is never updated**, so `head` is left dangling at freed memory.

**Trigger:** `deleteAll(&head, 1)` on `1 → 2 → 3 → 4 → 5`. The output becomes garbage or crashes.

The invariant `prev->next == curr` is violated from line one.

### Bug 3 — `prev` advances after a deletion

Even setting aside bug 1, `prev = curr` runs on **every** iteration, including after a delete. With
adjacent matches (`3 → 3 → 4`, key = 3) this skips the second match.

**The advance belongs in the `else` branch only.**

### Bug 4 (bonus) — the list is never freed

`main` calls `buildList(5)` and never frees anything. `valgrind` reports 5 leaked blocks.
Also `buildList` has no `malloc` NULL check.

### The corrected program

```c
#include <stdio.h>
#include <stdlib.h>

struct Node { int data; struct Node *next; };

struct Node *buildList(int n)
{
    struct Node *head = NULL;
    int i;
    for (i = n; i >= 1; i--) {
        struct Node *node = malloc(sizeof(struct Node));
        if (node == NULL) break;                  /* fix 4b */
        node->data = i;
        node->next = head;
        head = node;
    }
    return head;
}

void deleteAll(struct Node **head_ref, int key)
{
    struct Node *prev = NULL;                     /* fix 2: NULL, not *head_ref */
    struct Node *curr = *head_ref;

    while (curr != NULL) {
        if (curr->data == key) {
            struct Node *nextNode = curr->next;   /* fix 1: SAVE first */

            if (prev == NULL) {
                *head_ref = nextNode;             /* fix 2: update the head */
            } else {
                prev->next = nextNode;
            }

            free(curr);
            curr = nextNode;                      /* fix 3: advance curr only */
        } else {
            prev = curr;                          /* fix 3: prev advances here only */
            curr = curr->next;
        }
    }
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
    struct Node *head = buildList(5);

    deleteAll(&head, 3);

    struct Node *t = head;
    while (t != NULL) { printf("%d ", t->data); t = t->next; }
    printf("\n");

    freeList(&head);                              /* fix 4a */
    return 0;
}
```

### The three lessons

1. **"Compiles with no warnings" tells you nothing about memory correctness** — and neither does the
   runtime symptom, which flips between "crashes instantly" and "prints the right answer" depending on
   the C library. `-fsanitize=address` gives you the same, correct diagnosis everywhere, in under a
   second.

2. **`prev` must start at NULL, not at the head.** Starting both pointers on the same node breaks the
   `prev->next == curr` invariant before the loop even begins.

3. **After deleting, advance only `curr`.** A deletion already moved you forward; advancing `prev` too
   skips a node.

**Now go run the buggy version both ways** — a copy is kept at
[`../assets/buggy-m15.c`](../assets/buggy-m15.c):

```bash
# 1. plain build — the symptom tells you nothing useful
gcc -Wall -Wextra assets/buggy-m15.c -o buggy && ./buggy

# 2. with the sanitizer — names the bug and both line numbers
gcc -g -fsanitize=address assets/buggy-m15.c -o buggy && ./buggy

# 3. with valgrind — reports the leak nothing else mentioned
gcc -g assets/buggy-m15.c -o buggy_vg && valgrind --leak-check=full ./buggy_vg
```

Watch step 2 find in one second what took you twenty minutes to reason about. **That's the moment the
[Chapter 9](../09-debugging-linked-lists.md) habit becomes permanent.**

📖 [Chapter 7](../07-deleting-a-node.md) · [Chapter 9](../09-debugging-linked-lists.md)
</details>

---
---

## 🎓 You're done

If you worked through both exercise files honestly — writing answers down, drawing diagrams, resisting
the urge to peek — then you can now do something most students in your year cannot:

**Open an unfamiliar C file with pointers in it and read what it actually does.**

That skill transfers to doubly linked lists, trees, graphs, hash tables with chaining, and every other
pointer-based structure you'll meet. They're all "a struct with pointers to itself" — you just learned
how to read that.

### Recommended next steps

| Next | Why |
|---|---|
| 🖨️ Print [Cheat Sheets 2 and 5](../10-cheat-sheet.md) | Keep them next to your keyboard |
| 📖 Re-read [Chapter 8](../08-common-interview-programs.md) before an interview | The eight programs, one hour |
| 🔬 Doubly linked lists | Add a `prev` field. Everything you know still applies |
| 🌳 Binary trees | A node with **two** self-pointers. Same idea, branching |
| 🧪 Write your own tests | Take any function here and try to break it with the 12 edge cases |

---

[← easy.md](easy.md) · [← medium.md](medium.md) · [Back to README](../README.md) · [Cheat Sheets](../10-cheat-sheet.md)

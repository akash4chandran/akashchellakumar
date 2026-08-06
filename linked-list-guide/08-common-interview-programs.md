# Chapter 8 — Common Interview Programs

⏱️ **Time: ~60 minutes** · 🎯 **Goal: read and explain the eight classic linked list programs**

[← Chapter 7: Deleting](07-deleting-a-node.md) · [Back to README](README.md) · [Next: Chapter 9 → Debugging](09-debugging-linked-lists.md)

---

> **What this chapter is:** the eight programs that appear in nearly every exam paper and technical
> interview. You already know every *technique* they use — traversal, the two Golden Rules, `prev`/`curr`.
> These programs just combine them.
>
> **How to use this chapter:** for each program, read the intuition, try to write it yourself, *then*
> read the code. Reading the code first feels productive and teaches you almost nothing.

---

## 📋 The eight programs

| # | Program | Key technique | Difficulty |
|---|---|---|---|
| 1 | [Reverse a linked list](#-program-1-reverse-a-linked-list) | three-pointer walk | ⭐⭐ |
| 2 | [Find the middle node](#-program-2-find-the-middle-node) | slow/fast pointers | ⭐⭐ |
| 3 | [Find the Nth node from the end](#-program-3-find-the-nth-node-from-the-end) | gap between two pointers | ⭐⭐ |
| 4 | [Detect a cycle (Floyd's)](#-program-4-detect-a-cycle-floyds-tortoise-and-hare) | slow/fast pointers | ⭐⭐⭐ |
| 5 | [Merge two sorted lists](#-program-5-merge-two-sorted-lists) | tail-building | ⭐⭐⭐ |
| 6 | [Check if a list is a palindrome](#-program-6-check-if-a-list-is-a-palindrome) | middle + reverse + compare | ⭐⭐⭐ |
| 7 | [Count nodes (iterative + recursive)](#-program-7-count-nodes-two-ways) | traversal template | ⭐ |
| 8 | [Remove the Nth node from the end](#program-8) | gap + `prev` | ⭐⭐⭐ |

**The two ideas that power six of these eight:**

1. **The three-pointer walk** (`prev`, `curr`, `next`) — for rewiring links.
2. **Two pointers at different speeds or with a fixed gap** — for finding positions in one pass.

Learn those two patterns and this chapter is mostly bookkeeping.

---

## 🔄 Program 1: Reverse a Linked List

**The most-asked linked list question in existence.**

### 🧠 The Intuition

You have a row of people, each pointing at the person in front of them. You want everyone to point
*backwards* instead.

You walk down the line and tell each person: **"stop pointing forward — point at the person behind
you."**

But there's a catch. The moment person B points backwards at A, B has **forgotten who was in front**.
So before flipping B's arm, you must **write down who was in front of B.**

```
   Three pointers, and you need all three:

   prev  ──  who came before (where curr should now point)
   curr  ──  who I'm flipping right now
   next  ──  who came after (saved, because flipping destroys this link)
```

### The four-step loop

```c
next = curr->next;    /* 1. SAVE the forward link before destroying it */
curr->next = prev;    /* 2. FLIP this node's arrow backwards           */
prev = curr;          /* 3. prev moves up                             */
curr = next;          /* 4. curr moves up to the saved node            */
```

> 🔑 **Step 1 is the whole trick.** Step 2 overwrites `curr->next`. If you didn't save it first, you'd
> have no way to reach the rest of the list — you'd have reversed one link and lost everything after
> it. This is the same "save before you overwrite" principle as the Golden Rules in Chapters 6 and 7.

### The code

```c
struct Node *reverseList(struct Node *head)
{
    struct Node *prev = NULL;      /* nothing before the first node */
    struct Node *curr = head;
    struct Node *next = NULL;

    while (curr != NULL) {
        next = curr->next;         /* 1. save */
        curr->next = prev;         /* 2. flip */
        prev = curr;               /* 3. advance prev */
        curr = next;               /* 4. advance curr */
    }

    return prev;                   /* prev is the NEW head */
}
```

**Called as:** `head = reverseList(head);`

### Line by line

| Line | Code | Plain English | Why this line exists |
|---|---|---|---|
| 3 | `struct Node *prev = NULL;` | "Nothing comes before the first node." | The old head becomes the new **tail**, and a tail's `next` must be NULL. Starting `prev` at NULL gives that for free. |
| 4 | `struct Node *curr = head;` | "Start at the front." | |
| 5 | `struct Node *next = NULL;` | "A temporary holder." | Declared outside the loop by convention; inside works too. |
| 7 | `while (curr != NULL)` | "While there's a node to flip." | Standard traversal guard. |
| 8 | `next = curr->next;` | "**Save** where we were going." | ⚠️ **Must be first.** Line 9 destroys this information. |
| 9 | `curr->next = prev;` | "Flip this node's pointer backwards." | The actual reversal. |
| 10 | `prev = curr;` | "prev catches up to curr." | Ready for the next node's flip. |
| 11 | `curr = next;` | "curr moves to the saved node." | Continues the walk. |
| 14 | `return prev;` | "prev is the new head." | 🔑 When the loop exits, `curr` is NULL and `prev` is standing on the **last node visited** — which is now the front. Returning `curr` would return NULL and lose everything. |

### 🗺️ Memory, frame by frame

Reversing `1 → 2 → 3 → NULL`:

```
   ── INITIAL ────────────────────────────────────────────────────
   prev = NULL      curr ──► [1] ──► [2] ──► [3] ──► NULL


   ── ITERATION 1 ────────────────────────────────────────────────
   next = curr->next            → next points at [2]
   curr->next = prev            → [1]->next = NULL
   prev = curr                  → prev points at [1]
   curr = next                  → curr points at [2]

   NULL ◄── [1]        curr ──► [2] ──► [3] ──► NULL
             ▲
            prev


   ── ITERATION 2 ────────────────────────────────────────────────
   next = [3]
   [2]->next = [1]
   prev = [2],  curr = [3]

   NULL ◄── [1] ◄── [2]        curr ──► [3] ──► NULL
                     ▲
                    prev


   ── ITERATION 3 ────────────────────────────────────────────────
   next = NULL
   [3]->next = [2]
   prev = [3],  curr = NULL

   NULL ◄── [1] ◄── [2] ◄── [3]        curr = NULL
                             ▲
                            prev


   ── LOOP EXITS (curr == NULL) ──────────────────────────────────
   return prev  →  [3]

   Redrawn conventionally:
   head ──► [3] ──► [2] ──► [1] ──► NULL      ✅ reversed
```

**Complexity:** O(n) time, **O(1) extra space** — no new nodes are allocated, only pointers rewired.
Interviewers love that.

### The recursive version (be able to recognize it)

```c
struct Node *reverseRecursive(struct Node *head)
{
    /* BASE CASE: empty list, or a single node — already reversed */
    if (head == NULL || head->next == NULL) {
        return head;
    }

    struct Node *newHead = reverseRecursive(head->next);   /* reverse the rest */

    head->next->next = head;      /* make the next node point back at me */
    head->next = NULL;            /* I become the new tail               */

    return newHead;               /* pass the new head all the way up    */
}
```

**Why it works, in one sentence:** *trust the recursive call to reverse everything after `head`, then
just fix the single link between `head` and `head->next`.*

```
   reverseRecursive(1 → 2 → 3)
     └── reverseRecursive(2 → 3)
           └── reverseRecursive(3)  →  base case, returns [3]

         back in the (2 → 3) call:  head = [2], head->next = [3]
           head->next->next = head    →  [3] → [2]
           head->next = NULL          →  [2] → NULL
           returns [3]  (state: 3 → 2 → NULL)

       back in the (1 → 2 → 3) call:  head = [1], head->next = [2]
         head->next->next = head      →  [2] → [1]
         head->next = NULL            →  [1] → NULL
         returns [3]  (state: 3 → 2 → 1 → NULL)   ✅
```

⚠️ **O(n) stack space.** A 100,000-node list will overflow the stack. Elegant, but the iterative
version is what you'd actually ship.

### ⚠️ Common mistakes

| Mistake | What happens |
|---|---|
| Forgetting `next = curr->next` first | You reverse one link, lose the entire rest of the list |
| `return curr;` instead of `return prev;` | Returns `NULL` — **you lose the whole list** |
| Starting `prev = head` | The old head points at itself → infinite loop |
| Not reassigning: `reverseList(head);` | Your `head` still points at what is now the **tail** — you see a one-element list |

### ✅ Think Before Reading the Answer

Why does the loop return `prev` and not `curr`?

<details>
<summary><b>▶ Show answer</b></summary>

Because the loop's exit condition is `curr == NULL`. By definition, `curr` is NULL when the loop ends —
returning it would return an empty list.

`prev`, meanwhile, trails exactly one node behind. When `curr` steps off the end, `prev` is standing
on the **last node it processed** — which, after all the flipping, is the **front** of the reversed
list.

```
   final state:   NULL ◄── [1] ◄── [2] ◄── [3]      curr = NULL
                                            ▲
                                           prev  ← the new head
```

**This is the single most common way people get reverse wrong.** `prev`, not `curr`.
</details>

---

## 🎯 Program 2: Find the Middle Node

### 🧠 The Intuition

The obvious approach: count all the nodes, then walk halfway. That's **two passes** through the list.

The clever approach — **the tortoise and the hare:**

> Two runners start together. One moves **1 node per step**; the other moves **2 nodes per step**.
> When the fast one reaches the end, the slow one is exactly **halfway**.

```
   step 0:   [1] [2] [3] [4] [5]
              S
              F

   step 1:   [1] [2] [3] [4] [5]
                  S
                      F

   step 2:   [1] [2] [3] [4] [5]
                      S           ← slow is at the middle
                              F     ← fast is at the end   ✅
```

Because `fast` covers exactly twice the ground, `slow` is always at the halfway mark. **One pass.**

### The code

```c
struct Node *findMiddle(struct Node *head)
{
    if (head == NULL) return NULL;

    struct Node *slow = head;
    struct Node *fast = head;

    while (fast != NULL && fast->next != NULL) {
        slow = slow->next;              /* 1 step  */
        fast = fast->next->next;        /* 2 steps */
    }

    return slow;
}
```

### Line by line

| Line | Code | Plain English | Why this line exists |
|---|---|---|---|
| 3 | `if (head == NULL) return NULL;` | "An empty list has no middle." | Prevents dereferencing NULL below. |
| 5–6 | both start at `head` | "Both runners on the start line." | |
| 8 | `while (fast != NULL && fast->next != NULL)` | "While fast can take **two** more steps." | 🔑 **Both checks are mandatory.** `fast != NULL` guards odd-length lists; `fast->next != NULL` guards even-length lists. Drop either one and you segfault on half your test cases. |
| 9 | `slow = slow->next;` | "Tortoise: one step." | |
| 10 | `fast = fast->next->next;` | "Hare: two steps." | Safe *only* because of the line-8 guard. |
| 13 | `return slow;` | "Slow is at the middle." | |

### 🗺️ Odd length: `10 → 20 → 30 → 40 → 50`

```
   start:   [10] [20] [30] [40] [50]
             SF

   iter 1:  fast!=NULL ✅ fast->next!=NULL ✅  → step
            [10] [20] [30] [40] [50]
                  S         F

   iter 2:  fast(40)!=NULL ✅ fast->next(50)!=NULL ✅ → step
            [10] [20] [30] [40] [50]
                       S              F = NULL (50->next->next)

   check:   fast == NULL → EXIT

   slow is on [30] — the exact middle of 5 nodes.   ✅
```

### 🗺️ Even length: `10 → 20 → 30 → 40`

```
   start:   [10] [20] [30] [40]
             SF

   iter 1:  → step
            [10] [20] [30] [40]
                  S         F

   check:   fast(30)!=NULL ✅  fast->next(40)!=NULL ✅ → step
   iter 2:  [10] [20] [30] [40]
                       S         F = NULL

   check:   fast == NULL → EXIT

   slow is on [30] — the SECOND of the two middles.
```

> 📝 **Even-length lists have two middles**, and this version returns the **second** one (`30` for
> `10 20 30 40`). That's the standard convention (and what LeetCode expects). If your professor wants
> the *first* middle, use `while (fast->next != NULL && fast->next->next != NULL)` instead. **Ask
> which convention your course uses** — it's a real source of lost marks.

**Complexity:** O(n) time, O(1) space, **one pass.**

---

## 🎯 Program 3: Find the Nth Node from the End

### 🧠 The Intuition

Again the naive way is two passes: count the nodes, then walk to position `length - n + 1`.

The one-pass trick: **create a gap of exactly `n` nodes between two pointers, then move them
together.** When the front pointer falls off the end, the back pointer is sitting on the answer.

```
   Find the 2nd node from the end of  [10] [20] [30] [40] [50]

   Phase 1 — open a gap of 2:
            [10] [20] [30] [40] [50]
              B         F               ← gap = 2

   Phase 2 — move both until F runs off the end:
            [10] [20] [30] [40] [50]
                   B         F
            [10] [20] [30] [40] [50]
                        B         F
            [10] [20] [30] [40] [50]
                             B         F = NULL

   B is on [40] — the 2nd from the end.   ✅
```

The gap never changes, so when `F` is at the end, `B` is `n` nodes back from it. **That's the whole
algorithm.**

### The code

```c
struct Node *nthFromEnd(struct Node *head, int n)
{
    if (head == NULL || n <= 0) return NULL;

    struct Node *front = head;
    struct Node *back  = head;
    int i;

    /* Phase 1: move front n nodes ahead */
    for (i = 0; i < n; i++) {
        if (front == NULL) {
            return NULL;                /* the list is shorter than n */
        }
        front = front->next;
    }

    /* Phase 2: move both until front falls off the end */
    while (front != NULL) {
        front = front->next;
        back  = back->next;
    }

    return back;
}
```

### Line by line

| Line | Code | Plain English | Why this line exists |
|---|---|---|---|
| 3 | `if (head == NULL \|\| n <= 0)` | "Reject empty lists and nonsense n." | |
| 10 | `for (i = 0; i < n; i++)` | "Take exactly n steps with front." | Opens the gap. |
| 11–13 | `if (front == NULL) return NULL;` | "Did we run out of list while opening the gap?" | ⚠️ **Essential.** If the list has 3 nodes and n = 5, `front->next` would crash without this. |
| 14 | `front = front->next;` | "Step." | |
| 18 | `while (front != NULL)` | "Until front is past the end." | |
| 19–20 | move both | "Slide the whole gap along." | The gap stays exactly `n`. |
| 23 | `return back;` | "back is n from the end." | |

### 🔍 Why the gap arithmetic works

Let the list have `L` nodes, at positions 1..L.

- After phase 1, `front` is at position `n + 1`, and `back` is at position `1`. **Gap = n.**
- Phase 2 runs until `front` is past position `L`, i.e. at position `L + 1`.
- Both moved the same number of steps, so `back` is at position `(L + 1) − n`.
- Counting from the end: position `(L + 1) − n` **is** the `n`th from the end. ✅

Sanity check with `n = 1` (the last node): `back` lands at position `L`. ✅
And `n = L` (the first node): `back` lands at position `1`. ✅

**Complexity:** O(n) time, O(1) space, one pass.

### ✅ Think Before Reading the Answer

What should `nthFromEnd` do if `n` equals the list length? What if `n` is one more than the length?

<details>
<summary><b>▶ Show answer</b></summary>

**`n == length`** → returns the **first** node. Phase 1 moves `front` exactly `length` times, landing
it on `NULL` (never dereferencing it, because the `if` check happens before each step). Phase 2's
`while` is immediately false, so `back` is still at `head`. ✅

**`n == length + 1`** → returns `NULL`. On the final iteration of phase 1, `front` is already `NULL`,
the guard fires, and we return `NULL` — correctly reporting "no such node." ✅

**This is why the check goes *inside* the loop, before the step.** Putting it after the loop would let
`front->next` be evaluated on a NULL pointer first. One line's placement is the difference between
graceful handling and a segfault.
</details>

---

## 🔁 Program 4: Detect a Cycle (Floyd's Tortoise and Hare)

### 🧠 The Intuition

A **cycle** means some node's `next` points back to an earlier node, so the list has no end:

```
   [1] ──► [2] ──► [3] ──► [4]
                    ▲       │
                    └───────┘

   A normal traversal loops forever. while (temp != NULL) never becomes false.
```

**The insight:** put two runners on a circular track at different speeds. On a straight road the fast
one just leaves. On a **loop**, the fast one laps the slow one and they **meet**.

```
   Straight road:  🐇 reaches the end and exits. No meeting. → NO CYCLE
   Circular track: 🐇 gains 1 node on 🐢 per step, and eventually catches it. → CYCLE
```

Why must they meet? Once both are inside the loop, `fast` closes the gap by **exactly one node per
step**. A gap that shrinks by 1 each step, in a finite loop, must reach 0. They cannot "jump past"
each other.

### The code

```c
int hasCycle(struct Node *head)
{
    struct Node *slow = head;
    struct Node *fast = head;

    while (fast != NULL && fast->next != NULL) {
        slow = slow->next;              /* 1 step  */
        fast = fast->next->next;        /* 2 steps */

        if (slow == fast) {             /* they met */
            return 1;                   /* cycle detected */
        }
    }

    return 0;                           /* fast reached the end → no cycle */
}
```

### Line by line

| Line | Code | Plain English | Why this line exists |
|---|---|---|---|
| 3–4 | both start at `head` | "Same starting line." | |
| 6 | `while (fast != NULL && fast->next != NULL)` | "While fast can take two more steps." | Identical guard to `findMiddle`. If this loop **ends**, there's an end to reach → no cycle. |
| 7–8 | move slow 1, fast 2 | | |
| 10 | `if (slow == fast)` | "Are they standing on the **same node**?" | ⚠️ **Compare the pointers, not the data.** Two different nodes can hold equal values; only equal *addresses* prove they're the same node. |
| 11 | `return 1;` | "Cycle confirmed." | |
| 15 | `return 0;` | "Loop exited → fast found NULL → no cycle." | |

### 🗺️ Trace on a cyclic list

`1 → 2 → 3 → 4 → 5 → back to 3`

```
   ┌───────────────────────────────┐
   │                               │
   ▼                               │
  [1] ──► [2] ──► [3] ──► [4] ──► [5]
                   ▲               │
                   └───────────────┘

   step | slow | fast | met?
   -----|------|------|------
     0  |  1   |  1   | (start)
     1  |  2   |  3   | no
     2  |  3   |  5   | no
     3  |  4   |  4   | ✅ MET → cycle detected
```

At step 3: `slow` moves 3→4. `fast` moves 5→3→4. **Same node.** Return 1.

### 🗺️ Trace on a normal list

`1 → 2 → 3 → 4 → NULL`

```
   step | slow | fast        | met?
   -----|------|-------------|------
     0  |  1   |  1          | (start)
     1  |  2   |  3          | no
     2  |  3   |  NULL       | no   (fast: 3→4→NULL)
     3  |  guard: fast == NULL → EXIT LOOP → return 0
```

### 🎁 Bonus: finding *where* the cycle starts

The classic follow-up question. Once `slow` and `fast` meet, reset `slow` to `head` and move **both
one step at a time** — they meet again exactly at the cycle's entry point.

```c
struct Node *findCycleStart(struct Node *head)
{
    struct Node *slow = head, *fast = head;
    int found = 0;

    /* Phase 1: detect */
    while (fast != NULL && fast->next != NULL) {
        slow = slow->next;
        fast = fast->next->next;
        if (slow == fast) { found = 1; break; }
    }

    if (!found) return NULL;            /* no cycle */

    /* Phase 2: locate the entry point */
    slow = head;
    while (slow != fast) {
        slow = slow->next;
        fast = fast->next;
    }
    return slow;                        /* == fast, the cycle's first node */
}
```

**Why phase 2 works** (worth knowing, not worth memorizing): let `a` be the distance from head to the
cycle entry, and `b` the distance from the entry to the meeting point. It can be shown that
`a ≡ b (mod cycleLength)` — meaning a pointer starting at the head and one starting at the meeting
point, both moving one step at a time, arrive at the entry together. If an interviewer asks, saying
*"the distances are congruent modulo the cycle length"* is a perfectly good answer.

**Complexity:** O(n) time, **O(1) space** — that O(1) is why Floyd's beats the obvious "store every
visited node in a set" approach (O(n) space).

---

## 🔗 Program 5: Merge Two Sorted Lists

### 🧠 The Intuition

You have two sorted stacks of exam papers. To combine them into one sorted stack: **repeatedly take
the smaller of the two top papers.**

```
   List A:  1 → 3 → 5 → NULL
   List B:  2 → 4 → 6 → NULL

   compare 1 vs 2  →  take 1     result: 1
   compare 3 vs 2  →  take 2     result: 1 2
   compare 3 vs 4  →  take 3     result: 1 2 3
   compare 5 vs 4  →  take 4     result: 1 2 3 4
   compare 5 vs 6  →  take 5     result: 1 2 3 4 5
   A is empty      →  take all of B remaining
                                 result: 1 2 3 4 5 6   ✅
```

We don't allocate anything — we **rewire the existing nodes** into one chain.

### The code

```c
struct Node *mergeSorted(struct Node *a, struct Node *b)
{
    if (a == NULL) return b;            /* one is empty → return the other */
    if (b == NULL) return a;

    struct Node *head;
    struct Node *tail;

    /* Pick the smaller of the two first nodes as the result's head */
    if (a->data <= b->data) {
        head = a;
        a = a->next;
    } else {
        head = b;
        b = b->next;
    }
    tail = head;

    /* Repeatedly append the smaller front node */
    while (a != NULL && b != NULL) {
        if (a->data <= b->data) {
            tail->next = a;
            a = a->next;
        } else {
            tail->next = b;
            b = b->next;
        }
        tail = tail->next;              /* tail always at the end */
    }

    /* One list is exhausted — attach whatever remains of the other */
    tail->next = (a != NULL) ? a : b;

    return head;
}
```

### Line by line

| Line | Code | Plain English | Why this line exists |
|---|---|---|---|
| 3–4 | `if (a == NULL) return b;` etc. | "If either list is empty, the answer is the other one." | Handles the trivial cases and guarantees both are non-NULL below. |
| 10–17 | pick the smaller head | "Whichever list starts smaller provides the result's first node." | The head must be chosen separately because there's no `tail` yet to append to. |
| 18 | `tail = head;` | "tail tracks the end of the result." | Keeps each append O(1) — same idea as Chapter 6's `tail` pointer. |
| 21 | `while (a != NULL && b != NULL)` | "While **both** lists still have nodes." | Once either empties, comparison is meaningless. |
| 22–29 | compare and append | "Take the smaller, advance that list." | The core of the merge. |
| 30 | `tail = tail->next;` | "Move tail to the node we just appended." | Forget this and you overwrite the same link every iteration. |
| 34 | `tail->next = (a != NULL) ? a : b;` | "Attach the remainder of whichever list still has nodes." | 🔑 **The elegant finish.** The leftover is already sorted and already linked — a single pointer write appends *all* of it. |

> 📝 **`(a != NULL) ? a : b` is the ternary operator.** Read `cond ? x : y` as *"if cond then x else
> y."* It's just a compact `if`. Here: "if a still has nodes, attach a; otherwise attach b."
> (If both are NULL, `b` is NULL and `tail->next = NULL` — correctly terminating the list.)

### 🗺️ Memory during the merge

```
   ── START ──────────────────────────────────────────────────────
   a ──► [1] ──► [3] ──► [5] ──► NULL
   b ──► [2] ──► [4] ──► [6] ──► NULL


   ── head chosen: 1 <= 2, so head = [1], a advances ─────────────
   head ──► [1]
             ▲
            tail        a ──► [3] ──► [5]      b ──► [2] ──► [4] ──► [6]


   ── iter 1: 3 > 2 → append b's node ────────────────────────────
   head ──► [1] ──► [2]
                     ▲
                    tail       a ──► [3] ──► [5]      b ──► [4] ──► [6]


   ── iter 2: 3 <= 4 → append a's node ───────────────────────────
   head ──► [1] ──► [2] ──► [3]
                             ▲
                            tail    a ──► [5]     b ──► [4] ──► [6]


   ── iter 3: 5 > 4 → append b's node ────────────────────────────
   head ──► [1] ──► [2] ──► [3] ──► [4]
                                    ▲
                                   tail   a ──► [5]    b ──► [6]


   ── iter 4: 5 <= 6 → append a's node ───────────────────────────
   head ──► [1] ──► [2] ──► [3] ──► [4] ──► [5]
                                             ▲
                                            tail   a = NULL   b ──► [6]


   ── loop exits (a == NULL) ─────────────────────────────────────
   tail->next = b            (attaches [6] and anything after it)

   head ──► [1] ──► [2] ──► [3] ──► [4] ──► [5] ──► [6] ──► NULL   ✅
```

**Complexity:** O(n + m) time, **O(1) space** — no new nodes, only rewiring.

### 📝 The recursive version (short, and often what exams show)

```c
struct Node *mergeRecursive(struct Node *a, struct Node *b)
{
    if (a == NULL) return b;
    if (b == NULL) return a;

    if (a->data <= b->data) {
        a->next = mergeRecursive(a->next, b);
        return a;
    } else {
        b->next = mergeRecursive(a, b->next);
        return b;
    }
}
```

Six lines and beautiful: *"the smaller head, followed by the merge of everything else."* Uses O(n + m)
stack space, so it can overflow on huge lists — but for an exam answer it's hard to beat.

---

## 🔤 Program 6: Check if a List is a Palindrome

### 🧠 The Intuition

`1 → 2 → 3 → 2 → 1` reads the same forwards and backwards. In an array you'd use two indices moving
inward — but a singly linked list can't move backwards.

**The three-step plan:**

```
   1. Find the middle.                 1 → 2 → 3 → 2 → 1
                                                ▲

   2. Reverse the second half.         1 → 2 → 3     1 → 2 → NULL
                                                     (reversed)

   3. Compare the two halves node by node.
      1 vs 1 ✅    2 vs 2 ✅    → palindrome
```

Every piece is a program you already know: `findMiddle` (Program 2) and `reverseList` (Program 1).
**That's the real lesson of this chapter — hard problems are combinations of easy ones.**

### The code

```c
int isPalindrome(struct Node *head)
{
    if (head == NULL || head->next == NULL) {
        return 1;                       /* empty or single node → palindrome */
    }

    /* STEP 1: find the middle (slow ends on the start of the 2nd half) */
    struct Node *slow = head, *fast = head;
    while (fast->next != NULL && fast->next->next != NULL) {
        slow = slow->next;
        fast = fast->next->next;
    }
    /* slow is now the last node of the FIRST half */

    /* STEP 2: reverse the second half */
    struct Node *secondHalf = reverseList(slow->next);
    slow->next = NULL;                  /* split the list in two */

    /* STEP 3: compare */
    struct Node *p1 = head;
    struct Node *p2 = secondHalf;
    int result = 1;

    while (p1 != NULL && p2 != NULL) {  /* BOTH checks — see the note below */
        if (p1->data != p2->data) {
            result = 0;
            break;
        }
        p1 = p1->next;
        p2 = p2->next;
    }

    /* STEP 4: restore the list (polite, and often required) */
    slow->next = reverseList(secondHalf);

    return result;
}
```

### Line by line — the parts that need explaining

| Line | Code | Plain English | Why |
|---|---|---|---|
| 3 | `if (head == NULL \|\| head->next == NULL)` | "0 or 1 nodes is trivially a palindrome." | Also prevents the code below from mis-splitting. |
| 9 | `while (fast->next != NULL && fast->next->next != NULL)` | "Stop with slow on the **last node of the first half**." | 🔑 Slightly different from Program 2's condition, on purpose — here we need the node *before* the split so we can set `slow->next = NULL`. |
| 16 | `struct Node *secondHalf = reverseList(slow->next);` | "Reverse everything after slow." | Reuses Program 1 unchanged. |
| 17 | `slow->next = NULL;` | "Cut the list into two independent lists." | ⚠️ Without this, the first half still points into the reversed second half → the comparison loop never terminates properly. |
| 25 | `while (p1 != NULL && p2 != NULL)` | "Walk both halves in lockstep." | 🔑 **Both checks needed.** The two halves are not always the same length — see the trace below. |
| 26 | `if (p1->data != p2->data)` | "Mismatch → not a palindrome." | Compare **data** here, unlike cycle detection where we compare addresses. |
| 35 | `slow->next = reverseList(secondHalf);` | "Put the list back the way we found it." | ⚠️ **Often required.** A function that silently mangles its input is a bug in real code, and interviewers ask about it. |

### 🗺️ Full trace on `1 → 2 → 3 → 2 → 1`

```
   ── STEP 1: find the split point ───────────────────────────────
   [1] ──► [2] ──► [3] ──► [2] ──► [1] ──► NULL
            ▲
           slow (last node of the first half)


   ── STEP 2: reverse from slow->next ────────────────────────────
   secondHalf = reverseList([3] → [2] → [1])
              = [1] → [2] → [3] → NULL

   slow->next = NULL   →   two separate lists:

   first  : [1] ──► [2] ──► NULL
   second : [1] ──► [2] ──► [3] ──► NULL


   ── STEP 3: compare ────────────────────────────────────────────
   first  : [1] ──► [2] ──► NULL              (2 nodes)
   second : [1] ──► [2] ──► [3] ──► NULL      (3 nodes — one LONGER)

   p1=[1] p2=[1]   1 == 1 ✅
   p1=[2] p2=[2]   2 == 2 ✅
   p1=NULL         → loop exits because p1 is NULL

   result = 1  →  PALINDROME ✅
```

> ⚠️ **This is why the loop needs both NULL checks.** For an **odd**-length list, the reversed second
> half is one node **longer** than the first (it keeps the middle element). A loop written as
> `while (p2 != NULL)` would take one extra iteration and dereference a NULL `p1` → segfault.
>
> ```c
> while (p2 != NULL)                 /* 💀 crashes on ODD-length lists  */
> while (p1 != NULL && p2 != NULL)   /* ✅ correct for both parities     */
> ```
>
> A version with the weak condition passes `1 2 2 1` and crashes on `1 2 3 2 1`. **Always trace odd
> and even lengths separately** — that habit alone will catch a large fraction of your linked list
> bugs.

The extra middle node never needs comparing: it's the axis of symmetry, so it always equals itself.

**Complexity:** O(n) time, O(1) space. The naive alternatives — copy to an array, or push everything
onto a stack — are O(n) space. This is why the middle+reverse trick is the "good" answer.

---

## 🔢 Program 7: Count Nodes, Two Ways

The easiest program here, included because exams ask for **both** versions and compare them.

### Iterative

```c
int countIterative(struct Node *head)
{
    int count = 0;
    struct Node *temp = head;

    while (temp != NULL) {
        count++;
        temp = temp->next;
    }
    return count;
}
```

Straight from Chapter 5's template. O(n) time, **O(1) space.**

### Recursive

```c
int countRecursive(struct Node *head)
{
    if (head == NULL) {
        return 0;                          /* BASE CASE: empty → 0 nodes */
    }
    return 1 + countRecursive(head->next); /* me, plus however many follow */
}
```

**Read line 5 as:** *"one (myself) plus the count of everything after me."*

### 🗺️ How the recursion resolves

For `10 → 20 → 30 → NULL`:

```
   countRecursive(→10)  =  1 + countRecursive(→20)
                            └── 1 + countRecursive(→30)
                                     └── 1 + countRecursive(NULL)
                                              └── 0

   Unwinding:
     countRecursive(NULL) = 0
     countRecursive(→30)  = 1 + 0 = 1
     countRecursive(→20)  = 1 + 1 = 2
     countRecursive(→10)  = 1 + 2 = 3     ✅
```

### The comparison table (this is what exams want)

| | Iterative | Recursive |
|---|---|---|
| Time | O(n) | O(n) |
| Extra space | **O(1)** | **O(n)** — one stack frame per node |
| 1,000,000 nodes | fine | **stack overflow crash** |
| Lines of code | 8 | 4 |
| Readability | explicit | arguably more elegant |
| Which to ship | ✅ this one | only if depth is bounded |

> 💡 **The reusable exam sentence:** *"Both are O(n) in time, but recursion uses O(n) stack space
> because each call frame persists until the base case returns, so it can overflow the stack on large
> lists."* That sentence, or a version of it, earns marks on a huge number of papers.

---

<a id="program-8"></a>

## ✂️ Program 8: Remove the Nth Node from the End

Combines Program 3's gap trick with Chapter 7's `prev`/`free` discipline.

### 🧠 The Intuition

Program 3 found the nth-from-end node. To *delete* it we need the node **before** it — so open a gap of
`n + 1` instead of `n`, and `back` lands on the predecessor.

```
   Remove the 2nd from the end of  [10] [20] [30] [40] [50]

   gap of n+1 = 3:
            [10] [20] [30] [40] [50]
              B              F

   slide both until F is NULL:
            [10] [20] [30] [40] [50]  NULL
                        B              F

   B is on [30] — the node BEFORE the victim [40].
   Now it's a plain Chapter 7 delete:  B->next = victim->next;  free(victim);
```

### The code

```c
void removeNthFromEnd(struct Node **head_ref, int n)
{
    if (*head_ref == NULL || n <= 0) return;

    struct Node *front = *head_ref;
    int i;

    /* Move front n steps ahead */
    for (i = 0; i < n; i++) {
        if (front == NULL) return;          /* list shorter than n */
        front = front->next;
    }

    /* SPECIAL CASE: front is NULL → the victim IS the head */
    if (front == NULL) {
        struct Node *victim = *head_ref;
        *head_ref = (*head_ref)->next;
        free(victim);
        return;
    }

    /* Open the gap to n+1 by advancing front once more,
       moving back alongside it until front hits the end */
    struct Node *back = *head_ref;
    while (front->next != NULL) {
        front = front->next;
        back  = back->next;
    }

    /* back is now the node BEFORE the victim */
    struct Node *victim = back->next;
    back->next = victim->next;              /* UNLINK */
    free(victim);                           /* FREE   */
}
```

### Line by line

| Line | Code | Plain English | Why this line exists |
|---|---|---|---|
| 3 | `if (*head_ref == NULL \|\| n <= 0) return;` | "Reject empty list and bad n." | |
| 9–12 | move `front` n steps, checking for NULL | "Open a gap of n." | The inner `if` prevents walking off the end. |
| 15 | `if (front == NULL)` | "Did front land exactly past the end?" | 🔑 **This means the victim is the head itself** (n == length). The head has no predecessor, so it needs its own branch — exactly like Chapter 7's `deleteByValue`. |
| 16–19 | remember / unlink / free | | Chapter 7's three-step pattern. |
| 24 | `while (front->next != NULL)` | "Slide both until front is on the **last** node." | Stopping one node early is what turns the gap of `n` into an effective gap of `n+1`, putting `back` on the predecessor. |
| 30–32 | victim / unlink / free | | The standard delete. |

### 🗺️ Trace: remove the 2nd from the end of `10 → 20 → 30 → 40 → 50`

```
   ── phase 1: front takes 2 steps ───────────────────────────────
   [10] [20] [30] [40] [50]
     B         F

   front != NULL, so the victim is not the head.


   ── phase 2: slide until front->next == NULL ───────────────────
   [10] [20] [30] [40] [50]
          B         F

   [10] [20] [30] [40] [50]
               B         F     ← front->next == NULL → stop

   back is on [30]. victim = back->next = [40].  ✅


   ── unlink ─────────────────────────────────────────────────────
   [10] ──► [20] ──► [30] ─────────► [50] ──► NULL
                               [40]  ← bypassed, still held by victim

   ── free(victim) ───────────────────────────────────────────────
   [10] ──► [20] ──► [30] ──► [50] ──► NULL      ✅
```

### The edge case that catches everyone

**Remove the 1st from the end (the last node) of a one-node list `[10]`:**

```
   phase 1: i=0 → front != NULL → front = NULL   (10->next)
   check:   front == NULL → victim IS the head
            *head_ref = NULL,  free([10])

   Result: empty list.   ✅
```

**Remove the 2nd from the end of a two-node list `[10] [20]`:**

```
   phase 1: 2 steps → front = NULL
   check:   front == NULL → victim is the head [10]
            *head_ref = [20],  free([10])

   Result: [20] → NULL   ✅
```

**Whenever `n == length`, the victim is the head.** That's the single case students forget, and it's
why `**head_ref` is needed for this function at all.

**Complexity:** O(n) time, O(1) space, one pass.

---

## 🎓 Quiz Time

<details>
<summary><b>▶ Q1. In <code>reverseList</code>, why do we save <code>next = curr->next</code> before flipping?</b></summary>

Because `curr->next = prev` **destroys** the only record of where the rest of the list is. Without the
save, you reverse one link and lose everything after it — permanently.

```
   ✅ save first:      next=[2],  then [1]->next=NULL.  Still know about [2]. ✅
   💀 flip first:      [1]->next=NULL.  [2] is now unreachable. 💀
```

It's the same principle as Chapter 6's Golden Rule and Chapter 7's "save before free": **never
overwrite your only path to something you still need.**
</details>

<details>
<summary><b>▶ Q2. Why must <code>while (fast != NULL && fast->next != NULL)</code> check both?</b></summary>

Because `fast = fast->next->next` takes **two** hops, and each one can hit the end.

| Check | Catches |
|---|---|
| `fast != NULL` | fast already walked off the end (happens with **even**-length lists) |
| `fast->next != NULL` | there's no second hop available (happens with **odd**-length lists) |

Drop either one and you segfault on half your test cases. **Both are needed for the same reason:
double-stepping needs two nodes to exist.** (This is the exact trap from Chapter 5's Q3.)
</details>

<details>
<summary><b>▶ Q3. In cycle detection, why compare <code>slow == fast</code> and not <code>slow->data == fast->data</code>?</b></summary>

Because two **different** nodes can hold the same value. In `1 → 2 → 2 → 3` with no cycle at all, a
data comparison could report a false positive.

`slow == fast` compares **addresses** — it's true only when both pointers are on the literal same
node, which is the actual definition of "the fast runner lapped the slow one."

> **General principle:** identity questions use pointer comparison; value questions use data
> comparison. Cycle detection is about identity. Palindrome checking is about value.
</details>

<details>
<summary><b>▶ Q4. Why is Floyd's algorithm better than storing visited nodes in a set?</b></summary>

**Space.**

| Approach | Time | Space |
|---|---|---|
| Store every visited node, check for a repeat | O(n) | **O(n)** |
| Floyd's tortoise and hare | O(n) | **O(1)** |

Both find the cycle. Floyd's uses two pointer variables and nothing else, regardless of list size.
That's the entire reason it's famous — and it's the answer interviewers are listening for.
</details>

<details>
<summary><b>▶ Q5. Trace <code>mergeSorted</code> on <code>a = 1 → 5</code> and <code>b = 2 → 3 → 4</code>.</b></summary>

```
   head: 1 <= 2 → head = [1], a advances to [5], tail = [1]

   iter 1:  a=5, b=2   5 > 2   → append [2], b→[3], tail=[2]
   iter 2:  a=5, b=3   5 > 3   → append [3], b→[4], tail=[3]
   iter 3:  a=5, b=4   5 > 4   → append [4], b→NULL, tail=[4]
   loop exits (b == NULL)

   tail->next = (a != NULL) ? a : b   →  a, i.e. [5]

   Result:  1 → 2 → 3 → 4 → 5 → NULL   ✅
```

Note how the final line attached the *entire* remainder of `a` with one pointer write — here it's just
`[5]`, but if `a` had been `5 → 6 → 7` all three would have come along for free, already sorted and
already linked.
</details>

<details>
<summary><b>▶ Q6. Why does the palindrome check restore the list at the end?</b></summary>

Because steps 1–3 **destructively modify** the input: the second half is reversed and the list is cut
in two. A caller who passes in a list and gets it back mangled has been sabotaged by your function.

```c
slow->next = reverseList(secondHalf);   /* reverse it back and reattach */
```

In an interview this earns real credit — it shows you think about side effects, not just the return
value. And if you *can't* restore it, saying so out loud ("note that this mutates the input") is the
next best thing.
</details>

<details>
<summary><b>▶ Q7. Which of these eight programs allocate memory with <code>malloc</code>?</b></summary>

**None of them.**

Every one works by **rewiring existing pointers**. That's why they're all O(1) extra space (except the
recursive variants, which use stack space, not heap).

**This is a genuinely useful realization.** When you see one of these problems, you should not be
reaching for `malloc` — you should be asking *"which pointers do I need to move, and in what order?"*
Reaching for `malloc` in a reverse-a-list question is a signal that you haven't understood the problem.
</details>

---

## 🏆 Challenge Problems

### Challenge 1 — Reverse only the first k nodes (⭐⭐⭐ hard)

Reverse the first `k` nodes and leave the rest alone. For `1→2→3→4→5` with `k=3`, produce
`3→2→1→4→5`.

<details>
<summary><b>▶ Show answer</b></summary>

```c
struct Node *reverseFirstK(struct Node *head, int k)
{
    if (head == NULL || k <= 1) return head;

    struct Node *prev = NULL;
    struct Node *curr = head;
    struct Node *next = NULL;
    int count = 0;

    /* Reverse exactly k nodes (or fewer, if the list is shorter) */
    while (curr != NULL && count < k) {
        next = curr->next;
        curr->next = prev;
        prev = curr;
        curr = next;
        count++;
    }

    /* head is now the TAIL of the reversed section.
       Attach it to the un-reversed remainder (which curr points at). */
    head->next = curr;

    return prev;            /* prev is the new head */
}
```

**The two insights:**

1. It's the standard reverse loop with `&& count < k` bolted on.
2. **`head->next = curr` is the stitch.** After reversing, the original `head` is the *last* node of
   the reversed chunk, and `curr` points at the first un-reversed node. That single line joins the two
   pieces.

**Trace `1→2→3→4→5`, k=3:**

```
   after the loop:   prev=[3]   curr=[4]   head=[1]
   reversed chunk:   3 → 2 → 1 → NULL
   remainder:        4 → 5 → NULL

   head->next = curr   →   1 → 4

   result: 3 → 2 → 1 → 4 → 5 → NULL     ✅
```

**Follow-up you should expect:** *"now reverse every group of k."* The answer is to call this
recursively — reverse the first k, then set `head->next = reverseInGroups(curr, k)` instead of
`head->next = curr`. That's LeetCode 25, a genuinely hard problem built entirely out of this one.
</details>

### Challenge 2 — Find the intersection of two lists (⭐⭐⭐ hard)

Two lists merge at some node and share a common tail. Find the first shared node. **Return the node,
not the value** — the lists share actual nodes, not just equal data.

```
   A: 1 → 2 ──┐
              ▼
              7 → 8 → NULL
              ▲
   B: 3 → 4 ──┘
```

<details>
<summary><b>▶ Show answer</b></summary>

**Approach: equalize the lengths, then walk together.**

```c
int getLength(struct Node *head)
{
    int len = 0;
    while (head != NULL) { len++; head = head->next; }
    return len;
}

struct Node *findIntersection(struct Node *a, struct Node *b)
{
    if (a == NULL || b == NULL) return NULL;

    int lenA = getLength(a);
    int lenB = getLength(b);

    /* Advance the longer list's pointer by the difference */
    while (lenA > lenB) { a = a->next; lenA--; }
    while (lenB > lenA) { b = b->next; lenB--; }

    /* Now both are the same distance from the end — walk in lockstep */
    while (a != NULL && b != NULL) {
        if (a == b) return a;           /* POINTER comparison */
        a = a->next;
        b = b->next;
    }

    return NULL;                        /* no intersection */
}
```

**Why it works:** after the shared node, both lists are **identical** — same nodes, same length. So the
shared portion is the same distance from the end in both lists. Cancel the length difference at the
front, and the two pointers reach the intersection **simultaneously**.

```
   lenA = 4 (1,2,7,8)      lenB = 4 (3,4,7,8)      already equal

   step 1:  a=[1]  b=[3]   not the same node
   step 2:  a=[2]  b=[4]   not the same node
   step 3:  a=[7]  b=[7]   SAME NODE ✅  → return [7]
```

**Complexity:** O(n + m) time, O(1) space.

⚠️ **`if (a == b)`, not `if (a->data == b->data)`.** In the example above, if list A were `7 → 8` and
list B were a *separate* `7 → 8` with no shared nodes, a data comparison would falsely report an
intersection at the first node. Only address equality proves the lists actually share a node.

*(There's a famous two-pointer variant that avoids computing lengths: walk both, and when one hits
NULL, restart it at the other list's head. Both pointers then travel `lenA + lenB` and meet at the
intersection. Worth knowing if you enjoy that sort of thing.)*
</details>

### Challenge 3 — Sort a linked list with merge sort (⭐⭐⭐ hard)

Sort a linked list in O(n log n) time. **Merge sort is the right algorithm here** — it needs only
sequential access, which is all a linked list offers.

<details>
<summary><b>▶ Show answer</b></summary>

```c
/* Split a list into two halves. front gets the first half, back the second. */
void splitList(struct Node *head, struct Node **front, struct Node **back)
{
    struct Node *slow = head;
    struct Node *fast = head->next;         /* start fast one ahead */

    while (fast != NULL && fast->next != NULL) {
        slow = slow->next;
        fast = fast->next->next;
    }

    *front = head;
    *back  = slow->next;
    slow->next = NULL;                      /* cut the link */
}

struct Node *mergeSortList(struct Node *head)
{
    /* BASE CASE: 0 or 1 node is already sorted */
    if (head == NULL || head->next == NULL) {
        return head;
    }

    struct Node *a = NULL;
    struct Node *b = NULL;
    splitList(head, &a, &b);                /* divide  */

    a = mergeSortList(a);                   /* conquer */
    b = mergeSortList(b);

    return mergeSorted(a, b);               /* combine — Program 5! */
}
```

**How the three pieces fit:**

| Piece | What it does | Where it came from |
|---|---|---|
| `splitList` | cut the list in half | Program 2's slow/fast pointers |
| the recursion | sort each half | merge sort's divide-and-conquer |
| `mergeSorted` | combine two sorted halves | **Program 5, unchanged** |

**Why `fast = head->next` instead of `head`?** So a two-node list splits `1|1` rather than `2|0`. With
`fast = head`, `slow` would stay on node 1, `*back` would be node 2 — actually that works. But for
some lengths starting fast at `head` puts more nodes in the first half, and the recursion can fail to
shrink the problem. Starting one ahead guarantees the second half is never empty, which guarantees
termination. **This is exactly the kind of off-by-one that makes recursive list code subtle — trace it
on a 2-node and 3-node list before trusting it.**

**Complexity:** O(n log n) time. Space is O(log n) for the recursion stack — no arrays, no extra nodes.

**Why merge sort and not quicksort?** Quicksort needs random access to partition efficiently, which
linked lists don't have. Merge sort only ever walks forward, which is exactly what a linked list is
good at. **That's the answer to "why is merge sort preferred for linked lists?" — a very common exam
question.**

**Note on `**front` / `**back`:** `splitList` needs to set *two* pointers in the caller, so it takes
two `**` parameters. This is the same Chapter 6 concept — a function changing the caller's pointers —
just doubled.
</details>

---

## 📌 Chapter 8 Summary

### The two patterns behind everything

```
   ┌──────────────────────────────────────────────────────────────┐
   │  PATTERN 1 — Three-pointer rewiring (prev, curr, next)       │
   │                                                              │
   │    next = curr->next;    save before you destroy             │
   │    curr->next = prev;    rewire                              │
   │    prev = curr;          advance                             │
   │    curr = next;          advance                             │
   │                                                              │
   │  Used by: reverse, reverse-first-k, reverse-in-groups         │
   ├──────────────────────────────────────────────────────────────┤
   │  PATTERN 2 — Two pointers, different speed or fixed gap       │
   │                                                              │
   │    while (fast != NULL && fast->next != NULL) {              │
   │        slow = slow->next;                                    │
   │        fast = fast->next->next;                              │
   │    }                                                         │
   │                                                              │
   │  Used by: middle, cycle detect, nth-from-end, palindrome,     │
   │           split for merge sort                               │
   └──────────────────────────────────────────────────────────────┘
```

### Complexity summary

| Program | Time | Extra space | One pass? |
|---|---|---|---|
| Reverse (iterative) | O(n) | O(1) | ✅ |
| Reverse (recursive) | O(n) | O(n) stack | ✅ |
| Find middle | O(n) | O(1) | ✅ |
| Nth from end | O(n) | O(1) | ✅ |
| Detect cycle | O(n) | O(1) | ✅ |
| Merge two sorted | O(n+m) | O(1) | ✅ |
| Palindrome | O(n) | O(1) | ✅ |
| Count (iterative) | O(n) | O(1) | ✅ |
| Count (recursive) | O(n) | O(n) stack | ✅ |
| Remove nth from end | O(n) | O(1) | ✅ |
| Merge sort | O(n log n) | O(log n) stack | ❌ |

### Things to say in an interview

| Situation | Say this |
|---|---|
| Asked to reverse | *"Three pointers — prev, curr, next. Save the forward link before flipping. Return prev."* |
| Asked to find the middle | *"Slow/fast pointers. One pass, O(1) space."* |
| Asked about a cycle | *"Floyd's tortoise and hare. O(1) space, unlike a hash set."* |
| Asked iterative vs recursive | *"Same O(n) time, but recursion is O(n) stack space and can overflow."* |
| Asked why merge sort for lists | *"Merge sort only needs sequential access; quicksort needs random access."* |
| You mutated the input | *"Note this modifies the input list — here's how I'd restore it."* |

### ✅ Before moving on, you should be able to:

- [ ] Write iterative reverse from memory and explain why it returns `prev`
- [ ] Explain why `fast != NULL && fast->next != NULL` needs both checks
- [ ] Explain why Floyd's beats a hash set
- [ ] Say why cycle detection compares pointers but palindrome compares data
- [ ] Explain the `tail` trick in `mergeSorted` and the one-line remainder attach
- [ ] State the iterative-vs-recursive space trade-off in one sentence
- [ ] Notice that none of these programs call `malloc`

---

**Next up:** what to do when your program crashes, prints garbage, or hangs forever. Debugging is a
skill, not a talent.

[← Chapter 7: Deleting](07-deleting-a-node.md) · [Back to README](README.md) · [Next: Chapter 9 → Debugging](09-debugging-linked-lists.md)

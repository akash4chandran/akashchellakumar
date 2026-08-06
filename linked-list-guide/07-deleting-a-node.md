# Chapter 7 — Deleting a Node

⏱️ **Time: ~50 minutes** · 🎯 **Goal: read any delete function, and free memory without crashing**

[← Chapter 6: Inserting](06-inserting-a-node.md) · [Back to README](README.md) · [Next: Chapter 8 → Interview Programs](08-common-interview-programs.md)

---

> Deletion is insertion's mirror image, plus one extra responsibility: **you must give the memory
> back.** That single extra step is where all the interesting bugs live.

---

## 🧠 The Intuition

Back to the paper clip chain. You want to remove clip B.

```
   BEFORE:      [A]────[B]────[C]

   Step 1: remember where C is        (hold onto C)
   Step 2: hook A directly to C       [A]────────[C]     [B] dangling
   Step 3: throw B away               [A]────────[C]     🗑️
```

Two things could go wrong, and both are fatal:

### Problem 1 — you can't unhook B without holding A

To remove B from the chain, you have to change **A's** hook. But if you're standing at B, you have no
way to get back to A — the chain only points forward.

```
   [A] ──► [B] ──► [C]
            ▲
          you are here.  Where is A?  NO IDEA.
          A node has no "previous" pointer.
```

> 🔑 **This is why every delete function uses TWO pointers:** one walking pointer (`curr`) and one
> trailing pointer (`prev`) that stays exactly one node behind.

### Problem 2 — if you throw B away first, you lose C

```
   ❌ WRONG ORDER:
   free(B);                    [A] ──► 🗑️      [C]  ← where's C? B knew. B is gone.
   A->next = B->next;          💀 reading a freed node
```

```
   ✅ RIGHT ORDER:
   A->next = B->next;          [A] ──────────► [C]     B is bypassed but intact
   free(B);                    [A] ──────────► [C]     🗑️  now safe to destroy
```

> 🔑 **The Golden Rule of Deletion:**
> **Unlink the node FIRST. Free it LAST.**
>
> Exactly the reverse of insertion's rule, and for the same reason: never destroy the only path to
> something you still need.

---

## 🔑 New Words in This Chapter

| Word | Say it as | What it means |
|---|---|---|
| **unlink** / **bypass** | "unlink" | Making the previous node skip over the target node. The node is out of the list but still in memory. |
| `prev` | "prev" | A pointer kept one node **behind** `curr`, so we can modify `prev->next`. |
| `curr` / `temp` | "curr" | The walking pointer — the node currently being examined. |
| `free(p)` | "free p" | Return the node's memory to the heap. (Chapter 4.) |
| **use after free** | "use after free" | Reading a node you already freed. Undefined behaviour. |
| **double free** | "double free" | Freeing the same node twice. Heap corruption. |
| **dangling pointer** | "dangling pointer" | A pointer to memory that's been freed. |
| **orphaned node** | "orphan" | A node still in memory with nothing pointing to it — a leak. |
| `break` | "break" | Exit the enclosing loop immediately. |

---

## 🔬 Part 1: Delete the First Node

The easiest case — no `prev` needed, because there's nothing before the head.

```c
void deleteFirst(struct Node **head_ref)
{
    if (*head_ref == NULL) {                 /* nothing to delete */
        printf("List is already empty\n");
        return;
    }

    struct Node *temp = *head_ref;           /* 1. remember the victim */
    *head_ref = (*head_ref)->next;           /* 2. head skips over it  */
    free(temp);                              /* 3. destroy it          */
}
```

### Line by line

| Line | Code | Plain English | Why this line exists |
|---|---|---|---|
| 3 | `if (*head_ref == NULL)` | "Is the list empty?" | Deleting from an empty list must not crash. |
| 8 | `struct Node *temp = *head_ref;` | "Remember the node we're about to remove." | ⚠️ **Essential.** Once `head` moves, this is the *only* pointer left to the old first node. Without it, the node is leaked. |
| 9 | `*head_ref = (*head_ref)->next;` | "The caller's head now points to the second node." | The unlink. Note the parentheses — `->` binds tighter than `*`. |
| 10 | `free(temp);` | "Give the memory back." | Golden Rule: unlink first, free last. |

### 🗺️ Memory, step by step

```
   ── BEFORE ─────────────────────────────────────────────────────
   head ──► [10] ──► [20] ──► [30] ──► NULL


   ── STEP 1: temp = *head_ref ───────────────────────────────────
   head ──► [10] ──► [20] ──► [30] ──► NULL
             ▲
            temp        two pointers reach node 10 now


   ── STEP 2: *head_ref = (*head_ref)->next ──────────────────────
   head ──────────────► [20] ──► [30] ──► NULL

            [10] ──────►┘
             ▲
            temp        node 10 is OUT of the list, but temp still holds it.
                        Nothing is leaked, nothing is broken.


   ── STEP 3: free(temp) ─────────────────────────────────────────
   head ──► [20] ──► [30] ──► NULL      ✅

            🗑️ node 10's memory returned to the heap
```

### 💀 What happens if you get the order wrong

```c
free(*head_ref);                  /* 💀 destroy the node first */
*head_ref = (*head_ref)->next;    /* 💀 now read a freed node */
```

That second line reads `->next` from memory you no longer own. It might work today (the bytes are
often still there) and fail next week. That's the definition of undefined behaviour: **it's allowed
to appear correct**, which is why it's so dangerous.

And this version leaks:

```c
*head_ref = (*head_ref)->next;    /* head moves... */
/* ...but nobody saved the old first node → it's orphaned forever */
```

**Both bugs are avoided by the same three-line pattern: remember, unlink, free.**

---

## 🔬 Part 2: Delete the Last Node

Now we need `prev`, because we must set the *second-to-last* node's `next` to NULL.

```c
void deleteLast(struct Node **head_ref)
{
    if (*head_ref == NULL) {                 /* CASE 1: empty */
        printf("List is empty\n");
        return;
    }

    if ((*head_ref)->next == NULL) {         /* CASE 2: exactly one node */
        free(*head_ref);
        *head_ref = NULL;                    /* the list is now empty */
        return;
    }

    /* CASE 3: two or more nodes — walk to the SECOND-TO-LAST */
    struct Node *temp = *head_ref;
    while (temp->next->next != NULL) {
        temp = temp->next;
    }

    free(temp->next);                        /* destroy the last node */
    temp->next = NULL;                       /* temp is the new last  */
}
```

### Line by line

| Line | Code | Plain English | Why this line exists |
|---|---|---|---|
| 3 | `if (*head_ref == NULL)` | "Empty list?" | Nothing to delete. |
| 8 | `if ((*head_ref)->next == NULL)` | "Is there exactly one node?" | ⚠️ **Special case.** Deleting the only node means `head` must become NULL — and there's no "second-to-last" node to walk to. |
| 9–10 | `free(*head_ref); *head_ref = NULL;` | "Destroy it and empty the list." | If you skipped `*head_ref = NULL`, the caller's head would dangle. |
| 15 | `struct Node *temp = *head_ref;` | "Start walking." | |
| 16 | `while (temp->next->next != NULL)` | "While there are **two** nodes ahead of me, step." | 🔑 We stop when `temp->next` is the last node — i.e. `temp` is the *second-to-last*. Safe because CASE 2 already guaranteed at least two nodes exist. |
| 20 | `free(temp->next);` | "Destroy the last node." | |
| 21 | `temp->next = NULL;` | "temp is the new end of the list." | ⚠️ **Do not skip this.** `temp->next` is now a dangling pointer; traversal would follow it into freed memory. |

> ⚠️ **The order on lines 20–21 is unusual and worth noticing.** We free *before* nulling — that's
> fine, because we never *read* the freed node afterwards; we only overwrite `temp->next`, and `temp`
> itself is still perfectly valid. The Golden Rule forbids **reading** freed memory, not writing to a
> live node.

### 🗺️ Memory

```
   ── BEFORE ─────────────────────────────────────────────────────
   head ──► [10] ──► [20] ──► [30] ──► NULL


   ── the walk: temp = *head_ref ─────────────────────────────────
   head ──► [10] ──► [20] ──► [30] ──► NULL
             ▲
            temp    temp->next->next == node 30, not NULL → step


   ── after one step ─────────────────────────────────────────────
   head ──► [10] ──► [20] ──► [30] ──► NULL
                      ▲
                     temp   temp->next->next == NULL → stop.
                            temp is the SECOND-TO-LAST node. ✅


   ── free(temp->next) ───────────────────────────────────────────
   head ──► [10] ──► [20] ──► 🗑️
                      ▲    │
                     temp  └── temp->next is now DANGLING ⚠️


   ── temp->next = NULL ──────────────────────────────────────────
   head ──► [10] ──► [20] ──► NULL      ✅
```

### ✅ Think Before Reading the Answer

Why can't we use `while (temp->next != NULL)` here, the same condition `insertAtEnd` used?

<details>
<summary><b>▶ Show answer</b></summary>

Because that would leave `temp` standing **on** the last node — and from there we cannot reach the
node *before* it, which is the one whose `next` we need to change.

```
   while (temp->next != NULL)        →  temp lands on [30], the victim
                                        We need to modify [20]->next.
                                        Can't get back to [20]. ❌

   while (temp->next->next != NULL)  →  temp lands on [20]
                                        temp->next is [30] — the victim.
                                        temp->next = NULL works. ✅
```

**The general principle** (same as Chapter 6): choose the condition based on **where you need to be
standing when the loop stops.**

| Condition | Stops with `temp` on | Good for |
|---|---|---|
| `temp != NULL` | past the end | visiting every node |
| `temp->next != NULL` | the last node | appending, reading the last value |
| `temp->next->next != NULL` | the second-to-last node | deleting the last node |

**Each extra `->next` in the condition backs you up one node earlier.** Notice, too, that the deeper
conditions need more nodes to exist before they're safe — which is exactly why `deleteLast` has two
guard clauses before the loop.
</details>

---

## 🔬 Part 3: Delete by Value — the `prev`/`curr` dance

This is the one that shows up on every exam. Find the first node holding `key` and remove it.

```c
void deleteByValue(struct Node **head_ref, int key)
{
    if (*head_ref == NULL) {
        printf("List is empty\n");
        return;
    }

    /* CASE 1: the head itself is the victim */
    if ((*head_ref)->data == key) {
        struct Node *temp = *head_ref;
        *head_ref = (*head_ref)->next;
        free(temp);
        return;
    }

    /* CASE 2: search with a trailing pointer */
    struct Node *prev = *head_ref;
    struct Node *curr = (*head_ref)->next;

    while (curr != NULL && curr->data != key) {
        prev = curr;                 /* prev catches up */
        curr = curr->next;           /* curr moves on   */
    }

    if (curr == NULL) {              /* walked off the end */
        printf("%d not found\n", key);
        return;
    }

    prev->next = curr->next;         /* UNLINK: prev skips over curr */
    free(curr);                      /* FREE: now it's safe          */
}
```

### Line by line

| Line | Code | Plain English | Why this line exists |
|---|---|---|---|
| 3 | `if (*head_ref == NULL)` | "Empty list?" | Nothing to search. |
| 9 | `if ((*head_ref)->data == key)` | "Is the first node the one we want?" | ⚠️ **The head has no `prev`**, so it needs its own branch. This is the case students forget. |
| 10–12 | remember / unlink / free | | Identical to `deleteFirst`. |
| 17 | `struct Node *prev = *head_ref;` | "prev starts at node 1." | We already know node 1 isn't the victim. |
| 18 | `struct Node *curr = (*head_ref)->next;` | "curr starts at node 2." | `curr` is always exactly one node ahead of `prev`. |
| 20 | `while (curr != NULL && curr->data != key)` | "While there's a node here **and** it isn't the one..." | 🔑 The order of the two tests matters. `curr != NULL` must come **first** — C short-circuits `&&`, so if `curr` is NULL the second test is never evaluated. Swap them and you segfault at the end of the list. |
| 21–22 | `prev = curr; curr = curr->next;` | "Both pointers step forward together." | ⚠️ **This order is mandatory.** Reverse it and `prev` ends up equal to `curr`. |
| 25 | `if (curr == NULL)` | "Did we run out of list?" | The value isn't present. |
| 30 | `prev->next = curr->next;` | "prev now points past curr." | **The unlink.** Golden Rule step 1. |
| 31 | `free(curr);` | "Destroy the removed node." | Golden Rule step 2. |

### 🗺️ The `prev`/`curr` dance, frame by frame

Deleting `30` from `10 → 20 → 30 → 40 → NULL`:

```
   ── SETUP ──────────────────────────────────────────────────────
   head ──► [10] ──► [20] ──► [30] ──► [40] ──► NULL
             ▲        ▲
            prev     curr        curr->data (20) != 30 → keep going


   ── ITERATION 1: prev = curr; curr = curr->next ────────────────
   head ──► [10] ──► [20] ──► [30] ──► [40] ──► NULL
                      ▲        ▲
                     prev     curr    curr->data (30) == 30 → FOUND, exit loop


   ── UNLINK: prev->next = curr->next ────────────────────────────
   head ──► [10] ──► [20] ─────────────► [40] ──► NULL
                               ▲
                              curr   ← [30] is out of the list,
                             [30]       but curr still holds it. Safe.


   ── FREE: free(curr) ───────────────────────────────────────────
   head ──► [10] ──► [20] ──► [40] ──► NULL      ✅

                              🗑️ node 30 returned to the heap
```

### 🔬 Why the two pointers must move in that exact order

```c
prev = curr;          /* ✅ prev takes curr's current spot   */
curr = curr->next;    /* ✅ then curr moves ahead            */
```

```c
curr = curr->next;    /* 💀 curr moves ahead FIRST...        */
prev = curr;          /* 💀 ...so prev lands on the same node */
```

After the wrong version, `prev == curr` always. Then `prev->next = curr->next` becomes
`curr->next = curr->next` — a no-op that deletes nothing, followed by `free(curr)` which frees a node
that's **still in the list**. Instant dangling pointer inside your data structure.

```
   ✅ correct:              prev ──► [20]    curr ──► [30]
                            one apart. prev->next IS curr.

   💀 wrong order:          prev ──► [30] ◄── curr
                            same node. Unlink does nothing.
                            free() destroys a node still linked in. 💀💀
```

> 🔑 **The invariant to hold in your head:** `prev->next == curr`, at every moment. That's the entire
> point of the pair. If a line breaks that relationship, the code is wrong.

---

## 🔬 Part 4: Delete at Position

```c
void deleteAtPosition(struct Node **head_ref, int pos)
{
    if (*head_ref == NULL) {
        printf("List is empty\n");
        return;
    }

    if (pos < 1) {
        printf("Invalid position\n");
        return;
    }

    /* CASE 1: delete the head */
    if (pos == 1) {
        struct Node *temp = *head_ref;
        *head_ref = (*head_ref)->next;
        free(temp);
        return;
    }

    /* CASE 2: walk to the node BEFORE the target */
    struct Node *prev = *head_ref;
    int i;
    for (i = 1; i < pos - 1 && prev != NULL; i++) {
        prev = prev->next;
    }

    /* prev must exist, AND the node after it must exist */
    if (prev == NULL || prev->next == NULL) {
        printf("Position out of range\n");
        return;
    }

    struct Node *curr = prev->next;      /* the victim   */
    prev->next = curr->next;             /* UNLINK       */
    free(curr);                          /* FREE         */
}
```

### Line by line — the tricky parts

| Line | Code | Plain English | Why |
|---|---|---|---|
| 14 | `if (pos == 1)` | "Deleting the first node is special." | No `prev` exists for position 1. |
| 24 | `for (i = 1; i < pos - 1 && prev != NULL; i++)` | "Step until `prev` is at position `pos-1`." | Same `pos - 1` logic as Chapter 6 — we need the node **before** the victim. `&& prev != NULL` stops us walking off the end. |
| 29 | `if (prev == NULL \|\| prev->next == NULL)` | "Is `prev` real, and does a node exist after it?" | 🔑 **Two checks, both needed.** `prev == NULL` catches "the list is shorter than `pos-1`." `prev->next == NULL` catches "`prev` is the last node, so position `pos` doesn't exist." Missing either one gives a segfault. And the order matters — short-circuiting means `prev->next` is only evaluated when `prev` is non-NULL. |
| 33–35 | victim / unlink / free | | The standard three-step. |

### 🗺️ Deleting position 3 from `10 → 20 → 30 → 40`

```
   Positions:  1        2        3        4
             [10] ──► [20] ──► [30] ──► [40] ──► NULL

   To delete position 3, we must modify position 2's next.
   So prev must stop at position 2 = pos - 1.

   Loop:  for (i = 1; i < pos-1; i++)  →  for (i = 1; i < 2; i++)
     i=1:  1 < 2 → step.  prev: node1 → node2
     i=2:  2 < 2 → false. Stop. prev is at position 2. ✅

   ── curr = prev->next ──────────────────────────────────────────
             [10] ──► [20] ──► [30] ──► [40] ──► NULL
                       ▲        ▲
                      prev     curr

   ── prev->next = curr->next ────────────────────────────────────
             [10] ──► [20] ─────────────► [40] ──► NULL
                                ▲
                               curr  [30] bypassed, still held

   ── free(curr) ─────────────────────────────────────────────────
             [10] ──► [20] ──► [40] ──► NULL      ✅
```

---

## 🔬 Part 5: Delete the Entire List (`freeList`)

Every program that uses `malloc` must clean up. Here's the pattern, and it must be exactly this.

```c
void freeList(struct Node **head_ref)
{
    struct Node *curr = *head_ref;
    struct Node *nextNode;

    while (curr != NULL) {
        nextNode = curr->next;      /* 1. SAVE the next address */
        free(curr);                 /* 2. destroy this node     */
        curr = nextNode;            /* 3. move to the saved one */
    }

    *head_ref = NULL;               /* 4. the list is now empty */
}
```

### Line by line

| Line | Code | Plain English | Why this exact order |
|---|---|---|---|
| 3 | `struct Node *curr = *head_ref;` | "Start at the front." | |
| 6 | `while (curr != NULL)` | "While nodes remain..." | |
| 7 | `nextNode = curr->next;` | "**First**, remember where to go next." | ⚠️ **Must be before the `free`.** After freeing, `curr->next` is unreadable. |
| 8 | `free(curr);` | "Now destroy this node." | Safe — we saved what we needed. |
| 9 | `curr = nextNode;` | "Move to the remembered node." | |
| 12 | `*head_ref = NULL;` | "Leave the caller with an honestly empty list." | ⚠️ Without this, the caller's `head` dangles at freed memory. |

### 💀 The bug everyone writes once

```c
while (curr != NULL) {
    free(curr);
    curr = curr->next;      /* 💀 reading a node we just destroyed */
}
```

It often *appears* to work — the bytes usually survive a few microseconds. Then one day the heap
reuses that memory between the two lines and your program walks into a random address. Under
`-fsanitize=address` this is caught immediately and reported as
**"heap-use-after-free."**

### 🗺️ One iteration

```
   ── START ──────────────────────────────────────────────────────
   curr ──► [10] ──► [20] ──► [30] ──► NULL


   ── nextNode = curr->next ──────────────────────────────────────
   curr ──► [10] ──► [20] ──► [30] ──► NULL
                      ▲
                   nextNode


   ── free(curr) ─────────────────────────────────────────────────
   curr ──► 🗑️       [20] ──► [30] ──► NULL
                      ▲
                   nextNode      ← this is why we saved it


   ── curr = nextNode ────────────────────────────────────────────
                    curr ──► [20] ──► [30] ──► NULL

   ...repeat until curr == NULL, then *head_ref = NULL.
```

---

## 🔬 Complete runnable program

```c
#include <stdio.h>
#include <stdlib.h>

struct Node {
    int data;
    struct Node *next;
};

void insertAtEnd(struct Node **head_ref, int value)
{
    struct Node *newNode = malloc(sizeof(struct Node));
    if (newNode == NULL) return;
    newNode->data = value;
    newNode->next = NULL;

    if (*head_ref == NULL) { *head_ref = newNode; return; }

    struct Node *temp = *head_ref;
    while (temp->next != NULL) temp = temp->next;
    temp->next = newNode;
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

void deleteFirst(struct Node **head_ref)
{
    if (*head_ref == NULL) { printf("List is empty\n"); return; }

    struct Node *temp = *head_ref;
    *head_ref = (*head_ref)->next;
    free(temp);
}

void deleteLast(struct Node **head_ref)
{
    if (*head_ref == NULL) { printf("List is empty\n"); return; }

    if ((*head_ref)->next == NULL) {
        free(*head_ref);
        *head_ref = NULL;
        return;
    }

    struct Node *temp = *head_ref;
    while (temp->next->next != NULL) temp = temp->next;

    free(temp->next);
    temp->next = NULL;
}

void deleteByValue(struct Node **head_ref, int key)
{
    if (*head_ref == NULL) { printf("List is empty\n"); return; }

    if ((*head_ref)->data == key) {
        struct Node *temp = *head_ref;
        *head_ref = (*head_ref)->next;
        free(temp);
        return;
    }

    struct Node *prev = *head_ref;
    struct Node *curr = (*head_ref)->next;

    while (curr != NULL && curr->data != key) {
        prev = curr;
        curr = curr->next;
    }

    if (curr == NULL) { printf("%d not found\n", key); return; }

    prev->next = curr->next;
    free(curr);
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
    int i;

    for (i = 10; i <= 50; i += 10) insertAtEnd(&head, i);
    printf("Start            : ");  printList(head);

    deleteFirst(&head);
    printf("After deleteFirst: ");  printList(head);

    deleteLast(&head);
    printf("After deleteLast : ");  printList(head);

    deleteByValue(&head, 30);
    printf("After delete 30  : ");  printList(head);

    deleteByValue(&head, 99);       /* not present */
    printf("After delete 99  : ");  printList(head);

    freeList(&head);
    printf("After freeList   : ");  printList(head);

    deleteFirst(&head);             /* deleting from empty — must not crash */

    return 0;
}
```

**Output:**

```
Start            : 10 -> 20 -> 30 -> 40 -> 50 -> NULL
After deleteFirst: 20 -> 30 -> 40 -> 50 -> NULL
After deleteLast : 20 -> 30 -> 40 -> NULL
After delete 30  : 20 -> 40 -> NULL
99 not found
After delete 99  : 20 -> 40 -> NULL
After freeList   : NULL
List is empty
```

**Verify:**

```bash
gcc -g -Wall -Wextra -fsanitize=address delete.c -o delete && ./delete
```

Zero leaks, zero errors. That last `deleteFirst(&head)` on an empty list is deliberate — it proves the
guard clauses work.

---

<a id="mistakes"></a>

## ⚠️ Common Beginner Mistakes

### Mistake 1 — Freeing before unlinking

```c
free(curr);
prev->next = curr->next;      /* 💀 heap-use-after-free */
```

```c
prev->next = curr->next;      /* ✅ unlink first */
free(curr);                   /* ✅ then free    */
```

### Mistake 2 — Unlinking without freeing (a leak)

```c
prev->next = curr->next;      /* the node is out of the list... */
/* forgot free(curr);         ...but still occupying memory forever */
```

Delete 10,000 nodes this way and you've leaked 160 KB with no way to reclaim it. **Every removal
needs exactly one `free`.**

### Mistake 3 — Forgetting the head special case

```c
void deleteByValue(struct Node **head_ref, int key)
{
    struct Node *prev = NULL;
    struct Node *curr = *head_ref;

    while (curr != NULL && curr->data != key) {
        prev = curr;
        curr = curr->next;
    }
    if (curr == NULL) return;

    prev->next = curr->next;      /* 💀 if curr was the head, prev is NULL! */
    free(curr);
}
```

If the head holds the key, the loop never runs, `prev` stays `NULL`, and `prev->next` segfaults.

**Two ways to fix it.** Either give the head its own branch (as this chapter does), or handle `prev == NULL` inline:

```c
if (prev == NULL) {
    *head_ref = curr->next;       /* ✅ curr was the head */
} else {
    prev->next = curr->next;
}
free(curr);
```

The second form is more compact and is what you'll often see in real code. Both are correct — know
both, because your exam might show either.

### Mistake 4 — Moving `curr` before `prev`

```c
curr = curr->next;
prev = curr;            /* 💀 now prev == curr */
```

```c
prev = curr;            /* ✅ */
curr = curr->next;
```

**The invariant `prev->next == curr` must hold after every iteration.**

### Mistake 5 — Wrong `&&` order in the loop condition

```c
while (curr->data != key && curr != NULL)     /* 💀 */
```

At the end of the list `curr` is `NULL`, and `curr->data` is evaluated **first** → segfault. C's `&&`
short-circuits **left to right**, so the NULL check must be on the left:

```c
while (curr != NULL && curr->data != key)     /* ✅ */
```

> 💡 **General rule for the rest of your C career:** in any `&&` chain, put the safety check first.
> `if (p != NULL && p->data == x)` is safe; the reverse is a crash waiting for the right input.

### Mistake 6 — Using the pointer after freeing

```c
free(curr);
printf("Deleted %d\n", curr->data);      /* 💀 */
```

```c
int deletedValue = curr->data;           /* ✅ read it BEFORE freeing */
free(curr);
printf("Deleted %d\n", deletedValue);
```

### Mistake 7 — Not setting `*head_ref = NULL` after freeing everything

```c
freeList(&head);
printList(head);            /* 💀 head still points at freed memory */
```

With `*head_ref = NULL` in `freeList`, `printList(head)` correctly prints `NULL`. Without it, you're
walking a chain of freed nodes.

### Mistake 8 — Double free

```c
free(curr);
/* ...later, through another path... */
free(curr);                 /* 💀 heap corruption */
```

Most often caused by having two pointers to the same node and freeing through both. **Set pointers to
`NULL` after freeing** — `free(NULL)` is a legal no-op, so the second call becomes harmless.

---

## 🎓 Quiz Time

<details>
<summary><b>▶ Q1. Why do delete functions need <code>prev</code> but traversal doesn't?</b></summary>

Because deleting means **modifying the previous node's `next` field** — and a singly linked list has
no way to go backwards.

```
   [A] ──► [B] ──► [C]
            ▲
           standing here. To remove B, I must change A->next.
           But B holds no pointer to A. Dead end.
```

`prev` is a second pointer you drag along one step behind, purely so you have `A` in hand when you
reach `B`.

*(This is exactly the problem a **doubly** linked list solves — each node stores a `prev` pointer too,
so deletion needs no trailing pointer. The cost is 8 more bytes per node and twice as many pointer
updates.)*
</details>

<details>
<summary><b>▶ Q2. What are the three steps of deleting the first node?</b></summary>

```c
struct Node *temp = *head_ref;      /* 1. REMEMBER the victim */
*head_ref = (*head_ref)->next;      /* 2. UNLINK it           */
free(temp);                         /* 3. FREE it             */
```

Skip step 1 → the node is orphaned and leaked.
Do step 3 before step 2 → you read freed memory.

**Remember, unlink, free. In that order, every time.**
</details>

<details>
<summary><b>▶ Q3. Spot the bug.</b>

```c
while (curr != NULL) {
    free(curr);
    curr = curr->next;
}
```
</summary>

**Use after free.** `curr->next` is read from a node that was destroyed on the previous line.

```c
while (curr != NULL) {
    struct Node *nextNode = curr->next;   /* ✅ save first */
    free(curr);
    curr = nextNode;
}
```

This bug frequently "works" in testing — the freed bytes are usually still intact for a few
microseconds — and then fails in production or under a grader's memory checker. `-fsanitize=address`
finds it instantly.
</details>

<details>
<summary><b>▶ Q4. Trace it. What's the final list?</b>

```c
/* start: 10 -> 20 -> 30 -> 40 -> NULL */
deleteByValue(&head, 20);
deleteFirst(&head);
deleteLast(&head);
```
</summary>

**`30 → NULL`**

| Operation | List after |
|---|---|
| start | `10 → 20 → 30 → 40 → NULL` |
| `deleteByValue(20)` | `10 → 30 → 40 → NULL` |
| `deleteFirst()` | `30 → 40 → NULL` |
| `deleteLast()` | `30 → NULL` |

Worth noting: that last `deleteLast` on a two-node list takes the CASE 3 path (walk to the
second-to-last), while a `deleteLast` on the *resulting* one-node list would take the CASE 2 path
(`free` and set head to NULL). **Both paths get exercised by a short test — which is why short tests
are still valuable.**
</details>

<details>
<summary><b>▶ Q5. Why must <code>curr != NULL</code> come before <code>curr->data != key</code>?</b></summary>

Because `&&` in C **short-circuits left to right**: if the left operand is false, the right one is
never evaluated.

```c
while (curr != NULL && curr->data != key)
/*     └─ checked first. If NULL, stop here — never touch curr->data. ✅ */

while (curr->data != key && curr != NULL)
/*     └─ dereferences curr BEFORE checking it. At the end of the list, curr
          is NULL → segfault. 💀 */
```

**Safety check on the left. Always.** This applies to every `&&` involving a pointer, for the rest of
your programming life.
</details>

<details>
<summary><b>▶ Q6. What happens if you delete the only node in a list but forget <code>*head_ref = NULL</code>?</b></summary>

`head` becomes a **dangling pointer** — it still holds the freed node's address.

Then:
- `if (head == NULL)` is **false**, so your code thinks the list has a node
- `printList(head)` reads freed memory → garbage or crash
- `deleteFirst(&head)` frees it again → **double free** → heap corruption

```
   without *head_ref = NULL:      head ──► 🗑️ (freed)   "empty" checks all lie
   with    *head_ref = NULL:      head ──► ✗            everything works
```

**One line prevents three distinct catastrophic bugs.** Always null out a pointer whose target you
just freed.
</details>

<details>
<summary><b>▶ Q7. What's the time complexity of each deletion?</b></summary>

| Operation | Complexity | Why |
|---|---|---|
| delete first | **O(1)** | no traversal at all |
| delete last | **O(n)** | must walk to the second-to-last node |
| delete by value | **O(n)** | may have to search the whole list |
| delete at position k | **O(k)** | walk k−2 steps |
| free entire list | **O(n)** | one visit per node |

**Note the asymmetry with insertion:** front-insert *and* front-delete are both O(1), but appending
can be made O(1) with a `tail` pointer while deleting the last node **cannot** — you'd need the
second-to-last node, and a `tail` pointer can't walk backwards. That's a genuine limitation of
singly linked lists, and one of the strongest arguments for a doubly linked list.
</details>

---

## 🏆 Challenge Problems

<a id="challenge-delete-all"></a>

### Challenge 1 — Delete all occurrences of a value (⭐⭐ medium)

`deleteByValue` removes only the first match. Write `deleteAll(struct Node **head_ref, int key)` that
removes **every** node holding `key`. Test it on `2 → 2 → 3 → 2 → NULL` with `key = 2`.

<details>
<summary><b>▶ Show answer</b></summary>

```c
void deleteAll(struct Node **head_ref, int key)
{
    /* Step 1: strip matching nodes off the FRONT, possibly several in a row */
    while (*head_ref != NULL && (*head_ref)->data == key) {
        struct Node *temp = *head_ref;
        *head_ref = (*head_ref)->next;
        free(temp);
    }

    if (*head_ref == NULL) return;      /* the whole list matched */

    /* Step 2: now the head is safe. Walk with prev/curr. */
    struct Node *prev = *head_ref;
    struct Node *curr = (*head_ref)->next;

    while (curr != NULL) {
        if (curr->data == key) {
            prev->next = curr->next;    /* unlink */
            free(curr);                 /* free   */
            curr = prev->next;          /* ⚠️ do NOT advance prev */
        } else {
            prev = curr;                /* no match: both advance */
            curr = curr->next;
        }
    }
}
```

**Three critical details:**

1. **Step 1 is a `while`, not an `if`.** For `2 → 2 → 3`, one pass wouldn't be enough — you'd strip
   the first `2` and leave the second as the new head.

2. **After deleting, `prev` must NOT move.** `prev` is still the correct predecessor for the *new*
   `curr`. Advancing it would skip a node — and if two matches sit side by side, you'd miss the
   second one.

3. **`curr = prev->next` after freeing**, not `curr = curr->next`. `curr` was just destroyed; reading
   its `next` is use-after-free. `prev->next` holds the same address and is perfectly valid.

**Trace on `2 → 2 → 3 → 2 → NULL`, key = 2:**

| Stage | List |
|---|---|
| start | `2 → 2 → 3 → 2 → NULL` |
| step 1, pass 1 | `2 → 3 → 2 → NULL` |
| step 1, pass 2 | `3 → 2 → NULL` |
| step 1, pass 3 | head is `3`, doesn't match → exit |
| step 2: prev=`3`, curr=`2` → match, unlink+free, curr = NULL | `3 → NULL` |
| loop ends | **`3 → NULL`** ✅ |
</details>

### Challenge 2 — Delete a node given only a pointer to it (⭐⭐⭐ hard)

Classic interview question. You're given a pointer to a node in the middle of a list — **you do not
have `head`** and you cannot traverse backwards. Delete that node.

```c
void deleteGivenNode(struct Node *node);   /* no head parameter! */
```

<details>
<summary><b>▶ Show answer</b></summary>

You **cannot** actually unlink that specific node — that would require modifying the previous node's
`next`, and you can't reach it. So you cheat: **copy the next node's data into this one, then delete
the next node instead.**

```c
void deleteGivenNode(struct Node *node)
{
    if (node == NULL || node->next == NULL) {
        /* Cannot delete the LAST node this way — see the discussion below */
        return;
    }

    struct Node *nodeToFree = node->next;

    node->data = nodeToFree->data;      /* steal the next node's value */
    node->next = nodeToFree->next;      /* bypass it                  */

    free(nodeToFree);                   /* destroy it                 */
}
```

**Why this works — the illusion:**

```
   Given a pointer to the node holding 20, in  10 → 20 → 30 → 40:

   ── BEFORE ──────────────────────────────────────────
   [10] ──► [20] ──► [30] ──► [40] ──► NULL
             ▲
            node

   ── node->data = node->next->data ───────────────────
   [10] ──► [30] ──► [30] ──► [40] ──► NULL
             ▲        ▲
            node   nodeToFree

   ── node->next = nodeToFree->next ───────────────────
   [10] ──► [30] ─────────────► [40] ──► NULL
                      ▲
                  nodeToFree (orphaned)

   ── free(nodeToFree) ────────────────────────────────
   [10] ──► [30] ──► [40] ──► NULL      ✅

   From the outside, "20 was deleted." The list is exactly right.
   Physically, a DIFFERENT node was freed — but nobody can tell.
```

**Why the last node can't be handled:** if `node->next == NULL`, there is no next node to steal from,
and truly removing this one requires setting the *previous* node's `next` to NULL — which is
unreachable. The honest answer in an interview is: *"impossible for the tail without access to the
previous node or the head."* Saying that clearly is part of the correct answer.

**Complexity: O(1)** — versus O(n) for a normal search-and-delete. That's the reason this trick
exists at all.

⚠️ **Real-world caveat worth mentioning if asked:** if any *other* pointer in the program was holding
the node that got freed, it's now dangling. The trick is safe only when no external references exist
— a genuinely good thing to raise in an interview.
</details>

<a id="challenge-remove-duplicates"></a>

### Challenge 3 — Remove duplicates from a sorted list (⭐⭐⭐ hard)

Given a **sorted** list, remove duplicates so each value appears once.
`1 → 1 → 2 → 3 → 3 → 3 → 4` becomes `1 → 2 → 3 → 4`. One pass, no extra memory.

<details>
<summary><b>▶ Show answer</b></summary>

```c
void removeDuplicatesSorted(struct Node *head)
{
    if (head == NULL) return;           /* nothing to do */

    struct Node *curr = head;

    while (curr->next != NULL) {
        if (curr->data == curr->next->data) {
            struct Node *dup = curr->next;
            curr->next = dup->next;     /* bypass the duplicate */
            free(dup);
            /* ⚠️ do NOT advance curr — the NEW next might also be a duplicate */
        } else {
            curr = curr->next;          /* different value: move on */
        }
    }
}
```

**Why it works and why it's O(n):**

- The list is **sorted**, so all copies of a value are adjacent. Comparing each node to its immediate
  neighbour is enough — no nested loop, no hash set.
- **Not advancing `curr` after a deletion** is the crux. For `3 → 3 → 3`, we delete one `3`, then
  compare the same `curr` against the *new* next, and delete again.
- No `**head_ref` needed! The head can never be removed — we only ever delete `curr->next`, and
  `curr` starts at the head. That's a nice property worth noticing.

**Trace on `1 → 1 → 2 → 3 → 3 → 3 → 4`:**

| curr at | curr->next | equal? | action | list |
|---|---|---|---|---|
| 1 (#1) | 1 (#2) | yes | delete #2, stay | `1 → 2 → 3 → 3 → 3 → 4` |
| 1 | 2 | no | advance | — |
| 2 | 3 (#1) | no | advance | — |
| 3 (#1) | 3 (#2) | yes | delete, stay | `1 → 2 → 3 → 3 → 4` |
| 3 (#1) | 3 (#3) | yes | delete, stay | `1 → 2 → 3 → 4` |
| 3 | 4 | no | advance | — |
| 4 | NULL | — | loop ends | **`1 → 2 → 3 → 4`** ✅ |

**Bonus — why does `while (curr->next != NULL)` not need a `curr != NULL` guard?** Because `curr` is
never advanced past a node that exists: we either delete `curr->next` (leaving `curr` valid) or move
`curr` to a node we just confirmed is non-NULL. The early `if (head == NULL) return;` handles the only
remaining case. **Being able to argue that is what separating "it works" from "I know it works."**

*(For an **unsorted** list, duplicates aren't adjacent, so this approach fails. You'd need a nested
loop — O(n²) — or a hash set — O(n) time, O(n) space.)*
</details>

---

## 📌 Chapter 7 Summary

### The Golden Rule of Deletion

```
   ┌──────────────────────────────────────────────────────────────┐
   │                                                              │
   │   1.  REMEMBER  →  save a pointer to the victim              │
   │   2.  UNLINK    →  prev->next = curr->next                   │
   │   3.  FREE      →  free(curr)                                │
   │                                                              │
   │   Never free before unlinking.                               │
   │   Never unlink without freeing.                              │
   │                                                              │
   └──────────────────────────────────────────────────────────────┘
```

| Concept | One-line version |
|---|---|
| why `prev` exists | you must modify the previous node's `next`, and you can't go backwards |
| the invariant | `prev->next == curr`, always |
| step order | `prev = curr;` **then** `curr = curr->next;` |
| delete first | remember → `head = head->next` → free — O(1) |
| delete last | walk with `temp->next->next != NULL`, then free and NULL — O(n) |
| delete by value | `prev`/`curr` walk, **head is a special case** |
| `&&` order | NULL check on the **left** — `&&` short-circuits |
| `freeList` | save `next`, free, move. Then `*head_ref = NULL` |
| after any free | set the pointer to `NULL` |
| the three fatal bugs | use-after-free, double free, leak |

### The two Golden Rules together

| | Order |
|---|---|
| **Insert** | point the new node **outward** first, attach second |
| **Delete** | **unlink** first, free second |

Both are the same idea: **never destroy your only path to something you still need.**

### ✅ Before moving on, you should be able to:

- [ ] Explain why `prev` is necessary in a singly linked list
- [ ] State the invariant `prev->next == curr` and why it matters
- [ ] Write the `prev`/`curr` walk from memory
- [ ] Explain why the head needs a special case in `deleteByValue`
- [ ] Explain why `curr != NULL` must come first in the `&&`
- [ ] Write `freeList` from memory, in the correct order
- [ ] Name the three fatal memory bugs and how to prevent each

---

🎉 **You now know all three core operations.** Chapters 8–10 are about speed and confidence — the
classic programs, how to debug them, and the cheat sheets. **The hard part is behind you.**

[← Chapter 6: Inserting](06-inserting-a-node.md) · [Back to README](README.md) · [Next: Chapter 8 → Interview Programs](08-common-interview-programs.md)

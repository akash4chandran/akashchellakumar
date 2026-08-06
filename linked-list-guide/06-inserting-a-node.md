# Chapter 6 — Inserting a Node

⏱️ **Time: ~50 minutes** · 🎯 **Goal: read any insert function, and finally understand `struct Node **head_ref`**

[← Chapter 5: Traversing](05-traversing-a-linked-list.md) · [Back to README](README.md) · [Next: Chapter 7 → Deleting](07-deleting-a-node.md)

---

> **This is the most important chapter in the guide.** It's also where the `**` appears — the thing
> that makes people slam their laptop shut. We're going to build up to it so gently that when it
> arrives, it's obvious.

---

## 🧠 The Intuition

You have a chain of paper clips. You want to add one in the middle.

```
   BEFORE:      [A]────[B]────[C]

   Step 1: unhook B from C          [A]────[B]    [C]
   Step 2: hook the new clip to C   [A]────[B]    [N]────[C]
   Step 3: hook B to the new clip   [A]────[B]────[N]────[C]
```

**The order of steps 2 and 3 is everything.**

If you did step 3 first — hook B to N *before* N knows about C — then the moment you unhook B from C,
**you have lost C and everything after it.** Nothing points to C anymore. It's gone.

```
   ❌ WRONG ORDER:
   Step A: B->next = N     [A]────[B]────[N]        [C]  ← who points to C?
                                                     ▲     NOBODY.
                                                     │     C, D, E... all LOST.
   Step B: N->next = ???   we no longer know where C was!
```

```
   ✅ RIGHT ORDER:
   Step A: N->next = C     [A]────[B]────[C]
                                    │      ▲
                                    │  [N]─┘   N knows about C. B still knows about C too.
                                    │          Nothing is lost yet.
   Step B: B->next = N     [A]────[B]────[N]────[C]   ✅ done
```

> 🔑 **The Golden Rule of Insertion:**
> **Point the new node at the rest of the list FIRST. Only then attach it to the list.**
>
> Every insert function in every textbook obeys this rule. Once you see it, you'll spot it
> instantly — and you'll spot when it's violated.

---

## 🔑 New Words in This Chapter

| Word | Say it as | What it means |
|---|---|---|
| **insert at beginning** | "insert at head" / "push front" | New node becomes the first node. O(1) — fastest. |
| **insert at end** | "append" / "push back" | New node becomes the last node. O(n) unless you keep a `tail`. |
| **insert after** | "insert after node X" | New node goes between X and X's old next. |
| **insert at position** | "insert at index k" | New node lands at a given position, 1-based or 0-based. |
| `struct Node **head_ref` | **"pointer to a pointer to a node"** | A parameter that lets a function change the caller's `head`. The whole reason `**` exists. |
| `&head` | "address of head" | What you pass when a function wants `**head_ref`. |
| `*head_ref` | "the head pointer itself" | Dereference once to reach the caller's `head`. |
| **dummy node** / **sentinel** | "dummy node" | A fake first node used to avoid special-casing the head. Advanced; mentioned for recognition. |
| **tail** | "tail" | A pointer kept at the last node so appending is O(1). |
| O(1) | "constant time" | Same cost no matter how long the list is. |

---

## 🔬 Part 1: Insert at the Beginning — the easy one

### The idea

```
   BEFORE:
   head ──► [10] ──► [20] ──► NULL

   We want to add 5 at the front:

   AFTER:
   head ──► [5] ──► [10] ──► [20] ──► NULL
```

Two steps, in this exact order:

1. **New node points to the old first node.** (`newNode->next = head`)
2. **head points to the new node.** (`head = newNode`)

### Version A — returning the new head (simplest to read)

```c
struct Node *insertAtBeginning(struct Node *head, int value)
{
    struct Node *newNode = malloc(sizeof(struct Node));

    if (newNode == NULL) {
        printf("Memory allocation failed\n");
        return head;                  /* list unchanged */
    }

    newNode->data = value;            /* fill the payload            */
    newNode->next = head;             /* STEP 1: point at old first  */

    return newNode;                   /* STEP 2: caller updates head */
}
```

**Called like this:**

```c
head = insertAtBeginning(head, 5);    /* the assignment is essential! */
```

### Line by line

| Line | Code | Plain English | Why this line exists |
|---|---|---|---|
| 1 | `struct Node *insertAtBeginning(struct Node *head, int value)` | "Takes the current head and a value; **returns the new head**." | The return type is `struct Node *` because the head changes. |
| 3 | `struct Node *newNode = malloc(...)` | "Get heap space for one node." | The node is born (Ch 4). |
| 5–8 | `if (newNode == NULL) { return head; }` | "If allocation failed, hand back the unchanged list." | Fails gracefully instead of crashing. |
| 10 | `newNode->data = value;` | "Store the payload." | |
| 11 | `newNode->next = head;` | "**New node's next points to the old first node.**" | ⚠️ **Golden Rule step 1.** If `head` was NULL, `newNode->next` becomes NULL — which is exactly right for a one-node list. **The empty case needs no special code.** |
| 13 | `return newNode;` | "The new node is now the front — tell the caller." | Golden Rule step 2, delegated to the caller. |

### 🗺️ Memory, step by step

```
   ── START: head ──► [10] ──► [20] ──► NULL ─────────────────────

   head ┌────────┐      ┌──────┬───┐      ┌──────┬──────┐
        │ 0x1000 ├─────►│  10  │ ●─┼─────►│  20  │ NULL │
        └────────┘      └──────┴───┘      └──────┴──────┘
                          0x1000            0x2000


   ── AFTER malloc: a node exists but is not attached ────────────

   head ┌────────┐      ┌──────┬───┐      ┌──────┬──────┐
        │ 0x1000 ├─────►│  10  │ ●─┼─────►│  20  │ NULL │
        └────────┘      └──────┴───┘      └──────┴──────┘

   newNode ┌────────┐   ┌──────┬──────┐
           │ 0x3000 ├──►│  ??  │  ??  │   floating, unlinked, garbage
           └────────┘   └──────┴──────┘
                          0x3000


   ── AFTER newNode->data = 5;  newNode->next = head; ────────────

   head ┌────────┐      ┌──────┬───┐      ┌──────┬──────┐
        │ 0x1000 ├─────►│  10  │ ●─┼─────►│  20  │ NULL │
        └────────┘      └──────┴───┘      └──────┴──────┘
                           ▲ 0x1000
                           │
   newNode ┌────────┐   ┌──┴───┬────────┐
           │ 0x3000 ├──►│  5   │ 0x1000 │   ← now points into the list
           └────────┘   └──────┴────────┘
                          0x3000

   ⚠️ Notice: right now TWO pointers reach node 10 (head and newNode->next).
      Nothing is lost. This is exactly why the Golden Rule order is safe.


   ── AFTER head = newNode;  (done by the caller) ────────────────

   head ┌────────┐   ┌──────┬────────┐   ┌──────┬───┐   ┌──────┬──────┐
        │ 0x3000 ├──►│  5   │ 0x1000 ├──►│  10  │ ●─┼──►│  20  │ NULL │
        └────────┘   └──────┴────────┘   └──────┴───┘   └──────┴──────┘

   Clean picture:
   head ──► [5] ──► [10] ──► [20] ──► NULL     ✅
```

### ⚠️ The trap with Version A

```c
insertAtBeginning(head, 5);        /* 💀 return value THROWN AWAY */
```

The function did its job perfectly — created the node, linked it — and then you discarded the answer.
`head` still points at node 10. Your new node is on the heap with nothing pointing to it: **leaked
and invisible.**

```
   head ──► [10] ──► [20] ──► NULL

           [5] ──► [10]        ← the node exists, but no variable reaches it.
            ▲                     LEAKED.
            └── nobody
```

You **must** write `head = insertAtBeginning(head, 5);`.

This is such a common mistake that it motivates the alternative — Version B.

---

## 🔬 Part 2: `struct Node **head_ref` — decoded at last

Here's the version textbooks use, and the one that scares everyone:

```c
void insertAtBeginning(struct Node **head_ref, int value)
{
    struct Node *newNode = malloc(sizeof(struct Node));
    if (newNode == NULL) return;

    newNode->data = value;
    newNode->next = *head_ref;      /* STEP 1 */
    *head_ref     = newNode;        /* STEP 2 */
}
```

**Called like this:**

```c
insertAtBeginning(&head, 5);        /* note the & */
```

### Why does `**` exist? Work it out from Chapter 1

Remember this from Chapter 1?

```c
void tryToChange(int x) { x = 100; }    /* fails — x is a copy */
void reallyChange(int *x) { *x = 100; } /* works — we got the address */
```

**Identical situation, one level up.** We want the function to change `head`, and `head` is a
`struct Node *`. So:

| To change a... | The parameter must be a... | You pass |
|---|---|---|
| `int` | `int *` | `&myInt` |
| `struct Node` | `struct Node *` | `&myNode` |
| **`struct Node *`** (a pointer!) | **`struct Node **`** | **`&head`** |

**The `**` is not a new concept.** It's the *same* concept applied to a thing that happens to already
be a pointer. To change a pointer, you need a pointer to that pointer. That's it. That's the whole
mystery.

```
   ┌──────────────────────────────────────────────────────────────┐
   │  Want to change an int?      take  int *                     │
   │  Want to change a pointer?   take  pointer-to-pointer  **    │
   │                                                              │
   │  Same rule. One more star.                                   │
   └──────────────────────────────────────────────────────────────┘
```

### 🗺️ The three-box diagram — draw this one

This is the diagram that makes `**` click. `head` lives in `main`. `head_ref` lives in the function.

```
        ─── main's memory (stack) ───        ─── the heap ───

   0x9000 ┌────────────────┐
     head │     0x1000     ├──────────────► 0x1000 ┌──────┬──────┐
          └────────────────┘                       │  10  │ NULL │
                  ▲                                └──────┴──────┘
                  │
                  │  head_ref holds head's ADDRESS
                  │
   0x8000 ┌───────┴────────┐
 head_ref │     0x9000     │
          └────────────────┘
        ─── insertAtBeginning's memory (stack) ───


   Now read the expressions:

   head_ref     →  0x9000       "the address of main's head variable"
   *head_ref    →  0x1000       "main's head itself" (the pointer)
   **head_ref   →  the node     "the actual struct at 0x1000"
   (*head_ref)->data  →  10     "the first node's data"
```

| Expression | Plain English | What it is |
|---|---|---|
| `head_ref` | "the address of the caller's head variable" | a `struct Node **` |
| `*head_ref` | **"the caller's head pointer"** | a `struct Node *` |
| `*head_ref = newNode;` | **"change the caller's head to point at newNode"** | ✅ **This is the magic line** |
| `head_ref = newNode;` | "change my local copy of the address" | 💀 useless, changes nothing outside |

> 🎯 **Translate `*head_ref` to the word "head" whenever you read it.** Do that and the function
> becomes readable:
>
> ```c
> newNode->next = *head_ref;   →   "newNode->next = head"
> *head_ref     = newNode;     →   "head = newNode"
> ```
>
> Which is exactly the two Golden Rule steps. **The `**` version is doing nothing clever — it's just
> reaching across the function boundary to touch the real `head`.**

### Line by line

| Line | Code | Plain English | Why |
|---|---|---|---|
| 1 | `void insertAtBeginning(struct Node **head_ref, int value)` | "Takes **the address of** the caller's head pointer." | `void` — no return needed, we edit the original. |
| 3 | `struct Node *newNode = malloc(...)` | "Allocate a node." | |
| 4 | `if (newNode == NULL) return;` | "Bail out on failure." | Nothing was modified yet, so bailing is safe. |
| 6 | `newNode->data = value;` | "Set the payload." | |
| 7 | `newNode->next = *head_ref;` | "New node points to the **current first node**." | Golden Rule step 1. `*head_ref` *is* `head`. |
| 8 | `*head_ref = newNode;` | "**The caller's head now points to the new node.**" | Golden Rule step 2. The line that justifies the `**`. |

### 🗺️ Memory before and after

```
   ── BEFORE the call: main has head ──► [10] ──► NULL ───────────

   main:  head ┌────────┐        ┌──────┬──────┐
               │ 0x1000 ├───────►│  10  │ NULL │
               └────────┘        └──────┴──────┘
                  0x9000


   ── insertAtBeginning(&head, 5) — the function starts ──────────

   fn:  head_ref ┌────────┐
                 │ 0x9000 ├──┐   points at main's head
                 └────────┘  │
   main:  head ┌────────┐◄───┘   ┌──────┬──────┐
               │ 0x1000 ├───────►│  10  │ NULL │
               └────────┘        └──────┴──────┘


   ── after newNode->next = *head_ref; ──────────────────────────

   fn:  head_ref ──► main's head ──► [10] ──► NULL
                                      ▲
        newNode ──► ┌──────┬────────┐ │
                    │  5   │ 0x1000 ├─┘
                    └──────┴────────┘


   ── after *head_ref = newNode; ────────────────────────────────

   main:  head ┌────────┐   ┌──────┬────────┐   ┌──────┬──────┐
               │ 0x3000 ├──►│  5   │ 0x1000 ├──►│  10  │ NULL │
               └────────┘   └──────┴────────┘   └──────┴──────┘

   The function returns. head_ref and newNode vanish (they were on the
   stack), but MAIN'S HEAD WAS PERMANENTLY CHANGED.  ✅

   main: head ──► [5] ──► [10] ──► NULL
```

### Version A vs Version B — which will you see?

| | Version A (return new head) | Version B (`**head_ref`) |
|---|---|---|
| Signature | `struct Node *insert(struct Node *head, int v)` | `void insert(struct Node **head_ref, int v)` |
| Call | `head = insert(head, 5);` | `insert(&head, 5);` |
| Easier to read | ✅ | ❌ |
| Easier to *misuse* | ⚠️ yes (forget the assignment → leak) | ✅ no |
| In textbooks / exams | common | **very common** |

**You must be able to read both.** Version A is friendlier; Version B is what your exam paper will
show you. They do identical work.

---

## 🔬 Part 3: Insert at the End (append)

### The idea

```
   BEFORE:  head ──► [10] ──► [20] ──► NULL

   AFTER:   head ──► [10] ──► [20] ──► [30] ──► NULL
```

To attach at the end, you must **find** the end first — which means traversing. Note the loop
condition:

```c
void insertAtEnd(struct Node **head_ref, int value)
{
    struct Node *newNode = malloc(sizeof(struct Node));
    if (newNode == NULL) return;

    newNode->data = value;
    newNode->next = NULL;              /* it will be the last node */

    /* CASE 1: the list is empty */
    if (*head_ref == NULL) {
        *head_ref = newNode;
        return;
    }

    /* CASE 2: walk to the last node */
    struct Node *temp = *head_ref;
    while (temp->next != NULL) {       /* stop AT the last node */
        temp = temp->next;
    }

    temp->next = newNode;              /* attach */
}
```

### Line by line

| Line | Code | Plain English | Why this line exists |
|---|---|---|---|
| 7 | `newNode->next = NULL;` | "This node will be the end." | The new tail must terminate the list. |
| 10 | `if (*head_ref == NULL)` | "Is the list empty?" | ⚠️ **Required.** Line 17 would dereference NULL otherwise. |
| 11 | `*head_ref = newNode;` | "Then the new node IS the list." | The only node, so it's also the head. |
| 12 | `return;` | "Done — don't fall into the walking code." | Without this you'd walk from a node you just handled. |
| 16 | `struct Node *temp = *head_ref;` | "Start walking from the front." | Never walk with `head` (Ch 5). |
| 17 | `while (temp->next != NULL)` | "While there's a node **after** me, move on." | 🔑 **This is why `temp->next != NULL` is the right condition here.** We need to stop **on** the last node, holding it, so we can modify its `next`. |
| 18 | `temp = temp->next;` | "Step right." | |
| 21 | `temp->next = newNode;` | "The old last node now points to the new node." | The attachment. |

> 🎯 **Compare the two loop conditions — this is the crux of reading linked list code:**
>
> | Condition | Where you end up | Use it for |
> |---|---|---|
> | `while (temp != NULL)` | past the end, `temp == NULL` | visiting every node (print, count, sum) |
> | `while (temp->next != NULL)` | **on** the last node | modifying the last node (append, delete last) |
>
> If you used `while (temp != NULL)` here, `temp` would be `NULL` at the end and `temp->next = newNode`
> would segfault. **The condition is chosen to leave you standing where you need to be.**

### 🗺️ Memory

```
   ── BEFORE ─────────────────────────────────────────────────────
   head ──► [10] ──► [20] ──► NULL


   ── after malloc + fill: newNode floats free ───────────────────
   head ──► [10] ──► [20] ──► NULL

   newNode ──► [30 | NULL]


   ── the walk: temp = *head_ref ─────────────────────────────────
   head ──► [10] ──► [20] ──► NULL
             ▲
            temp     temp->next != NULL?  YES → step


   ── after one step ─────────────────────────────────────────────
   head ──► [10] ──► [20] ──► NULL
                      ▲
                     temp    temp->next != NULL?  NO → stop.
                             We are standing ON the last node. ✅


   ── after temp->next = newNode ─────────────────────────────────
   head ──► [10] ──► [20] ──► [30] ──► NULL     ✅
                      ▲        ▲
                     temp    newNode
```

### 💡 The O(n) problem, and the `tail` fix

`insertAtEnd` walks the whole list every single time. Building a 1,000-node list this way costs
1 + 2 + 3 + ... + 1000 ≈ **500,000 steps** — O(n²).

The fix: keep a second pointer at the end.

```c
void appendFast(struct Node **head_ref, struct Node **tail_ref, int value)
{
    struct Node *newNode = malloc(sizeof(struct Node));
    if (newNode == NULL) return;

    newNode->data = value;
    newNode->next = NULL;

    if (*head_ref == NULL) {           /* empty list */
        *head_ref = newNode;
        *tail_ref = newNode;           /* the only node is both head and tail */
    } else {
        (*tail_ref)->next = newNode;   /* attach after the current tail */
        *tail_ref = newNode;           /* the new node IS the tail now  */
    }
}
```

**No traversal.** O(1) per append, O(n) to build the whole list.

> ⚠️ **Note the parentheses in `(*tail_ref)->next`.** They are **required**. `->` binds tighter than
> `*`, so `*tail_ref->next` would be read as `*(tail_ref->next)` — the wrong thing entirely. The
> parentheses force the dereference to happen first. This is the same precedence lesson as Chapter 2's
> `(*p).roll`.

---

## 🔬 Part 4: Insert After a Given Node

```c
void insertAfter(struct Node *prevNode, int value)
{
    if (prevNode == NULL) {
        printf("Previous node cannot be NULL\n");
        return;
    }

    struct Node *newNode = malloc(sizeof(struct Node));
    if (newNode == NULL) return;

    newNode->data = value;
    newNode->next = prevNode->next;    /* STEP 1: point at the rest */
    prevNode->next = newNode;          /* STEP 2: attach            */
}
```

### Line by line

| Line | Code | Plain English | Why |
|---|---|---|---|
| 3 | `if (prevNode == NULL)` | "Was I given a real node?" | Otherwise line 12 crashes. |
| 12 | `newNode->next = prevNode->next;` | "New node points to whatever came after prevNode." | ⚠️ **Golden Rule step 1.** Save the rest of the list *before* overwriting the link. |
| 13 | `prevNode->next = newNode;` | "prevNode now points to the new node." | Golden Rule step 2. |

**Note: no `**head_ref` needed here**, because inserting after an existing node can never change
`head`. Only operations that might touch the *first* node need `**`. That's a useful reading signal:
**if you see `**head_ref`, the function can change the front of the list.**

### 🗺️ Memory — the two-step dance

```
   ── BEFORE ────────────────────────────────────────────────────
   head ──► [10] ──► [20] ──► [30] ──► NULL
                      ▲
                   prevNode        we want 25 between 20 and 30


   ── STEP 1: newNode->next = prevNode->next ────────────────────
   head ──► [10] ──► [20] ──► [30] ──► NULL
                      ▲        ▲
                   prevNode    │
                               │
        newNode ──► [25 | ●]───┘

   Two pointers now reach node 30 (prevNode->next and newNode->next).
   NOTHING IS LOST. This is the safe intermediate state.


   ── STEP 2: prevNode->next = newNode ──────────────────────────
   head ──► [10] ──► [20] ──► [25] ──► [30] ──► NULL     ✅
                      ▲        ▲
                   prevNode  newNode
```

### 💀 What happens with the WRONG order

```
   ── WRONG STEP 1: prevNode->next = newNode ────────────────────
   head ──► [10] ──► [20] ──► [25 | ??]

                              [30] ──► NULL
                               ▲
                               │
                          NOBODY POINTS HERE.

   ── WRONG STEP 2: newNode->next = prevNode->next ──────────────
              = newNode itself!  →  [25] points to [25]  →  💀 INFINITE LOOP

   Result: node 30 is leaked forever, AND your list now contains a cycle.
           printList() never terminates.
```

Two catastrophic bugs from swapping two lines. **This is why the Golden Rule matters.**

---

## 🔬 Part 5: Insert at Position (the exam favourite)

Insert so the new node ends up at position `pos`, counting from 1.

```c
void insertAtPosition(struct Node **head_ref, int value, int pos)
{
    if (pos < 1) {
        printf("Invalid position\n");
        return;
    }

    struct Node *newNode = malloc(sizeof(struct Node));
    if (newNode == NULL) return;
    newNode->data = value;

    /* CASE 1: inserting at the front is a different job */
    if (pos == 1) {
        newNode->next = *head_ref;
        *head_ref     = newNode;
        return;
    }

    /* CASE 2: walk to the node JUST BEFORE the target position */
    struct Node *temp = *head_ref;
    int i;
    for (i = 1; i < pos - 1 && temp != NULL; i++) {
        temp = temp->next;
    }

    if (temp == NULL) {                 /* position is beyond the list */
        printf("Position out of range\n");
        free(newNode);                  /* don't leak the unused node! */
        return;
    }

    newNode->next = temp->next;         /* STEP 1 */
    temp->next    = newNode;            /* STEP 2 */
}
```

### Line by line

| Line | Code | Plain English | Why |
|---|---|---|---|
| 3 | `if (pos < 1)` | "Reject nonsense positions." | Position 0 or −5 is meaningless in 1-based counting. |
| 13 | `if (pos == 1)` | "Front insertion is special." | ⚠️ It's the only case that changes `head`. There is no "node before position 1." |
| 14–15 | (the two Golden Rule steps) | | Identical to `insertAtBeginning`. |
| 20 | `struct Node *temp = *head_ref;` | "Start at node 1." | |
| 22 | `for (i = 1; i < pos - 1 && temp != NULL; i++)` | "Step until `temp` is at position `pos - 1`." | 🔑 We need the node **before** the target, because we must edit *its* `next`. The `&& temp != NULL` guard prevents walking off the end. |
| 26 | `if (temp == NULL)` | "Did we run out of list?" | E.g. `pos = 10` in a 3-node list. |
| 28 | `free(newNode);` | "Release the node we can't use." | ⚠️ **Easy to forget — a textbook leak.** We allocated before we knew the position was valid. |
| 32–33 | (the two Golden Rule steps) | | Same dance as `insertAfter`. |

### 🧠 Why `pos - 1`? Count it out

To insert at position 3, the new node needs to sit **between** positions 2 and 3. So we must be
holding the node at position **2** — that's `pos - 1`.

```
   Positions:      1        2        3        4
                 [10] ──► [20] ──► [30] ──► [40]

   Insert 25 at position 3:
     • need to modify node at position 2 (that's pos-1 = 2)
     • temp must stop there

   Loop: for (i = 1; i < pos-1; i++)   →   for (i = 1; i < 2; i++)
     i=1: 1 < 2 → step. temp moves from node 1 to node 2.
     i=2: 2 < 2 → false. Stop. temp is on node 2. ✅  (one step taken)

   Then:  newNode->next = temp->next   →  25 points to 30
          temp->next    = newNode      →  20 points to 25

   Result:       1        2        3        4        5
               [10] ──► [20] ──► [25] ──► [30] ──► [40]   ✅
```

> 💡 **The universal off-by-one check:** to insert *at* position `k`, you need the node at position
> `k-1`, which means taking `k-2` steps from the head. Write the tiny table above on your exam paper
> before you write the loop. It takes 20 seconds and eliminates the most common source of lost marks.

---

## 🔬 Complete runnable program

```c
#include <stdio.h>
#include <stdlib.h>

struct Node {
    int data;
    struct Node *next;
};

void insertAtBeginning(struct Node **head_ref, int value)
{
    struct Node *newNode = malloc(sizeof(struct Node));
    if (newNode == NULL) return;

    newNode->data = value;
    newNode->next = *head_ref;
    *head_ref     = newNode;
}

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

void insertAfter(struct Node *prevNode, int value)
{
    if (prevNode == NULL) return;

    struct Node *newNode = malloc(sizeof(struct Node));
    if (newNode == NULL) return;

    newNode->data  = value;
    newNode->next  = prevNode->next;
    prevNode->next = newNode;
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

void freeList(struct Node **head_ref)
{
    struct Node *temp = *head_ref;
    while (temp != NULL) {
        struct Node *nextNode = temp->next;
        free(temp);
        temp = nextNode;
    }
    *head_ref = NULL;               /* leave the caller with an empty list */
}

int main(void)
{
    struct Node *head = NULL;       /* start with an EMPTY list */

    printf("Empty list        : ");  printList(head);

    insertAtEnd(&head, 10);
    printf("After append 10   : ");  printList(head);

    insertAtEnd(&head, 20);
    printf("After append 20   : ");  printList(head);

    insertAtBeginning(&head, 5);
    printf("After prepend 5   : ");  printList(head);

    insertAfter(head->next, 15);    /* head->next is the node holding 10 */
    printf("After 15 after 10 : ");  printList(head);

    freeList(&head);
    printf("After freeList    : ");  printList(head);

    return 0;
}
```

**Output:**

```
Empty list        : NULL
After append 10   : 10 -> NULL
After append 20   : 10 -> 20 -> NULL
After prepend 5   : 5 -> 10 -> 20 -> NULL
After 15 after 10 : 5 -> 10 -> 15 -> 20 -> NULL
After freeList    : NULL
```

**Verify no leaks:**

```bash
gcc -g -Wall -Wextra -fsanitize=address insert.c -o insert && ./insert
```

---

<a id="mistakes"></a>

## ⚠️ Common Beginner Mistakes

### Mistake 1 — Wrong order (the Golden Rule violation)

```c
prevNode->next = newNode;          /* 💀 */
newNode->next  = prevNode->next;   /* now points to itself → cycle */
```

**Result:** the rest of the list is leaked, and `newNode->next == newNode`, so any traversal loops
forever. **Always: point the new node outward first.**

### Mistake 2 — Throwing away the returned head

```c
insertAtBeginning(head, 5);        /* 💀 Version A, return value ignored */
head = insertAtBeginning(head, 5); /* ✅ */
```

### Mistake 3 — Forgetting `&` with the `**` version

```c
insertAtBeginning(head, 5);        /* 💀 passing a Node*, function wants Node** */
insertAtBeginning(&head, 5);       /* ✅ */
```

The compiler warns: *"incompatible pointer type."* **That warning is the bug — don't ignore it.**

### Mistake 4 — Forgetting the parentheses

```c
*tail_ref->next = newNode;        /* 💀 parsed as *(tail_ref->next) */
(*tail_ref)->next = newNode;      /* ✅ */
```

### Mistake 5 — No empty-list check in `insertAtEnd`

```c
struct Node *temp = *head_ref;
while (temp->next != NULL) { ... }    /* 💀 if the list is empty, temp is NULL */
```

Every function that starts by dereferencing `head` needs `if (*head_ref == NULL)` first.

### Mistake 6 — Assigning to `head_ref` instead of `*head_ref`

```c
head_ref = newNode;         /* 💀 changes the local copy of an address. No effect. */
*head_ref = newNode;        /* ✅ changes the caller's head */
```

This is Chapter 1's `p = 10` vs `*p = 10` mistake, one level deeper. **Count the stars.**

### Mistake 7 — Leaking on the error path

```c
if (temp == NULL) {
    printf("Position out of range\n");
    return;                 /* 💀 newNode was malloc'd and is now unreachable */
}
```

```c
if (temp == NULL) {
    printf("Position out of range\n");
    free(newNode);          /* ✅ */
    return;
}
```

> 💡 **Better still: validate before you allocate.** If you check the position first and only
> `malloc` once you know the insert will succeed, there's no cleanup to forget. Fewer error paths
> means fewer chances to leak.

### Mistake 8 — Forgetting `newNode->next` entirely

```c
newNode->data = value;
/* forgot newNode->next = ...anything */
temp->next = newNode;         /* 💀 the list now ends in garbage */
```

`malloc` leaves garbage. `printList` follows it into nowhere. **Every new node needs both fields
set.**

---

## 🎓 Quiz Time

<details>
<summary><b>▶ Q1. Why must <code>newNode->next = head;</code> come before <code>head = newNode;</code>?</b></summary>

Because after `head = newNode`, the address of the old first node is **gone**. `head` no longer
remembers it, and nothing else ever did.

```
   Wrong order:
     head = newNode;             head ──► [5 | ??]      [10] ──► [20]
                                                         ▲
                                                    unreachable — LEAKED
     newNode->next = head;       →  newNode->next = newNode  →  cycle!
```

Doing it in the right order means node 10 has two pointers to it briefly, and losing one is harmless.
**Golden Rule: link outward first, attach second.**
</details>

<details>
<summary><b>▶ Q2. What is <code>*head_ref</code>, in plain English?</b></summary>

**The caller's `head` pointer itself.**

- `head_ref` = the *address of* the caller's head variable
- `*head_ref` = the caller's head variable (a `struct Node *`)
- `*head_ref = newNode;` = "make the caller's head point at newNode"

**Reading trick:** every time you see `*head_ref`, substitute the word **"head"** in your head. The
function immediately becomes readable.
</details>

<details>
<summary><b>▶ Q3. Why does <code>insertAfter</code> not need <code>**head_ref</code>?</b></summary>

Because inserting *after* an existing node can never change which node is first. `head` is untouched,
so there's nothing to write back.

**Useful reading heuristic:**

| Signature | What it tells you |
|---|---|
| `void f(struct Node *head, ...)` | this function will **not** change the front of the list |
| `void f(struct Node **head_ref, ...)` | this function **might** change the front of the list |
| `struct Node *f(struct Node *head, ...)` | same, but returns the new head instead |

You can often guess what a function does from its signature alone.
</details>

<details>
<summary><b>▶ Q4. Trace this. What's the final list?</b>

```c
struct Node *head = NULL;
insertAtBeginning(&head, 1);
insertAtBeginning(&head, 2);
insertAtEnd(&head, 3);
insertAtBeginning(&head, 4);
```
</summary>

**`4 → 2 → 1 → 3 → NULL`**

| Operation | List after |
|---|---|
| start | `NULL` (empty) |
| `insertAtBeginning(1)` | `1 → NULL` |
| `insertAtBeginning(2)` | `2 → 1 → NULL` |
| `insertAtEnd(3)` | `2 → 1 → 3 → NULL` |
| `insertAtBeginning(4)` | `4 → 2 → 1 → 3 → NULL` |

Notice how repeated front-insertion produces **reverse** order (`2, 1` from inserting 1 then 2). This
is why front-insertion is sometimes called *push* — it behaves like a stack. That property is the
basis of one of the reverse-a-list techniques in [Chapter 8](08-common-interview-programs.md).
</details>

<details>
<summary><b>▶ Q5. Spot the bug.</b>

```c
void insertAtEnd(struct Node **head_ref, int value)
{
    struct Node *newNode = malloc(sizeof(struct Node));
    newNode->data = value;
    newNode->next = NULL;

    struct Node *temp = *head_ref;
    while (temp->next != NULL) {
        temp = temp->next;
    }
    temp->next = newNode;
}
```
</summary>

**Two bugs:**

1. **No empty-list check.** If `*head_ref == NULL`, then `temp` is `NULL` and `temp->next` on line 8
   segfaults immediately. The very first insertion into a new list crashes.
2. **No `malloc` NULL check.** If allocation fails, `newNode->data` on line 4 crashes.

```c
void insertAtEnd(struct Node **head_ref, int value)
{
    struct Node *newNode = malloc(sizeof(struct Node));
    if (newNode == NULL) return;                 /* fix 2 */

    newNode->data = value;
    newNode->next = NULL;

    if (*head_ref == NULL) {                     /* fix 1 */
        *head_ref = newNode;
        return;
    }

    struct Node *temp = *head_ref;
    while (temp->next != NULL) temp = temp->next;
    temp->next = newNode;
}
```

**The empty list is the #1 untested case in student code.** Always ask: *"what if the list has zero
nodes? One node?"*
</details>

<details>
<summary><b>▶ Q6. In <code>insertAtEnd</code>, why <code>while (temp->next != NULL)</code> and not <code>while (temp != NULL)</code>?</b></summary>

Because we need to **modify the last node's `next` field**, which means we must still be *holding*
the last node when the loop stops.

```
   while (temp != NULL)          →  ends with temp == NULL
                                    temp->next = newNode  →  💀 SEGFAULT

   while (temp->next != NULL)    →  ends with temp on the LAST node
                                    temp->next = newNode  →  ✅ correct
```

**The general principle:** choose the loop condition based on *where you need to be standing when it
stops.* Visiting every node → `temp != NULL`. Modifying the last node → `temp->next != NULL`. This
one idea explains most linked list loop conditions you'll ever read.
</details>

<details>
<summary><b>▶ Q7. What's the time complexity of each insertion?</b></summary>

| Operation | Complexity | Why |
|---|---|---|
| insert at beginning | **O(1)** | two pointer writes, no traversal |
| insert at end (no `tail`) | **O(n)** | must walk to the last node |
| insert at end (with `tail`) | **O(1)** | you already know where the end is |
| insert after a given node | **O(1)** | you're already there |
| insert at position k | **O(k)** | must walk k−2 steps |

**This is the whole selling point of linked lists.** An array insertion at the front is O(n) — every
element shifts. A linked list front-insertion is O(1) — two writes, done. That single property is why
linked lists exist.
</details>

---

## 🏆 Challenge Problems

### Challenge 1 — Insert in sorted order (⭐⭐ medium)

Write `void insertSorted(struct Node **head_ref, int value)` that keeps the list in ascending order
at all times.

<details>
<summary><b>▶ Show answer</b></summary>

```c
void insertSorted(struct Node **head_ref, int value)
{
    struct Node *newNode = malloc(sizeof(struct Node));
    if (newNode == NULL) return;
    newNode->data = value;
    newNode->next = NULL;

    /* CASE 1: empty list, OR the new value belongs at the front */
    if (*head_ref == NULL || (*head_ref)->data >= value) {
        newNode->next = *head_ref;
        *head_ref     = newNode;
        return;
    }

    /* CASE 2: walk while the NEXT node is still smaller than value */
    struct Node *temp = *head_ref;
    while (temp->next != NULL && temp->next->data < value) {
        temp = temp->next;
    }

    newNode->next = temp->next;      /* Golden Rule step 1 */
    temp->next    = newNode;         /* Golden Rule step 2 */
}
```

**Three things to study:**

1. **The combined front condition.** `*head_ref == NULL || (*head_ref)->data >= value` handles both
   "empty list" and "smallest value so far" with one branch — and C's `||` **short-circuits**, so if
   the list is empty the second half is never evaluated. That's what keeps it from crashing. Order
   matters: swap the two halves and it segfaults on an empty list.

2. **`temp->next->data < value`** — we look *one node ahead* because we need to stop **before** the
   insertion point (we must hold the node whose `next` we're changing). Note the `temp->next != NULL`
   guard comes first, again relying on short-circuit.

3. **The `>=` vs `>` choice** decides where duplicates land. With `>=`, a new equal value goes
   *before* the existing one; with `>`, after. Either is fine — but know which you wrote.

**Test:** insert 30, 10, 20, 5, 40 in that order → `5 → 10 → 20 → 30 → 40 → NULL`
</details>

<a id="challenge-build-from-array"></a>

### Challenge 2 — Build a list from an array (⭐⭐ medium)

Write `struct Node *buildList(int arr[], int n)` that returns a list with the array's values **in the
same order**, in O(n) total.

<details>
<summary><b>▶ Show answer</b></summary>

**Approach A — forward with a `tail` pointer (clearest, O(n)):**

```c
struct Node *buildList(int arr[], int n)
{
    struct Node *head = NULL;
    struct Node *tail = NULL;
    int i;

    for (i = 0; i < n; i++) {
        struct Node *newNode = malloc(sizeof(struct Node));
        if (newNode == NULL) break;          /* out of memory: keep what we have */
        newNode->data = arr[i];
        newNode->next = NULL;

        if (head == NULL) {
            head = newNode;
            tail = newNode;
        } else {
            tail->next = newNode;
            tail       = newNode;
        }
    }
    return head;
}
```

**Approach B — backwards with front-insertion (clever, also O(n)):**

```c
struct Node *buildList(int arr[], int n)
{
    struct Node *head = NULL;
    int i;

    for (i = n - 1; i >= 0; i--) {           /* walk the array BACKWARDS */
        struct Node *newNode = malloc(sizeof(struct Node));
        if (newNode == NULL) break;
        newNode->data = arr[i];
        newNode->next = head;                /* front-insert */
        head = newNode;
    }
    return head;
}
```

Front-insertion reverses order, so reading the array backwards un-reverses it. Two negatives make a
positive. Approach B needs no `tail` and no empty-list branch — many people find it more elegant.

**What NOT to do:**

```c
for (i = 0; i < n; i++) insertAtEnd(&head, arr[i]);   /* 💀 O(n²) */
```

Correct output, but it re-walks the entire list on every insertion. For n = 10,000 that's 50 million
steps instead of 10,000.
</details>

### Challenge 3 — Insert at position, from scratch, all edge cases (⭐⭐⭐ hard)

Write `insertAtPosition` yourself and verify it against **every** edge case in the table below,
without peeking.

| # | Situation | Expected behaviour |
|---|---|---|
| 1 | empty list, pos = 1 | becomes a one-node list |
| 2 | empty list, pos = 5 | error, no leak |
| 3 | pos = 1 on a non-empty list | new node becomes the head |
| 4 | pos in the middle | inserted correctly |
| 5 | pos = length + 1 (just past the end) | appended |
| 6 | pos = length + 2 or more | error, no leak |
| 7 | pos = 0 or negative | error, no leak |

<details>
<summary><b>▶ Show answer</b></summary>

```c
void insertAtPosition(struct Node **head_ref, int value, int pos)
{
    if (pos < 1) {                                  /* case 7 */
        printf("Invalid position\n");
        return;
    }

    /* Case 1 & 3: position 1 always means "become the new head" */
    if (pos == 1) {
        struct Node *newNode = malloc(sizeof(struct Node));
        if (newNode == NULL) return;
        newNode->data = value;
        newNode->next = *head_ref;                  /* NULL if empty — fine */
        *head_ref     = newNode;
        return;
    }

    /* pos >= 2, so we need the node at pos-1 to exist. */
    struct Node *temp = *head_ref;                  /* NULL if list is empty */
    int i;
    for (i = 1; i < pos - 1 && temp != NULL; i++) {
        temp = temp->next;
    }

    if (temp == NULL) {                             /* cases 2 & 6 */
        printf("Position out of range\n");
        return;                                     /* nothing allocated yet ✅ */
    }

    struct Node *newNode = malloc(sizeof(struct Node));
    if (newNode == NULL) return;
    newNode->data = value;
    newNode->next = temp->next;                     /* case 5: NULL → appends */
    temp->next    = newNode;
}
```

**The key design decision:** `malloc` happens **after** all validation. That's why there's no
`free(newNode)` cleanup path — an impossible leak beats a remembered one.

**Walking through the cases:**

| # | Path taken | Result |
|---|---|---|
| 1 | `pos == 1`, `*head_ref` is NULL → `newNode->next = NULL` | ✅ one-node list |
| 2 | `pos = 5`, `temp` starts NULL, loop doesn't run, `temp == NULL` | ✅ error, no leak |
| 3 | `pos == 1` branch | ✅ new head |
| 4 | loop stops at `pos-1`, two-step insert | ✅ correct |
| 5 | `temp` is the last node, `temp->next` is NULL, so `newNode->next = NULL` | ✅ appended |
| 6 | loop hits NULL before finishing | ✅ error, no leak |
| 7 | `pos < 1` guard | ✅ error, no leak |

**Test harness:**

```c
int main(void)
{
    struct Node *head = NULL;

    insertAtPosition(&head, 10, 1);   printList(head);  /* 10 -> NULL */
    insertAtPosition(&head, 30, 2);   printList(head);  /* 10 -> 30 -> NULL */
    insertAtPosition(&head, 20, 2);   printList(head);  /* 10 -> 20 -> 30 -> NULL */
    insertAtPosition(&head,  5, 1);   printList(head);  /* 5 -> 10 -> 20 -> 30 -> NULL */
    insertAtPosition(&head, 99, 6);   printList(head);  /* appended: ... -> 99 -> NULL */
    insertAtPosition(&head, 77, 99);  printList(head);  /* error, unchanged */
    insertAtPosition(&head, 66,  0);  printList(head);  /* error, unchanged */

    freeList(&head);
    return 0;
}
```

Run it under `-fsanitize=address`. Zero leaks, zero errors. **If your version passes all seven, you
can write production-quality insert code.** 🎉
</details>

---

## 📌 Chapter 6 Summary

### The Golden Rule

```
   ┌──────────────────────────────────────────────────────────────┐
   │                                                              │
   │   1.  newNode->next = <the rest of the list>                 │
   │   2.  <the thing before it>->next = newNode                  │
   │                                                              │
   │   ALWAYS in that order. Swapping them loses the list         │
   │   and creates a cycle.                                       │
   │                                                              │
   └──────────────────────────────────────────────────────────────┘
```

| Concept | One-line version |
|---|---|
| insert at beginning | `newNode->next = head; head = newNode;` — O(1) |
| insert at end | walk with `temp->next != NULL`, then `temp->next = newNode` — O(n) |
| insert at end with `tail` | `tail->next = newNode; tail = newNode;` — O(1) |
| insert after | `newNode->next = prev->next; prev->next = newNode;` — O(1) |
| insert at position k | walk to `k-1`, then the two-step dance — O(k) |
| `**head_ref` | lets a function change the caller's `head` |
| `*head_ref` | **read this as the word "head"** |
| `(*tail_ref)->next` | parentheses **required** — `->` binds tighter than `*` |
| empty list | **always** check `*head_ref == NULL` before dereferencing |
| error paths | `free` anything you allocated — or allocate last |
| signature tells you | `**head_ref` present → the function may change the front |

### ✅ Before moving on, you should be able to:

- [ ] State the Golden Rule of Insertion from memory
- [ ] Explain what goes wrong — both bugs — when the order is swapped
- [ ] Explain `**head_ref` by analogy to `int *x` from Chapter 1
- [ ] Draw the three-box diagram (`head_ref` → `head` → node)
- [ ] Say why `insertAtEnd` uses `temp->next != NULL` but `printList` uses `temp != NULL`
- [ ] List the edge cases every insert function must handle
- [ ] Name the time complexity of each insertion type

---

**Next up:** deletion. Same skills, one extra complication — you have to `free` the node, and you
have to be holding the *previous* node to do it. This is where the `prev`/`curr` pair enters your
life.

[← Chapter 5: Traversing](05-traversing-a-linked-list.md) · [Back to README](README.md) · [Next: Chapter 7 → Deleting](07-deleting-a-node.md)

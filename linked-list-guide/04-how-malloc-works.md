# Chapter 4 — How malloc Works

⏱️ **Time: ~40 minutes** · 🎯 **Goal: fully decode `(struct Node *)malloc(sizeof(struct Node))`**

[← Chapter 3: Reading a Node](03-reading-a-node.md) · [Back to README](README.md) · [Next: Chapter 5 → Traversing](05-traversing-a-linked-list.md)

---

> This is the last foundation chapter. After this, the actual linked list operations are mostly
> just loops. We're going to take the single most intimidating line in beginner C and dismantle it
> completely.

---

## 🧠 The Intuition

Your program has two very different places to put things.

### The Stack — your desk

When you write `int x = 5;` inside a function, `x` lives on **the stack**. The stack is like your
desk while you work on one task:

- The compiler decides the size **before the program runs**.
- Everything is cleaned up **automatically** when the function ends.
- Fast, tidy, and completely out of your control.

```
   FUNCTION STARTS  →  desk is set up with exactly the space needed
   FUNCTION ENDS    →  desk is wiped clean, everything on it is GONE
```

That last line is the problem. If `createNode()` makes a node on its desk and returns a pointer to
it, the desk gets wiped and your pointer now points at garbage.

### The Heap — the warehouse

**The heap** is a huge storage warehouse next door. To use it:

1. You **ask** for space: *"I need 16 bytes."* → that's `malloc`
2. The warehouse clerk hands you **a location** (an address), or says *"sorry, full"* (`NULL`)
3. That space is **yours** until you explicitly give it back → that's `free`
4. It **survives** function calls. Nobody wipes it but you.

```
   ┌────────────────────────────────────────────────────────────────┐
   │                                                                │
   │   STACK (your desk)              HEAP (the warehouse)          │
   │   ─────────────────              ────────────────────          │
   │   automatic                      you ask (malloc)              │
   │   auto-destroyed                 you release (free)            │
   │   size known at compile time     size decided while running    │
   │   dies with the function         lives until you free it       │
   │   small                          large                         │
   │                                                                │
   └────────────────────────────────────────────────────────────────┘
```

**Every node in every real linked list lives on the heap.** That's why `malloc` appears in every
linked list program ever written.

> 🔑 **The one-sentence reason `malloc` exists:**
> You need nodes whose count is decided *while the program runs* and which *outlive* the function
> that created them. The stack can do neither. The heap does both.

---

## 🔑 New Words in This Chapter

| Word | Say it as | What it means |
|---|---|---|
| **stack** | "stack" | Automatic memory for local variables. Created and destroyed with each function call. |
| **heap** | "heap" | Manual memory you request and release yourself. Survives function returns. |
| `malloc` | **"em-alloc"** or "malloc" | *memory allocate.* Asks the heap for N bytes. Returns the address of the block, or `NULL` on failure. |
| `free` | "free" | Gives a heap block back. After this you must not touch it. |
| `#include <stdlib.h>` | "stdlib dot h" | **st**andar**d lib**rary. Required for `malloc` and `free`. |
| `sizeof(T)` | "size of T" | How many bytes type `T` needs. Computed by the compiler. |
| **cast** | "cast" | `(struct Node *)x` — "treat `x` as a pointer to struct Node." A relabelling, not a conversion. |
| `void *` | **"void star"** / "generic pointer" | A pointer to *something unspecified*. `malloc` returns this because it doesn't know what you'll store. |
| **dynamic allocation** | "dynamic allocation" | Getting memory while the program runs, instead of at compile time. |
| **memory leak** | "leak" | Heap memory you allocated and never freed. Your program's memory use grows until it dies. |
| **dangling pointer** | "dangling pointer" | A pointer to memory that has already been freed. Using it is undefined behaviour. |
| **double free** | "double free" | Calling `free` twice on the same block. Corrupts the heap. Crash. |
| `calloc` | "cee-alloc" | Like `malloc`, but zeroes the memory for you. |

---

## 🔬 The Big Line, dismantled

Here it is. The line that makes people give up:

```c
struct Node *newNode = (struct Node *)malloc(sizeof(struct Node));
```

Let's cut it into five pieces and handle each one.

```
struct Node *newNode  =  (struct Node *)  malloc(  sizeof(struct Node)  );
└──────┬─────────────┘    └──────┬─────┘  └──┬──┘  └────────┬─────────┘
       1                         3           2              ...
                                                            (evaluated first)

  READ IT INSIDE-OUT, like a maths expression:
   ① sizeof(struct Node)      → "how many bytes is one node?"   e.g. 16
   ② malloc(16)               → "heap, give me 16 bytes"        → an address
   ③ (struct Node *)          → "treat that address as a node pointer"
   ④ struct Node *newNode =   → "store it in newNode"
```

### Piece 1: `sizeof(struct Node)`

```c
sizeof(struct Node)      /* → 16 (typically) */
```

**Plain English:** *"How many bytes does one `struct Node` occupy?"*

The compiler computes this for you at compile time. Why not just write `16`?

| | `sizeof(struct Node)` | `16` |
|---|---|---|
| You add a field to `Node` | ✅ updates automatically | 💀 silently too small → corruption |
| Different machine (32-bit vs 64-bit) | ✅ correct everywhere | 💀 wrong |
| Struct padding | ✅ accounted for | 💀 you'd have to guess |

**Rule: never hardcode a size. Always `sizeof`.**

### Piece 2: `malloc(...)`

```c
malloc(16)               /* → 0x55f3a2b0, or NULL if it failed */
```

**Plain English:** *"Heap, please reserve 16 bytes for me and tell me where they are."*

What you get back:
- **On success:** the address of the first byte of a 16-byte block that is yours alone.
- **On failure:** `NULL`. (Rare on a laptop, but it *can* happen — and checking is a habit worth having.)

> ⚠️ **`malloc` does NOT clear the memory.** The bytes contain whatever junk was there before. This
> is why every node you create must have its fields explicitly set — especially `next`.

### Piece 3: `(struct Node *)` — the cast

```c
(struct Node *)someAddress
```

**Plain English:** *"Treat this address as the address of a `struct Node`."*

`malloc` returns a `void *` — a *"pointer to I-don't-know-what."* It has to, because `malloc` has no
idea whether you're allocating a node, a string, or a million integers. The cast tells the compiler
what you intend to store there so `->data` and `->next` mean something.

**Does the cast change the bytes?** No. Not one bit. It's purely a relabelling for the compiler's
benefit — like writing "FRAGILE" on a box. The box is unchanged; you just told everyone how to
handle it.

> 📝 **Is the cast required?** In C, technically **no** — `void *` converts to any object pointer
> automatically, so `malloc(sizeof(struct Node))` alone is valid and many experts prefer it. But
> **every textbook and exam paper includes the cast**, so you must be able to read it. This guide
> writes it in the "textbook style" examples so nothing surprises you.

### Piece 4: `struct Node *newNode = ...`

```c
struct Node *newNode = <that address>;
```

**Plain English:** *"Make a pointer-to-node called `newNode`, and store that address in it."*

Straight from Chapter 1. `newNode` is a note; the heap block is the room.

### Putting it back together, in English

> **"Ask the heap for exactly enough bytes to hold one Node, treat the address it gives back as a
> pointer to a Node, and store that address in `newNode`."**

Say that sentence out loud twice. You now understand the scariest line in beginner C.

---

## 🔬 Program 1: allocate one node, safely

```c
#include <stdio.h>
#include <stdlib.h>       /* malloc, free live here */

struct Node {
    int data;
    struct Node *next;
};

int main(void)
{
    struct Node *newNode;

    newNode = (struct Node *)malloc(sizeof(struct Node));

    if (newNode == NULL) {                       /* the safety check */
        printf("Memory allocation failed!\n");
        return 1;
    }

    newNode->data = 10;                          /* fill the payload */
    newNode->next = NULL;                        /* MUST set this    */

    printf("data = %d\n", newNode->data);

    free(newNode);                               /* give it back     */
    newNode = NULL;                              /* good hygiene     */

    return 0;
}
```

### Line by line

| Line | Code | Plain English | Why this line exists |
|---|---|---|---|
| 2 | `#include <stdlib.h>` | "Bring in the standard library." | Without it, `malloc` is undeclared → warnings and possible breakage. |
| 11 | `struct Node *newNode;` | "Make a pointer-to-node." | A note. No node yet. |
| 13 | `newNode = (struct Node *)malloc(sizeof(struct Node));` | "Get heap space for one node; point `newNode` at it." | **The node is born here.** |
| 15 | `if (newNode == NULL)` | "Did the request fail?" | If it failed and you continue, line 20 dereferences NULL → segfault. |
| 16–17 | `printf(...); return 1;` | "Report and quit." | `return 1` means *"exited with an error."* |
| 20 | `newNode->data = 10;` | "Set the payload." | `->` because `newNode` is a pointer (Ch 2). |
| 21 | `newNode->next = NULL;` | "This node has no successor." | ⚠️ **Non-negotiable.** `malloc` left garbage here. |
| 25 | `free(newNode);` | "Give the 16 bytes back to the heap." | Prevents a memory leak. |
| 26 | `newNode = NULL;` | "Erase the note too." | So you can't accidentally use freed memory. |

### 🗺️ Memory, step by step

**After line 11** — a note with nothing on it:

```
   STACK                          HEAP
   ┌───────────────────┐          ┌──────────────────────────────┐
   │ newNode │ ?????   │          │  (nothing allocated yet)     │
   └───────────────────┘          └──────────────────────────────┘
```

**After line 13** — 16 bytes exist on the heap, holding garbage:

```
   STACK                          HEAP
   ┌───────────────────┐          ┌──────────────────────────────┐
   │ newNode │ 0x55f3a2├─────────►│ 0x55f3a2 ┌──────┬──────┐     │
   └───────────────────┘          │          │  ??  │  ??  │     │
                                  │          └──────┴──────┘     │
                                  │            data   next       │
                                  └──────────────────────────────┘
```

**After lines 20–21** — a proper one-node list:

```
   STACK                          HEAP
   ┌───────────────────┐          ┌──────────────────────────────┐
   │ newNode │ 0x55f3a2├─────────►│ 0x55f3a2 ┌──────┬──────┐     │
   └───────────────────┘          │          │  10  │ NULL │     │
                                  │          └──────┴──────┘     │
                                  └──────────────────────────────┘
```

**After line 25** (`free(newNode)`) — the block is returned, but the note still has the old number:

```
   STACK                          HEAP
   ┌───────────────────┐          ┌──────────────────────────────┐
   │ newNode │ 0x55f3a2├────╳────►│ 0x55f3a2  (no longer yours)  │
   └───────────────────┘          └──────────────────────────────┘
        ▲
        └── this is now a DANGLING POINTER. Using it = undefined behaviour.
```

**After line 26** (`newNode = NULL`) — safe:

```
   STACK                          HEAP
   ┌───────────────────┐          ┌──────────────────────────────┐
   │ newNode │  NULL   │──► ✗     │  (nothing of ours)           │
   └───────────────────┘          └──────────────────────────────┘
```

> 💡 **Why set the pointer to NULL after freeing?** Because `free(p)` changes the *heap*, not the
> *pointer*. `p` still holds the old address. Setting it to `NULL` turns a silent,
> impossible-to-debug bug into an immediate, obvious crash — and lets `if (p != NULL)` work
> correctly. This habit costs one line and saves entire evenings.

---

## 🔬 Program 2: `createNode()` — the function you'll see everywhere

This helper appears in nearly every linked list program on the planet. Now you can read all of it.

```c
#include <stdio.h>
#include <stdlib.h>

struct Node {
    int data;
    struct Node *next;
};

/* Make one node on the heap, fill it, and hand back its address. */
struct Node *createNode(int value)
{
    struct Node *newNode = (struct Node *)malloc(sizeof(struct Node));

    if (newNode == NULL) {
        printf("Memory allocation failed\n");
        exit(1);                    /* quit the whole program */
    }

    newNode->data = value;
    newNode->next = NULL;

    return newNode;                 /* return the ADDRESS */
}

int main(void)
{
    struct Node *head = createNode(10);
    head->next        = createNode(20);
    head->next->next  = createNode(30);

    printf("%d %d %d\n",
           head->data,
           head->next->data,
           head->next->next->data);

    /* clean up (Chapter 7 shows the proper loop) */
    free(head->next->next);
    free(head->next);
    free(head);

    return 0;
}
```

### Line by line

| Line | Code | Plain English | Why |
|---|---|---|---|
| 10 | `struct Node *createNode(int value)` | "A function that takes an int and **returns a pointer to a node**." | The return type is `struct Node *` because we hand back an address. |
| 12 | `struct Node *newNode = ...malloc...` | "Get heap space for one node." | The node is born. |
| 14–17 | `if (newNode == NULL) { ...exit(1); }` | "If the heap said no, quit." | `exit(1)` stops the entire program immediately. Blunt but standard in textbooks. |
| 19 | `newNode->data = value;` | "Store the caller's value." | |
| 20 | `newNode->next = NULL;` | "New nodes start unlinked." | The caller decides what it links to. |
| 22 | `return newNode;` | "Hand back the address." | ✅ **Safe** — the node is on the **heap**, so it survives this function returning. |
| 27 | `struct Node *head = createNode(10);` | "Make a node; `head` points to it." | A one-node list. |
| 28 | `head->next = createNode(20);` | "Make another node; link it after the first." | A two-node list. |
| 29 | `head->next->next = createNode(30);` | "And a third." | Three nodes. |

> 🎯 **Why returning `newNode` is safe but returning a local struct's address is not:**
>
> ```c
> struct Node *broken(void) {
>     struct Node n;        /* on the STACK — the desk */
>     n.data = 10;
>     return &n;            /* 💀 the desk gets wiped when we return */
> }
> ```
>
> That's a **dangling pointer** the instant the function returns. The heap version has no such
> problem — the warehouse doesn't clear your shelf when you walk out of the room. **This is the
> single clearest demonstration of why linked lists need `malloc`.**

### 🗺️ Memory after all three calls

```
   STACK                     HEAP
   ┌──────────────┐          ┌───────────────────────────────────────────────────┐
   │ head │0x1000 ├─────────►│ 0x1000 ┌──────┬────────┐                          │
   └──────────────┘          │        │  10  │ 0x2000 │──┐                       │
                             │        └──────┴────────┘  │                       │
                             │ 0x2000 ┌──────┬────────┐◄─┘                       │
                             │        │  20  │ 0x3000 │──┐                       │
                             │        └──────┴────────┘  │                       │
                             │ 0x3000 ┌──────┬────────┐◄─┘                       │
                             │        │  30  │  NULL  │                          │
                             │        └──────┴────────┘                          │
                             └───────────────────────────────────────────────────┘

   The clean picture everyone draws:

   head
    │
    ▼
 ┌──────┬──────┐   ┌──────┬──────┐   ┌──────┬──────┐
 │  10  │  ●───┼──►│  20  │  ●───┼──►│  30  │ NULL │
 └──────┴──────┘   └──────┴──────┘   └──────┴──────┘
```

Note that **only `head` is on the stack.** All three nodes are in the warehouse. If `main` were a
helper function that returned `head`, the list would still be perfectly intact.

---

## 🔬 Program 3: `free` and the order you must free in

```c
#include <stdio.h>
#include <stdlib.h>

struct Node { int data; struct Node *next; };

int main(void)
{
    struct Node *head = malloc(sizeof(struct Node));
    head->data = 10;
    head->next = malloc(sizeof(struct Node));
    head->next->data = 20;
    head->next->next = NULL;

    /* ⚠️ THE WRONG ORDER */
    /* free(head);              */
    /* free(head->next);        */   /* head is already freed — reading head->next
                                        is undefined behaviour */

    /* ✅ THE RIGHT WAY: save the next pointer BEFORE freeing */
    struct Node *temp;
    while (head != NULL) {
        temp = head->next;      /* remember where to go next */
        free(head);             /* now it's safe to destroy head */
        head = temp;            /* move on */
    }

    printf("List freed.\n");
    return 0;
}
```

### The free-loop, line by line — memorize this pattern

| Line | Code | Plain English | Why this exact order |
|---|---|---|---|
| 21 | `while (head != NULL)` | "While there are still nodes..." | Standard traversal condition. |
| 22 | `temp = head->next;` | "**First**, remember the next node's address." | Must happen **before** `free`, because after `free(head)` reading `head->next` is illegal. |
| 23 | `free(head);` | "Now destroy this node." | Safe — we already saved what we needed. |
| 24 | `head = temp;` | "Move to the node we remembered." | Continues the walk. |

### 🗺️ One iteration, visualized

```
   BEFORE the iteration:
        head              temp = ?
         │
         ▼
      ┌──────┬───┐   ┌──────┬──────┐
      │  10  │ ●─┼──►│  20  │ NULL │
      └──────┴───┘   └──────┴──────┘

   Step 1: temp = head->next
        head            temp
         │               │
         ▼               ▼
      ┌──────┬───┐   ┌──────┬──────┐
      │  10  │ ●─┼──►│  20  │ NULL │
      └──────┴───┘   └──────┴──────┘

   Step 2: free(head)            ← node 10 is gone
        head            temp
         │               │
         ▼               ▼
      ╳╳╳╳╳╳╳╳╳╳╳    ┌──────┬──────┐
      ╳ FREED    ╳    │  20  │ NULL │
      ╳╳╳╳╳╳╳╳╳╳╳    └──────┴──────┘

   Step 3: head = temp
                      head, temp
                          │
                          ▼
                      ┌──────┬──────┐
                      │  20  │ NULL │
                      └──────┴──────┘
```

> 🔑 **The universal rule:** **never read a pointer's fields after freeing it.**
> `free(p); x = p->next;` is a bug even if it seems to work — the value might still be sitting there
> today and be garbage tomorrow. That's what "undefined behaviour" means: it's allowed to work by
> accident, which is the worst possible outcome because you won't find it until it matters.

---

## 🧯 `calloc`, `realloc`, and friends (brief, for recognition)

You'll see these in textbooks. You need to *recognize* them, not master them.

| Function | What it does | Note |
|---|---|---|
| `malloc(n)` | n bytes, **uninitialized** (garbage) | What linked lists use |
| `calloc(count, size)` | `count × size` bytes, **all zeroed** | `calloc(1, sizeof(struct Node))` gives a node with `data=0, next=NULL` for free |
| `realloc(p, n)` | Resizes an existing block | Used for dynamic **arrays**, almost never for linked lists |
| `free(p)` | Returns a block to the heap | Must be called exactly once per `malloc` |

```c
/* These two are nearly equivalent: */
struct Node *a = malloc(sizeof(struct Node));
a->data = 0; a->next = NULL;                     /* set by hand */

struct Node *b = calloc(1, sizeof(struct Node)); /* already 0 and NULL */
```

Textbooks overwhelmingly use `malloc`, so this guide does too. But if `calloc` shows up in your
course, now you know: **it's `malloc` that pre-cleans the room.**

---

<a id="mistakes"></a>

## ⚠️ Common Beginner Mistakes

### Mistake 1 — Not checking for `NULL`

```c
struct Node *p = malloc(sizeof(struct Node));
p->data = 10;               /* 💀 if malloc failed, this crashes */
```

```c
struct Node *p = malloc(sizeof(struct Node));
if (p == NULL) { printf("out of memory\n"); exit(1); }   /* ✅ */
p->data = 10;
```

Will `malloc` ever actually fail on your laptop? Almost never. **Check anyway** — exams award marks
for it, and the habit matters in real systems.

### Mistake 2 — Forgetting `next = NULL`

```c
struct Node *p = malloc(sizeof(struct Node));
p->data = 10;
/* forgot p->next = NULL; */
printList(p);               /* 💀 follows garbage → segfault or infinite garbage */
```

`malloc` does **not** zero memory. This is the most common `malloc`-related linked list bug in
existence.

### Mistake 3 — `sizeof` the pointer instead of the struct

```c
struct Node *p = malloc(sizeof(struct Node *));   /* 💀 8 bytes — too small! */
struct Node *p = malloc(sizeof(struct Node));     /* ✅ 16 bytes */
```

Look for the `*` inside `sizeof`. If it's there, you allocated space for **an address**, not for a
**node**, and writing `p->next` scribbles past the end of your block. Compiles fine, corrupts
silently, crashes later somewhere unrelated. Brutal to debug.

> 💡 **The bulletproof idiom professionals use:**
> ```c
> struct Node *p = malloc(sizeof *p);   /* "enough bytes for whatever p points to" */
> ```
> This can't be wrong, because it derives the size from `p` itself. Read it as *"sizeof the thing p
> points to."* Recognize it; use `sizeof(struct Node)` in exams unless told otherwise.

### Mistake 4 — Memory leak (forgetting `free`)

```c
for (int i = 0; i < 1000000; i++) {
    struct Node *p = malloc(sizeof(struct Node));
    /* never freed → 16 MB gone */
}
```

Each iteration abandons a block with no pointer left to reach it. It's not reusable and not
reclaimable until the program exits.

```
   HEAP after 1,000,000 leaked nodes:
   ┌──────────────────────────────────────────────────────────┐
   │ [used][used][used][used][used][used][used][used]... 💀   │
   │  no pointer to any of them. can't be freed. can't be     │
   │  reused. this is a LEAK.                                 │
   └──────────────────────────────────────────────────────────┘
```

**Rule: every `malloc` needs exactly one matching `free`.**

### Mistake 5 — Double free

```c
free(p);
free(p);        /* 💀 corrupts the heap's bookkeeping. Crash, often much later. */
```

**Fix:** set the pointer to `NULL` after freeing. `free(NULL)` is explicitly legal and does nothing,
so the second call becomes harmless:

```c
free(p);
p = NULL;
free(p);        /* ✅ harmless no-op */
```

### Mistake 6 — Use after free (dangling pointer)

```c
free(p);
printf("%d\n", p->data);      /* 💀 undefined behaviour */
```

The really nasty part: **this often prints the right answer.** The bytes haven't been overwritten
*yet*. So the bug hides until an unrelated change makes it appear, in a completely different part of
the program. `-fsanitize=address` catches this instantly — see [Chapter 9](09-debugging-linked-lists.md).

### Mistake 7 — Returning a pointer to a stack variable

```c
struct Node *makeBadNode(int v) {
    struct Node n;        /* on the STACK */
    n.data = v;
    n.next = NULL;
    return &n;            /* 💀 dangling the moment we return */
}
```

Your compiler will actually warn you here (*"function returns address of local variable"*). **Listen
to it.** The heap version is the fix, and it's why `createNode` uses `malloc`.

---

## 🎓 Quiz Time

<details>
<summary><b>▶ Q1. What are the three things <code>malloc(sizeof(struct Node))</code> does?</b></summary>

1. `sizeof(struct Node)` asks the **compiler** how many bytes one node needs (say 16).
2. `malloc(16)` asks the **heap** to reserve 16 bytes and return their starting address.
3. It hands back that address as a `void *` — or `NULL` if the request couldn't be met.

Notice what it does **not** do: it does not clear the bytes, and it does not create a "Node" in any
meaningful sense — it hands you 16 raw bytes that you then choose to treat as a node.
</details>

<details>
<summary><b>▶ Q2. Why not just write <code>malloc(16)</code>?</b></summary>

Because `16` is a guess that will eventually be wrong:

- Add a field to `Node` → 16 is now too small → you write past your block → silent corruption.
- Compile on a 32-bit machine → pointers are 4 bytes → 16 is wrong the other way.
- Struct padding → your hand-count may not match reality anyway.

`sizeof` is computed by the compiler from the actual struct, so it's right by construction.
**Never hardcode a size.**
</details>

<details>
<summary><b>▶ Q3. What is the cast <code>(struct Node *)</code> actually doing to the bytes?</b></summary>

**Nothing.** Zero bytes change.

`malloc` returns `void *` — *"a pointer to something."* The cast tells the **compiler** to treat that
address as pointing at a `struct Node`, so that `p->data` and `p->next` know which offsets to use.
It's a label for the type system, not an operation on memory.

(In C the cast is optional; in C++ it's required. Every textbook writes it, so learn to read it.)
</details>

<details>
<summary><b>▶ Q4. Spot the bug.</b>

```c
struct Node *p = malloc(sizeof(struct Node));
p->data = 5;
printList(p);
```
</summary>

**`p->next` was never set.** `malloc` leaves garbage there, so `printList` follows a random address
and either prints nonsense forever or segfaults.

```c
struct Node *p = malloc(sizeof(struct Node));
if (p == NULL) exit(1);
p->data = 5;
p->next = NULL;          /* ✅ the missing line */
printList(p);
```

**Every node you allocate needs both fields set, immediately.** No exceptions.
</details>

<details>
<summary><b>▶ Q5. Predict what happens.</b>

```c
struct Node *p = malloc(sizeof(struct Node));
p->data = 42;
free(p);
printf("%d\n", p->data);
```
</summary>

**Undefined behaviour** — and it will very often print `42`, which is exactly what makes it
dangerous.

`free` returns the block to the heap's free-list; it doesn't scrub the bytes. So `42` is probably
still sitting there... until the next `malloc` hands that memory to someone else, at which point
this line starts printing garbage — usually in a build where you changed something unrelated.

The habit that prevents it:

```c
free(p);
p = NULL;                 /* now p->data crashes immediately and obviously */
```

Compile with `-fsanitize=address` and this bug is reported instantly with the exact line number.
</details>

<details>
<summary><b>▶ Q6. Why can <code>createNode</code> safely return <code>newNode</code>?</b></summary>

Because the node lives on the **heap**, and the heap is not touched when a function returns.

Contrast:

| Where the node lives | On function return | Safe to return its address? |
|---|---|---|
| stack (`struct Node n;`) | destroyed | ❌ dangling pointer |
| heap (`malloc(...)`) | untouched | ✅ perfectly fine |

`newNode` (the pointer, on the stack) *is* destroyed — but we copied its **value** (the address) out
via `return`, and that address still names a live heap block.
</details>

<details>
<summary><b>▶ Q7. How many bytes leak here?</b>

```c
struct Node *p = malloc(sizeof(struct Node));
p = malloc(sizeof(struct Node));
free(p);
```
</summary>

**`sizeof(struct Node)` bytes — one whole node (typically 16).**

Line 1 allocates block A and points `p` at it. Line 2 allocates block B and **overwrites `p`** — the
address of A is now lost forever. Line 3 frees B. A is unreachable and unfreeable.

```
   after line 1:   p ──► [A]
   after line 2:   p ──► [B]      [A] ← orphaned, LEAKED
   after line 3:   p ──► ╳        [A] ← still leaked
```

**The lesson:** overwriting the only pointer to a heap block leaks it. This exact mistake, inside a
loop, is how linked list programs leak thousands of nodes.
</details>

---

## 🏆 Challenge Problems

### Challenge 1 — Two nodes, no leaks (⭐ easy)

Write a program that allocates two nodes (`100` and `200`), links them, prints both values, and frees
everything. Verify with `valgrind` or `-fsanitize=address` that there are no leaks.

<details>
<summary><b>▶ Show answer</b></summary>

```c
#include <stdio.h>
#include <stdlib.h>

struct Node { int data; struct Node *next; };

int main(void)
{
    struct Node *first  = malloc(sizeof(struct Node));
    struct Node *second = malloc(sizeof(struct Node));

    if (first == NULL || second == NULL) {
        printf("allocation failed\n");
        free(first);            /* free(NULL) is safe */
        free(second);
        return 1;
    }

    first->data  = 100;
    first->next  = second;      /* link */

    second->data = 200;
    second->next = NULL;        /* end of list */

    printf("%d -> %d\n", first->data, first->next->data);

    free(second);               /* free the tail first... */
    free(first);                /* ...then the head       */

    return 0;
}
```

Verify:
```bash
gcc -g -fsanitize=address two_nodes.c -o two_nodes && ./two_nodes
# or
valgrind --leak-check=full ./two_nodes
```

You want to see **"no leaks are possible"** / **"0 errors"**.

Note we freed `second` before `first` here — that's fine because we still had a separate pointer to
each. With only `head` you must save `head->next` before freeing, as in Program 3.
</details>

### Challenge 2 — Fix all four bugs (⭐⭐ medium)

```c
#include <stdio.h>

struct Node { int data; struct Node *next; };

int main(void)
{
    struct Node *p = malloc(sizeof(struct Node *));
    p->data = 5;
    printf("%d %d\n", p->data, p->next->data);
    return 0;
}
```

<details>
<summary><b>▶ Show answer</b></summary>

| # | Bug | Fix |
|---|---|---|
| 1 | `#include <stdlib.h>` missing | add it — `malloc`/`free` live there |
| 2 | `sizeof(struct Node *)` allocates 8 bytes, not a whole node | `sizeof(struct Node)` |
| 3 | No `NULL` check after `malloc` | `if (p == NULL) { ... exit(1); }` |
| 4 | `p->next` never set, then dereferenced with `p->next->data` | set `p->next = NULL;` and don't dereference it |
| 5 (bonus) | `p` is never freed → leak | `free(p);` |

```c
#include <stdio.h>
#include <stdlib.h>                             /* fix 1 */

struct Node { int data; struct Node *next; };

int main(void)
{
    struct Node *p = malloc(sizeof(struct Node));   /* fix 2 */

    if (p == NULL) {                                /* fix 3 */
        printf("allocation failed\n");
        return 1;
    }

    p->data = 5;
    p->next = NULL;                                 /* fix 4 */

    printf("%d\n", p->data);                        /* fix 4: don't follow NULL */

    free(p);                                        /* fix 5 */
    return 0;
}
```
</details>

### Challenge 3 — Build a list of N nodes from user input (⭐⭐⭐ hard)

Ask the user how many nodes they want, read that many integers, build the list, print it, then free
it. **This is the program that proves why `malloc` exists** — you cannot write it with
`struct Node n1, n2, n3;`.

<details>
<summary><b>▶ Show answer</b></summary>

```c
#include <stdio.h>
#include <stdlib.h>

struct Node { int data; struct Node *next; };

struct Node *createNode(int value)
{
    struct Node *n = malloc(sizeof(struct Node));
    if (n == NULL) { printf("out of memory\n"); exit(1); }
    n->data = value;
    n->next = NULL;
    return n;
}

int main(void)
{
    struct Node *head = NULL;   /* empty list          */
    struct Node *tail = NULL;   /* remembers the end   */
    int count, i, value;

    printf("How many nodes? ");
    if (scanf("%d", &count) != 1 || count < 0) {
        printf("bad input\n");
        return 1;
    }

    for (i = 0; i < count; i++) {
        printf("Enter value %d: ", i + 1);
        if (scanf("%d", &value) != 1) { printf("bad input\n"); break; }

        struct Node *newNode = createNode(value);

        if (head == NULL) {
            head = newNode;          /* first node: it's both head and tail */
            tail = newNode;
        } else {
            tail->next = newNode;    /* link it after the current tail */
            tail = newNode;          /* it's the new tail              */
        }
    }

    /* print */
    struct Node *temp = head;
    while (temp != NULL) {
        printf("%d -> ", temp->data);
        temp = temp->next;
    }
    printf("NULL\n");

    /* free — save next before freeing! */
    temp = head;
    while (temp != NULL) {
        struct Node *nextNode = temp->next;
        free(temp);
        temp = nextNode;
    }

    return 0;
}
```

**Why the `tail` pointer?** Without it, appending would mean walking the whole list every time —
O(n) per insert, O(n²) total. Keeping `tail` makes each append O(1). You'll meet this idea again in
[Chapter 6](06-inserting-a-node.md).

**Why `scanf("%d", ...) != 1`?** `scanf` returns how many items it successfully read. Checking it
means a user typing "hello" gets an error instead of an infinite loop on garbage.

Run it with `-fsanitize=address` — it should report zero leaks and zero errors.
</details>

---

## 📌 Chapter 4 Summary

| Concept | One-line version |
|---|---|
| stack | automatic, dies with the function |
| heap | manual, survives until you `free` it |
| `#include <stdlib.h>` | required for `malloc`/`free` |
| `sizeof(struct Node)` | how many bytes one node needs — **never hardcode** |
| `malloc(n)` | "heap, give me n bytes" → address, or `NULL` |
| `(struct Node *)` | a cast — relabels the type, changes no bytes |
| after `malloc` | contents are **garbage**; set every field yourself |
| `free(p)` | give the block back; `p` still holds the old address |
| `p = NULL;` after free | turns silent bugs into loud crashes |
| leak | `malloc` with no matching `free` |
| dangling pointer | pointer to freed memory |
| golden rule | **one `malloc` ⇄ one `free`, and always set `next`** |

### The full line, one last time

```c
struct Node *newNode = (struct Node *)malloc(sizeof(struct Node));
```

> *"Ask the heap for exactly enough bytes to hold one Node, treat the returned address as a pointer
> to a Node, and store it in `newNode`."*

### ✅ Before moving on, you should be able to:

- [ ] Explain stack vs heap in one sentence each
- [ ] Decode the big `malloc` line piece by piece, inside-out
- [ ] Say why `sizeof(struct Node *)` is a bug
- [ ] Explain why `createNode` can safely return its pointer
- [ ] List the three fatal `free` mistakes (leak, double free, use-after-free)
- [ ] Write the safe free-loop from memory (`temp = head->next; free(head); head = temp;`)

---

🎉 **You've finished the foundations.** Take a break — genuinely, go get a drink. Chapters 5, 6, and
7 are the actual linked list operations, and they're going to feel surprisingly easy from here.

[← Chapter 3: Reading a Node](03-reading-a-node.md) · [Back to README](README.md) · [Next: Chapter 5 → Traversing](05-traversing-a-linked-list.md)

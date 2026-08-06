# Medium Exercises — Trace, Diagnose, and Fix

⏱️ **Time: ~75 minutes** · 🎯 **15 problems. Harder, and much closer to what exams actually ask.**

[← easy.md](easy.md) · [Back to README](../README.md) · [Solutions](solutions.md)

---

## 📋 How to use this file

These are **not** predict-the-output questions. Each one asks you to do one of three things:

| Type | What you do |
|---|---|
| 🔍 **Trace** | Walk through the code on paper and report the final state |
| 🐛 **Debug** | Find the bug(s), name them, and write the fix |
| 🔧 **Complete** | Fill in missing code |

**Rules:**

1. **Paper and pen. Always.** These are too big to hold in your head, and that's deliberate.
2. **Use the three-column table** from [Cheat Sheet 4](../10-cheat-sheet.md#the-three-column-exam-trace-table) for anything with `prev`/`curr`.
3. **Check every edge case** before declaring a function correct: empty, one node, two nodes, first,
   last, missing.
4. Full worked answers in [**solutions.md**](solutions.md).

**Assume throughout:**

```c
struct Node {
    int data;
    struct Node *next;
};
```

...and that `createNode(v)`, `printList(head)`, and `freeList(&head)` exist and are correct.

---

## M1 🔍 Trace ⭐⭐

```c
struct Node *head = NULL;

insertAtEnd(&head, 10);
insertAtBeginning(&head, 20);
insertAtEnd(&head, 30);
insertAtBeginning(&head, 40);
deleteFirst(&head);
insertAtEnd(&head, 50);
deleteLast(&head);

printList(head);
```

**Give the list after *each* of the seven operations**, not just the final one.

---

## M2 🐛 Debug ⭐⭐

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

**Find both bugs.** For each: what input triggers it, and what's the fix?

<details><summary>💡 Hint</summary>

What if the list has zero nodes? And what if the heap says no?
</details>

---

## M3 🐛 Debug ⭐⭐⭐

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

    prev->next = curr->next;
    free(curr);
}
```

**One bug.** What input triggers it, and what are the *two* different ways to fix it?

<details><summary>💡 Hint</summary>

What is `prev` when the very first node is the match?
</details>

---

## M4 🔍 Trace ⭐⭐⭐

```c
/* list: 1 → 2 → 3 → 4 → NULL */

struct Node *prev = NULL;
struct Node *curr = head;
struct Node *next = NULL;

while (curr != NULL) {
    next = curr->next;
    curr->next = prev;
    prev = curr;
    curr = next;
}
head = prev;

printList(head);
```

**Fill in this table**, then give the final output.

| Iteration | `prev` | `curr` | `next` | List so far |
|---|---|---|---|---|
| before | NULL | 1 | NULL | `1 → 2 → 3 → 4` |
| 1 | | | | |
| 2 | | | | |
| 3 | | | | |
| 4 | | | | |
| after | | | | |

---

## M5 🐛 Debug ⭐⭐

```c
struct Node *reverse(struct Node *head)
{
    struct Node *prev = NULL;
    struct Node *curr = head;

    while (curr != NULL) {
        curr->next = prev;
        prev = curr;
        curr = curr->next;
    }
    return prev;
}
```

**What goes wrong, and on which iteration?** Trace it on `1 → 2 → 3`.

<details><summary>💡 Hint</summary>

Line 7 overwrites something that line 9 needs.
</details>

---

## M6 🔧 Complete ⭐⭐

Fill in the blanks so this counts how many nodes hold a value **greater than** `limit`.

```c
int countGreater(struct Node *head, int limit)
{
    int count = ______;
    struct Node *temp = ______;

    while (______________) {
        if (______________) {
            ______;
        }
        ______________;
    }
    return count;
}
```

---

## M7 🔍 Trace ⭐⭐⭐

```c
/* list: 10 → 20 → 30 → 40 → 50 → NULL */

struct Node *slow = head;
struct Node *fast = head;

while (fast != NULL && fast->next != NULL) {
    slow = slow->next;
    fast = fast->next->next;
}

printf("%d\n", slow->data);
```

**Fill in the table**, then give the output. Then answer: **what would the output be if the list had
only four nodes (`10 20 30 40`)?**

| Iteration | `slow->data` | `fast->data` (or NULL) | Continue? |
|---|---|---|---|
| before | 10 | 10 | — |
| 1 | | | |
| 2 | | | |
| 3 | | | |

---

## M8 🐛 Debug ⭐⭐⭐

```c
void insertAfter(struct Node *prevNode, int value)
{
    struct Node *newNode = malloc(sizeof(struct Node));
    newNode->data = value;

    prevNode->next = newNode;
    newNode->next = prevNode->next;
}
```

**Two bugs.** Describe the exact state of the list after this runs on
`10 → 20 → 30` with `prevNode` = the node holding 20, `value` = 25. Draw it.

<details><summary>💡 Hint</summary>

Golden Rule of Insertion. And: what does `prevNode->next` equal by the time line 7 runs?
</details>

---

## M9 🔍 Trace ⭐⭐⭐

```c
struct Node *a = NULL, *b = NULL;

insertAtEnd(&a, 1);
insertAtEnd(&a, 3);
insertAtEnd(&a, 5);

insertAtEnd(&b, 2);
insertAtEnd(&b, 4);

struct Node *merged = mergeSorted(a, b);
printList(merged);
```

Using the `mergeSorted` from [Chapter 8](../08-common-interview-programs.md#-program-5-merge-two-sorted-lists),
**trace every comparison** and give the final list.

Also answer: **after this runs, what do `a` and `b` point at?** Is it safe to call `printList(a)`?

---

## M10 🐛 Debug ⭐⭐⭐

```c
void freeList(struct Node **head_ref)
{
    struct Node *curr = *head_ref;
    while (curr != NULL) {
        curr = curr->next;
        free(curr);
    }
    *head_ref = NULL;
}
```

**Two bugs.** One leaks, one crashes. Find both and give the corrected function.

<details><summary>💡 Hint</summary>

Which node never gets freed? And which node gets freed while `curr` still needs it?
</details>

---

## M11 🔧 Complete ⭐⭐⭐

Complete `deleteAtPosition` so that it handles **all** of these:

- empty list
- `pos < 1`
- `pos == 1` (delete the head)
- `pos` in the middle
- `pos > length`

```c
void deleteAtPosition(struct Node **head_ref, int pos)
{
    if (______________ || ______________) {
        printf("Invalid\n");
        return;
    }

    if (pos == 1) {
        struct Node *victim = ______________;
        *head_ref = ______________;
        free(______);
        return;
    }

    struct Node *prev = ______________;
    int i;
    for (i = 1; ______________; i++) {
        prev = ______________;
    }

    if (______________ || ______________) {
        printf("Out of range\n");
        return;
    }

    struct Node *victim = ______________;
    prev->next = ______________;
    free(______);
}
```

---

## M12 🔍 Trace ⭐⭐⭐

```c
/* list: 1 → 2 → 2 → 3 → 3 → 3 → NULL */

struct Node *curr = head;
while (curr != NULL && curr->next != NULL) {
    if (curr->data == curr->next->data) {
        struct Node *dup = curr->next;
        curr->next = dup->next;
        free(dup);
    } else {
        curr = curr->next;
    }
}
printList(head);
```

**Trace every iteration** in a table with columns `curr->data`, `curr->next->data`, action, and
resulting list. Then answer: **why is `curr` not advanced inside the `if` branch?**

---

## M13 🐛 Debug ⭐⭐⭐

This function is *supposed* to return the number of nodes. It compiles with no warnings and returns
plausible numbers.

```c
int countNodes(struct Node *head)
{
    int count = 1;
    struct Node *temp = head;

    while (temp->next != NULL) {
        count++;
        temp = temp->next;
    }
    return count;
}
```

**For which inputs is it correct, and for which is it wrong?** Fill in this table, then give the fix.

| Input | Returns | Should return | Correct? |
|---|---|---|---|
| empty list | | 0 | |
| `10` | | 1 | |
| `10 → 20` | | 2 | |
| `10 → 20 → 30` | | 3 | |

<details><summary>💡 Hint</summary>

It's not off by one everywhere. Check the empty list *very* carefully.
</details>

---

## M14 🔍 Trace ⭐⭐⭐

```c
/* list: 10 → 20 → 30 → 40 → 50 → NULL */
removeNthFromEnd(&head, 2);
printList(head);
```

Using the version from [Chapter 8](../08-common-interview-programs.md#program-8):

1. Where is `front` after phase 1?
2. Where do `front` and `back` end up after phase 2?
3. Which node is freed?
4. What's the final list?
5. **What happens if you call `removeNthFromEnd(&head, 5)` on the original 5-node list?** Which branch
   runs?

---

## M15 🐛 Debug ⭐⭐⭐ — the hard one

This program compiles with **zero warnings** and is wrong in three separate ways. Find all three
**without running it.**

> ⚠️ **Before you run it, predict what happens.** Then know this: on modern glibc it **segfaults and
> prints nothing**, while on some other C libraries it prints `1 2 4 5` — the completely correct
> answer. **Same source, opposite symptoms, depending on the machine.** That's undefined behaviour,
> and it's exactly why you can't debug this class of bug by running it and looking at the output.
>
> A runnable copy lives at [`../assets/buggy-m15.c`](../assets/buggy-m15.c) with the full explanation
> of why glibc in particular crashes.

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
        node->data = i;
        node->next = head;
        head = node;
    }
    return head;
}

void deleteAll(struct Node **head_ref, int key)
{
    struct Node *prev = *head_ref;
    struct Node *curr = *head_ref;

    while (curr != NULL) {
        if (curr->data == key) {
            prev->next = curr->next;
            free(curr);
        }
        prev = curr;
        curr = curr->next;
    }
}

int main(void)
{
    struct Node *head = buildList(5);       /* 1 2 3 4 5 */

    deleteAll(&head, 3);

    struct Node *t = head;
    while (t != NULL) { printf("%d ", t->data); t = t->next; }
    printf("\n");

    return 0;
}
```

<details><summary>💡 Hint 1 — memory</summary>

Two of the three bugs are about memory: one is something you read after destroying, one is something
you never destroy at all.
</details>

<details><summary>💡 Hint 2 — logic</summary>

The third is in `deleteAll`. Try it mentally with `key = 1`, then with a list like `3 → 3 → 4`.
</details>

---

## 🏁 Done?

### Self-assessment

| Score | What it means |
|---|---|
| 13–15 | You can read, trace, *and* debug linked list code. That's the whole goal. |
| 10–12 | Strong. Review the specific chapters your misses point to. |
| 6–9 | Re-read Chapters 6 and 7, then retry M2, M3, M8, M10. |
| under 6 | Go back and do [easy.md](easy.md) properly first — these build directly on it. |

### The most valuable thing you can do now

**Take M15 and actually run it** under sanitizers:

```bash
gcc -g -Wall -Wextra -fsanitize=address m15.c -o m15 && ./m15
```

Watch the tool find, in under a second, the bugs that took you twenty minutes to reason about. That's
the moment the [Chapter 9](../09-debugging-linked-lists.md) habit becomes permanent.

### Where your misses point

| You missed | Re-read |
|---|---|
| M1, M9, M14 | [Chapter 8](../08-common-interview-programs.md) — trace practice |
| M2, M8 | [Chapter 6: Inserting](../06-inserting-a-node.md) — Golden Rule + edge cases |
| M3, M10, M12 | [Chapter 7: Deleting](../07-deleting-a-node.md) — `prev`/`curr` + free order |
| M4, M5 | [Chapter 8, Program 1](../08-common-interview-programs.md#-program-1-reverse-a-linked-list) — reverse |
| M6, M13 | [Chapter 5: Traversing](../05-traversing-a-linked-list.md) — loop conditions |
| M7 | [Chapter 8, Program 2](../08-common-interview-programs.md#-program-2-find-the-middle-node) — slow/fast |
| M11 | [Chapter 6 + 7](../07-deleting-a-node.md) — position arithmetic |
| M15 | [Chapter 9: Debugging](../09-debugging-linked-lists.md) |

---

[← easy.md](easy.md) · [Back to README](../README.md) · [Solutions →](solutions.md)

# Easy Exercises — Read the Code, Predict the Output

⏱️ **Time: ~45 minutes** · 🎯 **20 questions. All about *reading*, none about writing.**

[← Chapter 10: Cheat Sheets](../10-cheat-sheet.md) · [Back to README](../README.md) · [Next: medium.md →](medium.md) · [Solutions](solutions.md)

---

## 📋 How to use this file

**The rules:**

1. **Write your answer down** before checking. On paper, in a text file, anywhere. A guess you didn't
   record is a guess you'll pretend you got right.
2. **Do not compile first.** The whole point is reading. Compile *after* you've committed.
3. **Draw the diagram** for anything involving more than two pointers.
4. Each question has a 💡 **hint** you can peek at, and the full worked answer is in
   [solutions.md](solutions.md).

**Scoring yourself:**

| Score | What it means |
|---|---|
| 18–20 | You can read C linked list code. Go do [medium.md](medium.md). |
| 14–17 | Solid. Re-read the chapters your misses point to. |
| 10–13 | Re-read Chapters 1, 3, and 5 before continuing. |
| under 10 | Go back to [Chapter 1](../01-understanding-pointers.md). Genuinely — it'll be faster than pushing on. |

**Assume this node definition for every question:**

```c
struct Node {
    int data;
    struct Node *next;
};
```

---

## Section A — Pointers (Q1–Q5)

### Q1 ⭐

```c
int a = 10;
int *p = &a;
*p = 20;
printf("%d %d\n", a, *p);
```

What is printed?

<details><summary>💡 Hint</summary>

`*p = 20` changes the *thing at* `p`. What is the thing at `p`?
</details>

---

### Q2 ⭐

```c
int a = 1, b = 2;
int *p = &a;
p = &b;
*p = 9;
printf("%d %d\n", a, b);
```

What is printed?

<details><summary>💡 Hint</summary>

Line 3 uses `p = ` (moving the note). Line 4 uses `*p = ` (changing the room). Which room does `p`
point at by then?
</details>

---

### Q3 ⭐⭐

```c
void mystery(int x)  { x = x * 2; }
void mystery2(int *x) { *x = *x * 2; }

int main(void) {
    int n = 5;
    mystery(n);
    printf("%d ", n);
    mystery2(&n);
    printf("%d\n", n);
    return 0;
}
```

What is printed?

<details><summary>💡 Hint</summary>

One of these functions receives a photocopy. The other receives a house number.
</details>

---

### Q4 ⭐⭐

```c
struct Node n;
n.data = 7;
n.next = NULL;

struct Node *p = &n;

printf("%d %d\n", n.data, p->data);
```

What is printed? And what would `p.data` do?

<details><summary>💡 Hint</summary>

Struct → dot. Pointer → arrow. What happens when you mix them up?
</details>

---

### Q5 ⭐⭐

```c
struct Node *head = NULL;
printf("%d\n", head == NULL);
```

What is printed, and how many nodes exist at this moment?

<details><summary>💡 Hint</summary>

In C, a true comparison evaluates to `1` and false to `0`. And: does declaring a pointer create the
thing it points to?
</details>

---

## Section B — Reading a Node (Q6–Q9)

**For Q6–Q9, the list is `10 → 20 → 30 → 40 → NULL`, with `head` pointing at the node holding 10.**

### Q6 ⭐

What is the value of each expression?

| # | Expression | Value? |
|---|---|---|
| a | `head->data` | |
| b | `head->next->data` | |
| c | `head->next->next->data` | |
| d | `head->next->next->next->data` | |
| e | `head->next->next->next->next` | |

---

### Q7 ⭐⭐

What happens when you evaluate `head->next->next->next->next->data`?

<details><summary>💡 Hint</summary>

Count the hops. Four nodes means how many safe `->next` hops?
</details>

---

### Q8 ⭐⭐

```c
struct Node *t = head->next;
t->data = 99;
printf("%d\n", head->next->data);
```

What is printed, and why?

<details><summary>💡 Hint</summary>

Does `t` hold a *copy* of node 2, or its *address*?
</details>

---

### Q9 ⭐⭐

```c
struct Node *t = head;
t = t->next;
printf("%d\n", head->data);
```

What is printed?

<details><summary>💡 Hint</summary>

Moving `t` — does that move `head`?
</details>

---

## Section C — Traversal (Q10–Q14)

### Q10 ⭐

```c
struct Node *temp = head;      /* list: 5 → 10 → 15 → NULL */
while (temp != NULL) {
    printf("%d ", temp->data);
    temp = temp->next;
}
printf("\n");
```

What is printed?

---

### Q11 ⭐⭐

```c
struct Node *temp = head;      /* list: 5 → 10 → 15 → NULL */
while (temp->next != NULL) {
    printf("%d ", temp->data);
    temp = temp->next;
}
printf("\n");
```

What is printed? And what happens if the list is empty?

<details><summary>💡 Hint</summary>

Where does this loop stop? Two separate problems here — one about output, one about crashing.
</details>

---

### Q12 ⭐⭐

```c
struct Node *temp = head;      /* list: 5 → 10 → 15 → NULL */
while (temp != NULL) {
    printf("%d ", temp->data);
}
```

What happens?

<details><summary>💡 Hint</summary>

What's missing? What's the tell-tale output pattern?
</details>

---

### Q13 ⭐⭐

```c
int count = 0;
struct Node *temp = head;      /* list: 1 → 2 → 3 → 4 → 5 → NULL */
while (temp != NULL) {
    if (temp->data % 2 == 0) count++;
    temp = temp->next;
}
printf("%d\n", count);
```

What is printed?

---

### Q14 ⭐⭐⭐

```c
void f(struct Node *head) {
    if (head == NULL) return;
    f(head->next);
    printf("%d ", head->data);
}
/* called with list: 1 → 2 → 3 → NULL */
```

What is printed?

<details><summary>💡 Hint</summary>

When does the *first* `printf` actually execute — on the way down, or on the way back up?
</details>

---

## Section D — malloc (Q15–Q17)

### Q15 ⭐⭐

```c
struct Node *p = malloc(sizeof(struct Node));
p->data = 10;
printf("%d\n", p->data);
printf("%d\n", p->next == NULL);
```

What's wrong with the last line's *premise*?

<details><summary>💡 Hint</summary>

Does `malloc` clear the memory it hands you?
</details>

---

### Q16 ⭐⭐

```c
struct Node *p = malloc(sizeof(struct Node *));
```

How many bytes were allocated, and why is this a bug?

<details><summary>💡 Hint</summary>

Look very carefully inside the `sizeof`. There's one extra character.
</details>

---

### Q17 ⭐⭐⭐

```c
struct Node *makeNode(int v) {
    struct Node n;
    n.data = v;
    n.next = NULL;
    return &n;
}
```

Why is this function broken, and what warning does the compiler give?

<details><summary>💡 Hint</summary>

Where does `n` live — the desk or the warehouse? What happens to the desk when the function returns?
</details>

---

## Section E — Insert and Delete (Q18–Q20)

### Q18 ⭐⭐

Starting from an **empty** list, what is the final list?

```c
struct Node *head = NULL;
insertAtBeginning(&head, 1);
insertAtBeginning(&head, 2);
insertAtBeginning(&head, 3);
```

<details><summary>💡 Hint</summary>

Each new node goes at the **front**. What does that do to the order?
</details>

---

### Q19 ⭐⭐

```c
newNode->next = head;
head = newNode;
```

...versus...

```c
head = newNode;
newNode->next = head;
```

What does the second version actually do?

<details><summary>💡 Hint</summary>

After `head = newNode`, what does `head` point at? Now substitute that into the next line.
</details>

---

### Q20 ⭐⭐⭐

```c
struct Node *curr = head;
while (curr != NULL) {
    free(curr);
    curr = curr->next;
}
```

Name the bug, say what it's called, and write the correct version.

<details><summary>💡 Hint</summary>

Read the two lines in order. On line 3 you destroy something. On line 4, what do you read?
</details>

---

## 🏁 Done?

**Now** compile and check the ones you were unsure about:

```bash
gcc -g -Wall -Wextra -fsanitize=address test.c -o test && ./test
```

Then go to [**solutions.md**](solutions.md) for the full worked answers — including *why*, not just
*what*.

### Where your misses point

| You missed | Re-read |
|---|---|
| Q1–Q5 | [Chapter 1: Pointers](../01-understanding-pointers.md) |
| Q4 specifically | [Chapter 2: Structs](../02-understanding-structs.md) — dot vs arrow |
| Q6–Q9 | [Chapter 3: Reading a Node](../03-reading-a-node.md) |
| Q10–Q14 | [Chapter 5: Traversing](../05-traversing-a-linked-list.md) |
| Q15–Q17 | [Chapter 4: malloc](../04-how-malloc-works.md) |
| Q18–Q19 | [Chapter 6: Inserting](../06-inserting-a-node.md) |
| Q20 | [Chapter 7: Deleting](../07-deleting-a-node.md) |

---

[← Chapter 10](../10-cheat-sheet.md) · [Back to README](../README.md) · [Next: medium.md →](medium.md) · [Solutions](solutions.md)

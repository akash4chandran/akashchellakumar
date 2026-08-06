# Chapter 2 — Understanding Structs

⏱️ **Time: ~30 minutes** · 🎯 **Goal: understand how C bundles several values into one thing**

[← Chapter 1: Pointers](01-understanding-pointers.md) · [Back to README](README.md) · [Next: Chapter 3 → Reading a Node](03-reading-a-node.md)

---

> **Good news:** this chapter is much easier than Chapter 1. Structs are genuinely simple. The only
> reason they seem hard is that they usually show up *at the same time* as pointers, and two new
> ideas at once feels like ten.

---

## 🧠 The Intuition

Imagine you're storing information about a student. You need:

- a roll number (an integer)
- a name (text)
- a marks total (an integer)

Without structs, you'd write:

```c
int roll1 = 101;
char name1[20] = "Asha";
int marks1 = 87;

int roll2 = 102;
char name2[20] = "Ravi";
int marks2 = 91;
```

This is a nightmare. Three loose variables per student, and nothing tells the compiler (or you) that
`roll1`, `name1`, and `marks1` belong together. Add a 40-student class and you're doomed.

**A struct is a labelled folder.**

```
   ┌──────────── struct Student ────────────┐
   │                                        │
   │   roll  :  101                         │
   │   name  :  "Asha"                      │
   │   marks :   87                         │
   │                                        │
   └────────────────────────────────────────┘
        ONE thing. Three compartments.
```

You define the folder's *shape* once, then stamp out as many folders as you need. That's it. That's
structs.

Real-world analogies that all work:

| Analogy | Shape (the definition) | Instances (the variables) |
|---|---|---|
| Form template | The blank admission form | Each filled-in form |
| Cookie cutter | The cutter | Each cookie |
| Contact card | The layout: name/phone/email | Each contact in your phone |

---

## 🔑 New Words in This Chapter

| Word | Say it as | What it means |
|---|---|---|
| `struct` | "struct" (short for *structure*) | The keyword that says *"I am defining a group of related variables."* |
| **member** / **field** | "member" or "field" | One compartment inside a struct. `roll` is a member of `Student`. Both words mean the same thing; textbooks mix them freely. |
| **struct definition** | "definition" | The blueprint. Creates no storage. Just describes a shape. |
| **struct variable** | "instance" / "variable" | An actual folder in memory, made from the blueprint. |
| `.` (dot) | **"'s"** — possessive | `s.roll` → *"s's roll."* Access a member of a struct **variable**. |
| `->` (arrow) | **"'s"** — also possessive! | `p->roll` → *"the roll of the struct that p points to."* Used when you have a **pointer**. |
| `typedef` | "type def" (type definition) | Gives an existing type a nickname, so you can type less. |
| `char name[20]` | "an array of 20 chars" | Text in C is an array of characters. 20 slots. |
| `sizeof` | "size of" | An operator that reports how many **bytes** a type occupies. |
| **byte** | "byte" | 8 bits. The unit memory is measured in. An `int` is usually 4 bytes. |
| `%s` | "percent ess" | In `printf`, means *"print a string here."* |
| `strcpy` | "string copy" | Copies text into a `char` array. Needs `#include <string.h>`. |

---

## 🔬 Program 1: defining and using a struct

```c
#include <stdio.h>

/* THE BLUEPRINT — this creates no memory, it only describes a shape */
struct Student {
    int  roll;
    char name[20];
    int  marks;
};

int main(void)
{
    /* THE ACTUAL FOLDER — this creates memory */
    struct Student s1;

    s1.roll  = 101;
    s1.marks = 87;

    printf("Roll  : %d\n", s1.roll);
    printf("Marks : %d\n", s1.marks);

    return 0;
}
```

### Line by line

| Line | Code | Plain English | Why this line exists |
|---|---|---|---|
| 4 | `struct Student {` | "Begin defining a new shape called `Student`." | Names the blueprint so we can refer to it later. |
| 5 | `int roll;` | "This shape has an integer compartment named `roll`." | Declares a member. |
| 6 | `char name[20];` | "...and a 20-character text compartment named `name`." | Text needs an array in C. |
| 7 | `int marks;` | "...and another integer named `marks`." | Another member. |
| 8 | `};` | "End of definition." | ⚠️ **The semicolon here is required.** Forgetting it produces a wall of confusing errors. |
| 13 | `struct Student s1;` | "Make an actual `Student` folder called `s1`." | **This is the line that uses memory.** The type name is two words: `struct Student`. |
| 15 | `s1.roll = 101;` | "s1's roll becomes 101." | The dot reaches inside the folder. |
| 16 | `s1.marks = 87;` | "s1's marks becomes 87." | Same. |
| 18 | `printf(... s1.roll)` | "Print s1's roll." | Reading works exactly like writing. |

> 🔑 **The most important sentence in this chapter:**
> `struct Student { ... };` uses **zero** memory. It's a shape, like the word "rectangle."
> `struct Student s1;` uses **real** memory. It's an actual rectangle you can put things in.

### 🗺️ Memory after this program

A struct's members sit **side by side, in order**, in one contiguous block:

```
       s1  (one struct Student — 28 bytes total)
   ┌─────────┬─────────────────────────┬─────────┐
   │  roll   │        name[20]         │  marks  │
   │   101   │  (uninitialized junk)   │   87    │
   └─────────┴─────────────────────────┴─────────┘
    4 bytes           20 bytes           4 bytes
   ▲
   │
   address of s1  (&s1)
```

> ⚠️ We never set `name`, so it contains garbage. Printing it with `%s` would output nonsense or
> crash. **Uninitialized struct members are just as dangerous as uninitialized pointers.**

---

## 🔬 Program 2: initializing properly, including text

```c
#include <stdio.h>
#include <string.h>       /* needed for strcpy */

struct Student {
    int  roll;
    char name[20];
    int  marks;
};

int main(void)
{
    /* Style A: initialize all members at once, in order */
    struct Student s1 = {101, "Asha", 87};

    /* Style B: create first, fill in later */
    struct Student s2;
    s2.roll = 102;
    strcpy(s2.name, "Ravi");    /* NOT s2.name = "Ravi"; */
    s2.marks = 91;

    printf("%d %s %d\n", s1.roll, s1.name, s1.marks);
    printf("%d %s %d\n", s2.roll, s2.name, s2.marks);

    return 0;
}
```

### Line by line — the tricky bits

| Line | Code | Plain English | Note |
|---|---|---|---|
| 2 | `#include <string.h>` | "Bring in the string toolbox." | Required for `strcpy`. |
| 13 | `struct Student s1 = {101, "Asha", 87};` | "Make a Student and fill all three compartments in declaration order." | **Order matters.** `{101, "Asha", 87}` maps to roll, name, marks. |
| 17 | `s2.roll = 102;` | "s2's roll becomes 102." | Numbers assign normally. |
| 18 | `strcpy(s2.name, "Ravi");` | "Copy the text `"Ravi"` into s2's name array." | ⚠️ You **cannot** write `s2.name = "Ravi";` — see mistakes below. |

### 🗺️ Memory

```
       s1                                            s2
   ┌───────┬──────────────────┬───────┐   ┌───────┬──────────────────┬───────┐
   │  101  │ A s h a \0 . . . │  87   │   │  102  │ R a v i \0 . . . │  91   │
   └───────┴──────────────────┴───────┘   └───────┴──────────────────┴───────┘
     roll        name[20]       marks       roll        name[20]       marks
```

The `\0` is the **null terminator** — an invisible zero byte that marks the end of the text. C uses
it to know where a string stops. `strcpy` adds it for you; this is one reason you use `strcpy`
instead of copying by hand.

---

## 🔬 Program 3: pointers to structs, and the arrow `->`

Here's where Chapter 1 and Chapter 2 collide — and where the arrow finally makes sense.

```c
#include <stdio.h>

struct Student {
    int roll;
    int marks;
};

int main(void)
{
    struct Student s = {101, 87};
    struct Student *p = &s;        /* p points to s */

    /* All THREE of these lines do exactly the same thing: */
    printf("%d\n", s.roll);        /* 1. direct                       */
    printf("%d\n", (*p).roll);     /* 2. dereference, then dot        */
    printf("%d\n", p->roll);       /* 3. the arrow — same as line 2   */

    p->marks = 95;                 /* change s.marks through p        */
    printf("%d\n", s.marks);       /* 95 */

    return 0;
}
```

### Line by line

| Line | Code | Plain English |
|---|---|---|
| 10 | `struct Student s = {101, 87};` | "Make a Student folder `s`, roll 101, marks 87." |
| 11 | `struct Student *p = &s;` | "**p is a pointer to a struct Student**, and it holds the address of `s`." |
| 14 | `s.roll` | "s's roll." We have the folder itself → use the **dot**. |
| 15 | `(*p).roll` | "The thing at p — that's the folder — and then its roll." |
| 16 | `p->roll` | "The roll of the folder p points to." **Identical to line 15, just prettier.** |
| 18 | `p->marks = 95;` | "Set the marks of the folder p points to, to 95." |
| 19 | `s.marks` | Prints 95, proving we edited the real `s`, not a copy. |

### 🔑 The arrow, finally explained

```
        ┌──────────────────────────────────────────────┐
        │                                              │
        │      p->roll     is EXACTLY the same as      │
        │                                              │
        │      (*p).roll                               │
        │                                              │
        │  "follow the pointer, then grab the field"   │
        │                                              │
        └──────────────────────────────────────────────┘
```

Why does `->` exist if `(*p).roll` already works? Because in linked list code you write this
thousands of times, and `(*(*head).next).data` is unreadable while `head->next->data` is fine.
`->` is pure convenience — but it is *the* symbol of linked list programming.

### ⚡ The rule that removes all doubt

| What you're holding | Use | Example |
|---|---|---|
| the struct itself | `.` (dot) | `s.roll` |
| a pointer to the struct | `->` (arrow) | `p->roll` |

**One-sentence memory trick:** *an arrow travels — use it when you have to travel to the struct.*

> ⚠️ **Why `(*p).roll` needs the parentheses:** the dot binds tighter than the star. So `*p.roll`
> is read by C as `*(p.roll)` — "the thing at p's roll" — which is nonsense and won't compile. The
> parentheses force the dereference to happen first. This is exactly why `->` was invented.

### 🗺️ Memory

```
   0x1000 ┌───────┬───────┐
        s │  101  │  95   │◄──────────┐
          └───────┴───────┘           │
            roll   marks              │
                                      │
   0x2000 ┌──────────┐                │
        p │  0x1000  │────────────────┘
          └──────────┘

   p        → 0x1000  (an address)
   *p       → the whole struct {101, 95}
   p->roll  → 101
   p->marks → 95
```

---

## 🔬 Program 4: `sizeof` — how big is my struct?

You need `sizeof` for Chapter 4 (`malloc`), so let's meet it here.

```c
#include <stdio.h>

struct Student {
    int  roll;      /* 4 bytes */
    char name[20];  /* 20 bytes */
    int  marks;     /* 4 bytes */
};

int main(void)
{
    printf("sizeof(int)            = %zu\n", sizeof(int));
    printf("sizeof(struct Student) = %zu\n", sizeof(struct Student));
    return 0;
}
```

Typical output:

```
sizeof(int)            = 4
sizeof(struct Student) = 28
```

| Line | Code | Plain English |
|---|---|---|
| 11 | `sizeof(int)` | "How many bytes does one int take?" Usually 4. |
| 12 | `sizeof(struct Student)` | "How many bytes does one whole Student folder take?" |
| — | `%zu` | The correct `printf` code for a `sizeof` result. (`%d` often works but is technically wrong.) |

> 💡 **Padding — a small surprise.** Sometimes `sizeof` a struct is *bigger* than the sum of its
> members. The compiler inserts invisible gaps ("padding") so members land on addresses the CPU
> likes. You don't need to control this. You just need to **never compute a struct's size by hand**
> — always ask `sizeof`. This is precisely why Chapter 4 writes `malloc(sizeof(struct Node))` and
> never `malloc(8)`.

---

## 🔖 `typedef`: giving your struct a nickname

You will see two styles in textbooks. They are the same thing.

### Style 1 — plain struct (what this guide uses)

```c
struct Node {
    int data;
    struct Node *next;
};

struct Node *head = NULL;      /* type name is TWO words */
```

### Style 2 — with typedef

```c
typedef struct Node {
    int data;
    struct Node *next;
} Node;                        /* "Node" is now a nickname for "struct Node" */

Node *head = NULL;             /* type name is ONE word */
```

| Line | Plain English |
|---|---|
| `typedef struct Node { ... } Node;` | "Define this shape, *and also* let me write `Node` instead of `struct Node` from now on." |
| `Node *head = NULL;` | Same as `struct Node *head = NULL;` |

### Which should you use?

| | Plain `struct Node *` | `typedef` + `Node *` |
|---|---|---|
| Typing | more | less |
| Clarity for beginners | ✅ the word `struct` reminds you what this is | ⚠️ hides that it's a struct |
| Common in textbooks | ✅ very | ✅ very |

**This guide uses Style 1 deliberately**, so the word `struct` keeps reminding you what you're
looking at. But if your professor uses `typedef`, mentally replace `Node` with `struct Node`
everywhere and nothing else changes.

> 📝 **Note on the inner line.** Inside the definition you must still write
> `struct Node *next;` (not `Node *next;`) in C, because the nickname `Node` doesn't exist yet at
> that point — it's created by the closing `} Node;`. Some compilers are lenient; don't rely on it.

---

<a id="mistakes"></a>

## ⚠️ Common Beginner Mistakes

### Mistake 1 — Forgetting the semicolon after the closing brace

```c
struct Student {
    int roll;
}                  /* 💀 missing semicolon */

int main(void) { ... }
```

The compiler produces a bizarre error pointing at `main`, not at the struct. **If you get a
nonsense error near a function, check the struct above it for a missing `;`.**

```c
struct Student {
    int roll;
};                 /* ✅ */
```

### Mistake 2 — Assigning a string with `=`

```c
struct Student s;
s.name = "Asha";        /* 💀 won't compile */
strcpy(s.name, "Asha"); /* ✅ */
```

`s.name` is an *array*, and C won't let you assign to a whole array. `strcpy` copies character by
character. (Numbers are fine with `=` — only arrays/strings need this.)

### Mistake 3 — Using `.` on a pointer, or `->` on a struct

```c
struct Student s, *p = &s;

p.roll  = 1;    /* 💀 p is a pointer, needs -> */
s->roll = 1;    /* 💀 s is a struct, needs .   */

p->roll = 1;    /* ✅ */
s.roll  = 1;    /* ✅ */
```

Good news: the compiler catches this one every time, with a clear message. If you see *"request for
member 'roll' in something not a structure or union"* — you used `.` where you needed `->`.

### Mistake 4 — Forgetting the word `struct` in the type

```c
Student s;          /* 💀 in C (this is valid C++, but not C) */
struct Student s;   /* ✅ in C */
```

C requires the `struct` keyword unless you added a `typedef`. This trips up anyone coming from C++
or Java.

### Mistake 5 — Assuming struct assignment copies deeply

```c
struct Student a = {101, "Asha", 87};
struct Student b = a;      /* ✅ this works! b is a full copy */
b.roll = 999;              /* a.roll is still 101 */
```

Struct assignment **is** allowed and copies every member. That's fine here. But — preview of a
trap — if a struct contains a *pointer*, the copy shares the pointed-to thing:

```c
struct Node x = {5, someNode};
struct Node y = x;         /* y.next and x.next point to the SAME node */
```

That's called a **shallow copy**, and it's a classic source of linked list bugs.

---

## 🎓 Quiz Time

<details>
<summary><b>▶ Q1. Does <code>struct Point { int x; int y; };</code> use any memory?</b></summary>

**No.** Zero bytes. It's a blueprint — a description of a shape.

Memory is used only when you create a variable:

```c
struct Point p1;              /* NOW 8 bytes exist */
struct Point arr[100];        /* NOW 800 bytes exist */
```

This distinction matters in Chapter 4: `sizeof(struct Node)` asks the *blueprint* how big a node
*would be*, without creating one.
</details>

<details>
<summary><b>▶ Q2. Rewrite <code>(*ptr).marks = 90;</code> using the arrow.</b></summary>

```c
ptr->marks = 90;
```

Both mean *"set the marks field of the struct that `ptr` points to, to 90."* The arrow is preferred
everywhere in real code.
</details>

<details>
<summary><b>▶ Q3. What's wrong with this?</b>

```c
struct Student s;
printf("%s\n", s.name);
```
</summary>

`s.name` was never initialized, so it holds whatever bytes were lying in that memory. `printf` with
`%s` will keep reading until it stumbles onto a zero byte — printing garbage, or crashing.

Fix it either way:

```c
struct Student s = {0};             /* zero every member */
/* or */
strcpy(s.name, "");                 /* make it an empty string */
```

**Rule: initialize everything before you read it.** Same rule as pointers in Chapter 1.
</details>

<details>
<summary><b>▶ Q4. Predict the output.</b>

```c
struct P { int x; };

void change(struct P s)  { s.x = 100; }
void reallyChange(struct P *s) { s->x = 100; }

int main(void) {
    struct P a = {1};
    change(a);
    printf("%d ", a.x);
    reallyChange(&a);
    printf("%d\n", a.x);
    return 0;
}
```
</summary>

**`1 100`**

- `change(a)` receives a **whole copy** of the struct. It edits the copy; `a` is untouched → still `1`.
- `reallyChange(&a)` receives the **address**, so `s->x = 100` reaches the real `a` → `100`.

This is Chapter 1's lesson wearing a struct costume — and it's exactly why every linked list
function in this guide takes pointers. Copying a whole struct is also slower than copying an
address, which is the second reason real code always passes pointers.
</details>

<details>
<summary><b>▶ Q5. Why does <code>*p.roll</code> fail to compile?</b></summary>

Because `.` binds tighter than `*`. C reads `*p.roll` as `*(p.roll)` — *"take p's roll field, then
dereference it."* But `p` is a pointer, not a struct, so it has no `roll` field. Error.

You need one of:

```c
(*p).roll     /* parentheses force the dereference first */
p->roll       /* the reason -> exists */
```
</details>

<details>
<summary><b>▶ Q6. Given <code>typedef struct Node { int data; struct Node *next; } Node;</code> — what are these two declarations?</b>

```c
Node a;
Node *b;
```
</summary>

- `Node a;` — an actual node **folder**, 8-ish bytes of real memory, holding a `data` and a `next`.
- `Node *b;` — a **pointer** to a node. Holds only an address. It does *not* create a node.

This distinction is the #1 confusion in Chapter 3. `Node *head = NULL;` creates a *pointer* and no
node at all — an empty list.
</details>

---

## 🏆 Challenge Problems

### Challenge 1 — Design a struct (⭐ easy)

Define a struct called `Book` with a title (up to 50 chars), an author (up to 30 chars), and a
price (a `float`). Create one, fill it in, and print it.

<details>
<summary><b>▶ Show answer</b></summary>

```c
#include <stdio.h>
#include <string.h>

struct Book {
    char  title[50];
    char  author[30];
    float price;
};

int main(void)
{
    struct Book b;

    strcpy(b.title,  "The C Programming Language");
    strcpy(b.author, "Kernighan and Ritchie");
    b.price = 499.50f;

    printf("%s by %s — Rs. %.2f\n", b.title, b.author, b.price);
    return 0;
}
```

- `%.2f` prints a float with exactly 2 decimal places.
- `499.50f` — the `f` suffix says *"this is a float, not a double."* Optional but tidy.
- Strings use `strcpy`; the number uses `=`.
</details>

### Challenge 2 — Modify through a pointer (⭐⭐ medium)

Write `void applyDiscount(struct Book *b, float percent)` that reduces `b`'s price by the given
percentage, and prove from `main` that the original changed.

<details>
<summary><b>▶ Show answer</b></summary>

```c
void applyDiscount(struct Book *b, float percent)
{
    b->price = b->price - (b->price * percent / 100.0f);
}

int main(void)
{
    struct Book b = {"C Book", "K&R", 500.0f};

    printf("Before: %.2f\n", b.price);   /* 500.00 */
    applyDiscount(&b, 10.0f);            /* pass the ADDRESS */
    printf("After : %.2f\n", b.price);   /* 450.00 */
    return 0;
}
```

Every access inside the function uses `b->price` because `b` is a pointer. If the parameter had been
`struct Book b` (no star), `main`'s copy would be untouched.
</details>

### Challenge 3 — A struct that contains a pointer (⭐⭐⭐ hard)

Predict the output, then explain the diagram.

```c
#include <stdio.h>

struct Wrapper {
    int  id;
    int *ref;
};

int main(void)
{
    int value = 10;

    struct Wrapper w1 = {1, &value};
    struct Wrapper w2 = w1;          /* struct copy */

    w2.id   = 2;
    *w2.ref = 99;

    printf("w1.id=%d w2.id=%d value=%d *w1.ref=%d\n",
            w1.id, w2.id, value, *w1.ref);
    return 0;
}
```

<details>
<summary><b>▶ Show answer</b></summary>

**`w1.id=1 w2.id=2 value=99 *w1.ref=99`**

`struct Wrapper w2 = w1;` copies both members — but copying a *pointer* copies the note, not the
room. So `w1.ref` and `w2.ref` both point at the same `value`.

```
      w1                        w2
   ┌────┬──────┐            ┌────┬──────┐
   │ 1  │ &val │            │ 2  │ &val │
   └────┴──┬───┘            └────┴──┬───┘
           │                        │
           └────────► ┌──────┐ ◄────┘
                value │  99  │     both arrows land here
                      └──────┘
```

- `w2.id = 2` touches only `w2`'s own compartment → `w1.id` stays `1`. ✅ independent
- `*w2.ref = 99` walks through the shared pointer → `value` becomes 99, and `*w1.ref` reads 99 too. ⚠️ shared

**This is the shallow-copy trap**, and it is the exact reason linked list bugs are so slippery: two
different variables can be looking at the same node without you noticing.
</details>

---

## 📌 Chapter 2 Summary

| Concept | One-line version |
|---|---|
| `struct` | Groups related variables into one labelled folder |
| definition | `struct X { ... };` — a blueprint, zero memory, **needs the semicolon** |
| variable | `struct X v;` — a real folder in memory |
| member | one compartment inside a struct |
| `.` | Use when you have **the struct** — `s.roll` |
| `->` | Use when you have **a pointer to the struct** — `p->roll` |
| `p->f` | Exactly `(*p).f` |
| `sizeof(T)` | How many bytes type `T` takes. **Never hand-count.** |
| `typedef` | A nickname so you can write `Node` instead of `struct Node` |
| shallow copy | Copying a struct copies its pointers, not what they point to |

### ✅ Before moving on, you should be able to:

- [ ] Write a struct definition from memory, semicolon included
- [ ] Explain why the definition uses no memory but the variable does
- [ ] Choose between `.` and `->` without hesitating
- [ ] Say what `p->next` means in plain English
- [ ] Explain why `sizeof` is safer than counting bytes yourself

---

**Next up:** we combine Chapter 1 and Chapter 2 into the single weirdest-looking idea in beginner C
— **a struct that contains a pointer to itself.** It looks impossible. It isn't.

[← Chapter 1: Pointers](01-understanding-pointers.md) · [Back to README](README.md) · [Next: Chapter 3 → Reading a Node](03-reading-a-node.md)

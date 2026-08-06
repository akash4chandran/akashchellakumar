# assets/

Runnable C source for the guide. Everything here compiles and has been tested.

| File | What it is |
|---|---|
| [`linked-list-complete.c`](linked-list-complete.c) | ✅ **The reference implementation.** Every operation in the guide, correct and leak-free, with a 42-check test harness. |
| [`buggy-m15.c`](buggy-m15.c) | ⚠️ **Intentionally broken.** Exercise M15, kept as-is so you can watch a sanitizer find bugs that reading alone misses. |

---

## `linked-list-complete.c` — the reference implementation

Use this when your own code misbehaves: **diff yours against this.**

```bash
gcc -g -Wall -Wextra -fsanitize=address linked-list-complete.c -o list
./list
```

Expected: **42 / 42 checks passed**, zero warnings, zero sanitizer errors.

```bash
gcc -g -Wall -Wextra linked-list-complete.c -o list_vg
valgrind --leak-check=full ./list_vg
```

Expected: **`27 allocs, 27 frees`** and **`All heap blocks were freed -- no leaks are possible`**.

### What's inside

| Section | Functions | Chapter |
|---|---|---|
| Creation | `createNode` | [4](../04-how-malloc-works.md) |
| Traversal | `printList`, `countNodes`, `sumList`, `search`, `findMax` | [5](../05-traversing-a-linked-list.md) |
| Insertion | `insertAtBeginning`, `insertAtEnd`, `insertAfter`, `insertAtPosition`, `insertSorted` | [6](../06-inserting-a-node.md) |
| Deletion | `deleteFirst`, `deleteLast`, `deleteByValue`, `deleteAll`, `deleteAtPosition`, `freeList` | [7](../07-deleting-a-node.md) |
| Classics | `reverseList`, `findMiddle`, `hasCycle`, `mergeSorted`, `nthFromEnd` | [8](../08-common-interview-programs.md) |
| Debugging | `dumpList` | [9](../09-debugging-linked-lists.md) |

The test harness deliberately exercises the awkward cases first — **empty list, one node, two nodes** —
because that's where real bugs live. Read `main` to see what a thorough test actually looks like.

### Reusing it

Every function is self-contained and commented with *why* each line exists, not just what it does.
Copy what you need. The comments marking the Golden Rules and the required guard clauses are the parts
worth keeping.

---

## `buggy-m15.c` — the one that lies to you

This file exists to teach one thing: **a program can compile with zero warnings, produce the right
answer, and still be badly broken** — or crash on one machine and pass on another, from identical
source.

Run all three and compare what each tells you:

```bash
# 1. plain build — on glibc this segfaults; elsewhere it prints "1 2 4 5"
gcc -Wall -Wextra buggy-m15.c -o buggy && ./buggy

# 2. AddressSanitizer — names the bug and BOTH line numbers, on any platform
gcc -g -fsanitize=address buggy-m15.c -o buggy && ./buggy

# 3. valgrind — reports the memory leak nothing else mentioned
gcc -g buggy-m15.c -o buggy_vg && valgrind --leak-check=full ./buggy_vg
```

Step 1 gives you a symptom that varies by machine and tells you nothing about the cause. Step 2 gives
you `heap-use-after-free`, the line that read the freed memory, and the line that freed it.

**That contrast is the entire argument for [Chapter 9](../09-debugging-linked-lists.md).**

The file's header comment explains why glibc in particular crashes (its allocator writes tcache
metadata into the freed block, landing exactly on the `next` field). Full bug analysis and the
corrected version: [`../exercises/solutions.md`](../exercises/solutions.md) → M15.

> ⚠️ **Do not copy code from this file into your own work.** It is wrong on purpose.

---

## Compiler flags used throughout

```bash
gcc -g -Wall -Wextra -fsanitize=address -fsanitize=undefined prog.c -o prog
```

| Flag | Why |
|---|---|
| `-g` | debug symbols, so tools can name your lines |
| `-Wall -Wextra` | warnings — free bug reports |
| `-fsanitize=address` | catches use-after-free, double-free, overruns, leaks, **with line numbers** |
| `-fsanitize=undefined` | catches overflow, misaligned pointers, and other UB |

Tested with **gcc 13.3** on Linux. Everything here is portable C99 and should build unchanged with
clang, or on macOS and WSL. `valgrind` is Linux-only; `-fsanitize=address` works on all three and is
the better default anyway.

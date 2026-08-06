/* ===========================================================================
 * buggy-m15.c
 *
 * ⚠️  THIS PROGRAM IS INTENTIONALLY BROKEN. DO NOT COPY IT.  ⚠️
 *
 * This is exercise M15 from ../exercises/medium.md, preserved exactly as
 * written so you can watch a sanitizer find bugs that reading alone misses.
 *
 * It compiles with ZERO warnings. It is wrong in three separate ways, and
 * WHAT IT DOES AT RUNTIME DEPENDS ON YOUR C LIBRARY:
 *
 *   - On modern glibc (2.26+) it segfaults, printing nothing at all.
 *   - On other allocators it prints "1 2 4 5" -- the correct answer -- and
 *     you would never know anything was wrong.
 *
 * That variability IS the lesson. This is undefined behaviour: the same
 * source, compiled without warnings, silently does different things on
 * different machines. See the note at the bottom for why glibc crashes.
 *
 * THE WHOLE POINT -- run all three and compare:
 *
 *   1. Build it normally. Note that the symptom (crash or wrong-but-silent
 *      success) tells you nothing about WHAT is broken or WHERE.
 *          gcc -Wall -Wextra buggy-m15.c -o buggy && ./buggy
 *
 *   2. Now build it with the sanitizer. It names the bug, the line that
 *      read the freed memory, AND the line that freed it.
 *          gcc -g -fsanitize=address buggy-m15.c -o buggy && ./buggy
 *
 *   3. Then run valgrind to see the leak nothing else reported.
 *          gcc -g buggy-m15.c -o buggy_vg && valgrind --leak-check=full ./buggy_vg
 *
 * That contrast -- a bare "Segmentation fault" versus "heap-use-after-free:
 * READ at line 72, freed at line 69" -- is the most useful thing this file
 * can teach you.
 *
 * The three bugs, and the corrected version, are in ../exercises/solutions.md
 * (see M15). Try to find them yourself first.
 *
 * Guide: ../README.md
 * License: MIT (see ../LICENSE)
 * ======================================================================== */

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

/* ---------------------------------------------------------------------------
 * BONUS: once you've found the three bugs, predict what each of these does
 * on the ORIGINAL (broken) version BEFORE you run it:
 *
 *     deleteAll(&head, 1);      the HEAD matches -- what is prev?
 *     deleteAll(&head, 5);      the TAIL matches
 *     deleteAll(&head, 99);     nothing matches
 *
 * Then build a list like  3 -> 3 -> 4  and delete 3. Two ADJACENT matches
 * expose the third bug, which the plain 1..5 test never touches.
 *
 * That is the lesson: the test that passes is not the test that matters.
 * ---------------------------------------------------------------------------
 *
 * WHY GLIBC SPECIFICALLY CRASHES (worth understanding, not memorising):
 *
 * When you free() a small block, glibc puts it on a "tcache" free-list and
 * stores its bookkeeping INSIDE the block you just gave back -- a `next`
 * pointer at offset 0 and a `key` at offset 8.
 *
 * A struct Node is laid out:   data at offset 0 (4 bytes + 4 padding)
 *                              next at offset 8
 *
 * So offset 8 is exactly where node->next lives. free() overwrites it with
 * tcache's key. The very next line, `curr = curr->next`, therefore reads
 * allocator metadata instead of a node address -- and dereferencing it dies.
 *
 * On an allocator that does not scribble on freed blocks, node->next survives
 * and the program appears to work perfectly. Same bug, opposite symptom.
 * ------------------------------------------------------------------------ */

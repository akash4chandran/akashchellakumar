/* ===========================================================================
 * linked-list-complete.c
 *
 * A complete, correct, leak-free singly linked list in C.
 * Every operation taught in the guide, in one runnable file.
 *
 * This is the REFERENCE IMPLEMENTATION. When your own code misbehaves,
 * diff it against this.
 *
 * COMPILE AND RUN:
 *     gcc -g -Wall -Wextra -fsanitize=address linked-list-complete.c -o list
 *     ./list
 *
 * CHECK FOR LEAKS:
 *     valgrind --leak-check=full ./list
 *
 * Expected result: all tests pass, zero leaks, zero sanitizer errors.
 *
 * Guide: ../README.md
 * License: MIT (see ../LICENSE)
 * ======================================================================== */

#include <stdio.h>
#include <stdlib.h>

/* ---------------------------------------------------------------------------
 * THE NODE                                          (Chapter 3)
 * ------------------------------------------------------------------------ */

struct Node {
    int data;                   /* the payload */
    struct Node *next;          /* the link — a POINTER, so this isn't infinite */
};

/* ---------------------------------------------------------------------------
 * CREATION                                          (Chapter 4)
 * ------------------------------------------------------------------------ */

/* Allocate one node on the heap, fully initialized.
 * Returns NULL if the heap is exhausted. */
struct Node *createNode(int value)
{
    struct Node *newNode = malloc(sizeof(struct Node));

    if (newNode == NULL) {                  /* ALWAYS check */
        fprintf(stderr, "createNode: out of memory\n");
        return NULL;
    }

    newNode->data = value;
    newNode->next = NULL;                   /* NEVER skip this */

    return newNode;                         /* safe: the node is on the HEAP */
}

/* ---------------------------------------------------------------------------
 * TRAVERSAL                                         (Chapter 5)
 * ------------------------------------------------------------------------ */

void printList(struct Node *head)
{
    struct Node *temp = head;               /* never walk with head */

    while (temp != NULL) {                  /* guard against NULL */
        printf("%d -> ", temp->data);
        temp = temp->next;                  /* the step */
    }
    printf("NULL\n");
}

int countNodes(struct Node *head)
{
    int count = 0;                          /* 0, so an empty list returns 0 */
    struct Node *temp = head;

    while (temp != NULL) {
        count++;
        temp = temp->next;
    }
    return count;
}

int sumList(struct Node *head)
{
    int sum = 0;
    struct Node *temp = head;

    while (temp != NULL) {
        sum += temp->data;
        temp = temp->next;
    }
    return sum;
}

/* Returns the 1-based position of the first node holding `key`, or -1. */
int search(struct Node *head, int key)
{
    struct Node *temp = head;
    int position = 1;

    while (temp != NULL) {
        if (temp->data == key) {
            return position;
        }
        temp = temp->next;
        position++;
    }
    return -1;                              /* not found */
}

/* Writes the maximum to *out. Returns 1 on success, 0 if the list is empty. */
int findMax(struct Node *head, int *out)
{
    if (head == NULL) {
        return 0;
    }

    int max = head->data;
    struct Node *temp = head->next;

    while (temp != NULL) {
        if (temp->data > max) {
            max = temp->data;
        }
        temp = temp->next;
    }

    *out = max;
    return 1;
}

/* ---------------------------------------------------------------------------
 * INSERTION                                         (Chapter 6)
 *
 * GOLDEN RULE: point the new node OUTWARD first, attach it second.
 * ------------------------------------------------------------------------ */

void insertAtBeginning(struct Node **head_ref, int value)
{
    struct Node *newNode = createNode(value);
    if (newNode == NULL) return;

    newNode->next = *head_ref;              /* 1. point outward */
    *head_ref     = newNode;                /* 2. attach        */
}

void insertAtEnd(struct Node **head_ref, int value)
{
    struct Node *newNode = createNode(value);
    if (newNode == NULL) return;

    if (*head_ref == NULL) {                /* empty list: required guard */
        *head_ref = newNode;
        return;
    }

    struct Node *temp = *head_ref;
    while (temp->next != NULL) {            /* stop ON the last node */
        temp = temp->next;
    }
    temp->next = newNode;
}

void insertAfter(struct Node *prevNode, int value)
{
    if (prevNode == NULL) {
        fprintf(stderr, "insertAfter: prevNode must not be NULL\n");
        return;
    }

    struct Node *newNode = createNode(value);
    if (newNode == NULL) return;

    newNode->next  = prevNode->next;        /* 1. point outward */
    prevNode->next = newNode;               /* 2. attach        */
}

/* Positions are 1-based. pos == length+1 appends. */
void insertAtPosition(struct Node **head_ref, int value, int pos)
{
    if (pos < 1) {
        fprintf(stderr, "insertAtPosition: invalid position %d\n", pos);
        return;
    }

    if (pos == 1) {                         /* only case that changes head */
        insertAtBeginning(head_ref, value);
        return;
    }

    /* Walk to the node at pos-1. Validate BEFORE allocating, so there is
     * no cleanup path to forget. */
    struct Node *temp = *head_ref;
    int i;
    for (i = 1; i < pos - 1 && temp != NULL; i++) {
        temp = temp->next;
    }

    if (temp == NULL) {
        fprintf(stderr, "insertAtPosition: position %d out of range\n", pos);
        return;
    }

    struct Node *newNode = createNode(value);
    if (newNode == NULL) return;

    newNode->next = temp->next;             /* 1. point outward */
    temp->next    = newNode;                /* 2. attach        */
}

/* Keeps the list in ascending order. */
void insertSorted(struct Node **head_ref, int value)
{
    struct Node *newNode = createNode(value);
    if (newNode == NULL) return;

    /* Empty list, or the new value belongs at the front.
     * The NULL check MUST come first — && short-circuits. */
    if (*head_ref == NULL || (*head_ref)->data >= value) {
        newNode->next = *head_ref;
        *head_ref     = newNode;
        return;
    }

    struct Node *temp = *head_ref;
    while (temp->next != NULL && temp->next->data < value) {
        temp = temp->next;
    }

    newNode->next = temp->next;
    temp->next    = newNode;
}

/* ---------------------------------------------------------------------------
 * DELETION                                          (Chapter 7)
 *
 * GOLDEN RULE: remember, UNLINK, then free.
 * ------------------------------------------------------------------------ */

void deleteFirst(struct Node **head_ref)
{
    if (*head_ref == NULL) {
        printf("deleteFirst: list is empty\n");
        return;
    }

    struct Node *victim = *head_ref;        /* 1. remember */
    *head_ref = (*head_ref)->next;          /* 2. unlink   */
    free(victim);                           /* 3. free     */
}

void deleteLast(struct Node **head_ref)
{
    if (*head_ref == NULL) {
        printf("deleteLast: list is empty\n");
        return;
    }

    if ((*head_ref)->next == NULL) {        /* exactly one node */
        free(*head_ref);
        *head_ref = NULL;                   /* the list is now empty */
        return;
    }

    struct Node *temp = *head_ref;
    while (temp->next->next != NULL) {      /* stop at the SECOND-TO-LAST */
        temp = temp->next;
    }

    free(temp->next);
    temp->next = NULL;                      /* temp is the new tail */
}

/* Removes the FIRST node holding `key`. */
void deleteByValue(struct Node **head_ref, int key)
{
    if (*head_ref == NULL) {
        printf("deleteByValue: list is empty\n");
        return;
    }

    struct Node *prev = NULL;               /* NULL, not *head_ref */
    struct Node *curr = *head_ref;

    /* NULL check FIRST — && short-circuits left to right. */
    while (curr != NULL && curr->data != key) {
        prev = curr;
        curr = curr->next;                  /* prev first, then curr */
    }

    if (curr == NULL) {
        printf("deleteByValue: %d not found\n", key);
        return;
    }

    if (prev == NULL) {                     /* the head was the victim */
        *head_ref = curr->next;
    } else {
        prev->next = curr->next;            /* unlink */
    }
    free(curr);                             /* then free */
}

/* Removes EVERY node holding `key`. */
void deleteAll(struct Node **head_ref, int key)
{
    struct Node *prev = NULL;
    struct Node *curr = *head_ref;

    while (curr != NULL) {
        if (curr->data == key) {
            struct Node *nextNode = curr->next;   /* SAVE before freeing */

            if (prev == NULL) {
                *head_ref = nextNode;
            } else {
                prev->next = nextNode;
            }

            free(curr);
            curr = nextNode;                /* advance curr, NOT prev */
        } else {
            prev = curr;
            curr = curr->next;
        }
    }
}

/* Positions are 1-based. */
void deleteAtPosition(struct Node **head_ref, int pos)
{
    if (*head_ref == NULL || pos < 1) {
        printf("deleteAtPosition: invalid\n");
        return;
    }

    if (pos == 1) {
        deleteFirst(head_ref);
        return;
    }

    struct Node *prev = *head_ref;
    int i;
    for (i = 1; i < pos - 1 && prev != NULL; i++) {
        prev = prev->next;
    }

    /* prev must exist AND have a successor. Order matters (short-circuit). */
    if (prev == NULL || prev->next == NULL) {
        printf("deleteAtPosition: position %d out of range\n", pos);
        return;
    }

    struct Node *victim = prev->next;
    prev->next = victim->next;              /* unlink */
    free(victim);                           /* free   */
}

void freeList(struct Node **head_ref)
{
    struct Node *curr = *head_ref;

    while (curr != NULL) {
        struct Node *nextNode = curr->next; /* 1. SAVE */
        free(curr);                         /* 2. FREE */
        curr = nextNode;                    /* 3. MOVE */
    }

    *head_ref = NULL;                       /* 4. leave an honest empty list */
}

/* ---------------------------------------------------------------------------
 * CLASSIC PROGRAMS                                   (Chapter 8)
 * ------------------------------------------------------------------------ */

/* Reverse in place. Returns the NEW head. Call as: head = reverseList(head); */
struct Node *reverseList(struct Node *head)
{
    struct Node *prev = NULL;
    struct Node *curr = head;
    struct Node *next = NULL;

    while (curr != NULL) {
        next       = curr->next;            /* 1. save before destroying */
        curr->next = prev;                  /* 2. flip                   */
        prev       = curr;                  /* 3. advance prev           */
        curr       = next;                  /* 4. advance curr           */
    }

    return prev;                            /* prev, NOT curr */
}

/* For even-length lists this returns the SECOND of the two middles. */
struct Node *findMiddle(struct Node *head)
{
    if (head == NULL) return NULL;

    struct Node *slow = head;
    struct Node *fast = head;

    /* Both checks required: one for even lengths, one for odd. */
    while (fast != NULL && fast->next != NULL) {
        slow = slow->next;
        fast = fast->next->next;
    }
    return slow;
}

/* Floyd's tortoise and hare. O(1) space. */
int hasCycle(struct Node *head)
{
    struct Node *slow = head;
    struct Node *fast = head;

    while (fast != NULL && fast->next != NULL) {
        slow = slow->next;
        fast = fast->next->next;

        if (slow == fast) {                 /* compare POINTERS, not data */
            return 1;
        }
    }
    return 0;
}

/* Merges two sorted lists by rewiring. Both inputs are consumed —
 * do not use `a` or `b` afterwards. */
struct Node *mergeSorted(struct Node *a, struct Node *b)
{
    if (a == NULL) return b;
    if (b == NULL) return a;

    struct Node *head;

    if (a->data <= b->data) {
        head = a;
        a = a->next;
    } else {
        head = b;
        b = b->next;
    }

    struct Node *tail = head;

    while (a != NULL && b != NULL) {
        if (a->data <= b->data) {
            tail->next = a;
            a = a->next;
        } else {
            tail->next = b;
            b = b->next;
        }
        tail = tail->next;
    }

    tail->next = (a != NULL) ? a : b;       /* attach the whole remainder */

    return head;
}

/* Returns the nth node from the end (1-based), or NULL. */
struct Node *nthFromEnd(struct Node *head, int n)
{
    if (head == NULL || n <= 0) return NULL;

    struct Node *front = head;
    struct Node *back  = head;
    int i;

    for (i = 0; i < n; i++) {               /* open a gap of n */
        if (front == NULL) return NULL;     /* list shorter than n */
        front = front->next;
    }

    while (front != NULL) {                 /* slide the gap along */
        front = front->next;
        back  = back->next;
    }
    return back;
}

/* ---------------------------------------------------------------------------
 * DEBUG HELPERS                                      (Chapter 9)
 * ------------------------------------------------------------------------ */

/* Print values, addresses, and links. Stops after `limit` nodes so it can
 * never hang on a cycle. Keep this in every program you write. */
void dumpList(const char *label, struct Node *head, int limit)
{
    struct Node *temp = head;
    int i = 0;

    printf("\n=== %s ===\n", label);
    printf("head = %p\n", (void *)head);

    if (head == NULL) {
        printf("  (list is EMPTY)\n\n");
        return;
    }

    while (temp != NULL && i < limit) {
        printf("  [%d] addr=%p  data=%-6d  next=%p\n",
               i, (void *)temp, temp->data, (void *)temp->next);
        temp = temp->next;
        i++;
    }

    if (temp != NULL) {
        printf("  !!! stopped after %d nodes - CYCLE SUSPECTED !!!\n", limit);
    } else {
        printf("  (ends properly at NULL)\n");
    }
    printf("\n");
}

/* ---------------------------------------------------------------------------
 * TEST HARNESS
 *
 * Exercises every edge case from Chapter 9's table.
 * Nothing here may crash, and nothing may leak.
 * ------------------------------------------------------------------------ */

static int testsRun = 0;
static int testsPassed = 0;

static void check(const char *what, int condition)
{
    testsRun++;
    if (condition) {
        testsPassed++;
        printf("  [PASS] %s\n", what);
    } else {
        printf("  [FAIL] %s\n", what);
    }
}

int main(void)
{
    struct Node *head = NULL;
    int max;

    /* ---- EDGE CASE 1: the empty list. Nothing may crash. ---------------- */
    printf("--- empty list ---\n");
    printList(head);
    check("count of empty list is 0", countNodes(head) == 0);
    check("sum of empty list is 0", sumList(head) == 0);
    check("search in empty list returns -1", search(head, 10) == -1);
    check("findMax on empty list fails cleanly", findMax(head, &max) == 0);
    check("findMiddle of empty list is NULL", findMiddle(head) == NULL);
    check("empty list has no cycle", hasCycle(head) == 0);
    check("nthFromEnd on empty list is NULL", nthFromEnd(head, 1) == NULL);
    deleteFirst(&head);                     /* must not crash */
    deleteLast(&head);                      /* must not crash */
    deleteByValue(&head, 10);               /* must not crash */
    deleteAtPosition(&head, 1);             /* must not crash */

    /* ---- EDGE CASE 2: one node ----------------------------------------- */
    printf("\n--- one node ---\n");
    insertAtEnd(&head, 10);                 /* insert into an EMPTY list */
    printList(head);
    check("count is 1", countNodes(head) == 1);
    check("middle of one node is that node", findMiddle(head) == head);
    check("1st from end is the only node", nthFromEnd(head, 1) == head);
    check("2nd from end is NULL", nthFromEnd(head, 2) == NULL);
    deleteLast(&head);                      /* head must become NULL */
    check("deleting the only node empties the list", head == NULL);

    /* ---- EDGE CASE 3: two nodes ---------------------------------------- */
    printf("\n--- two nodes ---\n");
    insertAtEnd(&head, 10);
    insertAtEnd(&head, 20);
    printList(head);
    deleteByValue(&head, 10);               /* delete the HEAD */
    check("deleting the head leaves 20", head != NULL && head->data == 20);
    deleteByValue(&head, 20);               /* delete the only remaining node */
    check("list is empty again", head == NULL);

    /* ---- NORMAL OPERATION: five nodes ---------------------------------- */
    printf("\n--- five nodes ---\n");
    int i;
    for (i = 1; i <= 5; i++) {
        insertAtEnd(&head, i * 10);         /* 10 20 30 40 50 */
    }
    printList(head);
    check("count is 5", countNodes(head) == 5);
    check("sum is 150", sumList(head) == 150);
    check("search(30) is position 3", search(head, 30) == 3);
    check("search(99) is -1", search(head, 99) == -1);
    check("findMax succeeds", findMax(head, &max) == 1);
    check("max is 50", max == 50);
    check("middle of 5 nodes is 30", findMiddle(head)->data == 30);
    check("2nd from end is 40", nthFromEnd(head, 2)->data == 40);
    check("5th from end is 10", nthFromEnd(head, 5)->data == 10);
    check("6th from end is NULL", nthFromEnd(head, 6) == NULL);
    check("no cycle", hasCycle(head) == 0);

    /* ---- INSERTION variants -------------------------------------------- */
    printf("\n--- insertion ---\n");
    insertAtBeginning(&head, 5);            /* 5 10 20 30 40 50 */
    check("prepend puts 5 at the front", head->data == 5);
    insertAfter(head->next, 15);            /* 5 10 15 20 30 40 50 */
    check("insertAfter placed 15 third", search(head, 15) == 3);
    insertAtPosition(&head, 1, 1);          /* 1 5 10 15 20 30 40 50 */
    check("insertAtPosition(1) is the new head", head->data == 1);
    insertAtPosition(&head, 60, countNodes(head) + 1);   /* appends */
    check("insertAtPosition at length+1 appends", search(head, 60) == 9);
    insertAtPosition(&head, 99, 999);       /* out of range: no change */
    check("out-of-range insert changed nothing", search(head, 99) == -1);
    printList(head);

    /* ---- DELETION variants --------------------------------------------- */
    printf("\n--- deletion ---\n");
    deleteFirst(&head);                     /* removes 1 */
    deleteLast(&head);                      /* removes 60 */
    deleteByValue(&head, 20);               /* middle */
    deleteByValue(&head, 12345);            /* not present */
    deleteAtPosition(&head, 2);             /* removes the 2nd node */
    printList(head);
    check("list is still well-formed", hasCycle(head) == 0);

    /* ---- REVERSE -------------------------------------------------------- */
    printf("\n--- reverse ---\n");
    int firstBefore = head->data;
    head = reverseList(head);               /* MUST assign the result */
    printList(head);
    check("reverse moved the old head to the tail",
          nthFromEnd(head, 1)->data == firstBefore);
    head = reverseList(head);               /* reverse back */
    check("double reverse restores the original head", head->data == firstBefore);

    /* ---- duplicates ----------------------------------------------------- */
    printf("\n--- deleteAll with duplicates ---\n");
    struct Node *dups = NULL;
    insertAtEnd(&dups, 7);
    insertAtEnd(&dups, 7);
    insertAtEnd(&dups, 3);
    insertAtEnd(&dups, 7);
    printList(dups);
    deleteAll(&dups, 7);                    /* removes leading AND trailing */
    printList(dups);
    check("deleteAll removed every 7", search(dups, 7) == -1);
    check("only 3 remains", countNodes(dups) == 1 && dups->data == 3);
    deleteAll(&dups, 3);                    /* delete the last one */
    check("deleteAll can empty the list", dups == NULL);
    freeList(&dups);                        /* already empty — must be safe */

    /* ---- sorted insertion ----------------------------------------------- */
    printf("\n--- insertSorted ---\n");
    struct Node *sorted = NULL;
    insertSorted(&sorted, 30);
    insertSorted(&sorted, 10);
    insertSorted(&sorted, 20);
    insertSorted(&sorted, 5);
    insertSorted(&sorted, 40);
    printList(sorted);                      /* 5 10 20 30 40 */
    check("insertSorted produced ascending order",
          sorted->data == 5 && nthFromEnd(sorted, 1)->data == 40);

    /* ---- merge ---------------------------------------------------------- */
    printf("\n--- mergeSorted ---\n");
    struct Node *a = NULL, *b = NULL;
    insertAtEnd(&a, 1); insertAtEnd(&a, 3); insertAtEnd(&a, 5);
    insertAtEnd(&b, 2); insertAtEnd(&b, 4);
    struct Node *merged = mergeSorted(a, b);
    a = NULL;                               /* a and b are consumed — */
    b = NULL;                               /* null them so we can't misuse them */
    printList(merged);                      /* 1 2 3 4 5 */
    check("merge produced 5 nodes", countNodes(merged) == 5);
    check("merge is sorted",
          merged->data == 1 && nthFromEnd(merged, 1)->data == 5);

    /* ---- dumpList demo -------------------------------------------------- */
    dumpList("merged list", merged, 20);

    /* ---- CLEAN UP: every malloc needs a matching free ------------------- */
    freeList(&head);
    freeList(&sorted);
    freeList(&merged);
    check("freeList empties head", head == NULL);
    check("freeList empties sorted", sorted == NULL);
    check("freeList empties merged", merged == NULL);

    /* Using the list after freeing it must be safe, because freeList
     * set the pointers to NULL. */
    printList(head);
    deleteFirst(&head);

    /* ---- RESULTS -------------------------------------------------------- */
    printf("\n========================================\n");
    printf("  %d / %d checks passed\n", testsPassed, testsRun);
    printf("========================================\n");

    if (testsPassed != testsRun) {
        return 1;                           /* nonzero = failure */
    }

    printf("\nAll tests passed. Now confirm memory is clean:\n");
    printf("  valgrind --leak-check=full ./list\n");
    printf("Expected: \"All heap blocks were freed -- no leaks are possible\"\n");

    return 0;
}

/* words.c: the most frequent words of a text.    ./words 5 < ../data/well.txt */
#include <ctype.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct Word {
    char *text;                 /* in its own block */
    int count;
    struct Word *next;
} Word;

/* Counts one more occurrence of the text s, and returns the head of the list. */
Word *count_word(Word *head, const char s[])
{
    /* TODO 42.5: if the word is in the list, add 1 to its count; otherwise put a new node in front */
    (void)s; return head;
}

/* For qsort on an array of pointers to nodes: larger counts first, then the order of the alphabet. */
int compare_word(const void *p, const void *q)
{
    const Word *a = *(const Word *const *)p, *b = *(const Word *const *)q;
    if (a->count != b->count) {
        return a->count > b->count ? -1 : 1;
    }
    return strcmp(a->text, b->text);
}

/* Prints the k most frequent words of a list with n nodes. */
void print_top(Word *head, int n, int k)
{
    /* TODO 42.6: put the addresses of the nodes into an array, and sort the array with compare_word */
    (void)head; (void)n; (void)k; (void)compare_word;
}

int main(int argc, char *argv[])
{
    int k = argc > 1 ? atoi(argv[1]) : 10;
    Word *head = NULL;
    char s[50];
    int len = 0, ch, total = 0, n = 0;

    do {
        ch = getchar();
        if (ch != EOF && isalpha(ch) && len < 49) {
            s[len++] = tolower(ch);
        } else if (len > 0) {
            s[len] = '\0';
            head = count_word(head, s);
            total++;
            len = 0;
        }
    } while (ch != EOF);
    for (Word *p = head; p != NULL; p = p->next) {
        n++;
    }
    printf("%d words, %d different\n", total, n);
    print_top(head, n, k);
    while (head != NULL) {
        Word *next = head->next;
        free(head->text);
        free(head);
        head = next;
    }
    return 0;
}

/* chain.c: a list of words, the last one first. The program has three mistakes. (To keep it short, the results of
 * malloc are not tested. This is not one of the three.) */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct Node {
    char *text;
    struct Node *next;
} Node;

/* Prints the words from the last to the first, and gives back all memory. */
void print_back(char *word[], int n)
{
    /* TODO 44.5: repair the three mistakes */
    Node *head = NULL;
    for (int i = 0; i < n; i++) {
        Node *p = malloc(sizeof p);
        p->text = malloc(strlen(word[i]) + 1);
        strcpy(p->text, word[i]);
        p->next = head;
        head = p;
    }
    while (head != NULL) {
        printf("%s ", head->text);
        free(head);
        head = head->next;
    }
}

int main(int argc, char *argv[])
{
    print_back(argv + 1, argc - 1);
    printf("\n");
    return 0;
}

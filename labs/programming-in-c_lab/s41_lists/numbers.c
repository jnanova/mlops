/* numbers.c: reads whole numbers into a list.    make    ./numbers */
#include <stdio.h>
#include "list.h"

int main(void)
{
    Node *stack = NULL, *list = NULL;
    int x;

    while (scanf("%d", &x) == 1) {
        stack = push_front(stack, x);
        list = append(list, x);
    }
    printf("pushed in front: ");
    print_list(stack);
    printf("appended:        ");
    print_list(list);
    printf("%d nodes; the number 7 is %s the list\n", length(list), find(list, 7) != NULL ? "in" : "not in");
    list = reverse(list);
    printf("reversed:        ");
    print_list(list);
    free_list(stack);
    free_list(list);
    return 0;
}

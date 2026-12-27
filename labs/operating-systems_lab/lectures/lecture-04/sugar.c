/* sugar.c: the most sugary of four biscuits (made-up values), with a bug to find */
#include <stdio.h>

struct item { const char *name; double sugars; };

static int most_sugar(const struct item *it, int n) {
    int best = 0;
    int top = it[0].sugars;             /* the largest so far */
    for (int i = 1; i < n; i++)
        if (it[i].sugars > top) {
            best = i;
            top = it[i].sugars;
        }
    return best;
}

int main(void) {
    struct item b[] = {{"glucose biscuit", 25.0}, {"cream biscuit", 33.9},
                       {"cookie", 33.4}, {"marie biscuit", 21.0}};
    int k = most_sugar(b, 4);
    printf("most sugar: %s, %.1f g\n", b[k].name, b[k].sugars);
    return 0;
}

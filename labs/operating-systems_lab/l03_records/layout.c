/* layout.c: the size of each structure and the offset of each member (step 3.4 and struct product). */
#include "layout.h"
#include "product.h"
#include <stddef.h>
#include <stdio.h>

#define SHOW(T, m) printf("  %-12s offset %2zu size %zu\n", #m, offsetof(T, m), sizeof(((T *)0)->m))

int main(void) {
    printf("struct reading_bad: %zu bytes\n", sizeof(struct reading_bad));
    SHOW(struct reading_bad, sensor); SHOW(struct reading_bad, value); SHOW(struct reading_bad, unit);
    SHOW(struct reading_bad, count); SHOW(struct reading_bad, flag);
    printf("struct reading_good: %zu bytes\n", sizeof(struct reading_good));
    SHOW(struct reading_good, value); SHOW(struct reading_good, count); SHOW(struct reading_good, sensor);
    SHOW(struct reading_good, unit); SHOW(struct reading_good, flag);
    printf("struct product: %zu bytes\n", sizeof(struct product));
    SHOW(struct product, nutr); SHOW(struct product, quantity); SHOW(struct product, name_off);
    SHOW(struct product, name_len); SHOW(struct product, additives_n); SHOW(struct product, code);
    SHOW(struct product, nova_group); SHOW(struct product, nutriscore);
    return 0;
}

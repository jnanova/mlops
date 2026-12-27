/* layout.c: padding inside structures, and the order of the bytes of a number */
#include <arpa/inet.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>

struct loose { char grade; double kcal; char nova; int additives; };   /* in the order they came to mind */
struct tight { double kcal; int additives; char grade; char nova; };   /* largest first */

int main(void) {
    printf("loose: %zu bytes; kcal at %zu, nova at %zu, additives at %zu\n", sizeof(struct loose),
           offsetof(struct loose, kcal), offsetof(struct loose, nova), offsetof(struct loose, additives));
    printf("tight: %zu bytes; additives at %zu, grade at %zu, nova at %zu\n", sizeof(struct tight),
           offsetof(struct tight, additives), offsetof(struct tight, grade), offsetof(struct tight, nova));
    uint32_t x = 0x01020304, n = htonl(x);
    const unsigned char *a = (const unsigned char *)&x, *b = (const unsigned char *)&n;
    printf("0x01020304 in memory:  %02x %02x %02x %02x\n", a[0], a[1], a[2], a[3]);
    printf("after htonl:           %02x %02x %02x %02x\n", b[0], b[1], b[2], b[3]);
    return 0;
}

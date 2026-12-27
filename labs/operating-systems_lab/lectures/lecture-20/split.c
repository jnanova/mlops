/* split.c: the four indices of an x86-64 virtual address into the page tables, and the offset */
#include <stdio.h>

static void split(unsigned long va) {
    printf("0x%012lx: level 4 [%3lu]  level 3 [%3lu]  level 2 [%3lu]  level 1 [%3lu]  offset 0x%03lx\n", va,
           (va >> 39) & 511, (va >> 30) & 511, (va >> 21) & 511, (va >> 12) & 511, va & 4095);
}

int main(void) {
    split(0x00007f3a1c2b5e48UL);        /* an address in a shared library */
    split(0x00007f3a1c2b6e48UL);        /* 4 KiB further: the next page, the same tables above */
    split(0x00007f3a1c4b5e48UL);        /* 2 MiB further: another table at level 1 */
    split(0x0000555555558010UL);        /* the global of aslr.c, run without randomisation */
    return 0;
}

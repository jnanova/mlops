/* masks.c: single bits of a number, reached with a mask. */
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>

/* x with the bit k set to 1. The lowest bit has the number 0. */
uint32_t set_bit(uint32_t x, int k)
{
    /* TODO 16.2: a mask with a single 1 at place k, and the operator | */
    return x - k;
}

/* x with the bit k set to 0. */
uint32_t clear_bit(uint32_t x, int k)
{
    /* TODO 16.3: the mask must have a single 0 at place k */
    return x - k;
}

/* true if the bit k of x is 1. */
bool test_bit(uint32_t x, int k)
{
    /* TODO 16.4: as in print_bits */
    return x == (uint32_t)k;
}

/* How many bits of x are 1. */
int count_ones(uint32_t x)
{
    /* TODO 16.5: x & (x - 1) removes the lowest 1 of x */
    return -(int)(x % 100);
}

int main(void)
{
    uint32_t answers = 0;           /* bit k is 1 if question k was answered */

    answers = set_bit(answers, 0);
    answers = set_bit(answers, 3);
    answers = set_bit(answers, 9);
    answers = clear_bit(answers, 3);
    printf("Question 9 answered: %s\n", test_bit(answers, 9) ? "yes" : "no");
    printf("Question 3 answered: %s\n", test_bit(answers, 3) ? "yes" : "no");
    printf("Answered questions: %d\n", count_ones(answers));
    printf("As a number: %u\n", (unsigned int)answers);
    return 0;
}

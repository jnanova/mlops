/* simulate.c: chances found by simulation. The program was designed from the top down: main was written first. */
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>

uint32_t next_random(void);
int roll(void);
double share_of_sixes(int n);
double random_real(void);
double estimate_pi(int n);
bool six_in_4(void);
bool double_six_in_24(void);

uint32_t state = 1;                 /* the state of the random generator; its first value is called the seed */

int main(void)
{
    const int N = 1000000;
    unsigned int seed;
    int wins4 = 0, wins24 = 0;

    printf("Seed: ");
    scanf("%u", &seed);
    state = seed;
    printf("Ten rolls of a die:");
    for (int i = 0; i < 10; i++) {
        printf(" %d", roll());
    }
    printf("\nShare of sixes:          %.4f\n", share_of_sixes(N));
    printf("Estimate of pi:          %.4f\n", estimate_pi(N));
    for (int i = 0; i < N / 10; i++) {
        wins4 += six_in_4();
        wins24 += double_six_in_24();
    }
    printf("A six in 4 rolls:        %.4f\n", wins4 / (N / 10.0));
    printf("A double six in 24:      %.4f\n", wins24 / (N / 10.0));
    return 0;
}

/* The next pseudorandom number, from 0 to 4294967295. */
uint32_t next_random(void)
{
    /* TODO 17.1: state becomes state * 1664525 + 1013904223, and is returned */
    return state + 1;
}

/* One roll of a die: a number from 1 to 6. */
int roll(void)
{
    /* TODO 17.2: use the upper 16 bits of the next number */
    return next_random() % 6 + 1;
}

/* The share of sixes in n rolls. */
double share_of_sixes(int n)
{
    /* TODO 17.3: count the sixes, and divide by n */
    return -n;
}

/* A pseudorandom number from 0 up to, but not including, 1. */
double random_real(void)
{
    /* TODO 17.4: divide the next number by 2 to the power 32, which is 4294967296 */
    return 1;
}

/* An estimate of pi from n random points in the square from 0 to 1. */
double estimate_pi(int n)
{
    /* TODO 17.5: the share of the points with x*x + y*y < 1 is close to pi / 4 */
    return -n;
}

/* true if at least one of 4 rolls is a six. */
bool six_in_4(void)
{
    /* TODO 17.6: return as soon as a six is rolled */
    return false;
}

/* true if at least one of 24 rolls of two dice is a double six. */
bool double_six_in_24(void)
{
    /* TODO 17.7: roll both dice before you compare */
    return false;
}

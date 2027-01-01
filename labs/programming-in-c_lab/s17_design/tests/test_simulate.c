#include <stdbool.h>
#include <stdint.h>
#include "labtest.h"
extern uint32_t state;
uint32_t next_random(void);
int roll(void);
double share_of_sixes(int n);
double random_real(void);
double estimate_pi(int n);
bool six_in_4(void);
bool double_six_in_24(void);

static double share(bool (*game)(void), int n)
{
    int wins = 0;
    for (int i = 0; i < n; i++) {
        wins += game();
    }
    return (double)wins / n;
}

int main(void)
{
    if (STEP("17.1", "next_random")) {
        state = 1;
        CHECK_INT(next_random(), 1015568748);
        CHECK_INT(next_random(), 1586005467);
        CHECK_INT(next_random(), 2165703038u);
    }
    if (STEP("17.2", "roll")) {
        bool good = true;
        int seen[7] = {0};
        state = 7;
        for (int i = 0; i < 6000; i++) {
            int r = roll();
            good = good && r >= 1 && r <= 6;
            seen[good ? r : 0]++;
        }
        CHECK(good);
        for (int k = 1; k <= 6; k++) {
            CHECK(seen[k] > 850 && seen[k] < 1150);
        }
    }
    if (STEP("17.3", "share_of_sixes")) {
        state = 3;
        CHECK(fabs(share_of_sixes(100000) - 1 / 6.0) < 0.006);
    }
    if (STEP("17.4", "random_real")) {
        bool good = true;
        double sum = 0;
        state = 5;
        for (int i = 0; i < 10000; i++) {
            double x = random_real();
            good = good && x >= 0 && x < 1;
            sum += x;
        }
        CHECK(good);
        CHECK(fabs(sum / 10000 - 0.5) < 0.015);
    }
    if (STEP("17.5", "estimate_pi")) {
        state = 9;
        CHECK(fabs(estimate_pi(200000) - 3.14159265) < 0.02);
    }
    if (STEP("17.6", "six_in_4")) {
        state = 11;
        CHECK(fabs(share(six_in_4, 50000) - 0.5177) < 0.01);
    }
    if (STEP("17.7", "double_six_in_24")) {
        state = 13;
        CHECK(fabs(share(double_six_in_24, 50000) - 0.4914) < 0.01);
    }
    return RESULT();
}

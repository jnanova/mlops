#include <stdbool.h>
#include "labtest.h"
bool is_prime(int n);
int count_primes(int limit);

int main(void)
{
    if (STEP("13.4", "is_prime")) {
        CHECK(is_prime(2));
        CHECK(is_prime(13));
        CHECK(is_prime(2147483647));
        CHECK(!is_prime(1));
        CHECK(!is_prime(0));
        CHECK(!is_prime(-7));
        CHECK(!is_prime(25));
        CHECK(!is_prime(1009 * 1013));
    }
    if (STEP("13.5", "count_primes")) {
        CHECK_INT(count_primes(1), 0);
        CHECK_INT(count_primes(2), 1);
        CHECK_INT(count_primes(100), 25);
        CHECK_INT(count_primes(10000), 1229);
    }
    return RESULT();
}

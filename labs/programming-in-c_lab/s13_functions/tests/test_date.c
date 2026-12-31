#include "labtest.h"
int days_in_month(int month, int year);
int day_of_year(int day, int month, int year);

int main(void)
{
    if (STEP("13.7", "days_in_month")) {
        CHECK_INT(days_in_month(1, 2027), 31);
        CHECK_INT(days_in_month(4, 2027), 30);
        CHECK_INT(days_in_month(2, 2027), 28);
        CHECK_INT(days_in_month(2, 2028), 29);
        CHECK_INT(days_in_month(2, 2100), 28);
        CHECK_INT(days_in_month(12, 2027), 31);
    }
    if (STEP("13.8", "day_of_year")) {
        CHECK_INT(day_of_year(1, 1, 2027), 1);
        CHECK_INT(day_of_year(1, 3, 2027), 60);
        CHECK_INT(day_of_year(1, 3, 2028), 61);
        CHECK_INT(day_of_year(31, 12, 2027), 365);
        CHECK_INT(day_of_year(31, 12, 2028), 366);
    }
    return RESULT();
}

#include "labtest.h"
typedef struct { char name[24]; int team, points; } Player;
const Player *best_of_team(const Player p[], int n, int team);

int main(void)
{
    if (STEP("36.4", "best_of_team")) {
        Player p[] = {{"A", 1, 5}, {"B", 2, 0}, {"C", 1, 9}, {"D", 1, 9}, {"E", 2, -3}};
        CHECK(best_of_team(p, 5, 1) == &p[2]);
        CHECK(best_of_team(p, 5, 2) == &p[1]);
        CHECK(best_of_team(p, 5, 3) == NULL);
        CHECK(best_of_team(p, 0, 1) == NULL);
    }
    return RESULT();
}

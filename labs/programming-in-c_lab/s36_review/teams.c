/* teams.c: the best player of each team.    Each line of the input: name, team number, points. */
#include <stdio.h>

typedef struct {
    char name[24];
    int team, points;
} Player;

/* The address of the player of this team with the most points (the first one if several have the same), or NULL if
 * the team has no player. */
const Player *best_of_team(const Player p[], int n, int team)
{
    /* TODO 36.4: best begins as NULL; which condition must be tested first? */
    (void)n; (void)team; return p;
}

int main(void)
{
    enum { MAX = 100 };
    static Player p[MAX];
    int n = 0;

    while (n < MAX && scanf("%23s %d %d", p[n].name, &p[n].team, &p[n].points) == 3) {
        n++;
    }
    for (int team = 1; team <= 3; team++) {
        const Player *b = best_of_team(p, n, team);
        if (b == NULL) {
            printf("team %d: no player\n", team);
        } else {
            printf("team %d: %s, %d points\n", team, b->name, b->points);
        }
    }
    return 0;
}

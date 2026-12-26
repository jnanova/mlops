/* score_protein.c: a scoring library for rank (given): protein for each 100 kcal of energy. */
#include "product.h"
#include <math.h>

const char score_name[] = "protein (g per 100 kcal)";

double score(const struct product *p) {
    float e = p->nutr[N_ENERGY], q = p->nutr[N_PROTEIN];
    return isnan(e) || isnan(q) || e < 50 ? -1 : 100.0 * q / e;
}

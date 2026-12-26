/* score_sugar.c: a scoring library for rank (given): the more sugar, the higher the score. */
#include "product.h"
#include <math.h>

const char score_name[] = "sugars (g per 100 g)";

double score(const struct product *p) {
    return isnan(p->nutr[N_SUGARS]) ? -1 : p->nutr[N_SUGARS];
}

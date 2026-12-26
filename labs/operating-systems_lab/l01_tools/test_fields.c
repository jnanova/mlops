/* test_fields.c: the tests of split_fields (step 1.2). */
#include "fields.h"
#include <stdio.h>
#include <string.h>
#include "../common/labtest.h"

int main(void) {
    char *f[40];
    SECTION("1.2 split_fields");
    char a[] = "a,b,c\n";
    CHECK_INT(split_fields(a, f, 40), 3);
    CHECK_STR(f[0], "a");
    CHECK_STR(f[2], "c");                       /* the newline is gone */
    char b[] = "x,,z,";
    CHECK_INT(split_fields(b, f, 40), 4);       /* empty fields count, also the last one */
    CHECK_STR(f[1], "");
    CHECK_STR(f[3], "");
    char c[] = "1,\"Biscuits, cream\",3";
    CHECK_INT(split_fields(c, f, 40), 3);
    CHECK_STR(f[1], "Biscuits, cream");
    CHECK_STR(f[2], "3");
    char d[] = "\"say \"\"hi\"\"\",end\r\n";
    CHECK_INT(split_fields(d, f, 40), 2);
    CHECK_STR(f[0], "say \"hi\"");
    CHECK_STR(f[1], "end");
    char e[] = "\"\"";
    CHECK_INT(split_fields(e, f, 40), 1);
    CHECK_STR(f[0], "");
    char g[] = "1,2,3,4";
    CHECK_INT(split_fields(g, f, 3), -1);       /* more fields than room */
    char h[] = "";
    CHECK_INT(split_fields(h, f, 40), 1);       /* an empty line is one empty field */
    char real[] = "00000604,banana sily yellow,Weinbrand,weinbrand,700.0,ml,,,,,,,,546.0,kcal,False,33.4,0.0,,"
                  "58.5,0.0,,0.0,3.1,,,,,,\"en:beverages-and-beverages-preparations,en:beverages\",True,False,"
                  "2022-08-22 17:57:19,2025-01-14 12:41:50\n";
    CHECK_INT(split_fields(real, f, 40), NCOLS);
    CHECK_STR(f[COL_CODE], "00000604");
    CHECK_STR(f[COL_ENERGY], "546.0");
    CHECK_STR(f[29], "en:beverages-and-beverages-preparations,en:beverages");
    CHECK_STR(f[33], "2025-01-14 12:41:50");
    return report("test_fields");
}

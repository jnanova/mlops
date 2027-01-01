#include <stdbool.h>
#include <stdint.h>
#include "labtest.h"
bool save_weights(const char name[], const float w[], int32_t n);
float *load_weights(const char name[], int32_t *n);

static const char *const FILE_ = "check_model.tmp";

static void put(const void *bytes, size_t n)
{
    FILE *f = fopen(FILE_, "wb");
    if (f != NULL) {
        fwrite(bytes, 1, n, f);
        fclose(f);
    }
}

int main(void)
{
    const float w[3] = {1, -2.5f, 0.125f};
    unsigned char b[20] = {'L', 'I', 'N', '1', 3, 0, 0, 0};
    int32_t n = 0;
    memcpy(b + 8, w, 12);
    if (STEP("38.4", "save_weights")) {
        unsigned char c[21];
        CHECK(save_weights(FILE_, w, 3));
        FILE *f = fopen(FILE_, "rb");
        CHECK(f != NULL);
        if (f != NULL) {
            CHECK_INT(fread(c, 1, 21, f), 20);
            fclose(f);
            CHECK(memcmp(b, c, 20) == 0);
        }
        CHECK(!save_weights("/no/such/folder/x", w, 3));
    }
    if (STEP("38.5", "load_weights")) {
        put(b, 20);
        float *v = load_weights(FILE_, &n);
        CHECK(v != NULL && n == 3 && v[0] == 1 && v[2] == 0.125f);
        free(v);
        put(b, 19);
        CHECK(load_weights(FILE_, &n) == NULL);
        b[4] = 0;
        put(b, 20);
        CHECK(load_weights(FILE_, &n) == NULL);
        b[4] = 3;
        b[0] = 'X';
        put(b, 20);
        CHECK(load_weights(FILE_, &n) == NULL);
        put(b, 2);
        CHECK(load_weights(FILE_, &n) == NULL);
        CHECK(load_weights("/no/such/folder/x", &n) == NULL);
    }
    remove(FILE_);
    return RESULT();
}

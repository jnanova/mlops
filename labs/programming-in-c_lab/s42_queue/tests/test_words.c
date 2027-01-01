#include "labtest.h"
typedef struct Word { char *text; int count; struct Word *next; } Word;
Word *count_word(Word *head, const char s[]);

int main(void)
{
    if (STEP("42.5", "count_word")) {
        char s[] = "rain";
        Word *h = count_word(NULL, s);
        s[0] = 'g';
        CHECK(h != NULL && h->count == 1 && h->next == NULL);
        CHECK_STR(h->text, "rain");
        h = count_word(h, "well");
        h = count_word(h, "rain");
        h = count_word(h, "rain");
        CHECK(h->next != NULL && h->next->next == NULL);
        CHECK_STR(h->text, "well");
        CHECK(h->count == 1 && h->next->count == 3);
        while (h != NULL) {
            Word *n = h->next;
            free(h->text);
            free(h);
            h = n;
        }
    }
    return RESULT();
}

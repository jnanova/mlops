/* padding.c: how structures lie in memory. Nothing is to be written here. */
#include <stddef.h>
#include <stdio.h>

typedef struct {
    char grade;
    double marks;
    char section;
    int roll;
} Loose;

typedef struct {
    double marks;
    int roll;
    char grade;
    char section;
} Tight;

int main(void)
{
    printf("Loose: %zu bytes; grade at %zu, marks at %zu, section at %zu, roll at %zu\n", sizeof(Loose),
           offsetof(Loose, grade), offsetof(Loose, marks), offsetof(Loose, section), offsetof(Loose, roll));
    printf("Tight: %zu bytes; marks at %zu, roll at %zu, grade at %zu, section at %zu\n", sizeof(Tight),
           offsetof(Tight, marks), offsetof(Tight, roll), offsetof(Tight, grade), offsetof(Tight, section));
    return 0;
}

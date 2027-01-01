/* note.c: keeps notes in the file notes.txt.    ./note buy milk    adds a line; ./note alone shows all notes. */
#include <stdbool.h>
#include <stdio.h>

const char FILE_NAME[] = "notes.txt";

/* Adds the n words as one line at the end of the file. */
bool add_note(char *word[], int n)
{
    /* TODO 37.5: the mode "a" opens a file for writing at its end, and creates it if it does not exist */
    (void)word; (void)n; return false;
}

/* Prints the file, if there is one. */
void show_notes(void)
{
    FILE *f = fopen(FILE_NAME, "r");
    int ch;

    if (f == NULL) {
        printf("There are no notes yet.\n");
        return;
    }
    while ((ch = getc(f)) != EOF) {
        putchar(ch);
    }
    fclose(f);
}

int main(int argc, char *argv[])
{
    if (argc == 1) {
        show_notes();
    } else if (!add_note(argv + 1, argc - 1)) {
        fprintf(stderr, "note: cannot write %s\n", FILE_NAME);
        return 1;
    }
    return 0;
}

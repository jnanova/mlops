/* todo.h: TODO("1.2") marks a step that is not written yet: it says which, and stops the program with status 3. */
#ifndef TODO_H
#define TODO_H
#include <stdio.h>
#include <stdlib.h>
#define TODO(id) do { fflush(stdout); \
    fprintf(stderr, "TODO %s in %s: this step is not written yet\n", (id), __FILE__); exit(3); } while (0)
#endif

/* byname.c: load the maths library at run time and call functions found by their names */
#include <dlfcn.h>
#include <stdio.h>

int main(void) {
    void *h = dlopen("libm.so.6", RTLD_NOW);
    if (h == NULL) {
        printf("dlopen: %s\n", dlerror());
        return 1;
    }
    const char *names[] = {"cos", "sqrt", "no_such_function"};
    for (int i = 0; i < 3; i++) {
        double (*f)(double) = (double (*)(double))dlsym(h, names[i]);
        if (f == NULL)
            printf("%-17s not found: %s\n", names[i], dlerror());
        else
            printf("%-17s (2.0) = %.6f\n", names[i], f(2.0));
    }
    dlclose(h);
    return 0;
}

/* usegreet.c: a program that uses libgreet.so */
void greet(const char *name);
int greet_calls(void);

int main(void) {
    greet("students");
    greet("instructor");
    return greet_calls() == 2 ? 0 : 1;
}

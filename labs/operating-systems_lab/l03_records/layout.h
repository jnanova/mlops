/* layout.h: two structures with the same members in a different order (step 3.4). */
#ifndef LAYOUT_H
#define LAYOUT_H

struct reading_bad {                    /* one reading of a sensor, in the order the members came to mind */
    char   sensor;
    double value;
    char   unit;
    int    count;
    char   flag;
};

/* TODO 3.4: The same five members in an order that needs the least padding */
struct reading_good {
    char   sensor;
    double value;
    char   unit;
    int    count;
    char   flag;
};
#endif

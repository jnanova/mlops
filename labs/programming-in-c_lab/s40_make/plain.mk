# plain.mk: rules for the program report, written out one by one.    make -f plain.mk
report: report.o stats.o
	gcc report.o stats.o -o report -lm

# TODO 40.1: two more rules: for report.o and for stats.o; the line with the command begins with a tab

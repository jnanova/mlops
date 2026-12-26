# Makefile: the ten most frequent words of the GPL licence text
.PHONY: all clean

all: top10.txt

words.txt: ../data/corpus/GPL-3.txt
	tr -cs 'A-Za-z' '\n' < $< | tr 'A-Z' 'a-z' | grep -v '^$$' > $@

freq.txt: words.txt
	sort $< | uniq -c | sort -nr > $@

top10.txt: freq.txt
	head -10 $< > $@

clean:
	rm -f words.txt freq.txt top10.txt

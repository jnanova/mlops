results/shared.tex: src/shared_words.sh results/frequencies.csv
	bash src/shared_words.sh results/frequencies.csv > $@

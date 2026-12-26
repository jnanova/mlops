results/table.tex: src/make_table.sh results/summary.csv
	bash src/make_table.sh results/summary.csv > $@

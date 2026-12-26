all: report/report.pdf results/environment.txt

results/environment.txt: src/environment.sh results/summary.csv figures/curves.pdf
	bash src/environment.sh > $@

report/report.pdf: report/report.tex results/table.tex figures/curves.pdf
	git describe --tags --always --dirty > results/version.txt

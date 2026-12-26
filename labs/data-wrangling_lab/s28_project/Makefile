# Session 28: the mini-project
#     make test     check the template (or: make test PROJECT=my_project, for your copy of it)
#     make clean    remove what the check made
PROJECT ?= project_template
.PHONY: all test run check clean
all: test
test:
	@cd $(PROJECT) && python3 make_figures.py >/dev/null && python3 ../check_project.py .
run:
check: test
clean:
	@rm -rf $(PROJECT)/figures $(PROJECT)/__pycache__ __pycache__

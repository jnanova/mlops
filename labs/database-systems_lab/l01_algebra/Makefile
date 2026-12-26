# Lab 1: your PostgreSQL server, the release, and relational algebra in Python checked against SQL
MODS  := ra first
RUNS  := show_ra.py
NEEDS := release
include ../common/lab.mk

# make db   (once, at the start of the lab) makes your server in ../pgdata, starts it, creates the database food
#           and loads the release into its schema release, after checking every data file
db:
	@$(PY) ../common/db.py setup

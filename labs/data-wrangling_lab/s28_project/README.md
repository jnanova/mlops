# Session 28: the mini-project

The mini-project asks one question of the course data set (Release 1, and Release 2 if you need ingredients,
additives or labels), answers it with a short report and three to five honest charts, and offers the answer as a
small Streamlit page. Work in pairs or alone, as your teacher says.

## What to hand in: a copy of `project_template/`, filled in

Copy the template beside it (`cp -r project_template my_project`) and work in the copy, so that its paths to
`../../common` still hold.

| File | What it holds |
|:--|:--|
| `report.md` | the question, the data used, what was done to it, the findings (each with its chart), and the limits |
| `figures.py` | one function per chart, each returning a matplotlib Figure; the dictionary `FIGURES` names them |
| `make_figures.py` | (given) saves every chart of `FIGURES` in `figures/` |
| `app.py` | a Streamlit page that lets a reader explore the answer |
| `figures/` | the PNG files that `make_figures.py` wrote, used in `report.md` |

## Check it before the demonstration

    python3 ../check_project.py .

checks that the four sections of `report.md` are there, that every chart of `FIGURES` passes the checklist of
Session 23 (`chart_lint`), that every PNG named in `report.md` exists, and that `app.py` runs without an error
(with `streamlit.testing`, no browser needed). A project that passes is ready to be shown; the check does not
judge whether the question is a good one, or the answer right. That is the demonstration's job.

## The demonstration (about 8 minutes)

1. The question, and why it is worth asking (1 minute).
2. The data: which products, how many, what is missing (1 minute).
3. The findings, one chart each (3 minutes).
4. The app, live (2 minutes).
5. The limits: what the data cannot tell (1 minute).

## Questions to start from

- Do products with "no added sugar" on the label have less sugar than the others of their subgroup?
- Which food groups use the most additives, and which classes of additive?
- Is the Nutri-Score grade of a product predictable from three numbers on its label?
- How do Indian biscuits compare with the world sample's?
- Are products added recently any different from the older ones?
- Per serving or per 100 g: which products change their place most?

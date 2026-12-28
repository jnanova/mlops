#!/usr/bin/env python3
"""Write the Colab notebooks of the labs: colab/<course>/<lab>.ipynb."""
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
REPO = "https://github.com/jnanova/mlops"
BRANCH = "claude/project-thread-59ejc7"
FIGURES = '''from pathlib import Path
from IPython.display import Image, display
for figure in sorted(Path("out").glob("*.png")):
    display(Image(str(figure)))'''

LABS = [
    dict(course="Machine Learning", number=1, title="The estimator interface of scikit-learn", path="machine-learning_lab/l01_estimators"),
    dict(course="Operating Systems", number=1, title="Tools: make, gdb and Valgrind", path="operating-systems_lab/l01_tools",
         apt="build-essential gdb valgrind strace", pip="matplotlib", prepare="make -s data",
         more=[("Find memory errors and leaks", "!make -s valgrind")]),
    dict(course="Database Systems", number=1, title="Your server, the data and relational algebra", path="database-systems_lab/l01_algebra",
         apt="make", postgres=True, prepare="make -s db",
         more=[("Run one SQL statement. Change the text between the quotes", '!make -s sql Q="SELECT count(*) FROM release.products"')]),
    dict(course="Computer Networks", number=1, title="Measuring a network", path="computer-networks_lab/l01_measure",
         apt="build-essential gdb valgrind libssl-dev openssl iproute2 iputils-ping tcpdump nftables ethtool sudo", pip="matplotlib",
         prepare="make -s data"),
]


def files_to_write(folder):
    """The files of a lab that have steps for the student, in the order of their first step."""
    found = []
    for path in folder.iterdir():
        if path.is_file() and not path.name.startswith("test_"):
            steps = re.findall(r"TODO (\d+)\.(\d+):", path.read_text(errors="ignore"))
            if steps:
                found.append((min((int(a), int(b)) for a, b in steps), path.name))
    return [name for _, name in sorted(found)]


def markdown(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text.splitlines(True)}


def code(text, form=False):
    return {"cell_type": "code", "metadata": {"cellView": "form"} if form else {}, "source": text.splitlines(True),
            "execution_count": None, "outputs": []}


def notebook(lab):
    names = files_to_write(HERE.parent / "labs" / lab["path"])
    assert names, lab["path"]
    course_folder = lab["path"].split("/")[0]
    options = "".join(f' --{k} "{lab[k]}"' for k in ("apt", "pip", "prepare") if lab.get(k)) + (" --postgres" if lab.get("postgres") else "")
    start = f'''#@title Start the lab
%cd -q /content
![ -d .jnanova ] || git clone -q --depth 1 --filter=blob:none --sparse -b {BRANCH} {REPO} .jnanova
!git -C .jnanova sparse-checkout add colab labs/{course_folder}
%run .jnanova/colab/start.py {lab["path"]}{options}'''
    show = "#@title Open the files\nfrom google.colab import files\n" + "\n".join(f'files.view("{n}")' for n in names)
    listed = ", ".join(f"`{n}`" for n in names)
    cells = [
        markdown(f"""# {lab["course"]}, Lab {lab["number"]}: {lab["title"]}

Keep the lab sheet open in Jnanova while you work here. To run a cell, press the round **Run** button at its left."""),
        markdown("""## 1. Start

Run this cell each time you open the lab. Google asks for permission to use your Google Drive: your work is kept there, so you can close this page and continue on another day."""),
        code(start, True),
        markdown(f"""## 2. Write your code

This cell opens the files that you complete in this lab: {listed}. They open at the right side of the page. Look for `TODO`, write your code there, and press **Ctrl+S** to save."""),
        code(show, True),
        markdown("""## 3. Test your code

Run this cell after each step. It stops at the first step that is not written yet."""),
        code("!make -s test"),
        markdown("## 4. See the results\n\nRun this cell when all the tests pass."),
        code("!make -s run\n\n" + FIGURES),
    ]
    for title, command in lab.get("more", []):
        cells += [markdown(f"### {title}"), code(command)]
    cells.append(markdown("""## Your own cells

The lab sheet may ask for other commands. Add a code cell, and write `!` before the command, for example `!ls`."""))
    for i, cell in enumerate(cells):
        cell["id"] = f"cell-{i:02d}"
    return {"cells": cells, "metadata": {"colab": {"name": f'{lab["course"]}, Lab {lab["number"]}'},
            "kernelspec": {"display_name": "Python 3", "name": "python3"}, "language_info": {"name": "python"}},
            "nbformat": 4, "nbformat_minor": 5}


for lab in LABS:
    folder = HERE / lab["path"].split("/")[0].rsplit("_", 1)[0]
    folder.mkdir(exist_ok=True)
    out = folder / f'lab-{lab["number"]:02d}.ipynb'
    out.write_text(json.dumps(notebook(lab), indent=1, ensure_ascii=False) + "\n")
    print(out.relative_to(HERE.parent))

#!/usr/bin/env python3
"""Write the Colab notebook of every lab, colab/<course>/<lab>.ipynb, from the workspace settings in .devcontainer.

    python3 colab/build.py PORTAL      PORTAL is a copy of the website: its manifests have the titles of the labs
"""
import json
import pathlib
import re
import shlex
import sys

HERE = pathlib.Path(__file__).resolve().parent
TOP = HERE.parent
REPO = "https://github.com/jnanova/mlops"
BRANCH = "main"
TERMINAL = {"mlops": ".devcontainer", "computing-tools-for-ai": "labs/computing-tools-for-ai_practice .devcontainer"}
PORTS = {3: (5000, "MLflow"), 4: (8000, "the web service"), 5: (8000, "the web service"), 6: (8000, "the web service"), 15: (5000, "MLflow")}
FIGURES = '''from pathlib import Path
from IPython.display import Image, display
for figure in sorted(Path("out").glob("*.png")):
    display(Image(str(figure)))'''
NEWER = {("advanced-linear-algebra", "lecture-42"): "scipy==1.18.1"}      # this program fails with the older version of Colab
MORE = {
    "operating-systems": [("Find memory errors", "!make -s asan"), ("The same with Valgrind", "!make -s valgrind")],
    "computer-networks": [("Find memory errors", "!make -s asan")],
    "database-systems": [("Run one SQL statement. Change the text between the quotes",
                          '!make -s sql Q="SELECT count(*) FROM release.products"')],
}


def files_to_write(folder):
    """The files of a lab that have steps for the student, in the order of their first step."""
    found = []
    for path in folder.iterdir():
        if path.is_file() and not path.name.startswith("test_"):
            steps = re.findall(r"TODO (\d+)\.(\d+)", path.read_text(errors="ignore"))
            if steps:
                found.append((min((int(a), int(b)) for a, b in steps), path.name))
    return [name for _, name in sorted(found)]


def markdown(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text.strip().splitlines(True)}


def code(text, form=False):
    return {"cell_type": "code", "metadata": {"cellView": "form"} if form else {}, "source": text.splitlines(True),
            "execution_count": None, "outputs": []}


def start_cell(lab):
    folders = " ".join("labs/" + f for f in lab["folders"])
    options = {"apt": lab["apt"], "pip": lab["pip"], "extra": " ".join(lab["folders"][1:]), "prepare": lab["prepare"]}
    words = "".join(f" --{k} {shlex.quote(v)}" for k, v in options.items() if v) + (" --postgres" if lab["postgres"] else "")
    return f'''#@title Start the lab
%cd -q /content
![ -d .jnanova ] || git clone -q --depth 1 --filter=blob:none --sparse -b {BRANCH} {REPO} .jnanova
!git -C .jnanova sparse-checkout add colab {folders}
%run .jnanova/colab/start.py {lab["path"]}{words}'''


def notebook(lab):
    folder = TOP / "labs" / lab["path"]
    names = files_to_write(folder)
    cells = [
        markdown(f"""# {lab["course"]}, {lab["label"]}: {lab["title"]}

Keep the lab sheet open in Jnanova while you work here. To run a cell, press the round **Run** button at its left."""),
        markdown("""## 1. Start

Run this cell each time you open the lab. Google asks for permission to use your Google Drive: your work is kept there, so you can close this page and continue on another day.

Free Colab may run only one notebook at a time. If a window **Too many sessions** opens, choose **Manage sessions** and press the bin beside the other notebook. Work that is saved in Google Drive stays there."""),
        code(start_cell(lab), True),
    ]
    if names:
        listed = ", ".join(f"`{n}`" for n in names)
        cells += [
            markdown(f"""## 2. Write your code

This cell opens the files that you complete in this lab: {listed}. They open at the right side of the page. Look for `TODO`, write your code there, and press **Ctrl+S** to save. If a window **Save in GitHub** or **Save a copy** opens, press **Cancel**. Then click inside the file, and press **Ctrl+S** again."""),
            code("#@title Open the files\nfrom google.colab import files\nif \"_jnanova\" in globals():\n"
                 + "".join(f'    files.view("{n}")\n' for n in names)
                 + "else:\n    print(\"First run the cell Start the lab, and wait for the word Ready.\")", True),
        ]
    else:
        cells.append(markdown("""## 2. Write your code

The files of the lab are in the **Files** panel at the left of the page (the folder icon). Double-click a file to open it, and press **Ctrl+S** to save. If a window **Save in GitHub** or **Save a copy** opens, press **Cancel**. Then click inside the file, and press **Ctrl+S** again."""))
    if not (folder / "Makefile").exists():
        pass            # the last session of a course: students choose what to run
    elif lab["slug"] == "cuda-programming":
        cells += [
            markdown("""## 3. Test your code

Run this cell after each step. It needs no graphics card (GPU): the programs run in a small emulator, which checks that the results are correct."""),
            code("!make -s sim"),
            markdown("""## 4. Run on a graphics card

Choose **Runtime**, then **Change runtime type**, then a **GPU**, and run the start cell again. Your saved work comes back. A GPU is not always free, so use it only for this step."""),
            code("!make -s run"),
        ]
    else:
        cells += [
            markdown("""## 3. Test your code

Run this cell after each step. It stops at the first step that is not written yet."""),
            code("!make -s test"),
            markdown("## 4. See the results\n\nRun this cell when all the tests pass."),
            code("!make -s run\n\n" + FIGURES),
        ]
        if lab["slug"] == "computer-networks" and "ip netns" in (folder / "Makefile").read_text() + "".join(
                p.read_text() for p in folder.glob("*.sh")):
            cells[-2:] = [
                markdown("""## 4. Run the experiment

Run this cell when all the tests pass. The experiment builds small computers that are joined by a virtual network. Colab does not allow this directly, so `network` starts a small Linux machine for it. To run another command there, write `network` before it instead of `sudo`, for example `!network ip addr`."""),
                code("!network make -s run\n\n" + FIGURES),
            ]
    for title, command in MORE.get(lab["slug"], []):
        cells += [markdown(f"### {title}"), code(command)]
    cells.append(markdown("""## Other commands

The lab sheet may ask for other commands. Type them in the **Terminal** (the button at the bottom of the page), or add a code cell and write `!` before the command, for example `!ls`."""))
    return finish(cells, f'{lab["course"]}, {lab["label"]}')


def finish(cells, name):
    for i, cell in enumerate(cells):
        cell["id"] = f"cell-{i:02d}"
    return {"cells": cells, "metadata": {"colab": {"name": name},
            "kernelspec": {"display_name": "Python 3", "name": "python3"}, "language_info": {"name": "python"}},
            "nbformat": 4, "nbformat_minor": 5}


def terminal_notebook(slug, course, number, label, title):
    """The labs of two courses work in the Terminal, on one folder that goes on from lab to lab."""
    mlops = slug == "mlops"
    before = number - 1
    folders = TERMINAL[slug] + (f" week-{before:02d}" if mlops and before else "")
    fresh = (f"""

If you have saved work, you continue your own project. If you want to start from our copy instead, the project as it stands at the end of Lab {before}, tick **start_from_our_copy** first. Your earlier work stays in your Google Drive."""
             if mlops and number > 1 else "")
    start = f"""#@title Start the lab
start_from_our_copy = False #@param {{type:"boolean"}}
%cd -q /content
![ -d .jnanova ] || git clone -q --depth 1 --filter=blob:none --sparse -b {BRANCH} {REPO} .jnanova
!git -C .jnanova sparse-checkout add colab {folders}
%run .jnanova/colab/terminal.py {slug} {number} {{"--fresh" if start_from_our_copy else ""}}"""
    if not fresh:
        start = start.replace('start_from_our_copy = False #@param {type:"boolean"}\n', "").replace(
            ' {"--fresh" if start_from_our_copy else ""}', "")
    where = "`~/mlops`" if mlops and number == 1 else "`~/mlops/credit-default-mlops`" if mlops else "your home folder" if number == 1 else "`~/course`"
    cells = [
        markdown(f"""# {course}, {label}: {title}

Keep the lab sheet open in Jnanova while you work here."""),
        markdown(f"""## 1. Start

Run this cell each time you open a lab of this course: press the round **Run** button at its left. Google asks for permission to use your Google Drive: your work is kept there, so you can close this page and continue on another day.{fresh}

Free Colab may run only one notebook at a time. If a window **Too many sessions** opens, choose **Manage sessions** and press the bin beside the other notebook. Work that is saved in Google Drive stays there."""),
        code(start, True),
        markdown(f"""## 2. Work in the Terminal

Open the **Terminal** with the button at the bottom of the page. It starts in {where}. Type the commands of the lab sheet there.

To edit a file, use `nano` as the lab sheet says. You can also open it from the **Files** panel at the left (the folder icon), and press **Ctrl+S** to save. If a window **Save in GitHub** or **Save a copy** opens, press **Cancel**. Then click inside the file, and press **Ctrl+S** again."""),
    ]
    if mlops and number in PORTS:
        port, what = PORTS[number]
        cells += [
            markdown(f"""## 3. Open a page in the browser

When the lab sheet tells you to open `http://127.0.0.1:{port}` for {what}, start the program in the Terminal, and then run this cell. It gives you a link that opens the page."""),
            code(f"from google.colab import output\noutput.serve_kernel_port_as_window({port})"),
        ]
    return finish(cells, f"{course}, {label}")


def labs(portal):
    titles = {}
    for path in sorted((TOP / ".devcontainer").glob("*/devcontainer.json")):
        m = re.fullmatch(r"(.+)-((lab|session)-(\d+))", path.parent.name)
        if not m:
            continue
        slug = m[1]
        if slug not in titles:
            items = json.loads((portal / "content" / slug / "manifest.json").read_text())["items"]
            titles[slug] = {i["label"]: i["title"] for i in items if i["kind"] == "lab"}
        settings = json.loads(path.read_text())
        env = settings.get("containerEnv", {})
        label = f"{m[3].capitalize()} {int(m[4])}"
        if slug == "mlops" and 7 <= int(m[4]) <= 14:
            continue        # Docker and Kubernetes do not run in Colab: these labs use the workspace of docker-labs/
        if slug in TERMINAL:
            course = settings["name"].split(":")[0]
            yield slug, m[2], terminal_notebook(slug, course, int(m[4]), label, titles[slug][label])
            continue
        lab = dict(slug=slug, file=m[2], label=label, course=settings["name"].split(":")[0], title=titles[slug][label],
                   path=env["LAB_DIR"].removeprefix("labs/"),
                   folders=env["LAB_FOLDERS"].split() + (["machine-learning_reference_release"] if slug == "data-wrangling" else []), apt=env.get("LAB_APT", ""),
                   pip=env.get("LAB_PIP", ""), prepare=env.get("LAB_PREPARE", ""), postgres=bool(env.get("LAB_POSTGRES")))
        yield slug, m[2], notebook(lab)


START_FIRST = """

Run the start cell first: press the round **Run** button at its left. Then run the programs in order. To keep your changes, choose **File**, then **Save a copy in Drive**.

Free Colab may run only one notebook at a time. If a window **Too many sessions** opens, choose **Manage sessions** and press the bin beside the other notebook. Work that is saved in Google Drive stays there."""


def program_cells(source, build):
    """One program of the notes that is not Python: a cell that writes the file, and a cell that runs it."""
    text = source.read_text()
    file = source.name
    stem, kind = source.stem, source.suffix
    names = re.sub(r"^(lecture|tutorial)-\d+_", "", stem)
    if kind == ".c":
        run = f"!make -s {stem} && ./{stem}" if build else f"!gcc -O2 -Wall -o {names} {file} -lm && ./{names}"
    elif kind == ".s":
        run = f"!java -jar /content/rars.jar nc {file}"
    elif kind == ".pl":
        run = f"!swipl {file}"
    else:
        run = f"!python3 ../../common/db.py psql -q -f {file}"
    if stem in ENDLESS:
        run = run.replace(" ./", " timeout 10 ./")
    more = " Type your queries in the box that appears, and `halt.` to end." if kind == ".pl" else ""
    return [markdown(f"### `{file}`\n\nThe first cell writes the program into a file. The second cell runs it.{more} You can change the program: then run both cells again."),
            code(f"%%writefile {file}\n{text}"), code(run)]


KINDS = (".c", ".s", ".pl", ".sql")
ENDLESS = {"hang", "chunks"}       # these programs never end by themselves


def programs(folder):
    """The programs of each lecture that are not in a notebook: {"lecture-05": [paths]}."""
    found = {}
    for source in sorted(folder.rglob("*")):
        m = re.search(r"(lecture|tutorial)-\d+", source.relative_to(folder).as_posix())
        if m and source.suffix in KINDS and source.is_file() and not source.is_symlink():
            found.setdefault(m[0], []).append(source)
    return found


def lectures(portal):
    """The programs of the lectures, with a start cell before them."""
    for path in sorted((TOP / ".devcontainer").glob("*/devcontainer.json")):
        slug = path.parent.name
        if re.search(r"-(lab|session)-\d+$", slug) or slug in TERMINAL:
            continue
        settings = json.loads(path.read_text())
        env = settings.get("containerEnv", {})
        course, *extra = env["LAB_FOLDERS"].split()
        modules = (settings.get("remoteEnv", {}).get("PYTHONPATH") or "").partition("/labs/")[2]
        options = {"pip": env.get("LAB_PIP"), "apt": env.get("LAB_APT"), "extra": " ".join(extra), "prepare": env.get("LAB_PREPARE"), "modules": modules}
        for name in extra:      # the programs read the data set; the students' own check of it belongs to the labs
            options["prepare"] = f"mkdir -p release && cp ../{name}/release/*.parquet release/"
        root = settings["customizations"]["vscode"]["settings"].get("jupyter.notebookFileRoot")
        words = "".join(f" --{k} {shlex.quote(v)}" for k, v in options.items() if v) + (" --postgres" if env.get("LAB_POSTGRES") else "") + (" --editable" if env.get("LAB_EDITABLE") else "") + (" --rars" if env.get("LAB_RARS") else "")
        folder = TOP / "labs" / course
        top = folder / "lectures" if (folder / "lectures").is_dir() else folder
        others = programs(top)
        items = json.loads((portal / "content" / slug / "manifest.json").read_text())["items"]
        titles = {re.sub(r"(\w+) (\d+)", lambda m: f"{m[1].lower()}-{int(m[2]):02d}", i["label"]): f'{i["label"]}: {i["title"]}' for i in items}
        order = json.loads((portal / "content" / slug / "programs.json").read_text())
        names = [p[0] for found in order.values() for p in found if p]
        sources = {p.stem: p for p in top.rglob("*.ipynb")}
        for stem in sorted({*sources, *others}):
            found = sorted(others.get(stem, []), key=lambda p: names.index(p.name) if p.name in names else len(names))
            source = sources.get(stem) or found[0]
            title, *cells = json.loads(source.read_text())["cells"] if stem in sources else [markdown(f"# {titles[stem]}")]
            for other in found:
                cells += program_cells(other, (other.parent / "Makefile").exists())
            newer = f" --newer {NEWER[slug, stem]}" if (slug, stem) in NEWER else ""
            start = f"""#@title Start
%cd -q /content
![ -d .jnanova ] || git clone -q --depth 1 --filter=blob:none --sparse -b {BRANCH} {REPO} .jnanova
!git -C .jnanova sparse-checkout add colab {" ".join("labs/" + f for f in [course, *extra])}
%run .jnanova/colab/lecture.py {course} {"." if root else source.parent.relative_to(TOP / "labs" / course)}{words}{newer}"""
            for cell in cells:
                cell["source"] = "".join(cell["source"]).replace("/home/vscode/", "/content/").splitlines(True)
            intro = [markdown("".join(title["source"]) + START_FIRST), code(start, True)]
            name = "".join(title["source"]).lstrip("# ").split(":")[0]
            yield slug, stem, finish(intro + cells, f'{settings["name"]}, {name}')
        yield slug, "practice", practice(settings["name"], start)


FIRST = {"t9_save_models": 0, "t9_load_models": 1, "t35_make_data": 0}      # the others follow in the order of their names
BEFORE = {"t16_onnx": "!uv pip install -q -r requirements-onnx-demo.txt\n", "t16_production": "!uv pip install -q torch==2.5.1 --torch-backend cpu\n"}
AFTER = {"t9_load_models": "\n\n# The same with a newer version of scikit-learn\n!uv run -q --no-project --isolated --python 3.12 --with scikit-learn==1.6.1 --with pandas==2.2.3 --with xlrd python t9_load_models.py"}


def sessions(portal):
    """The demonstration programs of the MLOps sessions, one notebook for each session."""
    items = json.loads((portal / "content/mlops/manifest.json").read_text())["items"]
    titles = {i["key"]: f'{i["label"]}: {i["title"]}' for i in items}
    found = {}
    for source in TOP.glob("week-*/**/t*_*.py"):
        week = source.relative_to(TOP).parts[0]
        if source.parent.name in (week, "demonstrations") and source.stem != "t12_lineage":     # t12_lineage belongs into the project
            found.setdefault((week, source.name.split("_")[0]), []).append(source)
    for (week, key), sources in sorted(found.items()):
        cells = []
        for source in sorted(sources, key=lambda p: (FIRST.get(p.stem, 5), p.name)):
            cells += [markdown(f"### `{source.name}`\n\nThe first cell writes the program into a file. The second cell runs it. You can change the program: then run both cells again."),
                      code(f"%%writefile {source.name}\n{source.read_text()}"),
                      code(BEFORE.get(source.stem, "") + f"!python {source.name}" + AFTER.get(source.stem, ""))]
        yield "mlops", key, finish([markdown(f"# {titles[key]}{START_FIRST}"), code(demo_start(week), True), *cells], f"MLOps, {titles[key].split(':')[0]}")
    yield "mlops", "practice", practice("MLOps", demo_start("week-08"))


def demo_start(week):
    return f"""#@title Start
%cd -q /content
![ -d .jnanova ] || git clone -q --depth 1 --filter=blob:none --sparse -b {BRANCH} {REPO} .jnanova
!git -C .jnanova sparse-checkout add colab {week}
%run .jnanova/colab/demo.py {week}"""


def practice(course, start):
    """A notebook with the packages and the data of the course, for the short programs of the notes."""
    return finish([markdown(f"# {course}: practice{START_FIRST}"), code(start, True),
                   markdown("Paste a program from the notes into the cell below, and run it. For another program, add a cell with **+ Code**."), code("")],
                  f"{course}, practice")


count, written = 0, {}
for slug, name, content in [*labs(pathlib.Path(sys.argv[1])), *lectures(pathlib.Path(sys.argv[1])), *sessions(pathlib.Path(sys.argv[1]))]:
    out = HERE / slug / f"{name}.ipynb"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(content, indent=1, ensure_ascii=False) + "\n")
    count += 1
    written.setdefault(slug, []).append(name)
for slug, names in written.items():         # the website shows a button for each of them
    (pathlib.Path(sys.argv[1]) / "content" / slug / "notebooks.json").write_text(json.dumps(sorted(names)) + "\n")
print(count, "notebooks")

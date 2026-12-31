#!/usr/bin/env python3
"""Write the Colab notebook of every lab, colab/<course>/<lab>.ipynb, from the workspace settings in .devcontainer.

    python3 colab/build.py PORTAL      PORTAL is a copy of the website: its manifests have the titles of the labs
"""
import html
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
PORTS = {3: (5000, "/", "MLflow"), 4: (8000, "/", "the web service"), 5: (8000, "/form", "the web form"), 15: (5000, "/", "MLflow")}       # MLOps labs that open a page
SHOW = "%run /content/.jnanova/colab/page.py"
STREAMLIT = "streamlit run app.py --server.headless true --browser.gatherUsageStats false"
APPS = {25: ".", 26: ".", 27: ".", 28: "project_template"}      # sessions of Data Wrangling that make a page, and the folder of app.py
LONG_RUNS = {           # labs whose "make run" takes about two minutes or more; the lab sheet says how many
    "ai-security-and-privacy": {3, 4, 5, 7, 10, 11, 12, 13, 14, 15}, "computer-networks": {8, 9}, "computer-vision": {4, 5, 6, 8, 10, 11, 12, 13, 14, 15},
    "database-systems": {8}, "deep-learning": {5, 8, 9, 11, 12, 13, 14, 15}, "generative-and-agentic-ai": set(range(1, 16)),
    "nlp-and-llms": {6, 9, 10, 11, 12, 13, 14, 15}, "reinforcement-learning": {5, 8, 10, 11, 12, 13, 14, 15}}
MADE = (12, 13, 20, 21, 22, 23, 25, 26, 27, 28, 29, 30)         # sessions of Computing Tools for AI that make a PDF or a web page
FIGURES = '''from pathlib import Path
from IPython.display import Image, display
for figure in sorted(Path("out").glob("*.png")):
    display(Image(str(figure)))'''
CHECKS = {"programming-in-python": "check.py", "programming-in-c": "check"}      # courses whose sessions have a check of their own
PICTURES = {("programming-in-python", 27): "charts/*.png", ("programming-in-c", 23): "*.pgm"}      # sessions whose programs save pictures
NEWER = {("advanced-linear-algebra", "lecture-42"): "scipy==1.18.1"}      # this program fails with the older version of Colab
MORE = {
    "operating-systems": [("Find memory errors", "!make -s asan"), ("The same with Valgrind", "!make -s valgrind")],
    "computer-networks": [("Find memory errors", "!make -s asan")],
    "database-systems": [("Run one SQL statement. Change the text between the quotes",
                          '!make -s sql Q="SELECT count(*) FROM release.products"')],
}


def files_to_write(folder, tests=False):
    """The files of a lab that have steps for the student, in the order of their first step."""
    found = []
    for path in folder.iterdir():
        if path.is_file() and (tests or not path.name.startswith("test_")):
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
    names = files_to_write(folder, lab["slug"] in CHECKS)      # in these courses students write tests too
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
    if lab["slug"] in CHECKS:
        cells += own_check(lab, folder, names)
    elif not (folder / "Makefile").exists():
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
        number = int(lab["file"].rpartition("-")[2])
        wait = " The run takes some minutes, as the lab sheet says. Keep this page open until it ends." if number in LONG_RUNS.get(lab["slug"], ()) else ""
        cells += [
            markdown("""## 3. Test your code

Run this cell after each step. It stops at the first step that is not written yet."""),
            code("!make -s test"),
            markdown("## 4. See the results\n\nRun this cell when all the tests pass." + wait),
            code("!make -s run\n\n" + FIGURES),
        ]
        if lab["slug"] == "data-wrangling" and number in APPS:
            if number != 27:
                del cells[-2:]          # here make run only starts the page, or does nothing
            cells += see_your_app(APPS[number], 5 if number == 27 else 4)
        if lab["slug"] == "computer-networks" and "ip netns" in (folder / "Makefile").read_text() + "".join(
                p.read_text() for p in folder.glob("*.sh")):
            cells[-2:] = [
                markdown(f"""## 4. Run the experiment

Run this cell when all the tests pass.{wait} The experiment builds small computers that are joined by a virtual network. Colab does not allow this directly, so `network` starts a small Linux machine for it. To run another command there, write `network` before it instead of `sudo`, for example `!network ip addr`."""),
                code("!network make -s run\n\n" + FIGURES),
            ]
    for title, command in MORE.get(lab["slug"], []):
        cells += [markdown(f"### {title}"), code(command)]
    if lab["notes"]:
        cells += [
            markdown("""## Your notes

At the end, the lab sheet asks you to write down some results in the file `notes.md`. This cell opens the file at the right side of the page. Write there, and press **Ctrl+S** to save. Text that you write in this notebook itself is not saved."""),
            code(f"""#@title Open your notes
from pathlib import Path
from google.colab import files
if "_jnanova" in globals():
    if not Path("notes.md").exists():
        Path("notes.md").write_text("# {lab["label"]}: my notes\\n\\n")
    files.view("notes.md")
else:
    print("First run the cell Start the lab, and wait for the word Ready.")""", True),
        ]
    cells.append(markdown("""## Other commands

The lab sheet may ask for other commands. Type them in the **Terminal** (the button at the bottom of the page), or add a code cell and write `!` before the command, for example `!ls`."""))
    return finish(cells, f'{lab["course"]}, {lab["label"]}')


def own_check(lab, folder, names):
    """The cells that test the programs of a session, and that show the pictures which they make."""
    file, number = CHECKS[lab["slug"]], int(lab["file"].rpartition("-")[2])
    python = file.endswith(".py")
    command = "python3 check.py" if python else "./check"
    if (folder / "check_project.py").exists():
        return [markdown("""## 3. Check your project

Write the name of the folder of your project in the box, and run this cell. It says which parts are still missing, and it prints READY when the form is complete."""),
                code('#@title Check your project\nfolder = "template" #@param {type:"string"}\n!python3 check_project.py "{folder}"', True)]
    if not (folder / file).exists():
        return []       # the last session: students choose what to run
    # The examples come from the lab sheet, so that both say the same
    typed = [line for block in re.findall(r"<pre[^>]*>(.*?)</pre>", lab["sheet"], re.S)
             for line in re.findall(r"(?m)^\$ (.+)$", html.unescape(re.sub(r"<[^>]+>", "", block)))]
    if python:
        one = f"`!{command} {number}.1` checks one step"
        example = next((f", for example `{line}`" for line in typed if re.match(r"python3 (?!check)\w+\.py", line)), "")
        more = " To use the interpreter, type `python3` there." if "&gt;&gt;&gt;" in lab["sheet"] else ""
    else:
        tested = {path.stem for path in (folder / "tests").glob("*.txt")}
        one = f"`!{command} {next((s for s in (pathlib.Path(n).stem for n in names) if s in tested), min(tested))}` tests one program"
        build, start = next(((a, b) for a, b in zip(typed, typed[1:]) if a.startswith("gcc ")), ("", ""))
        example = f", for example `{build}` and then `{start}`" if start.startswith("./") else ""
        more = ""
    cells = [markdown(f"""## 3. Test your code

Run this cell after each step. It says which {"steps are right" if python else "programs are finished"}, and what is still to write. In a new code cell, {one} only."""),
             code("!" + command),
             markdown(f"""## 4. Run your programs

Open the **Terminal** with the button at the bottom of the page. It starts in the folder of this session. Type the commands of the lab sheet there{example}. A program that asks for something waits there for what you type.{more}""")]
    if pattern := PICTURES.get((lab["slug"], number)):
        cells += [markdown("## 5. See your pictures\n\nWhen your programs have made pictures, this cell shows them."),
                  code(f'''#@title See your pictures
from pathlib import Path
from IPython.display import display
from PIL import Image
pictures = sorted(Path(".").glob("{pattern}"))
for picture in pictures:
    print(picture)
    display(Image.open(picture).convert("RGB"))
if not pictures:
    print("There is no picture yet. First run the program that makes it.")''', True)]
    return cells


def see_your_app(folder, step):
    """The page of a Streamlit app, in the notebook."""
    asked = f'folder = "{folder}" #@param {{type:"string"}}\n%cd -q {{folder}}\n' if folder != "." else ""
    more = " If your project is in another folder, write its name in the box **folder** first." if asked else ""
    return [markdown(f"""## {step}. See your page

This cell starts your page and shows it here, with a link that opens it in a new tab. It does the work of `make app`: the address `http://localhost:8501` belongs to the machine in Colab, and your browser cannot open it.{more} When you change `app.py`, save it, and choose **Rerun** in the menu at the top right of the page."""),
            code(f'#@title See your page\n{asked}{SHOW} 8501 --start "{STREAMLIT}"' + ("\n%cd -q -" if asked else ""), True)]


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
    folders = TERMINAL[slug] + (f" week-{before:02d}" if mlops and before else "") + (" week-15" if number == 15 and mlops else "")
    fresh = ("""

This lab starts from our copy of the project, as it stands at the end of Lab 14, because Labs 7 to 14 have their own workspace. When you come back to this lab, you go on where you stopped. If you want to begin again from our copy, tick **start_from_our_copy** first. Your earlier work stays in your Google Drive."""
             if mlops and number == 15 else f"""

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
    if mlops and number in PORTS or not mlops and number >= 9:
        cells[-1]["source"] += f"""

**A second terminal:** press **Ctrl+B** and then **C** in the Terminal. The new one opens in the place of the first. **Ctrl+B** and then **N** goes from one to the other. Type `exit` to close one.""".splitlines(True)
    if mlops and number in PORTS:
        port, path, what = PORTS[number]
        cells += [
            markdown(f"""## 3. See the page of {what}

The address `http://127.0.0.1:{port}` belongs to the machine in Colab, and your browser cannot open it. So, when the lab sheet tells you to open it, start the program in the Terminal, as the sheet says, and then run this cell. It shows the page here, with a link that opens it in a new tab.""" + ("" if what == "MLflow" else """ The box **path** is the part of the address after the port, for example `/health`.""")),
            code("#@title See the page\n" + (f"{SHOW} {port}" if what == "MLflow" else f'path = "{path}" #@param {{type:"string"}}\n{SHOW} {port} {{path}}'), True),
        ]
    if not mlops and number in MADE:
        cells += [
            markdown("""## 3. See a PDF, a picture or a web page that you made

Write the name of the file in the box, with its folder in your home folder, and run this cell. It takes the place of `xdg-open` and of the file manager in the lab sheet."""),
            code(f'#@title See a file\nfile = "course/s{number:02d}/" #@param {{type:"string"}}\n{SHOW} "/home/student/{{file}}"', True),
        ]
    return finish(cells, f"{course}, {label}")


def labs(portal):
    titles, pages = {}, {}
    for path in sorted((TOP / ".devcontainer").glob("*/devcontainer.json")):
        m = re.fullmatch(r"(.+)-((lab|session)-(\d+))", path.parent.name)
        if not m:
            continue
        slug = m[1]
        if slug not in titles:
            items = json.loads((portal / "content" / slug / "manifest.json").read_text())["items"]
            titles[slug] = {i["label"]: i["title"] for i in items if i["kind"] == "lab"}
            pages[slug] = {i["label"]: portal / "content" / slug / "student" / f'{i["key"]}.html' for i in items if i["kind"] == "lab"}
        settings = json.loads(path.read_text())
        env = settings.get("containerEnv", {})
        label = f"{m[3].capitalize()} {int(m[4])}"
        if slug == "mlops" and 7 <= int(m[4]) <= 14:
            continue        # Docker and Kubernetes do not run in Colab: these labs use the workspace of docker-labs/
        if slug in TERMINAL:
            course = settings["name"].split(":")[0]
            yield slug, m[2], terminal_notebook(slug, course, int(m[4]), label, titles[slug][label])
            continue
        sheet = pages[slug][label].read_text()
        lab = dict(slug=slug, file=m[2], label=label, sheet=sheet, course=settings["name"].split(":")[0], title=titles[slug][label],
                   path=env["LAB_DIR"].removeprefix("labs/"),
                   folders=env["LAB_FOLDERS"].split() + (["machine-learning_reference_release"] if slug == "data-wrangling" else []), apt=env.get("LAB_APT", ""),
                   pip=env.get("LAB_PIP", ""), prepare=env.get("LAB_PREPARE", ""), postgres=bool(env.get("LAB_POSTGRES")),
                   notes="notes.md" in sheet)
        yield slug, m[2], notebook(lab)


START_FIRST = """

Run the start cell first: press the round **Run** button at its left. Then run the programs in order. Times, and the last digits of some results, can differ a little from the notes. That is normal. To keep your changes, choose **File**, then **Save a copy in Drive**.

Free Colab may run only one notebook at a time. If a window **Too many sessions** opens, choose **Manage sessions** and press the bin beside the other notebook. Work that is saved in Google Drive stays there."""


def commands(portal, slug):
    """What the notes type in the terminal after each program: {text of the program: [commands]}."""
    found = {}
    for page in sorted((portal / "content" / slug / "student").glob("*.html")):
        program = ""
        for block in re.findall(r"<pre[^>]*>(.*?)</pre>", page.read_text(), re.S):
            block = html.unescape(re.sub(r"<[^>]+>", "", block))
            typed = re.findall(r"(?m)^\$ ((?:.*\\\n)*.*)", block)
            if not typed:
                program = " ".join(block.split())
                found.setdefault(program, [])
            elif program:
                found[program] += typed
    return found


def program_cells(source, build, typed=()):
    """One program of the notes that is not Python: a cell that writes the file, and a cell that runs it.

    A C program that the notes start in another way than ./program (typed) starts here in the same way."""
    text = source.read_text()
    file = source.name
    stem, kind = source.stem, source.suffix
    names = re.sub(r"^(lecture|tutorial)-\d+_", "", stem)
    what = "The second cell runs it."
    if kind == ".c":
        make = f"make -s {stem}" if build else f"gcc -O2 -Wall -o {names} {file} -lm"
        run = f"!{make} && ./{names}"
        if any(c != f"./{names}" for c in typed):
            own = re.match(rf"gcc .*\b{re.escape(file)}", typed[0])      # the notes build the program themselves
            run = "\n".join("!" + c for c in ([] if own else [make]) + list(typed))
            what = "The second cell has the commands of the notes that build it and run it."
    elif kind == ".s":
        run = f"!java -jar /content/rars.jar nc {file}"
    elif kind == ".pl":
        run = f"!swipl {file}"
    else:
        run = f"!python3 ../../common/db.py psql -q -f {file}"
    more = " Type your queries in the box that appears, and `halt.` to end." if kind == ".pl" else ""
    return [markdown(f"### `{file}`\n\nThe first cell writes the program into a file. {what}{more} You can change the program: then run both cells again."),
            code(f"%%writefile {file}\n{text}"), code(run)]


# Programs that need a step which the notes do in the terminal first: some words of the program, what to say, a file to write, and the command
STEPS = {
    ("software-engineering", "lecture-37"): ("wheel = next(", "First build the package, as the notes do in the terminal.", "",
                                             "!SOURCE_DATE_EPOCH=1795132800 python3 -m pip wheel -q --no-deps --disable-pip-version-check -w c ."),
    ("software-engineering", "lecture-43"): ('Path("coverage.json")', "First run the tests and measure their coverage, as the notes do in the terminal.", "",
                                             "!python3 -m coverage run -m pytest -q | tail -1\n!python3 -m coverage json -q -o coverage.json"),
    ("operating-systems", "lecture-35"): ("ctypes.CDLL", "First make the library `libprimes.so` from the C program `primes.c`, as the notes do in the terminal.", "primes.c",
                                          "!gcc -O2 -Wall -shared -fPIC -o libprimes.so primes.c"),
    ("database-systems", "lecture-29"): ("import sched11", "This program uses the file `sched11.py`, which you write in Lab 11. Before that lab it stops with "
                                         "`NotImplementedError`: read its output in the notes. After the lab, copy the program into a new cell of the notebook of Lab 11 and run it there.", "", ""),
}


def with_steps(cells, step, folder):
    """The cells of a lecture, with the step that one of its programs needs just before that program."""
    words, text, file, command = step
    at = next(i for i, c in enumerate(cells) if c["cell_type"] == "code" and words in "".join(c["source"]))
    new = [markdown(text)]
    if file:
        new.append(code(f"%%writefile {file}\n{(folder / file).read_text()}"))
    if command:
        new.append(code(command))
    return cells[:at] + new + cells[at:]


KINDS = (".c", ".s", ".pl", ".sql")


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
        typed = commands(portal, slug)
        titles = {re.sub(r"(\w+) (\d+)", lambda m: f"{m[1].lower()}-{int(m[2]):02d}", i["label"]): f'{i["label"]}: {i["title"]}' for i in items}
        order = json.loads((portal / "content" / slug / "programs.json").read_text())
        names = [p[0] for found in order.values() for p in found if p]
        sources = {p.stem: p for p in top.rglob("*.ipynb")}

        def first_cell(place, newer=""):
            return f"""#@title Start
%cd -q /content
![ -d .jnanova ] || git clone -q --depth 1 --filter=blob:none --sparse -b {BRANCH} {REPO} .jnanova
!git -C .jnanova sparse-checkout add colab {" ".join("labs/" + f for f in [course, *extra])}
%run .jnanova/colab/lecture.py {course} {place}{words}{newer}"""
        place = "."      # where the practice notebook works: the folder of the labs, or that of the last lecture
        for stem in sorted({*sources, *others}):
            step = STEPS.get((slug, stem))
            found = sorted((p for p in others.get(stem, []) if not step or p.name != step[2]), key=lambda p: names.index(p.name) if p.name in names else len(names))
            source = sources.get(stem) or found[0]
            title, *cells = json.loads(source.read_text())["cells"] if stem in sources else [markdown(f"# {titles[stem]}")]
            for other in found:
                cells += program_cells(other, (other.parent / "Makefile").exists(), typed.get(" ".join(other.read_text().split()), []))
            if step:
                cells = with_steps(cells, step, source.parent)
            newer = f" --newer {NEWER[slug, stem]}" if (slug, stem) in NEWER else ""
            place = "." if root else source.parent.relative_to(TOP / "labs" / course)
            for cell in cells:
                cell["source"] = "".join(cell["source"]).replace("/home/vscode/", "/content/").splitlines(True)
            intro = [markdown("".join(title["source"]) + START_FIRST), code(first_cell(place, newer), True)]
            name = "".join(title["source"]).lstrip("# ").split(":")[0]
            yield slug, stem, finish(intro + cells, f'{settings["name"]}, {name}')
        yield slug, "practice", practice(settings["name"], first_cell(place))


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
    paste = [markdown("Paste a program from the notes into the cell below, and run it. For another program, add a cell with **+ Code**."), code("")]
    if course == "Programming in C":
        paste = [markdown("Paste a program from the notes into the cell below, under its first line. Run this cell to save the program, and the next cell to compile and run it. A program that asks for something waits in the box that opens."),
                 code("%%writefile program.c\n"), code("!gcc -std=c11 -Wall -Wextra program.c -o program -lm && ./program")]
    return finish([markdown(f"# {course}: practice{START_FIRST}"), code(start, True), *paste], f"{course}, practice")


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

# Programming in Python: the lab

One folder for each session (`s01_first` ... `s29_review`) and two shared folders:

| Folder | What it holds |
|:--|:--|
| `data/` | the data files; `PROVENANCE.md` says where each comes from and under which terms it may be used |
| `common/` | the small program that checks your steps |

## How to work

1. Open the folder of the session in your editor, and a terminal in the same folder.
2. Each program has steps marked `TODO`, with a number such as `6.2`. Read the text of the step in the notes, try it, and
   write your lines in the place of the comment.
3. Check your steps:

       python3 check.py            all the steps of the session
       python3 check.py 6.2        one step

   A step that you have not begun is "not written yet". A step that is wrong shows what your program did and what was expected.
4. Run the program itself, too, with your own input: `python3 NAME.py`.

Every program runs from the start, before you have written a step. Keep your folder: later sessions use what you write now.

## Setting up

Each lab opens in Google Colab from its page. The first cell of the notebook copies the lab files and prepares Python with
the libraries of `requirements.txt`. There is nothing to install on your own computer.

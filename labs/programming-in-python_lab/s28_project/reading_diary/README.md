# A reading diary

## Question

How many pages did I read in each month, and how long will the books on my list take me?

## Data

`data/diary.csv`: one line for each evening of reading, with the date, the book and the number of pages. `data/books.csv`:
the books and their numbers of pages. Both files were made up for this example.

## How to run

    python3 -m pip install -r requirements.txt
    python3 main.py data
    python3 -m pytest

## Results

From January to March 2026 the diary has 1,087 pages on 40 evenings, 27.2 pages an evening. Each month has about as many
pages as the others: 362, 349 and 376. The book that is not finished has 53 pages left, about 2 evenings at this speed.

## Limits

The estimate takes the mean of all evenings; it does not know that some books are read more slowly than others.

## Help received

None.

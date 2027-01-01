"""Grids as lists of rows, and the Game of Life of John Conway. A cell is 1 (alive) or 0 (dead)."""


def make_grid(rows, cols, value=0):
    """A grid with the given number of rows and columns, every cell with the same value."""
    # TODO 14.5: Append rows, each of them a new list
    raise NotImplementedError("TODO 14.5")


def neighbours(grid, r, c):
    """The number of living cells among the up to 8 cells around row r, column c. Outside the grid nothing lives."""
    # TODO 14.6: Two loops over the rows r-1 to r+1 and the columns c-1 to c+1; skip the cell itself and the outside
    raise NotImplementedError("TODO 14.6")


def life_step(grid):
    """A new grid, one step later: a living cell with 2 or 3 living neighbours lives on; a dead cell with exactly 3
    comes to life; every other cell is dead."""
    # TODO 14.7: Fill a new grid; do not change the old one while you count
    raise NotImplementedError("TODO 14.7")

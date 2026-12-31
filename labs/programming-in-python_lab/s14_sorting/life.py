"""Shows a glider in the Game of Life. Run:  python3 life.py STEPS"""
import sys

from grid import life_step, make_grid


def show(grid):
    for row in grid:
        for cell in row:
            if cell == 1:
                print("# ", end="")
            else:
                print(". ", end="")
        print()


grid = make_grid(8, 8)
for r, c in [(0, 1), (1, 2), (2, 0), (2, 1), (2, 2)]:
    grid[r][c] = 1
steps = int(sys.argv[1])
for k in range(steps):
    grid = life_step(grid)
print("after", steps, "steps:")
show(grid)

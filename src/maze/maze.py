"""The Maze model shared by the GUI, the metrics code and the tests."""

from ..utils.constants import OPEN, WALL, ROWS, COLS
from .generator import (
    generate_maze, generate_random_walls, is_solvable,
)
from .weights import generate_weights


class Maze:
    """Grid + start/goal + optional terrain costs.

    `grid` is the 0/1 list every algorithm takes. `weights` is None while the
    terrain is switched off, otherwise a same-sized grid of entry costs.
    """

    def __init__(self, rows=ROWS, cols=COLS, start=None, goal=None):
        self.rows = rows
        self.cols = cols
        self.start = start if start is not None else (0, 0)
        self.goal = goal if goal is not None else (rows - 1, cols - 1)
        self.grid = [[OPEN] * cols for _ in range(rows)]
        self.weights = None

    # -- editing ----------------------------------------------------------
    def in_bounds(self, row, col):
        return 0 <= row < self.rows and 0 <= col < self.cols

    def is_wall(self, row, col):
        return self.grid[row][col] == WALL

    def toggle_wall(self, row, col):
        """Flip a cell. Start and goal can never become walls."""
        if not self.in_bounds(row, col) or (row, col) in (self.start, self.goal):
            return False
        self.grid[row][col] = WALL if self.grid[row][col] == OPEN else OPEN
        return True

    def clear(self):
        """Remove every wall and the terrain."""
        self.grid = [[OPEN] * self.cols for _ in range(self.rows)]
        self.weights = None

    # -- generation -------------------------------------------------------
    def generate(self, kind="maze", seed=None, loop_ratio=0.12, density=0.25):
        """Fill the grid with a new random layout of the current size.

        kind="maze"   -> corridors with loops (generate_maze)
        kind="random" -> scattered walls   (generate_random_walls)
        Existing terrain is regenerated if it was switched on.
        """
        if kind == "maze":
            grid, start, goal = generate_maze(
                self.rows, self.cols, seed=seed, loop_ratio=loop_ratio)
        elif kind == "random":
            grid, start, goal = generate_random_walls(
                self.rows, self.cols, density=density, seed=seed)
        else:
            raise ValueError("kind must be 'maze' or 'random'")
        if len(grid) != self.rows or len(grid[0]) != self.cols:
            raise ValueError("Maze size must be odd for kind='maze'")
        self.grid, self.start, self.goal = grid, start, goal
        if self.weights is not None:
            self.add_terrain(seed=seed)

    def add_terrain(self, density=0.35, seed=None):
        self.weights = generate_weights(
            self.grid, density=density, seed=seed,
            protect=(self.start, self.goal))
        return self.weights

    def remove_terrain(self):
        self.weights = None

    # -- queries ----------------------------------------------------------
    def is_solvable(self):
        return is_solvable(self.grid, self.start, self.goal)

    def copy(self):
        other = Maze(self.rows, self.cols, self.start, self.goal)
        other.grid = [row[:] for row in self.grid]
        other.weights = (None if self.weights is None
                         else [row[:] for row in self.weights])
        return other

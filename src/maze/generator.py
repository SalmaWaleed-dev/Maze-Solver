"""Random maze generation (Member 5).

All functions return plain 2D lists using the project convention
(0 = open, 1 = wall) so they can be passed straight to any algorithm.
"""

import random
from collections import deque

from ..utils.constants import OPEN, WALL


def _odd(n):
    """Smallest odd number >= n (a perfect maze needs odd dimensions)."""
    return n if n % 2 == 1 else n + 1


def generate_maze(rows, cols, seed=None, loop_ratio=0.0):
    """Build a maze with a recursive backtracker (iterative, no recursion limit).

    Rooms sit on even coordinates, walls between them on odd ones, so the
    corners (0, 0) and (rows-1, cols-1) are always open and always connected.
    Even sizes are rounded UP to the next odd number.

    loop_ratio: share (0..1) of removable inner walls to knock down afterwards.
        0 gives a *perfect* maze (exactly one route between any two cells);
        > 0 creates several routes, which is what makes the algorithms differ.

    Returns (maze, start, goal).
    """
    if rows < 3 or cols < 3:
        raise ValueError("Maze must be at least 3x3")
    if not 0 <= loop_ratio <= 1:
        raise ValueError("loop_ratio must be between 0 and 1")

    rows, cols = _odd(rows), _odd(cols)
    rng = random.Random(seed)

    maze = [[WALL] * cols for _ in range(rows)]
    maze[0][0] = OPEN
    stack = [(0, 0)]

    while stack:
        r, c = stack[-1]
        options = [
            (r + dr, c + dc, dr, dc)
            for dr, dc in ((-2, 0), (2, 0), (0, -2), (0, 2))
            if 0 <= r + dr < rows
            and 0 <= c + dc < cols
            and maze[r + dr][c + dc] == WALL
        ]
        if options:
            nr, nc, dr, dc = rng.choice(options)
            maze[r + dr // 2][c + dc // 2] = OPEN
            maze[nr][nc] = OPEN
            stack.append((nr, nc))
        else:
            stack.pop()

    if loop_ratio:
        add_loops(maze, loop_ratio, rng)

    return maze, (0, 0), (rows - 1, cols - 1)


def add_loops(maze, ratio=0.1, seed=None):
    """Remove a share of the inner walls that separate two open cells.

    Works in place and also returns the maze. `seed` may be an int/None or an
    existing random.Random instance.
    """
    if not 0 <= ratio <= 1:
        raise ValueError("ratio must be between 0 and 1")

    rng = seed if isinstance(seed, random.Random) else random.Random(seed)
    rows, cols = len(maze), len(maze[0])

    candidates = [
        (r, c)
        for r in range(rows)
        for c in range(cols)
        if maze[r][c] == WALL and (
            (0 < r < rows - 1
             and maze[r - 1][c] == OPEN and maze[r + 1][c] == OPEN)
            or (0 < c < cols - 1
                and maze[r][c - 1] == OPEN and maze[r][c + 1] == OPEN)
        )
    ]

    for r, c in rng.sample(candidates, int(len(candidates) * ratio)):
        maze[r][c] = OPEN
    return maze


def is_solvable(maze, start, goal):
    """True when `goal` can be reached from `start` (plain BFS flood fill)."""
    rows, cols = len(maze), len(maze[0])
    if maze[start[0]][start[1]] != OPEN or maze[goal[0]][goal[1]] != OPEN:
        return False
    seen = {start}
    queue = deque([start])
    while queue:
        r, c = queue.popleft()
        if (r, c) == goal:
            return True
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if (0 <= nr < rows and 0 <= nc < cols
                    and maze[nr][nc] == OPEN and (nr, nc) not in seen):
                seen.add((nr, nc))
                queue.append((nr, nc))
    return False


def generate_random_walls(rows, cols, density=0.25, seed=None, max_tries=200):
    """Scatter walls at random (an open "arena" style map), always solvable.

    Retries until start->goal is reachable; as a last resort carves an
    L-shaped corridor so a solution is guaranteed.

    Returns (maze, start, goal) with start=(0, 0), goal=(rows-1, cols-1).
    """
    if rows < 2 or cols < 2:
        raise ValueError("Maze must be at least 2x2")
    if not 0 <= density < 1:
        raise ValueError("density must be in [0, 1)")

    rng = random.Random(seed)
    start, goal = (0, 0), (rows - 1, cols - 1)

    if max_tries < 1:
        raise ValueError("max_tries must be at least 1")

    for _ in range(max_tries):
        maze = [
            [WALL if rng.random() < density else OPEN for _ in range(cols)]
            for _ in range(rows)
        ]
        maze[start[0]][start[1]] = OPEN
        maze[goal[0]][goal[1]] = OPEN
        if is_solvable(maze, start, goal):
            return maze, start, goal

    for c in range(cols):
        maze[0][c] = OPEN
    for r in range(rows):
        maze[r][cols - 1] = OPEN
    return maze, start, goal

"""Weighted terrain generation (Member 5).

`weights[r][c]` is the cost of ENTERING cell (r, c), which is exactly what
dijkstra() and astar() expect. Normal ground costs 1; rough terrain costs more.
Wall cells keep weight 1 (the algorithms never read them).
"""

import random

from ..utils.constants import OPEN, TERRAIN_LEVELS


def uniform_weights(maze, value=1):
    """Same cost everywhere (what the algorithms assume when weights=None)."""
    return [[value] * len(maze[0]) for _ in maze]


def generate_weights(maze, density=0.35, levels=TERRAIN_LEVELS,
                     seed=None, protect=()):
    """Paint rough-terrain patches onto the open cells of `maze`.

    density: approximate share of open cells that end up with cost > 1.
    levels:  possible costs for a rough patch, e.g. (2, 3, 5, 8).
    protect: cells that must stay at cost 1 (usually start and goal).

    Patches are blobs (diamond-shaped, radius 1-3) rather than single random
    cells, so the terrain looks like mud / forest / water and makes the cheap
    detour a real decision for Dijkstra and A*.
    """
    if not 0 <= density <= 1:
        raise ValueError("density must be between 0 and 1")
    if not levels or any(level <= 1 for level in levels):
        raise ValueError("levels must be numbers greater than 1")

    rng = random.Random(seed)
    rows, cols = len(maze), len(maze[0])
    weights = uniform_weights(maze)

    open_cells = [(r, c) for r in range(rows) for c in range(cols)
                  if maze[r][c] == OPEN]
    if not open_cells:
        return weights

    target = int(len(open_cells) * density)
    painted = set()
    guard = 0
    while len(painted) < target and guard < 10 * len(open_cells):
        guard += 1
        cr, cc = rng.choice(open_cells)
        radius = rng.randint(1, 3)
        level = rng.choice(levels)
        for r in range(max(0, cr - radius), min(rows, cr + radius + 1)):
            for c in range(max(0, cc - radius), min(cols, cc + radius + 1)):
                if (abs(r - cr) + abs(c - cc) <= radius
                        and maze[r][c] == OPEN):
                    weights[r][c] = level
                    painted.add((r, c))

    for r, c in protect:
        weights[r][c] = 1
    return weights

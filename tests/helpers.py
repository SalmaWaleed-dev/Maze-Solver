"""Shared helpers for the test-suite (no test cases in here)."""

import heapq
import random

SIMPLE = [
    [0, 0, 0, 0],
    [1, 1, 0, 1],
    [0, 0, 0, 0],
    [0, 1, 1, 0],
]
SIMPLE_START, SIMPLE_GOAL = (0, 0), (3, 3)

BLOCKED = [
    [0, 1, 0],
    [1, 1, 0],
    [0, 0, 0],
]


def random_maze(n, wall_chance, rng):
    maze = [[1 if rng.random() < wall_chance else 0 for _ in range(n)]
            for _ in range(n)]
    maze[0][0] = 0
    maze[n - 1][n - 1] = 0
    return maze


def random_weights(n, rng, choices=(1, 2, 3, 5, 9)):
    return [[rng.choice(choices) for _ in range(n)] for _ in range(n)]


def assert_valid_path(test, maze, path, start, goal):
    """A path must start/end correctly, move 1 step at a time, avoid walls."""
    test.assertTrue(path, "expected a non-empty path")
    test.assertEqual(path[0], start)
    test.assertEqual(path[-1], goal)
    test.assertEqual(len(path), len(set(path)), "path repeats a cell")
    for r, c in path:
        test.assertEqual(maze[r][c], 0, "path walks through a wall")
    for (a, b), (c, d) in zip(path, path[1:]):
        test.assertEqual(abs(a - c) + abs(b - d), 1, "path jumps")


def reference_cost(maze, start, goal, weights=None):
    """Independent shortest-path cost (plain heap Dijkstra) or None."""
    rows, cols = len(maze), len(maze[0])
    best = {start: 0}
    heap = [(0, start)]
    while heap:
        cost, (r, c) = heapq.heappop(heap)
        if (r, c) == goal:
            return cost
        if cost > best[(r, c)]:
            continue
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and maze[nr][nc] == 0:
                new = cost + (1 if weights is None else weights[nr][nc])
                if new < best.get((nr, nc), float("inf")):
                    best[(nr, nc)] = new
                    heapq.heappush(heap, (new, (nr, nc)))
    return None


def rng(seed=0):
    return random.Random(seed)

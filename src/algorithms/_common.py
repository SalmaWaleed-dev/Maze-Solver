
from math import isfinite


DIRECTIONS = (
    (-1, 0),
    (1, 0),
    (0, -1),
    (0, 1)
)


def validate(maze, start, goal, weights=None):

    if (
        not maze
        or not maze[0]
        or any(len(row) != len(maze[0]) for row in maze)
    ):
        raise ValueError(
            "Maze must be nonempty and rectangular"
        )

    if any(
        cell not in (0, 1)
        for row in maze
        for cell in row
    ):
        raise ValueError("Maze cells must be 0 or 1")

    for point in (start, goal):

        if (
            not isinstance(point, tuple)
            or len(point) != 2
            or any(type(x) is not int for x in point)
        ):
            raise ValueError("Invalid coordinates")

        r, c = point

        if (
            not (
                0 <= r < len(maze)
                and 0 <= c < len(maze[0])
            )
            or maze[r][c] != 0
        ):
            raise ValueError(
                "Start and goal must be open cells"
            )

    if weights is not None:

        if (
            len(weights) != len(maze)
            or any(
                len(row) != len(maze[0])
                for row in weights
            )
        ):
            raise ValueError(
                "Weights must match maze dimensions"
            )

        for r, row in enumerate(maze):
            for c, cell in enumerate(row):

                if cell == 0:
                    w = weights[r][c]

                    if (
                        not isinstance(w, (int, float))
                        or not isfinite(w)
                        or w < 0
                    ):
                        raise ValueError(
                            "Invalid cell weight"
                        )


def neighbors(maze, current):

    r, c = current

    for dr, dc in DIRECTIONS:

        nr = r + dr
        nc = c + dc

        if (
            0 <= nr < len(maze)
            and 0 <= nc < len(maze[0])
            and maze[nr][nc] == 0
        ):
            yield nr, nc


def result(order, parent, goal=None):

    path = []

    while goal is not None:
        path.append(goal)
        goal = parent[goal]

    return {
        "visited": order,
        "path": path[::-1]
    }

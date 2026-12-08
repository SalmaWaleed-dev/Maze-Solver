
import heapq
from ._common import validate, neighbors, result
from ..utils.heuristics import manhattan_distance


def astar(maze, start, goal, weights=None):
    """Find a minimum-cost path with a consistent Manhattan heuristic."""

    validate(maze, start, goal, weights)

    min_cost = 1 if weights is None else min(
        weights[r][c]
        for r, row in enumerate(maze)
        for c, cell in enumerate(row)
        if cell == 0
    )

    queue = [
        (min_cost * manhattan_distance(start, goal), start)
    ]

    g_score = {start: 0}
    parent = {start: None}
    closed = set()
    order = []

    while queue:
        _, current = heapq.heappop(queue)

        if current in closed:
            continue

        closed.add(current)

        if current != start:
            order.append(current)

        if current == goal:
            return result(order, parent, goal)

        for neighbor in neighbors(maze, current):
            r, c = neighbor

            new_g = g_score[current] + (
                1 if weights is None else weights[r][c]
            )

            if (
                neighbor not in closed
                and new_g < g_score.get(
                    neighbor, float('inf')
                )
            ):
                g_score[neighbor] = new_g
                parent[neighbor] = current

                f = (
                    new_g
                    + min_cost
                    * manhattan_distance(neighbor, goal)
                )

                heapq.heappush(queue, (f, neighbor))

    return result(order, parent)

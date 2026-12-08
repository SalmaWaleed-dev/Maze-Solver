
import heapq
from ._common import validate, neighbors, result
from ..utils.heuristics import manhattan_distance


def greedy(maze, start, goal):
    """Find a path prioritizing estimated distance to the goal."""

    validate(maze, start, goal)

    queue = [
        (manhattan_distance(start, goal), start)
    ]

    parent = {start: None}
    order = []

    while queue:
        _, current = heapq.heappop(queue)

        if current != start:
            order.append(current)

        if current == goal:
            return result(order, parent, goal)

        for neighbor in neighbors(maze, current):
            if neighbor not in parent:
                parent[neighbor] = current

                heapq.heappush(
                    queue,
                    (
                        manhattan_distance(neighbor, goal),
                        neighbor
                    )
                )

    return result(order, parent)

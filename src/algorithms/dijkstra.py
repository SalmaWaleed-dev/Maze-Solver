
import heapq
from ._common import validate, neighbors, result


def dijkstra(maze, start, goal, weights=None):
    """Find a minimum-cost path with nonnegative entry costs."""

    validate(maze, start, goal, weights)

    queue = [(0, start)]
    distances = {start: 0}
    parent = {start: None}
    closed = set()
    order = []

    while queue:
        cost, current = heapq.heappop(queue)

        if current in closed:
            continue

        closed.add(current)

        if current != start:
            order.append(current)

        if current == goal:
            return result(order, parent, goal)

        for neighbor in neighbors(maze, current):
            r, c = neighbor

            new_cost = cost + (
                1 if weights is None else weights[r][c]
            )

            if (
                neighbor not in closed
                and new_cost < distances.get(
                    neighbor, float('inf')
                )
            ):
                distances[neighbor] = new_cost
                parent[neighbor] = current

                heapq.heappush(
                    queue, (new_cost, neighbor)
                )

    return result(order, parent)

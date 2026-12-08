from collections import deque
from ._common import validate, neighbors, result


def bfs(maze, start, goal):

    validate(maze, start, goal)

    queue = deque([start])
    parent = {start: None}
    order = []

    while queue:
        current = queue.popleft()

        if current != start:
            order.append(current)

        if current == goal:
            return result(order, parent, goal)

        for neighbor in neighbors(maze, current):
            if neighbor not in parent:
                parent[neighbor] = current
                queue.append(neighbor)

    return result(order, parent)

from ._common import validate, neighbors, result


def dfs(maze, start, goal):

    validate(maze, start, goal)

    stack = [(start, None)]
    parent = {}
    order = []

    while stack:
        current, previous = stack.pop()

        if current in parent:
            continue

        parent[current] = previous

        if current != start:
            order.append(current)

        if current == goal:
            return result(order, parent, goal)

        for neighbor in reversed(list(neighbors(maze, current))):
            if neighbor not in parent:
                stack.append((neighbor, current))

    return result(order, parent)

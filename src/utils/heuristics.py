
from math import hypot


def manhattan_distance(current, goal):
    return (
        abs(current[0] - goal[0])
        + abs(current[1] - goal[1])
    )


def euclidean_distance(current, goal):
    return hypot(
        current[0] - goal[0],
        current[1] - goal[1]
    )

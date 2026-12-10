

import pygame

from ..utils.constants import (
    ALGORITHM_NAMES, BASE_INTERVAL_MS, SPEEDS, DEFAULT_SPEED_INDEX,
)

# -- menu / instructions 
START_BUTTON = pygame.Rect(330, 440, 340, 58)
INSTRUCTIONS_BUTTON = pygame.Rect(330, 515, 340, 52)
EXIT_BUTTON = pygame.Rect(330, 583, 340, 45)
BACK_BUTTON = pygame.Rect(350, 640, 300, 45)

# -- game screen 
HOME_BUTTON = pygame.Rect(835, 35, 110, 40)
PAUSE_BUTTON = pygame.Rect(700, 35, 120, 40)
PANEL_RECT = pygame.Rect(600, 120, 365, 600)

ALGORITHM_BUTTONS = [
    (name, pygame.Rect(630, 170 + 40 * i, 305, 34))
    for i, name in enumerate(ALGORITHM_NAMES)
]

CLEAR_BUTTON = pygame.Rect(630, 380, 96, 34)
GENERATE_BUTTON = pygame.Rect(734, 380, 96, 34)
RESET_BUTTON = pygame.Rect(838, 380, 96, 34)
TERRAIN_BUTTON = pygame.Rect(630, 420, 145, 34)
COMPARE_BUTTON = pygame.Rect(790, 420, 145, 34)
SPEED_MINUS = pygame.Rect(800, 462, 60, 30)
SPEED_PLUS = pygame.Rect(870, 462, 65, 30)

VISITED_CARD = pygame.Rect(630, 505, 145, 60)
PATH_CARD = pygame.Rect(790, 505, 145, 60)
COST_CARD = pygame.Rect(630, 575, 145, 60)
TIME_CARD = pygame.Rect(790, 575, 145, 60)

# -- compare screen 
SAVE_CHARTS_BUTTON = pygame.Rect(280, 610, 210, 45)
COMPARE_BACK_BUTTON = pygame.Rect(510, 610, 210, 45)


def validate_results(results, rows, cols):

    if not isinstance(results, dict):
        raise ValueError("Results must be a dictionary")
    if "visited" not in results or "path" not in results:
        raise ValueError("Results must contain visited and path")

    clean = {}
    for name in ("visited", "path"):
        collection = results[name]
        if not isinstance(collection, (list, tuple)):
            raise ValueError(name + " must be a list or tuple")
        for cell in collection:
            if not isinstance(cell, (list, tuple)) or len(cell) != 2:
                raise ValueError(name + " contains an invalid coordinate")
            row, col = cell
            if type(row) is not int or type(col) is not int:
                raise ValueError("Coordinates must be integers")
            if not (0 <= row < rows and 0 <= col < cols):
                raise ValueError("Coordinate is outside the maze")
        clean[name] = [tuple(cell) for cell in collection]
    return clean


class AnimationController:

    def __init__(self, speed_index=DEFAULT_SPEED_INDEX):
        self.speed_index = speed_index
        self.clear()

    def clear(self):
        self.visited = []
        self.path = []
        self.visited_shown = 0
        self.path_shown = 0
        self.phase = "idle"
        self.paused = False
        self.timer = 0.0

    def load(self, visited, path):
        self.clear()
        self.visited = list(visited)
        self.path = list(path)
        if self.visited:
            self.phase = "visited"
        elif self.path:
            self.phase = "path"
        else:
            self.phase = "done"

    # speed / pause 
    @property
    def speed(self):
        return SPEEDS[self.speed_index]

    @property
    def interval(self):
        return BASE_INTERVAL_MS / self.speed

    def change_speed(self, delta):
        self.speed_index = max(0, min(len(SPEEDS) - 1, self.speed_index + delta))
        return self.speed

    @property
    def running(self):
        return self.phase in ("visited", "path")

    @property
    def finished(self):
        return self.phase == "done"

    def toggle_pause(self):
        if self.running:
            self.paused = not self.paused
        return self.paused

    #  stepping
    def update(self, dt_ms):

        if self.paused or not self.running:
            return
        self.timer += dt_ms
        steps = int(self.timer // self.interval)
        if steps <= 0:
            return
        self.timer -= steps * self.interval

        while steps > 0 and self.phase in ("visited", "path"):
            if self.phase == "visited":
                take = min(steps, len(self.visited) - self.visited_shown)
                self.visited_shown += take
                steps -= take
                if self.visited_shown >= len(self.visited):
                    self.phase = "path" if self.path else "done"
            else:
                take = min(steps, len(self.path) - self.path_shown)
                self.path_shown += take
                steps -= take
                if self.path_shown >= len(self.path):
                    self.phase = "done"


    @property
    def shown_visited(self):
        return self.visited[:self.visited_shown]

    @property
    def shown_path(self):
        return self.path[:self.path_shown]


import os
import random
import sys

import pygame

import config
from ..maze.maze import Maze
from ..utils import metrics
from ..utils.constants import (
    WIDTH, HEIGHT, FPS, BACKGROUND, ROWS, COLS, ALGORITHM_NAMES,
    WEIGHTED_ALGORITHMS,
)
from . import controls
from .controls import AnimationController, validate_results
from .grid import GridRenderer
from .renderer import Renderer


class App:
    def __init__(self, screen=None):
        if screen is None:
            pygame.init()
            screen = pygame.display.set_mode((WIDTH, HEIGHT))
            pygame.display.set_caption("AI Maze Solver")
        elif not pygame.font.get_init():
            pygame.font.init()

        self.screen = screen
        self.renderer = Renderer(screen)
        self.grid_view = GridRenderer(screen)

        self.maze = Maze(ROWS, COLS)
        self._starter_walls()
        self.animation = AnimationController()

        self.screen_name = "menu"
        self.running = True
        self.elapsed = 0

        self.selected = None
        self.status = "Ready - select an algorithm"
        self.solvable = self.maze.is_solvable()
        self.last_run = None          # metrics dict of the last algorithm run
        self.compare_results = []
        self.compare_message = ""

    def _starter_walls(self):
        for r, c in [(1, 2), (2, 2), (3, 2), (4, 2), (5, 5), (5, 6), (5, 7),
                        (8, 3), (8, 4), (8, 5), (10, 9), (11, 9), (12, 9)]:
            self.maze.grid[r][c] = 1

    # -- helpers 
    @property
    def terrain_on(self):
        return self.maze.weights is not None

    def reset_run(self):
        self.animation.clear()
        self.selected = None
        self.last_run = None

    def refresh_solvable(self):
        self.solvable = self.maze.is_solvable()
        return self.solvable

    # -- actions 
    def start_algorithm(self, name):
        if not self.refresh_solvable():
            self.status = "No solution! Check the maze."
            return False
        try:
            info = metrics.run_algorithm(
                name, self.maze.grid, self.maze.start, self.maze.goal,
                self.maze.weights, repeats=3)
            clean = validate_results(info["result"], self.maze.rows, self.maze.cols)
        except (ValueError, TypeError, KeyError) as error:
            self.reset_run()
            self.status = "Algorithm error: " + str(error)
            return False

        self.animation.load(clean["visited"], clean["path"])
        self.selected = name
        self.last_run = info
        self.status = name + " is running..."
        return True

    def toggle_terrain(self):
        self.reset_run()
        if self.terrain_on:
            self.maze.remove_terrain()
            self.status = "Terrain off - every step costs 1"
        else:
            self.maze.add_terrain(
                density=config.TERRAIN_DENSITY,
                seed=random.randrange(10**6)
            )
            self.status = "Terrain on - Dijkstra and A* use the costs"

    def generate(self):
        self.reset_run()
        self.maze.generate("maze", seed=random.randrange(10**6),
                            loop_ratio=config.LOOP_RATIO)
        self.refresh_solvable()
        self.status = "New maze generated"

    def reset_maze(self):
        self.reset_run()
        self.maze.clear()
        self.refresh_solvable()
        self.status = "Maze reset successfully"

    def open_compare(self):
        if not self.refresh_solvable():
            self.status = "No solution! Check the maze."
            return
        self.compare_results = metrics.compare_all(
            self.maze.grid, self.maze.start, self.maze.goal,
            self.maze.weights, repeats=3)
        self.compare_message = ""
        self.screen_name = "compare"

    def save_charts(self):
        from ..utils import charts
        folder = config.RESULTS_DIR
        subtitle = "weighted terrain" if self.terrain_on else "no terrain"
        try:
            png = charts.save_comparison_chart(
                self.compare_results, os.path.join(folder, "gui_comparison.png"),
                subtitle)
            metrics.to_csv(self.compare_results,
                            os.path.join(folder, "gui_comparison.csv"),
                            metrics.RESULT_FIELDS)
            self.compare_message = "Saved: " + png
        except ImportError:
            self.compare_message = "Install matplotlib to save charts"
        return self.compare_message

    # -- input 
    def handle_click(self, pos):
        screen = self.screen_name
        if screen == "menu":
            if controls.START_BUTTON.collidepoint(pos):
                self.screen_name = "game"
            elif controls.INSTRUCTIONS_BUTTON.collidepoint(pos):
                self.screen_name = "instructions"
            elif controls.EXIT_BUTTON.collidepoint(pos):
                self.running = False
        elif screen == "instructions":
            if controls.BACK_BUTTON.collidepoint(pos):
                self.screen_name = "menu"
        elif screen == "compare":
            if controls.SAVE_CHARTS_BUTTON.collidepoint(pos):
                self.save_charts()
            elif controls.COMPARE_BACK_BUTTON.collidepoint(pos):
                self.screen_name = "game"
        elif screen == "game":
            self._game_click(pos)

    def _game_click(self, pos):
        if controls.HOME_BUTTON.collidepoint(pos):
            self.reset_run()
            self.screen_name = "menu"
            return
        if controls.PAUSE_BUTTON.collidepoint(pos):
            if self.animation.running:
                paused = self.animation.toggle_pause()
                self.status = "Animation paused" if paused else "Animation resumed"
            return
        for name, rect in controls.ALGORITHM_BUTTONS:
            if rect.collidepoint(pos):
                self.start_algorithm(name)
                return
        if controls.CLEAR_BUTTON.collidepoint(pos):
            self.reset_run()
            self.status = "Visualization cleared"
        elif controls.GENERATE_BUTTON.collidepoint(pos):
            self.generate()
        elif controls.RESET_BUTTON.collidepoint(pos):
            self.reset_maze()
        elif controls.TERRAIN_BUTTON.collidepoint(pos):
            self.toggle_terrain()
        elif controls.COMPARE_BUTTON.collidepoint(pos):
            self.open_compare()
        elif controls.SPEED_MINUS.collidepoint(pos):
            self.animation.change_speed(-1)
        elif controls.SPEED_PLUS.collidepoint(pos):
            self.animation.change_speed(+1)
        else:
            cell = GridRenderer.cell_at(pos, self.maze.rows, self.maze.cols)
            if cell is not None and self.maze.toggle_wall(*cell):
                self.reset_run()
                self.status = ("Maze is solvable" if self.refresh_solvable()
                                else "No path to the goal!")

    # -- frame 
    def update(self, dt_ms):
        self.elapsed += dt_ms
        if self.screen_name != "game":
            return
        was_running = self.animation.running
        self.animation.update(dt_ms)
        if was_running and self.animation.finished and self.selected:
            self.status = self.selected + " finished"
        elif self.animation.phase == "path" and self.selected:
            self.status = "Drawing final path..."

    def dashboard_state(self):
        run = self.last_run
        cost = "-"
        if run and run["found"] and run["cost"] is not None:
            cost = "%g" % run["cost"]
        return {
            "selected": self.selected,
            "terrain": self.terrain_on,
            "speed": self.animation.speed,
            "visited": self.animation.visited_shown,
            "path": len(self.animation.path) if run else 0,
            "cost": cost,
            "time": "%.2f" % run["time_ms"] if run else "-",
            "solvable": self.solvable,
            "status": self.status,
        }

    def draw(self, mouse_pos=(0, 0)):
        r = self.renderer
        if self.screen_name == "menu":
            r.menu(mouse_pos, self.elapsed)
        elif self.screen_name == "instructions":
            r.instructions(mouse_pos)
        elif self.screen_name == "compare":
            sub = ("%dx%d maze, %s" % (self.maze.rows, self.maze.cols,
                    "weighted terrain" if self.terrain_on else "no terrain"))
            r.comparison(mouse_pos, self.compare_results, sub, self.compare_message)
        else:
            self.screen.fill(BACKGROUND)
            r.game_header(mouse_pos, self.animation.paused)
            r.maze_frame()
            self.grid_view.draw(self.maze, self.animation)
            r.dashboard(mouse_pos, self.dashboard_state())
            r.legend(self.terrain_on)

    # -- main loop 
    def run(self):
        clock = pygame.time.Clock()
        while self.running:
            dt = clock.tick(FPS)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self.handle_click(event.pos)
            self.update(dt)
            self.draw(pygame.mouse.get_pos())
            pygame.display.flip()
        pygame.quit()


def run():
    App().run()
    sys.exit()

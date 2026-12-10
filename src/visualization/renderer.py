
import math

import pygame

from ..utils.constants import (
    WIDTH, BACKGROUND, PANEL_COLOR, CARD_COLOR, CARD_INNER, WHITE, MUTED,
    BLUE, GREEN, ORANGE, RED, BUTTON_COLOR, BUTTON_HOVER, BUTTON_SELECTED,
    BORDER_COLOR, TERRAIN_COLOR, ALGORITHM_NAMES,
)
from . import controls


class Renderer:
    def __init__(self, screen):
        self.screen = screen
        f = pygame.font.SysFont
        self.title_font = f("arial", 38, bold=True)
        self.font = f("arial", 18, bold=True)
        self.small_font = f("arial", 14)
        self.menu_font = f("arial", 54, bold=True)
        self.menu_sub_font = f("arial", 20)
        self.stat_font = f("arial", 23, bold=True)
        self.hero_small_font = f("arial", 15, bold=True)
        self.hero_title_font = f("arial", 48, bold=True)
        self.hero_desc_font = f("arial", 17)
        self.menu_button_font = f("arial", 19, bold=True)
        self.instruction_font = f("arial", 18)

    # -- primitives 
    def text(self, text, x, y, color=WHITE, font=None):
        surface = (font or self.font).render(str(text), True, color)
        self.screen.blit(surface, (x, y))

    def centered(self, text, y, color, font, x=WIDTH // 2):
        surface = font.render(text, True, color)
        self.screen.blit(surface, surface.get_rect(center=(x, y)))

    def button(self, label, rect, mouse_pos, font=None, selected=False):
        if selected:
            color, border = BUTTON_SELECTED, BLUE
        elif rect.collidepoint(mouse_pos):
            color, border = BUTTON_HOVER, BLUE
        else:
            color, border = BUTTON_COLOR, BORDER_COLOR
        pygame.draw.rect(self.screen, color, rect, border_radius=9)
        pygame.draw.rect(self.screen, border, rect, 1, border_radius=9)
        surface = (font or self.font).render(label, True, WHITE)
        self.screen.blit(surface, surface.get_rect(center=rect.center))

    def stat_card(self, title, value, rect, accent):
        pygame.draw.rect(self.screen, CARD_INNER, rect, border_radius=12)
        pygame.draw.rect(self.screen, BORDER_COLOR, rect, 1, border_radius=12)
        pygame.draw.rect(self.screen, accent,
                            pygame.Rect(rect.x, rect.y + 9, 4, rect.height - 18),
                            border_radius=3)
        self.text(title, rect.x + 14, rect.y + 8, MUTED, self.small_font)
        self.text(value, rect.x + 14, rect.y + 29, accent, self.stat_font)

    def _decoration(self):
        pygame.draw.circle(self.screen, (19, 39, 65), (100, 100), 170)
        pygame.draw.circle(self.screen, (19, 39, 65), (900, 650), 190)
        for x in range(0, WIDTH, 50):
            pygame.draw.line(self.screen, (22, 34, 55), (x, 0), (x, 750), 1)
        for y in range(0, 750, 50):
            pygame.draw.line(self.screen, (22, 34, 55), (0, y), (WIDTH, y), 1)

    # -- menu
    def _mini_maze(self, cx, cy, t):
        cell = 22
        pattern = [
            [1, 1, 1, 1, 1, 1, 1, 1, 1],
            [1, 0, 0, 0, 1, 0, 0, 0, 1],
            [1, 0, 1, 0, 1, 0, 1, 0, 1],
            [1, 0, 1, 0, 0, 0, 1, 0, 1],
            [1, 0, 1, 1, 1, 0, 1, 0, 1],
            [1, 0, 0, 0, 1, 0, 0, 0, 1],
            [1, 1, 1, 1, 1, 1, 1, 1, 1],
        ]
        x0 = cx - len(pattern[0]) * cell // 2
        y0 = cy - len(pattern) * cell // 2
        for r, row in enumerate(pattern):
            for c, value in enumerate(row):
                color = (42, 64, 91) if value else (22, 35, 56)
                pygame.draw.rect(
                    self.screen, color,
                    pygame.Rect(x0 + c * cell, y0 + r * cell, cell - 3, cell - 3),
                    border_radius=4)
        pulse = int((math.sin(t * 0.004) + 1) * 35)
        pygame.draw.circle(self.screen, BLUE,
                           (x0 + cell + cell // 2, y0 + cell + cell // 2),
                           7 + pulse // 15)
        pygame.draw.circle(self.screen, GREEN,
                           (x0 + 7 * cell + cell // 2, y0 + 5 * cell + cell // 2), 7)

    def menu(self, mouse_pos, elapsed):
        self.screen.fill(BACKGROUND)
        self._decoration()
        card = pygame.Rect(190, 65, 620, 620)
        pygame.draw.rect(self.screen, (20, 32, 52), card, border_radius=25)
        pygame.draw.rect(self.screen, (55, 85, 115), card, 1, border_radius=25)
        tag = pygame.Rect(390, 95, 220, 30)
        pygame.draw.rect(self.screen, (27, 52, 76), tag, border_radius=15)
        label = self.hero_small_font.render("ARTIFICIAL INTELLIGENCE PROJECT", True, BLUE)
        self.screen.blit(label, label.get_rect(center=tag.center))
        self._mini_maze(500, 225, elapsed)
        self.centered("AI MAZE SOLVER", 340, WHITE, self.hero_title_font)
        self.centered("Explore. Search. Compare different paths.", 385, MUTED,
                        self.hero_desc_font)
        self.button("START", controls.START_BUTTON, mouse_pos, self.menu_button_font)
        self.button("INSTRUCTIONS", controls.INSTRUCTIONS_BUTTON, mouse_pos,
                    self.menu_button_font)
        self.button("EXIT", controls.EXIT_BUTTON, mouse_pos, self.menu_button_font)
        self.centered("SEARCH ALGORITHMS VISUALIZATION", 655, (100, 125, 155),
                        self.small_font)

    def instructions(self, mouse_pos):
        self.screen.fill(BACKGROUND)
        self._decoration()
        card = pygame.Rect(130, 65, 740, 620)
        pygame.draw.rect(self.screen, (20, 32, 52), card, border_radius=22)
        pygame.draw.rect(self.screen, BORDER_COLOR, card, 1, border_radius=22)
        self.centered("HOW TO PLAY", 120, WHITE, self.menu_font)
        self.centered("Learn how to use the maze solver", 165, MUTED,
                        self.menu_sub_font)
        lines = [
            ("01", "Press START to open the maze."),
            ("02", "Click cells to add or remove walls."),
            ("03", "Choose an algorithm to watch its search."),
            ("04", "Blue = visited cells, green = final path."),
            ("05", "Generate builds a new random maze, Reset clears it."),
            ("06", "Terrain adds costs - Dijkstra and A* minimize total cost."),
            ("07", "Compare runs all five algorithms and can save charts."),
        ]
        y = 225
        for number, line in lines:
            pygame.draw.rect(self.screen, CARD_COLOR,
                            pygame.Rect(190, y - 8, 620, 47), border_radius=9)
            self.text(number, 210, y + 5, BLUE, self.hero_small_font)
            self.text(line, 260, y + 5, WHITE, self.instruction_font)
            y += 57
        self.button("BACK TO MENU", controls.BACK_BUTTON, mouse_pos,
                    self.menu_button_font)

    # -- game -------------------------------------------------------------
    def game_header(self, mouse_pos, paused):
        self.text("AI MAZE SOLVER", 35, 25, WHITE, self.title_font)
        self.text("SEARCH ALGORITHMS VISUALIZATION", 38, 72, MUTED, self.small_font)
        pygame.draw.rect(self.screen, BLUE, pygame.Rect(35, 105, 95, 3),
                        border_radius=2)
        self.button("HOME", controls.HOME_BUTTON, mouse_pos, self.small_font)
        self.button("RESUME" if paused else "PAUSE", controls.PAUSE_BUTTON,
                    mouse_pos, self.small_font, selected=paused)

    def maze_frame(self):
        frame = pygame.Rect(20, 120, 560, 580)
        pygame.draw.rect(self.screen, PANEL_COLOR, frame, border_radius=18)
        pygame.draw.rect(self.screen, BORDER_COLOR, frame, 1, border_radius=18)
        self.text("MAZE ENVIRONMENT", 38, 122, WHITE, self.small_font)
        pygame.draw.circle(self.screen, BLUE, (555, 131), 4)

    def dashboard(self, mouse_pos, state):
        """`state` is a dict with the values the panel shows (see window.py)."""
        pygame.draw.rect(self.screen, PANEL_COLOR, controls.PANEL_RECT,
                        border_radius=18)
        pygame.draw.rect(self.screen, BORDER_COLOR, controls.PANEL_RECT, 1,
                        border_radius=18)
        self.text("ALGORITHMS", 630, 143, MUTED, self.small_font)
        for name, rect in controls.ALGORITHM_BUTTONS:
            label = name
            if state["terrain"] and name in ("Dijkstra", "A*"):
                label += "  (uses terrain)"
            self.button(label, rect, mouse_pos,
                        selected=(state["selected"] == name))

        self.button("Clear View", controls.CLEAR_BUTTON, mouse_pos, self.small_font)
        self.button("Generate", controls.GENERATE_BUTTON, mouse_pos, self.small_font)
        self.button("Reset", controls.RESET_BUTTON, mouse_pos, self.small_font)
        self.button("Terrain", controls.TERRAIN_BUTTON, mouse_pos, self.small_font,
                    selected=state["terrain"])
        self.button("Compare", controls.COMPARE_BUTTON, mouse_pos, self.small_font)

        self.text("SPEED  x%d" % state["speed"], 630, 468, MUTED, self.small_font)
        self.button("-", controls.SPEED_MINUS, mouse_pos, self.font)
        self.button("+", controls.SPEED_PLUS, mouse_pos, self.font)

        self.stat_card("VISITED NODES", state["visited"], controls.VISITED_CARD, BLUE)
        self.stat_card("PATH NODES", state["path"], controls.PATH_CARD, GREEN)
        self.stat_card("PATH COST", state["cost"], controls.COST_CARD, ORANGE)
        self.stat_card("TIME (ms)", state["time"], controls.TIME_CARD, MUTED)

        pygame.draw.line(self.screen, BORDER_COLOR, (630, 648), (935, 648), 1)
        solvable = state["solvable"]
        self.text("MAZE:", 630, 656, MUTED, self.small_font)
        self.text("SOLVABLE" if solvable else "NO SOLUTION", 690, 656,
                GREEN if solvable else RED, self.small_font)
        self.text(state["status"], 630, 684, WHITE, self.small_font)

    def legend(self, terrain):
        items = [(ORANGE, "Start", 40), (RED, "Goal", 135),
                (BLUE, "Visited", 220), (GREEN, "Path", 325)]
        if terrain:
            items.append((TERRAIN_COLOR, "Terrain (number = cost)", 415))
        for color, label, x in items:
            pygame.draw.circle(self.screen, color, (x, 714), 6)
            self.text(label, x + 12, 704, WHITE, self.small_font)

    # -- comparison table
    def comparison(self, mouse_pos, results, subtitle, message):
        self.screen.fill(BACKGROUND)
        self._decoration()
        card = pygame.Rect(100, 50, 800, 640)
        pygame.draw.rect(self.screen, (20, 32, 52), card, border_radius=22)
        pygame.draw.rect(self.screen, BORDER_COLOR, card, 1, border_radius=22)
        self.centered("ALGORITHM COMPARISON", 105, WHITE, self.title_font)
        self.centered(subtitle, 148, MUTED, self.small_font)

        columns = [("ALGORITHM", 140), ("VISITED", 330), ("PATH", 450),
                    ("COST", 570), ("TIME (ms)", 700)]
        for label, x in columns:
            self.text(label, x, 190, MUTED, self.small_font)
        pygame.draw.line(self.screen, BORDER_COLOR, (130, 215), (870, 215), 1)

        def best(key):
            values = [r[key] for r in results if r["found"] and r[key] is not None]
            return min(values) if values else None

        winners = {k: best(k) for k in ("visited", "path_nodes", "cost", "time_ms")}
        y = 235
        for result in results:
            pygame.draw.rect(self.screen, CARD_COLOR,
                            pygame.Rect(125, y - 6, 750, 50), border_radius=9)
            self.text(result["algorithm"], 140, y + 6, WHITE, self.font)
            cells = [
                ("visited", 330, "%d"), ("path_nodes", 450, "%d"),
                ("cost", 570, "%g"), ("time_ms", 700, "%.3f"),
            ]
            for key, x, fmt in cells:
                value = result[key]
                if not result["found"] or value is None:
                    shown, color = "-", MUTED
                else:
                    shown = fmt % value
                    color = GREEN if value == winners[key] else WHITE
                self.text(shown, x, y + 6, color, self.font)
            y += 58
        self.text("Green = best value in the column.", 140, y + 6, MUTED,
                self.small_font)
        if message:
            self.text(message, 140, y + 34, ORANGE, self.small_font)

        self.button("SAVE CHARTS", controls.SAVE_CHARTS_BUTTON, mouse_pos,
                    self.small_font)
        self.button("BACK", controls.COMPARE_BACK_BUTTON, mouse_pos, self.small_font)


import pygame

from ..utils.constants import (
    CELL_SIZE, GRID_X, GRID_Y, GRID_BACKGROUND, CELL_COLOR, CELL_BORDER,
    WALL_COLOR, WALL_BORDER, TERRAIN_COLOR, VISITED_COLOR, PATH_COLOR,
    START_COLOR, GOAL_COLOR, WHITE, MUTED,
)


def _blend(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


class GridRenderer:
    def __init__(self, screen):
        self.screen = screen
        self.marker_font = pygame.font.SysFont("arial", 15, bold=True)
        self.weight_font = pygame.font.SysFont("arial", 12, bold=True)

    # -- geometry 
    def cell_rect(self, row, col, inset=2):
        return pygame.Rect(
            GRID_X + col * CELL_SIZE + inset,
            GRID_Y + row * CELL_SIZE + inset,
            CELL_SIZE - 2 * inset, CELL_SIZE - 2 * inset)

    @staticmethod
    def cell_at(pos, rows, cols):
        x, y = pos
        col = (x - GRID_X) // CELL_SIZE
        row = (y - GRID_Y) // CELL_SIZE
        if (GRID_X <= x < GRID_X + cols * CELL_SIZE
                and GRID_Y <= y < GRID_Y + rows * CELL_SIZE):
            return int(row), int(col)
        return None

    # -- drawing 
    def draw(self, maze, animation):
        self._draw_board(maze)
        self._draw_cells(maze)
        self._draw_overlay(maze, animation)
        self._draw_weights(maze)
        self._draw_marker(maze.start, START_COLOR, "S")
        self._draw_marker(maze.goal, GOAL_COLOR, "G")

    def _draw_board(self, maze):
        board = pygame.Rect(
            GRID_X - 8, GRID_Y - 8,
            maze.cols * CELL_SIZE + 16, maze.rows * CELL_SIZE + 16)
        pygame.draw.rect(self.screen, (13, 10, 22), board.move(0, 6),
                        border_radius=16)
        pygame.draw.rect(self.screen, GRID_BACKGROUND, board, border_radius=16)

    def _draw_cells(self, maze):
        max_cost = max((max(row) for row in maze.weights), default=1) \
            if maze.weights else 1
        for r in range(maze.rows):
            for c in range(maze.cols):
                rect = self.cell_rect(r, c)
                if maze.is_wall(r, c):
                    fill, border = WALL_COLOR, WALL_BORDER
                else:
                    fill, border = CELL_COLOR, CELL_BORDER
                    if maze.weights and maze.weights[r][c] > 1:
                        strength = (maze.weights[r][c] - 1) / max(1, max_cost - 1)
                        fill = _blend(CELL_COLOR, TERRAIN_COLOR,
                                      0.25 + 0.65 * strength)
                pygame.draw.rect(self.screen, fill, rect, border_radius=7)
                pygame.draw.rect(self.screen, border, rect, 1, border_radius=7)

    def _draw_overlay(self, maze, animation):
        for cells, color in ((animation.shown_visited, VISITED_COLOR),
                            (animation.shown_path, PATH_COLOR)):
            for cell in cells:
                if cell in (maze.start, maze.goal):
                    continue
                pygame.draw.rect(self.screen, color, self.cell_rect(*cell),
                                border_radius=7)

    def _draw_weights(self, maze):
        if not maze.weights:
            return
        for r in range(maze.rows):
            for c in range(maze.cols):
                w = maze.weights[r][c]
                if w > 1 and not maze.is_wall(r, c) \
                        and (r, c) not in (maze.start, maze.goal):
                    label = self.weight_font.render(str(w), True, WHITE)
                    self.screen.blit(
                        label, label.get_rect(center=self.cell_rect(r, c).center))

    def _draw_marker(self, position, color, label):
        rect = self.cell_rect(*position)
        pygame.draw.rect(self.screen, color, rect, border_radius=8)
        text = self.marker_font.render(label, True, WHITE)
        self.screen.blit(text, text.get_rect(center=rect.center))

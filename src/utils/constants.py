"""Shared constants for the whole project.

Maze convention (agreed by the team, used by every algorithm):
    maze[row][col] == 0  -> open cell
    maze[row][col] == 1  -> wall
    weights[row][col]    -> cost of ENTERING that cell (open cells only)
Every algorithm returns {"visited": [(r, c), ...], "path": [(r, c), ...]}.
"""

OPEN = 0
WALL = 1

# --- grid -----------------------------------------------------------------
ROWS = 15
COLS = 15            # keep both odd so the generator can build a real maze
CELL_SIZE = 35
GRID_X = 35
GRID_Y = 145

# --- window ---------------------------------------------------------------
WIDTH = 1000
HEIGHT = 750
FPS = 60

# --- animation ------------------------------------------------------------
BASE_INTERVAL_MS = 140          # time per cell at speed x1
SPEEDS = (1, 2, 4, 8, 16, 32)
DEFAULT_SPEED_INDEX = 2         # x4

# --- terrain --------------------------------------------------------------
TERRAIN_LEVELS = (2, 3, 5, 8)

# --- algorithms -----------------------------------------------------------
ALGORITHM_NAMES = ("BFS", "DFS", "Dijkstra", "Greedy", "A*")
WEIGHTED_ALGORITHMS = ("Dijkstra", "A*")   # the only ones that read `weights`

# --- colours (dark blue theme from the GUI) -------------------------------
BACKGROUND = (15, 23, 42)
PANEL_COLOR = (20, 32, 52)
CARD_COLOR = (30, 45, 66)
CARD_INNER = (25, 39, 59)
GRID_BACKGROUND = (20, 30, 50)
CELL_COLOR = (38, 52, 75)
CELL_BORDER = (54, 72, 98)
WALL_COLOR = (12, 20, 36)
WALL_BORDER = (30, 43, 64)
TERRAIN_COLOR = (176, 118, 44)
WHITE = (241, 245, 249)
MUTED = (148, 163, 184)
BLUE = (56, 189, 248)
GREEN = (34, 197, 94)
ORANGE = (249, 115, 22)
RED = (244, 63, 94)
BUTTON_COLOR = (35, 52, 75)
BUTTON_HOVER = (47, 75, 105)
BUTTON_SELECTED = (25, 76, 108)
BORDER_COLOR = (57, 78, 105)
START_COLOR = ORANGE
GOAL_COLOR = RED
VISITED_COLOR = BLUE
PATH_COLOR = GREEN

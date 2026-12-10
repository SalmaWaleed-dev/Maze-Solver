<div align="center">

<p align="center">
  <img src="assets/maze_banner.gif" width="100%"
       alt="Nexus Aura - AI Intelligent Maze Solver">
</p>

# AI Intelligent Maze Solver

### Five search strategies. One maze. Infinite ways to learn.

**An interactive AI search and pathfinding laboratory by Team Nexus Aura**

![Python](https://img.shields.io/badge/Python-3.12%20recommended-3776AB?logo=python&logoColor=white)
![Pygame](https://img.shields.io/badge/GUI-Pygame-22C55E)
![Matplotlib](https://img.shields.io/badge/Analytics-Matplotlib-F59E0B)
![Algorithms](https://img.shields.io/badge/Search%20Algorithms-5-6366F1)
![Testing](https://img.shields.io/badge/Testing-unittest-0EA5E9)

[Overview](#overview) · [Algorithms](#search-algorithms) · [Quick Start](#first-time-setup) · [Controls](#application-controls) · [Testing](#testing) · [Team](#team-nexus-aura)

</div>

---

## Overview

AI Intelligent Maze Solver is an educational Python application that brings classical artificial intelligence search algorithms to life. Rather than simply displaying a solution, it visualizes the exploration process and lets users compare how different strategies navigate the same environment.

Build your own maze, generate a random layout, introduce weighted terrain, and watch five algorithms search for a route from the start to the goal. A built-in comparison dashboard and reproducible benchmark tools reveal the trade-offs between exploration, path length, total cost, and execution time.

## Key Features

- Interactive 15 × 15 maze editor with protected start and goal cells.
- Random maze generation with corridors and loops.
- Five real search algorithms with step-by-step visited-cell and path animations.
- Optional weighted terrain to demonstrate cost-aware search.
- Pause/resume and adjustable animation speeds from ×1 to ×32.
- Solvability checks and clear feedback when no route exists.
- Side-by-side algorithm performance comparison on the same maze.
- CSV data export and PNG charts for analysis and reporting.
- Automated tests and configurable command-line benchmarks.
- Modular architecture separating search, maze logic, metrics, and visualization.

## Search Algorithms

| Algorithm | Search strategy | Data structure | Optimality in this project | Uses terrain costs |
|---|---|---|---|---|
| BFS | Explore by depth level | FIFO queue | Fewest moves | No |
| DFS | Explore deeply before backtracking | LIFO stack | Not guaranteed | No |
| Dijkstra | Lowest accumulated cost, g(n) | Min-heap | Minimum total cost | Yes |
| Greedy Best-First | Lowest estimated distance, h(n) | Min-heap | Not guaranteed | No |
| A* | Lowest g(n) + h(n) | Min-heap | Minimum total cost with the implemented consistent heuristic | Yes |

BFS is optimal by number of moves when all moves have equal cost. Dijkstra and A* minimize the sum of nonnegative entry costs. Greedy and A* use Manhattan distance; A* scales the heuristic by the minimum open-cell cost when terrain weights are supplied. Euclidean distance is also available in the utilities module.

## Maze Model & Architecture

- `0` represents an open cell; `1` represents a wall.
- Coordinates use `(row, column)` tuples.
- Movement is restricted to four cardinal directions; diagonal movement is not allowed.
- The default start and goal are `(0, 0)` and `(14, 14)`.
- Terrain is stored in a separate weight grid. The start cell has no entry cost in path calculations.

```mermaid
flowchart TD
    A[main.py] --> B[Pygame application]
    B --> C[Maze model and generator]
    B --> D[Metrics and algorithm dispatch]
    C --> D
    D --> E[BFS / DFS / Dijkstra / Greedy / A*]
    E --> F[Visited order and final path]
    F --> G[Animation and rendering]
    D --> H[Comparison dashboard and CSV / PNG exports]
```

### Algorithm API

```python
from src.algorithms import bfs, dfs, dijkstra, astar, greedy

maze = [[0, 0, 1], [1, 0, 0], [0, 0, 0]]
start, goal = (0, 0), (2, 2)
result = bfs(maze, start, goal)
print(result["visited"])
print(result["path"])
```

All five algorithms return a dictionary containing `visited` (ordered explored cells, excluding the start) and `path` (the final route including start and goal). An unreachable goal produces an empty path. Dijkstra and A* also accept an optional `weights` grid.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application and search algorithms |
| Pygame | Interactive GUI, input handling and animation |
| Matplotlib | Comparison and benchmark charts |
| unittest | Automated testing |
| Git & GitHub | Version control and collaboration |

## First-Time Setup

The following commands are for **Windows PowerShell**, including the integrated terminal in VS Code. Python 3.12 is the recommended interpreter for this setup; Git is optional if the project is downloaded as a ZIP.

### 1. Open the project

Extract the ZIP if necessary. In VS Code, choose **File → Open Folder** and open the folder containing `main.py`. Then choose **Terminal → New Terminal**.

```powershell
dir
py -0p
py -3.12 --version
```

If Python 3.12 is unavailable, install it from [python.org](https://www.python.org/downloads/) and reopen VS Code. You do not need to remove another Python version.

### 2. Configure dependencies

Ensure `requirements.txt` in the project root contains the following lines:

```text
pygame
matplotlib
```

### 3. Create an isolated environment and install dependencies

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

These commands use the environment's Python directly, so PowerShell activation is not required.

In VS Code press `Ctrl+Shift+P`, choose **Python: Select Interpreter**, and select `.venv\Scripts\python.exe`.

### 4. Verify the installation and run the tests

```powershell
.\.venv\Scripts\python.exe -c "import pygame; import matplotlib; print('Dependencies OK')"
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

### 5. Launch the application

```powershell
.\.venv\Scripts\python.exe main.py
```

The graphical main menu should open. Select **Start** to enter the maze workspace.

## Running Again

After the first setup, open the same project folder and run just this command:

```powershell
.\.venv\Scripts\python.exe main.py
```

There is no need to recreate the environment or reinstall packages every time. If dependencies change, run:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Alternatively, activate the environment and use shorter commands:

```powershell
.\.venv\Scripts\Activate.ps1
python main.py
```

If PowerShell blocks activation, use the direct `.venv\Scripts\python.exe` commands above instead.

## Application Controls

| Control | Action |
|---|---|
| Start | Open the maze workspace |
| Instructions | Display the application guide |
| Click a grid cell | Toggle a wall (except start and goal) |
| BFS / DFS / Dijkstra / Greedy / A* | Run and animate the selected algorithm |
| Pause / Resume | Suspend or continue animation |
| Speed − / + | Adjust animation speed |
| Clear View | Clear search visualization without changing the maze |
| Generate | Create a new maze |
| Reset | Remove walls and terrain |
| Terrain | Enable or disable weighted movement costs |
| Compare | Compare all five algorithms on the current maze |
| Save Charts | Export the comparison as PNG and CSV |
| Home / Back | Return to the previous workspace or menu |
| Exit | Close the application |

### Visualization legend

| Color | Meaning |
|---|---|
| Orange | Start cell |
| Red | Goal cell |
| Dark navy | Wall |
| Light blue | Visited cells |
| Green | Final path |
| Amber | Weighted terrain |

### Try this experiment

1. Generate a maze and run BFS with terrain disabled.
2. Run DFS on the same maze and compare the routes.
3. Enable terrain, then run Dijkstra and A*.
4. Open Compare and examine path cost versus path length.
5. Save the comparison chart and CSV for your report.

## Performance Analysis

| Metric | Definition |
|---|---|
| Visited nodes | Number of explored cells reported by the algorithm, excluding the start |
| Path nodes | Number of cells in the final path, including both endpoints |
| Path moves | Path nodes minus one for a nonempty path |
| Path cost | Sum of entry costs, excluding the start; equals moves without terrain |
| Execution time | Best measured search time over repeated runs, in milliseconds; excludes animation |

All algorithms are evaluated against the same terrain costs, even if their search strategy does not use weights. Fewer visited cells do not necessarily imply a cheaper or shorter solution.

## Testing

Run the complete test suite from the project root:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The suite covers search algorithms, maze generation, weights, performance metrics, chart exports, integration, GUI behavior and animation controls. For a syntax check:

```powershell
.\.venv\Scripts\python.exe -m compileall -q src tests main.py benchmark.py config.py
```

For final manual verification, launch the GUI, try every algorithm and control, test an unsolvable maze, toggle terrain, compare results, and export charts. The team reports successful local testing of the integrated application.

## Benchmarks & Exports

Run the default weighted benchmark:

```powershell
.\.venv\Scripts\python.exe benchmark.py
```

Run an unweighted comparison in a separate output folder:

```powershell
.\.venv\Scripts\python.exe benchmark.py --no-terrain --out results/unweighted
```

Customize sizes, samples and seed (odd sizes are recommended for corridor generation):

```powershell
.\.venv\Scripts\python.exe benchmark.py --sizes 11 21 31 41 --mazes 5 --loops 0.12 --seed 42 --out results/custom
```

The default benchmark writes `comparison.csv`, `comparison.png`, `benchmark.csv`, and `benchmark.png` to `results/`. The GUI writes `gui_comparison.csv` and `gui_comparison.png` to the same default folder. Repeated runs can overwrite outputs with the same names.

## Project Structure

```text
Maze Solver/
├── main.py                     # Application entry point
├── config.py                   # Application configuration
├── benchmark.py                # CLI experiments
├── requirements.txt            # External dependencies
├── README.md                   # Project documentation
├── .gitignore                  # Git exclusions
├── src/
│   ├── algorithms/
│   │   ├── __init__.py
│   │   ├── _common.py          # Validation, neighbors, path reconstruction
│   │   ├── bfs.py
│   │   ├── dfs.py
│   │   ├── dijkstra.py
│   │   ├── astar.py
│   │   └── greedy.py
│   ├── maze/
│   │   ├── __init__.py
│   │   ├── maze.py
│   │   ├── generator.py
│   │   └── weights.py
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── constants.py
│   │   ├── heuristics.py
│   │   ├── metrics.py
│   │   └── charts.py
│   └── visualization/
│       ├── __init__.py
│       ├── window.py
│       ├── controls.py
│       ├── grid.py
│       └── renderer.py
├── tests/                      # Automated tests and helpers
└── results/                    # Generated on export / benchmark
```

## Troubleshooting

| Problem | Solution |
|---|---|
| `No module named pygame` or `matplotlib` | Install requirements using the `.venv` Python command above. |
| VS Code shows unresolved imports | Select the `.venv` interpreter, then reload the window if necessary. |
| `py -3.12` cannot find Python | Install Python 3.12 and reopen the terminal. |
| PowerShell refuses activation | Use the direct environment executable; activation is optional. |
| `main.py` cannot be found | Open the project root and check with `dir`. |
| No solution appears | Remove blocking walls or generate a new maze. |
| Some cells are never visited | Normal behavior: search stops when the goal is reached. |
| Dijkstra/A* choose a longer route | With terrain, lower total cost can require more moves. |

## Team Nexus Aura

| Member | Contribution |
|---|---|
| Salma | BFS, DFS and shared search utilities |
| Mayar | Dijkstra and weighted pathfinding |
| Basmala | A*, Greedy Best-First Search and heuristics |
| Anas | GUI, visualization, animation and integration |
| Yousef | Maze generation, weights, metrics, benchmarks and testing |

---

<div align="center">

### Designed with curiosity. Built through collaboration.

# 𝓝𝓮𝔁𝓾𝓼 𝓐𝓾𝓻𝓪

**TEAM NEXUS AURA**

*Where intelligence finds its way.*

*Salma.Mayar.Basmala.Anas.Yousef*

</div>

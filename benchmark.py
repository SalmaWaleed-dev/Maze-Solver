
import argparse
import os

from config import RESULTS_DIR
from src.maze.generator import generate_maze
from src.maze.weights import generate_weights
from src.utils import metrics, charts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sizes", type=int, nargs="+", default=[11, 21, 31, 41])
    parser.add_argument("--mazes", type=int, default=5, help="mazes per size")
    parser.add_argument("--loops", type=float, default=0.12)
    parser.add_argument("--no-terrain", action="store_true")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--out", default=RESULTS_DIR)
    args = parser.parse_args()

    terrain = not args.no_terrain
    label = "weighted terrain" if terrain else "no terrain"

    # 1) one example maze, all five algorithms
    size = args.sizes[len(args.sizes) // 2]
    maze, start, goal = generate_maze(size, size, seed=args.seed,
                                      loop_ratio=args.loops)
    weights = (generate_weights(maze, 0.35, seed=args.seed,
                                protect=(start, goal)) if terrain else None)
    one = metrics.compare_all(maze, start, goal, weights, repeats=5)
    metrics.to_csv(one, os.path.join(args.out, "comparison.csv"),
                   metrics.RESULT_FIELDS)
    charts.save_comparison_chart(
        one, os.path.join(args.out, "comparison.png"),
        "%dx%d maze, %s" % (size, size, label))

    # 2) averages over many mazes and sizes
    rows = metrics.benchmark(args.sizes, args.mazes, args.loops, terrain,
                             seed=args.seed)
    metrics.to_csv(rows, os.path.join(args.out, "benchmark.csv"))
    charts.save_benchmark_charts(
        rows, os.path.join(args.out, "benchmark.png"),
        "%d mazes per size, %s" % (args.mazes, label))

    print("%-9s %8s %8s %8s %9s" % ("algorithm", "visited", "path", "cost", "ms"))
    for r in one:
        print("%-9s %8d %8d %8s %9.3f" % (
            r["algorithm"], r["visited"], r["path_nodes"], r["cost"], r["time_ms"]))
    print("Saved to", os.path.abspath(args.out))


if __name__ == "__main__":
    main()

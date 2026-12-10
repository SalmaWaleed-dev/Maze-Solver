
import os

from .constants import ALGORITHM_NAMES

# categorical slots 1-5 of the validated palette, fixed per algorithm
COLORS = {
    "BFS": "#257de0",
    "DFS": "#f47230",
    "Dijkstra": "#00b894",
    "Greedy": "#f2a600",
    "A*": "#ee7fac",
}
INK = "#191919"
MUTED = "#666666"
GRID = "#e6e6e6"


def _pyplot():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    return plt


def _style(ax, title, ylabel):
    ax.set_title(title, loc="left", fontsize=11, color=INK, fontweight="bold")
    ax.set_ylabel(ylabel, color=MUTED, fontsize=9)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(colors=MUTED, labelsize=9, length=0)


def _fmt(value):
    if value is None:
        return "-"
    return ("%.2f" % value) if isinstance(value, float) and value < 100 \
        else "%d" % round(value)


def save_comparison_chart(results, filename, subtitle=""):
    """Bar charts for ONE maze: visited cells, path nodes, cost, time.

    `results` is the list returned by metrics.compare_all().
    """
    plt = _pyplot()
    panels = (
        ("visited", "Visited cells", "cells"),
        ("path_nodes", "Path length", "cells"),
        ("cost", "Path cost", "cost"),
        ("time_ms", "Run time", "ms"),
    )
    names = [r["algorithm"] for r in results]
    fig, axes = plt.subplots(1, 4, figsize=(13, 3.8), dpi=150)
    fig.patch.set_facecolor("white")

    for ax, (key, title, unit) in zip(axes, panels):
        values = [r[key] or 0 for r in results]
        bars = ax.bar(names, values, width=0.55,
                      color=[COLORS[n] for n in names],
                      edgecolor="white", linewidth=1.5)
        _style(ax, title, unit)
        top = max(values) if max(values) > 0 else 1
        ax.set_ylim(0, top * 1.18)
        for bar, result in zip(bars, results):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height(),
                    _fmt(result[key]), ha="center", va="bottom",
                    fontsize=8, color=INK)
        ax.tick_params(axis="x", labelrotation=35)

    fig.suptitle("Algorithm comparison" + (" - " + subtitle if subtitle else ""),
                 x=0.01, ha="left", fontsize=13, color=INK, fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    _ensure_dir(filename)
    fig.savefig(filename, facecolor="white")
    plt.close(fig)
    return filename


def save_benchmark_charts(rows, filename, subtitle=""):
    """Line charts over maze size: one line per algorithm, 4 small panels.

    `rows` is the list returned by metrics.benchmark(). Lines are labelled at
    their right end (direct labels) in addition to the colour.
    """
    plt = _pyplot()
    panels = (
        ("visited", "Visited cells", "cells"),
        ("path_nodes", "Path length", "cells"),
        ("cost", "Path cost", "cost"),
        ("time_ms", "Run time", "ms"),
    )
    sizes = sorted({r["size"] for r in rows})
    fig, axes = plt.subplots(2, 2, figsize=(11, 7), dpi=150)
    fig.patch.set_facecolor("white")

    for ax, (key, title, unit) in zip(axes.flat, panels):
        for name in ALGORITHM_NAMES:
            series = {r["size"]: r[key] for r in rows
                      if r["algorithm"] == name and r[key] is not None}
            if not series:
                continue
            xs = sorted(series)
            ys = [series[x] for x in xs]
            ax.plot(xs, ys, color=COLORS[name], linewidth=2, marker="o",
                    markersize=5, markeredgecolor="white", markeredgewidth=1)
        _style(ax, title, unit)
        ax.set_xticks(sizes)
        ax.set_xlabel("maze size (cells per side)", color=MUTED, fontsize=9)
        _label_line_ends(ax, rows, key)
        ax.margins(x=0.18)

    handles = [plt.Line2D([0], [0], color=COLORS[n], linewidth=2, marker="o",
                          markersize=5, label=n) for n in ALGORITHM_NAMES]
    fig.legend(handles=handles, loc="upper right", bbox_to_anchor=(0.985, 0.995),
               ncol=5, frameon=False,
               fontsize=9, labelcolor=INK)
    fig.suptitle("Performance by maze size" + (" - " + subtitle if subtitle else ""),
                 x=0.01, ha="left", fontsize=13, color=INK, fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    _ensure_dir(filename)
    fig.savefig(filename, facecolor="white")
    plt.close(fig)
    return filename


def _label_line_ends(ax, rows, key):
    """Name every line at its right end, nudging labels apart so none overlap."""
    last = max(r["size"] for r in rows)
    ends = sorted(
        ((r[key], r["algorithm"]) for r in rows
         if r["size"] == last and r[key] is not None))
    if not ends:
        return
    lo, hi = ax.get_ylim()
    gap = (hi - lo) * 0.07
    placed = []
    for value, name in ends:
        y = value if not placed else max(value, placed[-1][0] + gap)
        placed.append((y, name))
    for y, name in placed:
        ax.annotate(name, (last, y), xytext=(8, 0), textcoords="offset points",
                    fontsize=8, color=INK, va="center", annotation_clip=False)


def _ensure_dir(filename):
    folder = os.path.dirname(filename)
    if folder:
        os.makedirs(folder, exist_ok=True)

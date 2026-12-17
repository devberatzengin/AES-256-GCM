"""Static report figures (PNG, light surface) with one consistent style.

Categorical hues are assigned in a fixed order (validated default palette, slots 1..8), color
follows the entity (a method / model keeps its color in every figure), one y-axis per chart,
recessive grid, 2px lines, >= 8px markers, legend for >= 2 series.
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
TEXT, TEXT2, GRID, SURFACE = "#191919", "#666666", "#e6e6e6", "#ffffff"
SEQ = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]

# fixed entity -> slot (same color in every figure)
ENTITY = {}


def color(entity: str) -> str:
    if entity not in ENTITY:
        ENTITY[entity] = SERIES[len(ENTITY) % len(SERIES)]
    return ENTITY[entity]


def assign(entities):
    """Pre-assign a fixed order for a family of entities (call once per family)."""
    for e in entities:
        color(e)


def style(ax, title=None, xlabel=None, ylabel=None):
    ax.set_facecolor(SURFACE)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(GRID)
    ax.tick_params(colors=TEXT2, labelsize=9)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    if title:
        ax.set_title(title, color=TEXT, fontsize=11, loc="left")
    if xlabel:
        ax.set_xlabel(xlabel, color=TEXT2, fontsize=9)
    if ylabel:
        ax.set_ylabel(ylabel, color=TEXT2, fontsize=9)


def lines(path, x, series: dict, title, xlabel, ylabel, ylim=(0, 1.02), bands: dict | None = None,
          direct_labels=True):
    """series: name -> list of y (aligned with x). bands: name -> (lo, hi) lists for CI shading."""
    fig, ax = plt.subplots(figsize=(7.2, 4.2), dpi=150)
    for name, ys in series.items():
        c = color(name)
        ax.plot(x, ys, color=c, linewidth=2, marker="o", markersize=5, label=name)
        if bands and name in bands:
            lo, hi = bands[name]
            ax.fill_between(x, lo, hi, color=c, alpha=0.12, linewidth=0)
        if direct_labels and len(series) <= 4:
            ax.annotate(name, (x[-1], ys[-1]), xytext=(6, 0), textcoords="offset points",
                        color=TEXT, fontsize=8, va="center")
    style(ax, title, xlabel, ylabel)
    if ylim:
        ax.set_ylim(*ylim)
    if len(series) >= 2:
        ax.legend(frameon=False, fontsize=8, labelcolor=TEXT, loc="best")
    fig.tight_layout()
    fig.savefig(path, facecolor=SURFACE)
    plt.close(fig)


def grouped_bars(path, groups, series: dict, title, ylabel, ylim=(0, 1.05), errors: dict | None = None,
                 value_labels=False):
    fig, ax = plt.subplots(figsize=(max(6.0, 0.9 * len(groups) * max(1, len(series)) / 2 + 3), 4.2), dpi=150)
    k = len(series)
    w = 0.8 / max(1, k)
    xs = np.arange(len(groups))
    for i, (name, ys) in enumerate(series.items()):
        pos = xs - 0.4 + w * (i + 0.5)
        err = None
        if errors and name in errors:
            lo, hi = errors[name]
            err = [np.maximum(0, np.array(ys) - np.array(lo)), np.maximum(0, np.array(hi) - np.array(ys))]
        ax.bar(pos, ys, width=w - 0.02, color=color(name), label=name, edgecolor=SURFACE, linewidth=1,
               yerr=err, error_kw={"ecolor": TEXT2, "elinewidth": 0.8, "capsize": 2})
        if value_labels:
            for p, v in zip(pos, ys):
                ax.text(p, v + 0.01, f"{v:.2f}", ha="center", va="bottom", fontsize=7, color=TEXT)
    ax.set_xticks(xs, groups, rotation=20 if max(len(g) for g in groups) > 10 else 0, ha="right" if max(len(g) for g in groups) > 10 else "center")
    style(ax, title, None, ylabel)
    if ylim:
        ax.set_ylim(*ylim)
    if k >= 2:
        ax.legend(frameon=False, fontsize=8, labelcolor=TEXT, ncol=min(k, 4), loc="upper left", bbox_to_anchor=(0, -0.18))
    fig.tight_layout()
    fig.savefig(path, facecolor=SURFACE)
    plt.close(fig)


def hbars(path, labels, values, title, xlabel, entity="value"):
    order = np.argsort(values)
    fig, ax = plt.subplots(figsize=(7.0, 0.32 * len(labels) + 1.4), dpi=150)
    ax.barh(np.array(labels)[order], np.array(values)[order], color=color(entity), height=0.6, edgecolor=SURFACE)
    for i, v in enumerate(np.array(values)[order]):
        ax.text(v, i, f" {v:.3f}", va="center", fontsize=7, color=TEXT)
    style(ax, title, xlabel, None)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.grid(axis="y", visible=False)
    fig.tight_layout()
    fig.savefig(path, facecolor=SURFACE)
    plt.close(fig)


def heatmap(path, matrix, rows, cols, title, fmt="{:.2f}"):
    m = np.asarray(matrix, dtype=float)
    fig, ax = plt.subplots(figsize=(0.62 * len(cols) + 2.4, 0.5 * len(rows) + 1.6), dpi=150)
    from matplotlib.colors import LinearSegmentedColormap
    cmap = LinearSegmentedColormap.from_list("seq", ["#ffffff"] + SEQ)
    ax.imshow(m, cmap=cmap, vmin=0, vmax=max(1e-9, m.max()), aspect="auto")
    for i in range(m.shape[0]):
        for j in range(m.shape[1]):
            v = m[i, j]
            ax.text(j, i, fmt.format(v), ha="center", va="center", fontsize=7,
                    color="#ffffff" if v > 0.55 * m.max() else TEXT)
    ax.set_xticks(range(len(cols)), cols, rotation=35, ha="right", fontsize=8, color=TEXT2)
    ax.set_yticks(range(len(rows)), rows, fontsize=8, color=TEXT2)
    ax.set_title(title, color=TEXT, fontsize=11, loc="left")
    for s in ax.spines.values():
        s.set_visible(False)
    fig.tight_layout()
    fig.savefig(path, facecolor=SURFACE)
    plt.close(fig)


def curve(path, xs_list: dict, ys_list: dict, title, xlabel, ylabel, diag=False, marks: dict | None = None):
    """Generic x/y curves (ROC, PR). marks: name -> (x, y, label) highlighted point."""
    fig, ax = plt.subplots(figsize=(5.4, 4.6), dpi=150)
    if diag:
        ax.plot([0, 1], [0, 1], color=GRID, linewidth=1)
    for name in xs_list:
        ax.plot(xs_list[name], ys_list[name], color=color(name), linewidth=2, label=name)
    for name, (x, y, lab) in (marks or {}).items():
        ax.plot([x], [y], marker="o", markersize=8, color=color(name), markeredgecolor=SURFACE, markeredgewidth=2)
        ax.annotate(lab, (x, y), xytext=(8, -12), textcoords="offset points", fontsize=8, color=TEXT)
    style(ax, title, xlabel, ylabel)
    ax.set_xlim(0, 1.02)
    ax.set_ylim(0, 1.02)
    if len(xs_list) >= 2:
        ax.legend(frameon=False, fontsize=8, labelcolor=TEXT, loc="lower right")
    fig.tight_layout()
    fig.savefig(path, facecolor=SURFACE)
    plt.close(fig)

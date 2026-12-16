"""Shared chart style for Victor Adrian's analytics portfolio.

One look across every project: white surface, recessive grid, thin marks,
a validated categorical order, and text in neutral inks (never series colour).
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

SURFACE = "#ffffff"
TEXT = "#191919"
TEXT_2 = "#666666"
GRID = "#e6e6e6"
MUTED = "#c9c9c9"  # de-emphasised bars

# Categorical slots, fixed order (validated palette, light mode)
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600",
          "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
ACCENT = SERIES[0]

plt.rcParams.update({
    "figure.facecolor": SURFACE,
    "axes.facecolor": SURFACE,
    "savefig.facecolor": SURFACE,
    "font.family": "DejaVu Sans",
    "font.size": 10.5,
    "text.color": TEXT,
    "axes.labelcolor": TEXT_2,
    "axes.edgecolor": GRID,
    "axes.titlesize": 13,
    "axes.titleweight": "bold",
    "axes.titlelocation": "left",
    "axes.titlepad": 22,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.spines.left": False,
    "axes.grid": True,
    "grid.color": GRID,
    "grid.linewidth": 0.8,
    "xtick.color": TEXT_2,
    "ytick.color": TEXT_2,
    "xtick.major.size": 0,
    "ytick.major.size": 0,
    "lines.linewidth": 2,
    "legend.frameon": False,
})


def money(x, _=None, prefix="$"):
    if abs(x) >= 1e6:
        return f"{prefix}{x/1e6:.1f}M"
    if abs(x) >= 1e3:
        return f"{prefix}{x/1e3:.1f}K".replace(".0K", "K")
    return f"{prefix}{x:,.0f}"


def thousands(x, _=None):
    if abs(x) >= 1e3:
        return f"{x/1e3:.1f}K".replace(".0K", "K")
    return f"{x:,.0f}"


def subtitle(ax, text):
    ax.text(0, 1.02, text, transform=ax.transAxes, color=TEXT_2,
            fontsize=10, va="bottom")


def hbar(ax, labels, values, highlight=None, fmt=lambda v: f"{v:,.0f}",
         title="", sub="", xfmt=None):
    """Sorted horizontal bar chart; highlight = set of labels to colour."""
    pairs = sorted(zip(labels, values), key=lambda p: p[1])
    labels, values = [p[0] for p in pairs], [p[1] for p in pairs]
    colors = [ACCENT if (highlight is None or l in highlight) else MUTED
              for l in labels]
    bars = ax.barh(labels, values, color=colors, height=0.62)
    ax.grid(axis="y", visible=False)
    ax.set_axisbelow(True)
    vmax = max(values)
    for b, v in zip(bars, values):
        ax.text(b.get_width() + vmax * 0.01, b.get_y() + b.get_height() / 2,
                fmt(v), va="center", fontsize=9.5, color=TEXT)
    ax.set_xlim(0, vmax * 1.2)
    if xfmt:
        ax.xaxis.set_major_formatter(FuncFormatter(xfmt))
    ax.set_title(title)
    if sub:
        subtitle(ax, sub)
    return ax


def vbar(ax, labels, values, highlight=None, fmt=lambda v: f"{v:,.0f}",
         title="", sub="", yfmt=None, label_all=True):
    colors = [ACCENT if (highlight is None or l in highlight) else MUTED
              for l in labels]
    bars = ax.bar(labels, values, color=colors, width=0.66)
    ax.grid(axis="x", visible=False)
    ax.set_axisbelow(True)
    vmax = max(values)
    for b, v, l in zip(bars, values, labels):
        if label_all or (highlight and l in highlight):
            ax.text(b.get_x() + b.get_width() / 2, b.get_height() + vmax * 0.01,
                    fmt(v), ha="center", va="bottom", fontsize=9, color=TEXT)
    ax.set_ylim(0, vmax * 1.15)
    if yfmt:
        ax.yaxis.set_major_formatter(FuncFormatter(yfmt))
    ax.set_title(title)
    if sub:
        subtitle(ax, sub)
    return ax


def save(fig, path):
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    plt.close(fig)

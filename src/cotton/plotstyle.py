"""One plotting style for every figure in the paper.

Everything is set to match the IEEEtran body text: Times serif, 8.5 pt labels,
thin rules, no in-figure titles overlapping the artwork.
"""

from __future__ import annotations

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SERIF = ["Times New Roman", "STIXGeneral", "DejaVu Serif"]

# figure widths (inches), taken from the IEEEtran conference layout:
#   \textwidth = 516 pt, \columnwidth = 252 pt
# Generating at exactly these widths keeps the font size unchanged when the
# figure is placed at width=\textwidth or width=\columnwidth.
W_FULL = 516.0 / 72.27      # 7.14 in
W_COL = 252.0 / 72.27       # 3.49 in


def use_paper_style():
    plt.rcParams.update({
        "font.family": "serif",
        "font.serif": SERIF,
        "mathtext.fontset": "stix",
        "font.size": 8.5,
        "axes.titlesize": 8.5,
        "axes.labelsize": 8.5,
        "legend.fontsize": 7.5,
        "xtick.labelsize": 8.0,
        "ytick.labelsize": 8.0,
        "axes.linewidth": 0.7,
        "xtick.major.width": 0.6,
        "ytick.major.width": 0.6,
        "lines.linewidth": 1.0,
        "lines.markersize": 3.0,
        "grid.linewidth": 0.5,
        "figure.dpi": 120,
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.02,
    })


def panel_title(ax, text, pad=3.0, fontsize=None):
    """Title above the axes, never on top of the image."""
    kwargs = {} if fontsize is None else {"fontsize": fontsize}
    ax.set_title(text, pad=pad, **kwargs)


def save(fig, path):
    fig.savefig(path)
    plt.close(fig)


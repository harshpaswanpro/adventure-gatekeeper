"""Charts for the README."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from .gate import ASK, CLOSED, OPEN  # noqa: E402

INK, SOFT = "#12303f", "#55707d"
COLOUR = {OPEN: "#0b8f7a", ASK: "#f2b134", CLOSED: "#d9563f"}
SAY = {OPEN: "Let in", ASK: "Ask the operator", CLOSED: "Turned away"}


def _axes(title: str, note: str, tall: float, left: float):
    fig, ax = plt.subplots(figsize=(9, tall), dpi=150)
    fig.subplots_adjust(top=1 - 1.0 / tall, bottom=0.55 / tall, left=left, right=0.96)
    fig.text(0.02, 1 - 0.33 / tall, title, fontsize=14, fontweight="bold", color=INK)
    fig.text(0.02, 1 - 0.62 / tall, note, fontsize=10, color=SOFT)
    ax.spines[["top", "right", "left", "bottom"]].set_visible(False)
    ax.tick_params(colors=SOFT, length=0)
    ax.set_axisbelow(True)
    return fig, ax


def _save(fig, out: Path) -> None:
    fig.savefig(out, facecolor="white", metadata={"Software": None})
    plt.close(fig)


def draw(found: dict, out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    n, groups = len(found["tours"]), list(found["groups"].values())
    fig, ax = _axes(
        "Who can join, across 3,637 tours".replace("3,637", f"{n:,}"),
        "Share of tours that let the group in, leave the answer out, or turn the group away",
        1.6 + 0.5 * len(groups),
        0.25,
    )
    for i, g in enumerate(groups):
        x = 0
        for s in (OPEN, ASK, CLOSED):
            w = g[s] / n * 100
            ax.barh(i, w, left=x, color=COLOUR[s], height=0.62, edgecolor="white", linewidth=1.5, label=SAY[s] if i == 0 else None)
            if w >= 4:
                ax.text(x + w / 2, i, f"{w:.0f}%", ha="center", va="center", fontsize=9.5, fontweight="bold", color=INK if s == ASK else "white")
            x += w
    ax.set_yticks(range(len(groups)), [g["name"] for g in groups], color=INK, fontsize=10)
    ax.set_xticks([])
    ax.set_xlim(0, 100)
    ax.set_ylim(len(groups) - 0.5, -0.5)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 0.01), ncols=3, frameon=False, fontsize=10, labelcolor=INK)
    _save(fig, out / "who_can_join.png")

    rows = sorted((a for a in found["activities"] if a["weight_matters"]), key=lambda a: -a["with_kg"] / a["tours"])
    fig, ax = _axes(
        "Even where weight matters, most listings leave the limit out",
        "Share of tours that state a weight limit, for activities where at least one in ten do",
        1.6 + 0.34 * len(rows),
        0.2,
    )
    share = [a["with_kg"] / a["tours"] * 100 for a in rows]
    ax.barh(range(len(rows)), [100] * len(rows), color="#e9eff1", height=0.62)
    ax.barh(range(len(rows)), share, color=COLOUR[OPEN], height=0.62)
    for i, a in enumerate(rows):
        ax.text(share[i] + 1, i, f"{a['with_kg']} of {a['tours']}", va="center", fontsize=9, color=INK)
    ax.set_yticks(range(len(rows)), [a["activity"].replace("-", " ").capitalize() if a["activity"] != "atv" else "Quad bike" for a in rows], color=INK, fontsize=10)
    ax.set_xticks([])
    ax.set_xlim(0, 100)
    ax.set_ylim(len(rows) - 0.4, -0.6)
    _save(fig, out / "weight_limits.png")

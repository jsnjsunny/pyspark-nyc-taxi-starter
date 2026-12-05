"""Charts for the lessons.

The notebooks decide which numbers to plot. This module only draws them,
with a short Chinese title under the English one.
"""

from __future__ import annotations

from collections.abc import Sequence

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

_READY = False
_CHOSEN_FONT: str | None = None

COLORS = (
    "#4C78A8",
    "#F58518",
    "#54A24B",
    "#E45756",
    "#72B7B2",
    "#B279A2",
    "#FF9DA6",
    "#9D755D",
)

_FONT_CANDIDATES = (
    "WenQuanYi Micro Hei",
    "WenQuanYi Zen Hei",
    "Noto Sans CJK SC",
    "Noto Sans CJK JP",
    "Source Han Sans SC",
    "Droid Sans Fallback",
)


def setup_style() -> str | None:
    """Pick a font that can draw Chinese, if one is installed."""
    global _READY, _CHOSEN_FONT
    if _READY:
        return _CHOSEN_FONT
    from matplotlib import font_manager

    available = {font.name for font in font_manager.fontManager.ttflist}
    chosen = next((name for name in _FONT_CANDIDATES if name in available), None)
    if chosen:
        plt.rcParams["font.sans-serif"] = [chosen, "DejaVu Sans"]
    else:
        plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
    plt.rcParams["font.family"] = "sans-serif"
    plt.rcParams["axes.unicode_minus"] = False
    plt.rcParams["figure.dpi"] = 120
    plt.rcParams["figure.facecolor"] = "white"
    plt.rcParams["savefig.facecolor"] = "white"
    plt.rcParams["axes.spines.top"] = False
    plt.rcParams["axes.spines.right"] = False
    _READY = True
    _CHOSEN_FONT = chosen
    return chosen


def font_ready() -> bool:
    return setup_style() is not None


def show(fig: plt.Figure) -> None:
    """Show a figure once in a notebook, then close it.

    The PNG is embedded directly. A plain display(fig) only stored a text
    representation when the inline backend was not the one that started first.
    """
    import io

    setup_style()
    plt.ioff()
    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", bbox_inches="tight")
    plt.close(fig)
    png = buffer.getvalue()
    try:
        from IPython.display import Image, display

        display(Image(data=png))
    except Exception:
        print(f"figure, {len(png)} bytes")


def _title(ax_or_fig, title: str, title_zh: str) -> None:
    ax_or_fig.set_title(f"{title}\n{title_zh}", loc="left", fontsize=13, pad=10)


def _footnote(fig: plt.Figure, text: str | None) -> None:
    """Put a note under the axis labels. fig.text overlaps those labels."""
    if not text:
        return
    fig.supxlabel(text, fontsize=8, color="#444444")


def _clip_values(
    values: Sequence[float], clip: tuple[float, float] | None
) -> list[float]:
    cleaned = [float(value) for value in values if value is not None]
    if clip is None:
        return cleaned
    low, high = clip
    return [value for value in cleaned if low <= value <= high]


def _clip_footnote(clip: tuple[float, float] | None) -> str | None:
    if clip is None:
        return None
    low, high = clip
    return (
        f"The picture only shows {low:g} to {high:g}. "
        "Extreme values are left out of the drawing. They are not deleted from the data.\n"
        f"图上只画 {low:g} 到 {high:g}。极端值没有画进去，但没有从数据里删掉。"
    )


def bar(
    labels: Sequence[object],
    values: Sequence[float],
    *,
    title: str,
    title_zh: str,
    xlabel: str,
    ylabel: str,
    color: str = COLORS[0],
    horizontal: bool = False,
    fmt: str = ",.0f",
    footnote: str | None = None,
) -> plt.Figure:
    setup_style()
    plt.ioff()
    labels = [str(label) for label in labels]
    values = [float(value) for value in values]
    height = max(3.4, 0.48 * len(labels) + 1.5) if horizontal else 4.4
    width = 10 if horizontal else max(8, 0.7 * max(len(labels), 1) + 3)
    fig, ax = plt.subplots(figsize=(width, height), layout="constrained")
    positions = list(range(len(labels)))
    if not labels:
        ax.text(0.5, 0.5, "No rows / 没有数据", ha="center", va="center")
        ax.axis("off")
    elif horizontal:
        ax.barh(positions, values, color=color)
        ax.set_yticks(positions, labels)
        ax.invert_yaxis()
        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        if len(values) <= 16:
            for pos, value in zip(positions, values):
                ax.text(value, pos, f"  {value:{fmt}}", va="center", fontsize=8)
    else:
        ax.bar(positions, values, color=color)
        ax.set_xticks(positions, labels)
        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        if len(values) <= 12:
            for pos, value in zip(positions, values):
                ax.text(pos, value, f"{value:{fmt}}", ha="center", va="bottom", fontsize=8)
    ax.grid(True, axis="x" if horizontal else "y", alpha=0.25)
    _title(ax, title, title_zh)
    _footnote(fig, footnote)
    return fig


def grouped_bar(
    labels: Sequence[object],
    series: Sequence[tuple[str, Sequence[float]]],
    *,
    title: str,
    title_zh: str,
    xlabel: str,
    ylabel: str,
    footnote: str | None = None,
) -> plt.Figure:
    setup_style()
    plt.ioff()
    labels = [str(label) for label in labels]
    fig, ax = plt.subplots(figsize=(10.5, 4.6), layout="constrained")
    if not labels or not series:
        ax.text(0.5, 0.5, "No rows / 没有数据", ha="center", va="center")
        ax.axis("off")
    else:
        width = 0.8 / len(series)
        for index, (name, values) in enumerate(series):
            positions = [i + index * width for i in range(len(labels))]
            ax.bar(positions, list(values), width=width, label=name, color=COLORS[index % len(COLORS)])
        centers = [i + width * (len(series) - 1) / 2 for i in range(len(labels))]
        ax.set_xticks(centers, labels)
        ax.legend()
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.grid(True, axis="y", alpha=0.25)
    _title(ax, title, title_zh)
    _footnote(fig, footnote)
    return fig


def line(
    x: Sequence[object],
    series: Sequence[tuple[str, Sequence[float]]],
    *,
    title: str,
    title_zh: str,
    xlabel: str,
    ylabel: str,
    footnote: str | None = None,
) -> plt.Figure:
    setup_style()
    plt.ioff()
    fig, ax = plt.subplots(figsize=(10.5, 4.6), layout="constrained")
    def _as_float(value: object) -> float:
        if value is None:
            return float("nan")
        return float(value)

    for index, (name, values) in enumerate(series):
        ax.plot(
            list(x),
            [_as_float(value) for value in values],
            marker="o",
            linewidth=2,
            markersize=4,
            label=name,
            color=COLORS[index % len(COLORS)],
        )
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.grid(True, axis="y", alpha=0.3)
    if series:
        ax.legend()
    _title(ax, title, title_zh)
    _footnote(fig, footnote)
    return fig


def hist(
    values: Sequence[float],
    *,
    title: str,
    title_zh: str,
    xlabel: str,
    ylabel: str = "Trips / 行程数",
    bins: int = 30,
    clip: tuple[float, float] | None = None,
    footnote: str | None = None,
) -> plt.Figure:
    setup_style()
    plt.ioff()
    fig, ax = plt.subplots(figsize=(10, 4.4), layout="constrained")
    plotted = _clip_values(values, clip)
    if plotted:
        ax.hist(plotted, bins=bins, color=COLORS[0], edgecolor="white")
    else:
        ax.text(0.5, 0.5, "No rows / 没有数据", ha="center", va="center", transform=ax.transAxes)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.grid(True, axis="y", alpha=0.25)
    _title(ax, title, title_zh)
    _footnote(fig, footnote or _clip_footnote(clip))
    return fig


def paired_hist(
    left: Sequence[float],
    right: Sequence[float],
    *,
    title: str,
    title_zh: str,
    xlabel: str,
    left_name: str,
    right_name: str,
    bins: int = 30,
    clip: tuple[float, float] | None = None,
) -> plt.Figure:
    """Two histograms that share the same bins, so they can be compared."""
    setup_style()
    plt.ioff()
    left_vals = _clip_values(left, clip)
    right_vals = _clip_values(right, clip)
    combined = left_vals + right_vals
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.3), sharey=True, layout="constrained")
    if combined:
        low = min(combined) if clip is None else clip[0]
        high = max(combined) if clip is None else clip[1]
        if high == low:
            high = low + 1
        width = (high - low) / bins
        edges = [low + i * width for i in range(bins + 1)]
    else:
        edges = bins
    for axis, values, name in zip(axes, (left_vals, right_vals), (left_name, right_name)):
        if values:
            axis.hist(values, bins=edges, color=COLORS[0], edgecolor="white")
        axis.set_title(name, fontsize=11)
        axis.set_xlabel(xlabel)
        axis.grid(True, axis="y", alpha=0.25)
    axes[0].set_ylabel("Trips / 行程数")
    fig.suptitle(f"{title}\n{title_zh}", x=0.01, ha="left", fontsize=13)
    _footnote(fig, _clip_footnote(clip))
    return fig


def heatmap(
    matrix: Sequence[Sequence[float]],
    x_labels: Sequence[object],
    y_labels: Sequence[object],
    *,
    title: str,
    title_zh: str,
    xlabel: str,
    ylabel: str,
    colorbar: str = "Trips / 行程数",
) -> plt.Figure:
    setup_style()
    plt.ioff()
    fig, ax = plt.subplots(figsize=(12, 4.8), layout="constrained")
    image = ax.imshow(matrix, aspect="auto", cmap="Blues")
    fig.colorbar(image, ax=ax, label=colorbar)
    ax.set_xticks(range(len(x_labels)), [str(label) for label in x_labels], rotation=90)
    ax.set_yticks(range(len(y_labels)), [str(label) for label in y_labels])
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    _title(ax, title, title_zh)
    return fig


def flow(
    steps: Sequence[tuple[str, str]],
    *,
    title: str,
    title_zh: str,
) -> plt.Figure:
    """Draw boxes with arrows. Each step is (english, chinese)."""
    setup_style()
    plt.ioff()
    count = max(len(steps), 1)
    fig, ax = plt.subplots(figsize=(2.55 * count + 0.6, 2.6), layout="constrained")
    ax.set_xlim(0, count)
    ax.set_ylim(0, 1)
    ax.axis("off")
    for index, (english, chinese) in enumerate(steps):
        box = FancyBboxPatch(
            (index + 0.08, 0.28),
            0.68,
            0.46,
            boxstyle="round,pad=0.02,rounding_size=0.08",
            facecolor="#E8F1FB",
            edgecolor="#4C78A8",
            linewidth=1.4,
        )
        ax.add_patch(box)
        ax.text(index + 0.42, 0.58, english, ha="center", va="center", fontsize=9)
        ax.text(index + 0.42, 0.40, chinese, ha="center", va="center", fontsize=9, color="#333333")
        if index < len(steps) - 1:
            ax.annotate(
                "",
                xy=(index + 1.08, 0.51),
                xytext=(index + 0.78, 0.51),
                arrowprops={"arrowstyle": "->", "color": "#333333", "lw": 1.2},
            )
    _title(ax, title, title_zh)
    return fig


def join_picture() -> plt.Figure:
    """A fixed picture of a left join, before the code does a real one."""
    setup_style()
    plt.ioff()
    fig, ax = plt.subplots(figsize=(11.2, 4.8), layout="constrained")
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6)
    ax.axis("off")
    _title(ax, "Picture of a left join", "左连接的示意图")

    def card(x: float, y: float, w: float, h: float, face: str, lines: list[str]) -> None:
        ax.add_patch(
            FancyBboxPatch(
                (x, y),
                w,
                h,
                boxstyle="round,pad=0.02,rounding_size=0.06",
                facecolor=face,
                edgecolor="#355C7D",
                linewidth=1.2,
            )
        )
        ax.text(x + w / 2, y + h / 2, "\n".join(lines), ha="center", va="center", fontsize=8.5)

    card(0.3, 3.15, 3.3, 1.7, "#E8F1FB", ["Trips / 行程", "zone 4   $12", "zone 999  $9"])
    card(0.3, 0.7, 3.3, 1.7, "#E7F6E7", ["Zones / 区域", "4  Alphabet City", "13 Battery Park City"])
    ax.annotate("", xy=(5.15, 2.8), xytext=(3.8, 2.8), arrowprops={"arrowstyle": "->", "lw": 1.3})
    card(5.2, 3.15, 3.5, 1.55, "#E7F6E7", ["zone 4 kept, name found", "4 号保留，并找到名字", "Alphabet City"])
    card(5.2, 0.85, 3.5, 1.55, "#FDE8D0", ["zone 999 kept, name blank", "999 号也保留，名字为空", "left join / 左连接"])
    card(9.0, 1.7, 2.6, 2.2, "#F7F7F7", ["Inner join", "内连接", "would drop 999", "会丢掉 999"])
    return fig

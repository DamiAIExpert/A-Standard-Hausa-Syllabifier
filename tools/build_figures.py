from __future__ import annotations

import csv
import sys
from collections import Counter
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from evaluate_syllabifier import evaluate


DATA = ROOT / "data" / "hausa_syllabification_gold_pilot.csv"
FIGURES = ROOT / "figures"


BLUE = "#1f4e79"
TEAL = "#2a9d8f"
GOLD = "#d89c24"
GRAY = "#4b5563"
LIGHT = "#f8fafc"
LINE = "#cbd5e1"


def load_rows() -> list[dict[str, str]]:
    return list(csv.DictReader(DATA.open(encoding="utf-8-sig")))


def savefig(path: Path) -> None:
    plt.savefig(path, dpi=220, bbox_inches="tight", facecolor="white")
    plt.close()


def box(ax, xy, width, height, text, color=BLUE):
    patch = FancyBboxPatch(
        xy,
        width,
        height,
        boxstyle="round,pad=0.02,rounding_size=0.03",
        linewidth=1.4,
        edgecolor=color,
        facecolor="white",
    )
    ax.add_patch(patch)
    ax.text(
        xy[0] + width / 2,
        xy[1] + height / 2,
        text,
        ha="center",
        va="center",
        fontsize=10,
        color="#111827",
        wrap=True,
    )


def arrow(ax, start, end):
    ax.add_patch(
        FancyArrowPatch(
            start,
            end,
            arrowstyle="-|>",
            mutation_scale=14,
            linewidth=1.3,
            color=GRAY,
        )
    )


def architecture() -> Path:
    path = FIGURES / "figure_1_system_architecture.png"
    fig, ax = plt.subplots(figsize=(10, 3.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3)
    ax.axis("off")

    labels = [
        "Input\nHausa word",
        "Normalize\napostrophes and spaces",
        "Tokenize\nHausa graphemes",
        "Identify\nvowel nuclei",
        "Assign\nonsets/codas",
        "Output\nsyllables + CV pattern",
    ]
    xs = [0.2, 1.85, 3.5, 5.15, 6.8, 8.45]
    for x, label in zip(xs, labels):
        box(ax, (x, 1.05), 1.25, 0.9, label)
    for x in xs[:-1]:
        arrow(ax, (x + 1.25, 1.5), (x + 1.6, 1.5))

    ax.text(
        5,
        2.55,
        "Rule-based Hausa syllabification pipeline",
        ha="center",
        va="center",
        fontsize=13,
        weight="bold",
    )
    savefig(path)
    return path


def rule_flow() -> Path:
    path = FIGURES / "figure_2_rule_flow.png"
    fig, ax = plt.subplots(figsize=(8.6, 5.2))
    ax.set_xlim(0, 8.6)
    ax.set_ylim(0, 5.2)
    ax.axis("off")

    nodes = {
        "start": (3.25, 4.35, 2.1, 0.55, "Start with token stream"),
        "vowel": (3.25, 3.45, 2.1, 0.55, "Next token vowel?"),
        "onset": (0.55, 2.55, 2.3, 0.65, "No: hold as pending onset/coda material"),
        "nucleus": (5.75, 2.55, 2.25, 0.65, "Yes: read vowel nucleus"),
        "heavy": (5.75, 1.55, 2.25, 0.65, "Merge aa/ee/ii/oo/uu or ai/au"),
        "boundary": (3.25, 0.62, 2.1, 0.65, "Place boundary by intervocalic/cluster rules"),
    }
    for key, (x, y, w, h, text) in nodes.items():
        box(ax, (x, y), w, h, text, TEAL if key in {"nucleus", "heavy"} else BLUE)

    arrow(ax, (4.3, 4.35), (4.3, 4.0))
    arrow(ax, (3.25, 3.72), (2.85, 2.9))
    arrow(ax, (5.35, 3.72), (5.75, 2.9))
    arrow(ax, (6.87, 2.55), (6.87, 2.2))
    arrow(ax, (5.75, 1.86), (5.35, 1.0))
    arrow(ax, (1.7, 2.55), (3.25, 0.98))

    ax.text(1.75, 3.3, "consonant", fontsize=9, color=GRAY)
    ax.text(5.62, 3.3, "vowel", fontsize=9, color=GRAY)
    ax.text(
        4.3,
        5.05,
        "Boundary decision logic",
        ha="center",
        va="center",
        fontsize=13,
        weight="bold",
    )
    savefig(path)
    return path


def dataset_distribution(rows: list[dict[str, str]]) -> Path:
    path = FIGURES / "figure_3_dataset_distribution.png"
    counts = Counter(row["category"] for row in rows)
    items = sorted(counts.items(), key=lambda x: (-x[1], x[0]))
    labels = [k for k, _ in items]
    values = [v for _, v in items]

    fig, ax = plt.subplots(figsize=(9.5, 4.6))
    colors = [BLUE if i % 3 == 0 else TEAL if i % 3 == 1 else GOLD for i in range(len(values))]
    ax.bar(labels, values, color=colors)
    ax.set_ylabel("Number of words")
    ax.set_title("Pilot gold-standard dataset by item category", weight="bold")
    ax.grid(axis="y", linestyle="--", linewidth=0.6, alpha=0.35)
    ax.set_axisbelow(True)
    plt.xticks(rotation=35, ha="right")
    for i, value in enumerate(values):
        ax.text(i, value + 0.25, str(value), ha="center", fontsize=8)
    savefig(path)
    return path


def evaluation_metrics(report: dict[str, object]) -> Path:
    path = FIGURES / "figure_4_evaluation_metrics.png"
    metrics = ["Exact pilot\nagreement", "Boundary pilot\nprecision", "Boundary pilot\nrecall", "Boundary pilot\nF1"]
    rule = [
        report["exact_accuracy"],
        report["boundary_precision"],
        report["boundary_recall"],
        report["boundary_f1"],
    ]
    baseline = [
        report["baseline_exact_accuracy"],
        report["baseline_boundary_precision"],
        report["baseline_boundary_recall"],
        report["baseline_boundary_f1"],
    ]
    x = range(len(metrics))
    width = 0.35

    fig, ax = plt.subplots(figsize=(8.2, 4.4))
    ax.bar([i - width / 2 for i in x], rule, width=width, label="Rule-based", color=BLUE)
    ax.bar([i + width / 2 for i in x], baseline, width=width, label="Vowel baseline", color=GOLD)
    ax.set_ylim(0, 1.12)
    ax.set_ylabel("Score")
    ax.set_title("Pilot conformance check on the 91-item set", weight="bold")
    ax.set_xticks(list(x))
    ax.set_xticklabels(metrics)
    ax.legend(loc="lower right")
    ax.grid(axis="y", linestyle="--", linewidth=0.6, alpha=0.35)
    ax.set_axisbelow(True)
    for bars in ax.containers:
        ax.bar_label(bars, fmt="%.3f", fontsize=8, padding=3)
    savefig(path)
    return path


def ui_render() -> Path:
    path = FIGURES / "figure_5_web_ui.png"
    img = Image.new("RGB", (1280, 760), "#f8fafc")
    draw = ImageDraw.Draw(img)
    dejavu = font_manager.findfont("DejaVu Sans")
    dejavu_bold = font_manager.findfont("DejaVu Sans", fallback_to_default=True)

    def font(size, bold=False):
        names = [dejavu_bold, "segoeuib.ttf", "arialbd.ttf"] if bold else [dejavu, "segoeui.ttf", "arial.ttf"]
        for name in names:
            try:
                return ImageFont.truetype(name, size)
            except (OSError, ValueError):
                continue
        return ImageFont.load_default()

    title_font = font(34, True)
    label_font = font(18)
    value_font = font(28)
    small_font = font(16)

    draw.rounded_rectangle((260, 105, 1020, 625), radius=10, fill="white", outline="#d7dee8", width=2)
    draw.text((310, 155), "Hausa Syllabifier", fill="#111827", font=title_font)

    draw.rounded_rectangle((310, 235, 790, 292), radius=6, fill="white", outline="#cbd5e1", width=2)
    draw.text((330, 252), "gida", fill="#111827", font=value_font)
    draw.rounded_rectangle((815, 235, 970, 292), radius=6, fill="#1d4ed8", outline="#1d4ed8")
    draw.text((846, 252), "Syllabify", fill="white", font=label_font)

    draw.line((310, 350, 970, 350), fill="#e5e7eb", width=2)
    columns = [(310, "Word", "gida"), (525, "Syllables", "gi-da"), (760, "Pattern", "CV-CV")]
    for x, label, value in columns:
        draw.text((x, 395), label, fill="#64748b", font=small_font)
        draw.text((x, 427), value, fill="#111827", font=value_font)

    draw.text(
        (310, 545),
        "The interface exposes both boundary output and the abstract CV pattern used in the evaluation tables.",
        fill="#475569",
        font=small_font,
    )
    img.save(path)
    return path


def error_taxonomy() -> Path:
    path = FIGURES / "figure_6_error_taxonomy.png"
    fig, ax = plt.subplots(figsize=(9.5, 4.5))
    ax.set_xlim(0, 9.5)
    ax.set_ylim(0, 4.5)
    ax.axis("off")

    center = (3.65, 1.85, 2.2, 0.75, "Expected difficult cases\nfor expanded evaluation")
    box(ax, center[:2], center[2], center[3], center[4], BLUE)
    leaves = [
        (0.35, 3.15, 1.95, 0.6, "Unmarked tone"),
        (3.0, 3.45, 1.95, 0.6, "Unmarked vowel length"),
        (5.75, 3.15, 1.95, 0.6, "Loanword adaptation"),
        (0.7, 0.35, 1.95, 0.6, "Morphological boundaries"),
        (3.8, 0.25, 1.95, 0.6, "Dialect/spelling variation"),
        (6.6, 0.55, 1.95, 0.6, "Proper names"),
    ]
    for x, y, w, h, text in leaves:
        box(ax, (x, y), w, h, text, GOLD)
        arrow(ax, (4.75, 1.85 if y < 1 else 2.6), (x + w / 2, y + h / 2))
    ax.text(
        4.75,
        4.25,
        "Prospective error-analysis categories",
        ha="center",
        va="center",
        fontsize=13,
        weight="bold",
    )
    savefig(path)
    return path


def build_all() -> list[Path]:
    FIGURES.mkdir(exist_ok=True)
    rows = load_rows()
    report = evaluate(DATA)
    return [
        architecture(),
        rule_flow(),
        dataset_distribution(rows),
        evaluation_metrics(report),
        ui_render(),
        error_taxonomy(),
    ]


def main() -> None:
    for path in build_all():
        print(path.relative_to(ROOT))


if __name__ == "__main__":
    main()

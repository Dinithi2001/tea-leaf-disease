"""
Turn evaluation_results/metrics.json into thesis-ready figures and tables.

Usage:
    python present_results.py                     # reads evaluation_results/metrics.json
    python present_results.py path/to/metrics.json
    python present_results.py results_no_symptoms/metrics.json results_symptoms_by_disease/metrics.json
        # the tables compare both runs side by side; figures are drawn for the first run

Writes to the first run's folder, in figures/:
    fig1_ablation.png          accuracy and macro-F1 for every configuration
    fig2_confusion.png         row-normalised confusion matrices, CNN only vs full system
    fig3_per_class_f1.png      per-class F1, CNN only vs full system
    fig4_decision_levels.png   how many images land in each decision level, and how accurate each is
    results_tables.md          the same numbers as Markdown tables (paste into the thesis)
"""
import csv
import json
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap

# ---------- Style ----------
BLUE, ORANGE = "#257de0", "#f47230"          # categorical slots 1 and 2
INK, INK2 = "#191919", "#666666"
GRID, AXIS = "#e7e7e7", "#c2c2c2"
SEQ = LinearSegmentedColormap.from_list(
    "seq_blue", ["#ffffff", "#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"])

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Segoe UI", "Arial", "DejaVu Sans"],
    "font.size": 10,
    "text.color": INK, "axes.labelcolor": INK2,
    "xtick.color": INK2, "ytick.color": INK2,
    "axes.edgecolor": AXIS, "axes.linewidth": 0.8,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.titlesize": 11, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "savefig.dpi": 300, "savefig.bbox": "tight",
})

CONFIGS = [  # (key, display name)
    ("cnn_only", "CNN only"),
    ("no_symptoms", "Fusion without symptoms"),
    ("no_environment", "Fusion without environment"),
    ("no_maturity", "Fusion without maturity"),
    ("full_system", "Full system (CNN + ontology)"),
]
PRETTY = {"BlisterBlight": "Blister Blight", "Cercosporella": "Cercosporella",
          "GreyBlight": "Grey Blight", "Healthy": "Healthy", "RedRust": "Red Rust"}


def pct(x):
    return f"{100 * x:.1f}"


# ---------- Figures ----------

def fig_ablation(m, out):
    configs = [(k, n) for k, n in CONFIGS if k in m]
    names = [n for _, n in configs]
    acc = [m[k]["accuracy"] * 100 for k, _ in configs]
    f1 = [m[k]["macro_f1"] * 100 for k, _ in configs]
    y = np.arange(len(names))
    h = 0.36

    fig, ax = plt.subplots(figsize=(7.5, 3.6))
    b1 = ax.barh(y - h / 2 - 0.01, acc, h, color=BLUE, label="Accuracy")
    b2 = ax.barh(y + h / 2 + 0.01, f1, h, color=ORANGE, label="Macro F1")
    for bars in (b1, b2):
        for bar in bars:
            ax.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height() / 2,
                    f"{bar.get_width():.1f}", va="center", fontsize=8.5, color=INK)
    ax.set_yticks(y, names)
    ax.invert_yaxis()
    ax.set_xlim(75, 100)
    ax.set_xlabel("Score (%)")
    ax.xaxis.grid(True, color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, loc="lower right", ncol=2, bbox_to_anchor=(1, 1.0))
    ax.set_title(f"Ablation study (n = {m['n_images']} test images)", pad=18)
    ax.text(0.0, -0.22, "Axis starts at 75% to show the differences between configurations.",
            fontsize=8, color=INK2, transform=ax.transAxes)
    fig.savefig(out / "fig1_ablation.png")
    plt.close(fig)


def confusion_array(cm, labels):
    return np.array([[cm[t][p] for p in labels] for t in labels], dtype=float)


def fig_confusion(m, out):
    labels = m["labels"]
    ticks = [PRETTY.get(l, l) for l in labels]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8), constrained_layout=True)
    for ax, (key, title) in zip(axes, [("cnn_only", "CNN only"), ("full_system", "Full system")]):
        counts = confusion_array(m[key]["confusion_matrix"], labels)
        norm = counts / counts.sum(axis=1, keepdims=True)
        im = ax.imshow(norm, cmap=SEQ, vmin=0, vmax=1)
        for i in range(len(labels)):
            for j in range(len(labels)):
                if counts[i, j] == 0:
                    continue
                ax.text(j, i, f"{int(counts[i, j])}\n{norm[i, j]:.0%}", ha="center", va="center",
                        fontsize=8, color="white" if norm[i, j] > 0.55 else INK)
        ax.set_xticks(range(len(labels)), ticks, rotation=30, ha="right")
        ax.set_yticks(range(len(labels)), ticks)
        ax.set_xlabel("Predicted class")
        ax.set_ylabel("True class")
        ax.set_title(f"{title} (accuracy {pct(m[key]['accuracy'])}%)")
        for s in ax.spines.values():
            s.set_visible(False)
        ax.set_xticks(np.arange(-.5, len(labels)), minor=True)
        ax.set_yticks(np.arange(-.5, len(labels)), minor=True)
        ax.grid(which="minor", color="white", linewidth=2)
        ax.tick_params(which="minor", length=0)
    cbar = fig.colorbar(im, ax=axes, shrink=0.8)
    cbar.set_label("Share of true class")
    cbar.outline.set_visible(False)
    fig.savefig(out / "fig2_confusion.png")
    plt.close(fig)


def fig_per_class(m, out):
    labels = m["labels"]
    cnn = [m["cnn_only"]["per_class"][l]["f1"] * 100 for l in labels]
    full = [m["full_system"]["per_class"][l]["f1"] * 100 for l in labels]
    x = np.arange(len(labels))
    w = 0.36

    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    b1 = ax.bar(x - w / 2 - 0.01, cnn, w, color=BLUE, label="CNN only")
    b2 = ax.bar(x + w / 2 + 0.01, full, w, color=ORANGE, label="Full system")
    for bars in (b1, b2):
        for bar in bars:
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.4,
                    f"{bar.get_height():.1f}", ha="center", fontsize=8.5)
    for i, l in enumerate(labels):
        d = full[i] - cnn[i]
        ax.text(i, 101.5, f"{d:+.1f}", ha="center", fontsize=8.5,
                color="#006c10" if d > 0 else INK2, fontweight="bold")
    ax.set_xticks(x, [f"{PRETTY.get(l, l)}\n(n={m['full_system']['per_class'][l]['support']})"
                      for l in labels])
    ax.set_ylim(70, 104)
    ax.set_ylabel("F1 score (%)")
    ax.yaxis.grid(True, color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, loc="lower right", bbox_to_anchor=(1, 1.0), ncol=2)
    ax.set_title("Per-class F1: CNN only vs full system", pad=18)
    ax.text(0.0, -0.2, "Green numbers above each pair = change in F1 (percentage points).",
            fontsize=8, color=INK2, transform=ax.transAxes)
    fig.savefig(out / "fig3_per_class_f1.png")
    plt.close(fig)


def fig_decision_levels(m, out):
    dl = m["decision_levels"]
    order = [k for k in ["confirmed", "possible", "uncertain", "healthy"] if k in dl]
    names = [k.capitalize() for k in order]
    counts = [dl[k]["count"] for k in order]
    accs = [dl[k]["accuracy"] * 100 for k in order]
    total = sum(counts)

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 3.2), sharey=True)
    for ax, vals, fmt, title, xlabel in [
        (a1, counts, lambda v: f"{v} ({v / total:.0%})", "Images per decision level", "Images"),
        (a2, accs, lambda v: f"{v:.1f}%", "Accuracy within each level", "Accuracy (%)"),
    ]:
        bars = ax.barh(names, vals, 0.6, color=BLUE)
        for bar, v in zip(bars, vals):
            ax.text(bar.get_width() + max(vals) * 0.01, bar.get_y() + bar.get_height() / 2,
                    fmt(v), va="center", fontsize=8.5)
        ax.set_title(title)
        ax.set_xlabel(xlabel)
        ax.xaxis.grid(True, color=GRID, linewidth=0.6)
        ax.set_axisbelow(True)
    a1.set_xlim(0, max(counts) * 1.25)
    a2.set_xlim(0, 112)
    a1.invert_yaxis()
    fig.tight_layout()
    fig.savefig(out / "fig4_decision_levels.png")
    plt.close(fig)


# ---------- Tables ----------

def mcnemar_p(b, c):
    """Exact two-sided McNemar test on b and c discordant pairs."""
    n, k = b + c, min(b, c)
    return 1.0 if n == 0 else min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)


def fmt_p(p):
    return "p < 0.001" if p < 0.001 else f"p = {p + 1e-9:.3f}"  # round half up: 0.0625 -> 0.063


def paired(rows, key):
    """(corrected, introduced) CNN errors for one configuration, from predictions.csv rows."""
    col = "cnn_pred" if key == "cnn_only" else f"{key}_pred"
    b = sum(1 for r in rows if r["cnn_pred"] != r["true"] and r[col] == r["true"])
    c = sum(1 for r in rows if r["cnn_pred"] == r["true"] and r[col] != r["true"])
    return b, c


def run_label(src):
    name = src.parent.name.removeprefix("results_").replace("_", " ")
    return name[:1].upper() + name[1:]


def tables(runs):
    """runs: [(label, metrics, prediction rows or None)]; the first run is the main result."""
    label0, m0, _ = runs[0]
    n = m0["n_images"]
    has_rows = all(rows for _, _, rows in runs)
    t = 0
    lines = [f"# Evaluation results (n = {n} test images)", ""]
    if len(runs) > 1:
        lines += ["Runs compared: " + "; ".join(f"**{l}**" for l, _, _ in runs) +
                  f". The first run (**{label0}**) is the main result.", ""]

    # Accuracy, macro F1 and paired change against the CNN, every configuration, every run
    t += 1
    head = "| Configuration |"
    rule = "|---|"
    for label, _, _ in runs:
        head += f" {label}: accuracy (%) | {label}: macro F1 |"
        rule += "---:|---:|"
        if has_rows:
            head += f" {label}: corrected / introduced | {label}: McNemar |"
            rule += "---:|---:|"
    lines += [f"## Table {t}. Accuracy, macro F1 and paired change against the CNN", "", head, rule]
    names = dict(CONFIGS)
    for k in ["cnn_only", "no_environment", "no_maturity", "no_symptoms", "full_system"]:
        name = names[k]
        bold = "**" if k == "full_system" else ""
        row = f"| {bold}{name}{bold} |"
        for _, m, rows in runs:
            row += f" {bold}{pct(m[k]['accuracy'])}{bold} | {bold}{m[k]['macro_f1']:.3f}{bold} |"
            if has_rows:
                if k == "cnn_only":
                    row += " — | — |"
                else:
                    b, c = paired(rows, k)
                    row += f" {b} / {c} | {fmt_p(mcnemar_p(b, c))} |"
        lines.append(row)
    if has_rows:
        lines += ["", "Corrected = CNN wrong, configuration right. Introduced = CNN right, configuration wrong. "
                      "McNemar = exact two-sided test on those discordant images."]

    # Per-class, CNN vs full system, for each run
    for label, m, _ in runs:
        t += 1
        full = m["full_system"]
        lines += ["", f"## Table {t}. Per-class results, CNN only vs full system ({label})", "",
                  "| Class | Images | CNN precision | CNN recall | CNN F1 | Full precision | Full recall | Full F1 | Δ F1 |",
                  "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for l in m["labels"]:
            c, f = m["cnn_only"]["per_class"][l], full["per_class"][l]
            lines.append(f"| {PRETTY.get(l, l)} | {f['support']} | {c['precision']:.3f} | {c['recall']:.3f} | "
                         f"{c['f1']:.3f} | {f['precision']:.3f} | {f['recall']:.3f} | {f['f1']:.3f} | "
                         f"{f['f1'] - c['f1']:+.3f} |")
        avg = lambda d, s: sum(v[s] for v in d.values()) / len(d)
        cp, fp = m["cnn_only"]["per_class"], full["per_class"]
        lines.append(f"| **Macro average** | {n} | {avg(cp, 'precision'):.3f} | {avg(cp, 'recall'):.3f} | "
                     f"{m['cnn_only']['macro_f1']:.3f} | {avg(fp, 'precision'):.3f} | {avg(fp, 'recall'):.3f} | "
                     f"{full['macro_f1']:.3f} | {full['macro_f1'] - m['cnn_only']['macro_f1']:+.3f} |")

    # Decision levels, every run
    t += 1
    order = ["confirmed", "possible", "uncertain", "healthy"]
    head, rule = "| Decision level |", "|---|"
    for label, _, _ in runs:
        head += f" {label}: images | {label}: accuracy (%) | {label}: errors |"
        rule += "---:|---:|---:|"
    lines += ["", f"## Table {t}. Decision levels of the full system", "", head, rule]
    totals = []
    for lvl in order:
        row = f"| {'Healthy (no fused level)' if lvl == 'healthy' else lvl.capitalize()} |"
        for _, m, _ in runs:
            d = m["decision_levels"].get(lvl, {"count": 0, "accuracy": 0})
            row += f" {d['count']} | {pct(d['accuracy'])} | {d['count'] - round(d['count'] * d['accuracy'])} |"
        lines.append(row)
    row = "| **All images** |"
    for _, m, _ in runs:
        errors = n - round(n * m["full_system"]["accuracy"])
        uncertain = m["decision_levels"].get("uncertain", {"count": 0, "accuracy": 0})
        unc_err = uncertain["count"] - round(uncertain["count"] * uncertain["accuracy"])
        totals.append((errors, unc_err))
        row += f" {n} | {pct(m['full_system']['accuracy'])} | {errors} |"
    lines.append(row)
    lines += ["", "Errors labelled Uncertain: " + "; ".join(
        f"{label}: {u} of {e} ({100 * u / e:.1f}%)" for (label, _, _), (e, u) in zip(runs, totals) if e)]

    # Effect of fusion, every run
    t += 1
    head, rule = "| Outcome |", "|---|"
    for label, _, _ in runs:
        head += f" {label} |"
        rule += "---:|"
    lines += ["", f"## Table {t}. Effect of ontology fusion on CNN predictions", "", head, rule]
    fcs = [m["fusion_changes"] for _, m, _ in runs]
    lines += [
        "| Fusion changed the CNN's label |" + "".join(f" {f['changed']} |" for f in fcs),
        "| … and corrected a CNN error |" + "".join(f" {f['fixed_cnn_error']} |" for f in fcs),
        "| … and introduced a new error |" + "".join(f" {f['broke_correct_cnn']} |" for f in fcs),
        "| … changed one wrong label to another wrong label |" + "".join(
            f" {f['changed'] - f['fixed_cnn_error'] - f['broke_correct_cnn']} |" for f in fcs),
        "| Net images gained |" + "".join(
            f" {f['fixed_cnn_error'] - f['broke_correct_cnn']:+d} |" for f in fcs),
    ]
    return "\n".join(lines) + "\n"


def load_run(src):
    m = json.loads(src.read_text(encoding="utf-8"))
    preds = src.parent / "predictions.csv"
    rows = list(csv.DictReader(preds.open(encoding="utf-8"))) if preds.exists() else None
    return run_label(src), m, rows


def main():
    srcs = [Path(a) for a in sys.argv[1:]] or [Path("evaluation_results/metrics.json")]
    runs = [load_run(s) for s in srcs]
    m = runs[0][1]
    out = srcs[0].parent / "figures"
    out.mkdir(exist_ok=True)

    fig_ablation(m, out)
    fig_confusion(m, out)
    fig_per_class(m, out)
    fig_decision_levels(m, out)
    (out / "results_tables.md").write_text(tables(runs), encoding="utf-8")
    print(f"Wrote figures and tables to {out}")


if __name__ == "__main__":
    main()

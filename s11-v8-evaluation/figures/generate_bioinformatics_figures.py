#!/usr/bin/env python3
"""Generate Oxford Bioinformatics publication-ready figure collection (Figs 1-4).

All extraction metrics match ../results/summary_table1b.csv, ../results/runs_5primary_v8.csv,
and ../results/runs_stress70.csv (plus FAIR metrics from nfdi4plants/elab2arc/fair_evaluation).

Run:
  python3 generate_bioinformatics_figures.py
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
from matplotlib.lines import Line2D
import numpy as np

OUT_DIR = Path(__file__).resolve().parent

MM = 1.0 / 25.4
W_2COL = 178.0 * MM

# Colorblind-safe Okabe-Ito palette + cividis
C_INK = "#111111"
C_TEXT = "#262626"
C_MUTED = "#595959"
C_GRID = "#E8E8E8"
C_SPINE = "#262626"

C_OPUS = "#D55E00"      # Vermillion
C_GEMINI = "#0072B2"    # Deep blue
C_M4 = "#009E73"        # Bluish green
C_M31 = "#56B4E9"       # Sky blue (paired with #1D4E73 outline)
C_M31_DARK = "#1D4E73"
C_INKLING = "#CC79A7"   # Reddish purple
C_GRAY = "#7F7F7F"
C_LIGHT_GRAY = "#C4C4C4"
C_DET_BAR = "#8CC5E3"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "font.size": 7.5,
    "axes.titlesize": 8.4,
    "axes.titleweight": "bold",
    "axes.labelsize": 7.8,
    "axes.labelweight": "normal",
    "axes.edgecolor": C_SPINE,
    "axes.linewidth": 0.65,
    "axes.facecolor": "#FFFFFF",
    "figure.facecolor": "#FFFFFF",
    "xtick.color": C_TEXT,
    "ytick.color": C_TEXT,
    "xtick.labelsize": 6.9,
    "ytick.labelsize": 6.9,
    "xtick.major.size": 2.8,
    "ytick.major.size": 2.8,
    "xtick.major.width": 0.6,
    "ytick.major.width": 0.6,
    "xtick.direction": "out",
    "ytick.direction": "out",
    "text.color": C_INK,
    "text.parse_math": False,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
    "svg.fonttype": "none",
    "legend.frameon": False,
    "legend.fontsize": 6.5,
})


def style_axes(ax, grid_axis="y"):
    ax.set_facecolor("#FFFFFF")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_linewidth(0.65)
    ax.spines["bottom"].set_linewidth(0.65)
    ax.spines["left"].set_color(C_SPINE)
    ax.spines["bottom"].set_color(C_SPINE)
    ax.tick_params(axis="both", which="major", direction="out", length=2.8, width=0.6, color=C_SPINE)
    if grid_axis in ("x", "y", "both"):
        ax.grid(axis=grid_axis, which="major", linestyle="-", linewidth=0.45, color=C_GRID, zorder=0)
    ax.set_axisbelow(True)


def add_panel_label(ax, letter, x=-0.16, y=1.06):
    ax.text(
        x, y, letter,
        transform=ax.transAxes,
        fontsize=10.0,
        fontweight="bold",
        color=C_INK,
        va="bottom",
        ha="left",
    )


def save_pub_figure(fig, stem):
    for ext in ("pdf", "svg", "png"):
        out = OUT_DIR / f"{stem}.{ext}"
        kw = {"facecolor": "white", "bbox_inches": "tight", "pad_inches": 0.04}
        if ext == "png":
            kw["dpi"] = 600
        fig.savefig(out, **kw)
    plt.close(fig)
    print(f"Saved {stem}.{{pdf,svg,png}}")


def make_fig1():
    fig, axes = plt.subplots(
        2, 2,
        figsize=(W_2COL, 145.0 * MM),
        facecolor="white",
        gridspec_kw={"hspace": 0.44, "wspace": 0.34, "height_ratios": [1.0, 1.0]},
    )
    axA, axB = axes[0, 0], axes[0, 1]
    axC, axD = axes[1, 0], axes[1, 1]

    # Panel A: Model & Mode Progression (5 Curated ELNs)
    style_axes(axA, grid_axis="x")
    labels_a = [
        "Opus (v6 legacy)*",
        "MiniMax-M3.1 (Fast v8†)",
        "Inkling-2-Mini (oMLX†)",
        "MiniMax-M3.1 (Auto v8†)",
        "MiniMax-M4 (v8†)",
        "Gemini-4-Neon (v8†)",
        "Claude-Opus-5-5 (v8†)",
    ]
    vals_a = [0.591, 0.768, 0.806, 0.880, 0.892, 0.927, 0.940]
    notes_a = [
        "Rec F1",
        "~$0.009 · 42s",
        "$0 · 72s",
        "~$0.009 · 49s",
        "~$0.14 · 319s",
        "~$0.49 · 187s",
        "~$0.34 · 128s",
    ]
    cols_a = [C_LIGHT_GRAY, "#A6CEE3", C_INKLING, C_M31, C_M4, C_GEMINI, C_OPUS]
    edges_a = [C_GRAY, C_M31_DARK, "#5C2A49", C_M31_DARK, "#005E44", "#004670", "#7D3600"]
    hatches_a = ["///", "\\\\", "..", "", "", "", ""]

    yp = np.arange(len(labels_a))
    bars = axA.barh(yp, vals_a, height=0.56, color=cols_a, edgecolor=edges_a, linewidth=0.55, zorder=3)
    for b, ht in zip(bars, hatches_a):
        if ht:
            b.set_hatch(ht)

    for i, (v, nt) in enumerate(zip(vals_a, notes_a)):
        axA.text(
            v + 0.018, i, f"{v:.3f}",
            va="center", ha="left", fontsize=6.4, fontweight="bold" if i == 6 else "normal",
            color=C_OPUS if i == 6 else C_INK, zorder=4,
        )
        axA.text(
            v + 0.175, i, nt,
            va="center", ha="left", fontsize=5.7, color=C_MUTED, zorder=4,
        )

    axA.plot([0.591, 0.591], [0.34, 6.42], linestyle=":", linewidth=0.7, color=C_GRAY, zorder=2)
    axA.annotate(
        "", xy=(0.940, 6.42), xytext=(0.591, 6.42),
        arrowprops=dict(arrowstyle="<->", color=C_TEXT, lw=0.7, shrinkA=0, shrinkB=0),
    )
    axA.text(0.765, 6.50, "+0.349 F1 (v6 → v8)", ha="center", va="bottom", fontsize=6.1, fontweight="bold", color=C_INK)

    axA.text(
        1.48, -0.35, "*v6: Record F1 (n=3)\n†v8/oMLX: single run (n=1)",
        ha="right", va="bottom", fontsize=5.0, color=C_MUTED,
    )
    axA.set_yticks(yp)
    axA.set_yticklabels(labels_a, fontsize=6.4)
    axA.set_xlim(0.0, 1.50)
    axA.set_ylim(-0.55, 6.90)
    axA.set_xticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
    axA.set_xlabel("Mean F1 (v8†/oMLX†: Strict Cell; v6*: Record)")
    axA.set_title("Model & Pipeline Progression", loc="left", pad=8)
    add_panel_label(axA, "A", x=-0.42, y=1.05)

    # Panel B: Protocol Complexity & Multi-Month Stress Scaling
    style_axes(axB, grid_axis="y")
    xs_b = np.array([0, 1, 2])
    series_b = [
        ("Claude-Opus-5-5 (v8† / Tho†)", [0.956, 0.878, 0.711], C_OPUS, "-", "o", 4.5),
        ("Gemini-4-Neon (v8† / Tho†)", [0.943, 0.866, 0.636], C_GEMINI, "--", "s", 4.2),
        ("MiniMax-M3.1 (Auto† / Tho†)", [0.901, 0.795, 0.626], C_M4, "-.", "^", 4.6),
        ("Opus (v6 legacy Rec F1)", [0.615, 0.490, 0.514], C_GRAY, ":", "x", 4.6),
    ]
    for lbl, ys, col, ls, mk, ms in series_b:
        axB.plot(xs_b, ys, color=col, linestyle=ls, marker=mk, markersize=ms, linewidth=1.25,
                 markeredgewidth=0.8, markeredgecolor=col if mk == "x" else "white", label=lbl, zorder=3)

    axB.text(-0.05, 0.985, "0.956", ha="right", va="center", fontsize=6.2, fontweight="bold", color=C_OPUS)
    axB.text(-0.05, 0.935, "0.943", ha="right", va="center", fontsize=6.1, color=C_GEMINI)
    axB.text(-0.05, 0.888, "0.901", ha="right", va="center", fontsize=6.1, color=C_M4)
    axB.text(-0.05, 0.615, "0.615", ha="right", va="center", fontsize=6.1, color=C_GRAY)

    axB.text(0.96, 0.902, "0.878", ha="right", va="bottom", fontsize=6.2, fontweight="bold", color=C_OPUS)
    axB.annotate(
        "0.866", xy=(1.0, 0.866), xytext=(1.22, 0.874),
        ha="left", va="center", fontsize=6.1, color=C_GEMINI,
        arrowprops=dict(arrowstyle="-", color=C_GEMINI, lw=0.45, shrinkA=1, shrinkB=2),
    )
    axB.text(1.00, 0.770, "0.795", ha="center", va="top", fontsize=6.1, color=C_M4)
    axB.text(1.00, 0.464, "0.490", ha="center", va="top", fontsize=6.1, color=C_GRAY)

    axB.text(2.06, 0.715, "0.711 (96% R)", ha="left", va="center", fontsize=6.2, fontweight="bold", color=C_OPUS)
    axB.text(2.06, 0.648, "0.636 (99% R)", ha="left", va="bottom", fontsize=6.0, color=C_GEMINI)
    axB.text(2.06, 0.612, "0.626 (89% R)", ha="left", va="top", fontsize=6.0, color=C_M4)
    axB.text(2.06, 0.514, "0.514 Rec", ha="left", va="center", fontsize=6.0, color=C_GRAY)

    axB.set_xticks(xs_b)
    axB.set_xticklabels(["4 Standard\n(3–7 pp)", "Long (~4 mo)\n(#72729, 14 pp)", "Stress (~6 mo)\n(#70, 27 pp)"],
                        fontsize=6.5)
    axB.set_xlim(-0.36, 2.74)
    axB.set_ylim(0.41, 1.07)
    axB.set_yticks([0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0])
    axB.set_ylabel("Extraction F1 (Strict Cell; v6 Rec)")
    axB.set_title("Scaling Across Notebook Complexity", loc="left", pad=8)
    axB.legend(loc="upper right", bbox_to_anchor=(1.01, 1.02), fontsize=5.5, handlelength=1.8, labelspacing=0.25)
    add_panel_label(axB, "B", x=-0.19, y=1.05)

    # Panel C: Symmetric 5-Level Intrinsic FAIR Maturity (9 Indicators)
    style_axes(axC, grid_axis="y")
    corpora = ["Curated 5\nELNs", "Stress (~6 mo)\n(#70)", "protocols.io\n(70 prot.)", "4 Multi-ELN\nFormats"]
    raw_c = [36.1, 36.1, 11.1, 40.3]
    det_c = [47.2, 47.2, 47.2, 50.7]
    llm_c = [82.8, 83.3, 77.8, 0.0]

    xc = np.arange(len(corpora))
    bw = 0.225
    bstep = 0.250
    b_raw = axC.bar(xc - bstep, raw_c, bw, color=C_LIGHT_GRAY, edgecolor=C_GRAY, linewidth=0.55, hatch="///", label="Raw input", zorder=3)
    b_det = axC.bar(xc, det_c, bw, color=C_DET_BAR, edgecolor=C_M31_DARK, linewidth=0.55, hatch="..", label="Det. ARC", zorder=3)
    b_llm = axC.bar(xc[:3] + bstep, llm_c[:3], bw, color=C_GEMINI, edgecolor="#004670", linewidth=0.55, label="LLM ARC", zorder=3)

    for r in b_raw:
        h = r.get_height()
        axC.text(r.get_x() + r.get_width() / 2, h + 1.5, f"{h:.1f}", ha="center", va="bottom", fontsize=5.0, color=C_MUTED)
    for r in b_det:
        h = r.get_height()
        axC.text(r.get_x() + r.get_width() / 2, h + 1.5, f"{h:.1f}", ha="center", va="bottom", fontsize=5.0, color=C_TEXT)
    for r in b_llm:
        h = r.get_height()
        axC.text(r.get_x() + r.get_width() / 2, h + 1.5, f"{h:.1f}", ha="center", va="bottom", fontsize=5.4, fontweight="bold", color=C_GEMINI)

    axC.text(3 + bstep, 3.5, "Det.\nonly", ha="center", va="bottom", fontsize=5.6, color=C_MUTED)
    axC.annotate(
        "Curated 5 Live: 83.0%\n(0/33 ISA-API err)",
        xy=(bstep, 89.0), xytext=(0.45, 97.5),
        ha="center", va="center", fontsize=5.5, color=C_GEMINI, fontweight="bold",
        arrowprops=dict(arrowstyle="->", color=C_GEMINI, lw=0.6, shrinkA=1, shrinkB=1),
    )
    axC.text(3.04, 62.5, "Live Full-15:\n63.7%", ha="center", va="center", fontsize=5.5, color=C_MUTED)

    axC.set_xticks(xc)
    axC.set_xticklabels(corpora, fontsize=6.5)
    axC.set_xlim(-0.54, 3.58)
    axC.set_ylim(0, 118)
    axC.set_yticks([0, 20, 40, 60, 80, 100])
    axC.set_ylabel("Intrinsic FAIR maturity (%)")
    axC.set_title("5-Level FAIR Content Gain (9 Ind.)", loc="left", pad=8)
    axC.legend(loc="upper center", bbox_to_anchor=(0.50, 1.01), ncol=3, fontsize=6.0, columnspacing=1.0, handlelength=1.4)
    add_panel_label(axC, "C", x=-0.19, y=1.05)

    # Panel D: Speed-Accuracy-Cost Pareto Frontier (5-Curated Mean)
    style_axes(axD, grid_axis="both")
    pts_d = [
        ("M3.1 Fast v8†\n(~$0.009)", 42.5, 0.768, "#A6CEE3", C_M31_DARK, "<", 36, 8, -14, "left"),
        ("M3.1 Auto v8†\n(~$0.009/run)", 48.5, 0.880, C_M31, C_M31_DARK, "^", 46, -4, 22, "left"),
        ("Inkling-2-Mini\n($0 local)", 72.0, 0.806, C_INKLING, "#5C2A49", "v", 38, 8, 13, "left"),
        ("Claude-Opus-5-5 v8†\n(~$0.34/run)", 128.4, 0.940, C_OPUS, "#7D3600", "o", 46, 6, 12, "center"),
        ("Gemini-4-Neon v8†\n(~$0.49/run)", 187.0, 0.927, C_GEMINI, "#004670", "s", 40, 12, -8, "left"),
        ("M3.1 Agent (d10)\n(~$0.03/run)", 234.2, 0.852, C_GRAY, C_TEXT, "^", 34, 8, -10, "left"),
        ("MiniMax-M4 v8†\n(~$0.14/run)", 319.3, 0.892, C_M4, "#005E44", "D", 38, 0, -18, "center"),
    ]
    # Runtime-accuracy Pareto curve
    axD.plot([42.5, 48.5, 128.4], [0.768, 0.880, 0.940], linestyle="--", linewidth=0.9, color=C_MUTED, zorder=2, label="Speed–accuracy frontier")

    for lbl, xv, yv, col, edge, mk, ms, xo, yo, ha in pts_d:
        axD.scatter([xv], [yv], s=ms, c=col, marker=mk, edgecolors=edge, linewidths=0.7, zorder=4)
        axD.annotate(
            lbl, xy=(xv, yv), xytext=(xo, yo), textcoords="offset points",
            ha=ha, va="center", fontsize=5.6, fontweight="bold" if "Opus" in lbl else "normal",
            color=C_OPUS if "Opus" in lbl else C_INK,
            arrowprops=dict(arrowstyle="-", color="#999999", lw=0.5, shrinkA=1, shrinkB=2),
            zorder=5,
        )

    axD.set_xscale("log")
    axD.set_xlim(35, 440)
    axD.set_ylim(0.728, 0.980)
    xticks_d = [40, 60, 100, 150, 250, 400]
    axD.set_xticks(xticks_d)
    axD.get_xaxis().set_major_formatter(ticker.ScalarFormatter())
    axD.xaxis.set_minor_formatter(ticker.NullFormatter())
    axD.set_xticklabels([f"{t}s" for t in xticks_d], fontsize=6.5)
    axD.set_yticks([0.75, 0.80, 0.85, 0.90, 0.95])
    axD.set_xlabel("Mean runtime per notebook (s, log scale)")
    axD.set_ylabel("5-ELN mean Strict Cell F1")
    axD.set_title("Speed–Cost–Accuracy Frontier", loc="left", pad=8)
    axD.legend(loc="lower right", fontsize=5.8, handlelength=2.0)
    add_panel_label(axD, "D", x=-0.19, y=1.05)

    save_pub_figure(fig, "Fig1_main_overview")


def make_fig2():
    fig, (axA, axB) = plt.subplots(
        1, 2,
        figsize=(W_2COL, 90.0 * MM),
        facecolor="white",
        gridspec_kw={"width_ratios": [1.55, 1.0], "wspace": 0.64},
    )

    # Panel A: Strict Cell F1 Matrix (5 ELNs + Mean + #70 Stress)
    cols = [
        "#51585\n3p·1d",
        "#85318\n7p·1r",
        "#73918\n6p·6d",
        "#71968\n6p·4d",
        "#72729\n14p·22d",
        "5-ELN\nMean",
        "#70 Stress\n27p·~6mo",
    ]
    rows = [
        "Claude-Opus-5-5 (Fast/Tho†)",
        "Gemini-4-Neon (Fast/Tho†)",
        "MiniMax-M4 (Fast v8†)",
        "MiniMax-M3.1 (Auto v8†)",
        "MiniMax-M3.1 (Fast v8†)",
        "Inkling-2-Mini (oMLX†)",
    ]
    data = np.array([
        [1.00, 0.93, 0.96, 0.94, 0.88, 0.940, 0.711],
        [0.97, 0.93, 0.96, 0.91, 0.87, 0.927, 0.636],
        [0.97, 0.91, 0.95, 0.85, 0.78, 0.892, np.nan],
        [0.97, 0.88, 0.93, 0.83, 0.79, 0.880, 0.705],
        [0.33, 0.93, 0.93, 0.84, 0.81, 0.768, 0.672],
        [1.00, 0.65, 0.96, 0.72, 0.70, 0.806, 0.176],
    ])
    leaders = {
        0: {0, 5},
        1: {0, 1, 4},
        2: {0, 1, 5},
        3: {0},
        4: {0},
        5: {0},
        6: {0},
    }

    cmap = plt.get_cmap("cividis").copy()
    cmap.set_bad(color="#F0F0F0")
    masked = np.ma.masked_invalid(data)

    im = axA.imshow(masked, cmap=cmap, vmin=0.30, vmax=1.00, aspect="auto")
    axA.set_xticks(np.arange(len(cols)))
    axA.set_yticks(np.arange(len(rows)))
    axA.set_xticklabels(cols, fontsize=6.1)
    axA.set_yticklabels(rows, fontsize=6.1)
    axA.tick_params(axis="both", which="major", length=2.4, width=0.55)

    axA.set_xticks(np.arange(-0.5, len(cols), 1), minor=True)
    axA.set_yticks(np.arange(-0.5, len(rows), 1), minor=True)
    axA.grid(which="minor", color="white", linestyle="-", linewidth=1.4)
    axA.tick_params(which="minor", bottom=False, left=False)
    axA.axvline(4.5, color="#FFFFFF", linewidth=2.2, zorder=3)
    axA.axvline(4.5, color=C_SPINE, linewidth=0.9, zorder=4)
    axA.axvline(5.5, color="#FFFFFF", linewidth=2.2, zorder=3)
    axA.axvline(5.5, color=C_SPINE, linewidth=0.9, zorder=4)

    for spine in axA.spines.values():
        spine.set_linewidth(0.65)
        spine.set_color(C_SPINE)

    for r in range(data.shape[0]):
        for c in range(data.shape[1]):
            val = data[r, c]
            if np.isnan(val):
                axA.text(c, r, "—", ha="center", va="center", fontsize=7.0, color=C_MUTED, zorder=5)
                continue
            is_lead = r in leaders.get(c, set())
            txt_col = "#111111" if val >= 0.72 else "#FFFFFF"
            fmt = f"{val:.3f}" if c >= 5 else f"{val:.2f}"
            axA.text(c, r, fmt, ha="center", va="center", fontsize=6.4 if c < 5 else 6.1,
                     fontweight="bold" if is_lead else "normal", color=txt_col, zorder=5)
            if is_lead:
                rect = plt.Rectangle((c - 0.44, r - 0.42), 0.88, 0.84, fill=False,
                                     edgecolor=txt_col, linewidth=0.75, zorder=5)
                axA.add_patch(rect)

    cbar = fig.colorbar(im, ax=axA, fraction=0.032, pad=0.025)
    cbar.ax.tick_params(labelsize=6.1, length=2.0, width=0.5)
    cbar.outline.set_linewidth(0.55)
    cbar.set_label("Strict Cell F1", fontsize=6.7, labelpad=4)
    axA.set_title("Per-Notebook Strict (Value, Unit) Cell F1", loc="left", pad=8)
    add_panel_label(axA, "A", x=-0.38, y=1.06)

    # Panel B: #70 Stress Test Metric Decomposition (direct from runs_stress70.csv)
    style_axes(axB, grid_axis="x")
    runs_70 = [
        "M3.1 Thorough\n(8t · $0.100)",
        "Gemini-4 Tho\n(4t · $1.706)",
        "M3.1 Fast v8†\n(1t · $0.019)",
        "M3.1 Auto v8†\n(2t · $0.022)",
        "Opus-5-5 Tho\n(4t · $1.752)",
    ]
    prec_70 = [0.483, 0.468, 0.552, 0.654, 0.565]
    rec_70  = [0.892, 0.989, 0.860, 0.763, 0.957]
    f1_70   = [0.626, 0.636, 0.672, 0.705, 0.711]
    col_70  = [0.478, 0.462, 0.458, 0.414, 0.608]

    y70 = np.arange(len(runs_70))
    bh = 0.23
    b_p = axB.barh(y70 - bh, prec_70, bh, color=C_LIGHT_GRAY, edgecolor=C_GRAY, linewidth=0.5, hatch="///", label="Precision", zorder=3)
    b_r = axB.barh(y70, rec_70, bh, color=C_DET_BAR, edgecolor=C_M31_DARK, linewidth=0.5, hatch="..", label="Recall", zorder=3)
    b_f = axB.barh(y70 + bh, f1_70, bh, color=C_OPUS, edgecolor="#7D3600", linewidth=0.55, label="Strict Cell F1", zorder=3)
    axB.scatter(col_70, y70 + bh, s=18, c="#FFFFFF", edgecolors=C_INK, linewidths=0.8, marker="o", label="Col Header F1", zorder=5)

    for bars, txt_c, bold in [(b_p, C_MUTED, False), (b_r, C_GEMINI, False), (b_f, C_OPUS, True)]:
        for r in bars:
            w = r.get_width()
            axB.text(w + 0.015, r.get_y() + r.get_height() / 2, f"{w:.3f}",
                     va="center", ha="left", fontsize=5.5, fontweight="bold" if bold else "normal", color=txt_c)

    axB.set_yticks(y70)
    axB.set_yticklabels(runs_70, fontsize=6.0)
    axB.set_xlim(0.0, 1.24)
    axB.set_xticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
    axB.set_xlabel("#70 Glucose/CCCP metric score (186 gold cells)")
    axB.set_title("#70 Multi-Month Stress Decomposition", loc="left", pad=8)
    axB.legend(loc="upper center", bbox_to_anchor=(0.48, -0.18), ncol=2, fontsize=5.8, columnspacing=1.0, handlelength=1.5)
    add_panel_label(axB, "B", x=-0.42, y=1.06)

    save_pub_figure(fig, "Fig2_extraction_matrix_stress70")


def make_fig3():
    fig, (axA, axB) = plt.subplots(
        1, 2,
        figsize=(W_2COL, 82.0 * MM),
        facecolor="white",
        gridspec_kw={"width_ratios": [1.46, 1.0], "wspace": 0.54},
    )

    style_axes(axA, grid_axis="y")
    pillars = ["F\n(F1–F4)", "A\n(A1–A2)", "I\n(I1–I3)", "R\n(R1–R1.3)", "Intrinsic\n(9 ind.)", "Full\n(15 ind.)"]
    raw_v  = [32.3, 37.9, 27.4, 22.1, 26.8, 30.1]
    det_v  = [75.0, 87.5, 41.7, 39.4, 48.0, 62.2]
    llm_v  = [87.5, 87.5, 84.0, 67.3, 80.1, 81.4]
    mean20 = [83.1, 87.5, 72.5, 61.2, 71.7, 76.3]

    xp = np.arange(len(pillars))
    bw = 0.175
    gstep = 0.205
    g1 = axA.bar(xp - 1.5 * gstep, raw_v, bw, color=C_LIGHT_GRAY, edgecolor=C_GRAY, linewidth=0.5, hatch="///", label="Raw input (17 built)", zorder=3)
    g2 = axA.bar(xp - 0.5 * gstep, det_v, bw, color=C_DET_BAR, edgecolor=C_M31_DARK, linewidth=0.5, hatch="..", label="Det. ARC (17 built)", zorder=3)
    g3 = axA.bar(xp + 0.5 * gstep, llm_v, bw, color=C_GEMINI, edgecolor="#004670", linewidth=0.5, label="LLM ARC (13 paired)", zorder=3)
    g4 = axA.bar(xp + 1.5 * gstep, mean20, bw, color=C_M4, edgecolor="#005E44", linewidth=0.5, hatch="\\\\", label="20-ARC mean", zorder=3)

    for b_idx, (bars, col, is_b) in enumerate([(g1, C_MUTED, False), (g2, C_TEXT, False), (g3, C_GEMINI, True), (g4, "#005E44", False)]):
        for p_idx, r in enumerate(bars):
            # Pillar A (p_idx == 1) ties at 87.5 across det/llm/20-ARC; print one centered label to avoid triple overlap
            if p_idx == 1 and b_idx in (1, 3):
                continue
            h = r.get_height()
            axA.text(r.get_x() + r.get_width() / 2, h + 1.4, f"{int(h + 0.5)}",
                     ha="center", va="bottom", fontsize=4.6, fontweight="bold" if is_b else "normal", color=col)

    axA.annotate(
        "Pre-DOI cap (F1/F4=0.75)",
        xy=(0 + 0.5 * gstep, 94.0), xytext=(0.45, 108.0),
        ha="left", va="center", fontsize=5.7, color=C_MUTED,
        arrowprops=dict(arrowstyle="->", color=C_MUTED, lw=0.65, shrinkA=1, shrinkB=1),
    )
    axA.annotate(
        "Author LICENSE (R1.1=0)",
        xy=(3 + 0.5 * gstep, 74.0), xytext=(2.85, 102.0),
        ha="center", va="center", fontsize=5.7, color=C_MUTED,
        arrowprops=dict(arrowstyle="->", color=C_MUTED, lw=0.65, shrinkA=1, shrinkB=1),
    )

    axA.set_xticks(xp)
    axA.set_xticklabels(pillars, fontsize=6.3)
    axA.set_xlim(-0.56, 5.56)
    axA.set_ylim(0, 118)
    axA.set_yticks([0, 20, 40, 60, 80, 100])
    axA.set_ylabel("RDA FAIR maturity score (%)")
    axA.set_title("5-Level Maturity by Pillar (Live DataHUB)", loc="left", pad=8)
    axA.legend(loc="upper center", bbox_to_anchor=(0.50, -0.18), ncol=4, fontsize=5.8, columnspacing=0.9, handlelength=1.4)
    add_panel_label(axA, "A", x=-0.16, y=1.06)

    style_axes(axB, grid_axis="x")
    rows_b = [
        ("Curated 5 ELNs (Raw)",     None, 36.1, 50.0),
        ("Curated 5 ELNs (Det.)",    35.0, 47.2, 61.7),
        ("4 Multi-ELN (Det.)",       37.1, 50.7, 63.7),
        ("protocols.io 70 (LLM)",    None, 77.8, 80.0),
        ("Stress #70 (LLM)",         None, 83.3, 83.3),
        ("Curated 5 ELNs (LLM)",     54.7, 82.8, 83.0),
    ]
    yb = np.arange(len(rows_b))
    for i, (_, loc15, intr9, live15) in enumerate(rows_b):
        vals_row = [v for v in (loc15, intr9, live15) if v is not None]
        axB.plot([min(vals_row), max(vals_row)], [i, i], color="#999999", linewidth=1.1, zorder=2)
        if loc15 is not None:
            axB.scatter([loc15], [i], s=32, facecolors="white", edgecolors=C_GRAY, linewidths=1.0, marker="o", zorder=4)
            axB.text(loc15 - 2.3, i, f"{loc15:.1f}", ha="right", va="center", fontsize=5.8, color=C_MUTED)
        if abs(live15 - intr9) < 0.6:
            axB.scatter([intr9], [i], s=34, c=C_M4, edgecolors="#005E44", linewidths=0.6, marker="D", zorder=4)
            axB.scatter([live15 + 0.4], [i], s=32, c=C_GEMINI, edgecolors="#004670", linewidths=0.6, marker="s", zorder=5)
            axB.text(live15 + 2.4, i, f"{intr9:.1f} / {live15:.1f}", ha="left", va="center", fontsize=5.8, fontweight="bold", color=C_GEMINI)
        else:
            axB.scatter([intr9], [i], s=34, c=C_M4, edgecolors="#005E44", linewidths=0.6, marker="D", zorder=4)
            axB.scatter([live15], [i], s=34, c=C_GEMINI, edgecolors="#004670", linewidths=0.6, marker="s", zorder=5)
            if loc15 is None and (live15 - intr9) >= 5.0:
                axB.text(intr9 - 3.0, i, f"{intr9:.1f}", ha="right", va="center", fontsize=5.8, color="#005E44")
            else:
                axB.text(intr9, i + 0.25, f"{intr9:.1f}", ha="center", va="bottom", fontsize=5.8, color="#005E44")
            axB.text(live15 + 2.3, i, f"{live15:.1f}", ha="left", va="center", fontsize=5.9, fontweight="bold", color=C_GEMINI)

    axB.set_yticks(yb)
    axB.set_yticklabels([r[0] for r in rows_b], fontsize=6.3)
    axB.set_xlim(22, 107)
    axB.set_ylim(-0.6, 5.65)
    axB.set_xticks([30, 50, 70, 90])
    axB.set_xlabel("RDA FAIR score (%)")
    axB.set_title("Local vs. Intrinsic vs. Live Host", loc="left", pad=8)

    handles_b = [
        Line2D([0], [0], marker="o", color="w", markerfacecolor="white", markeredgecolor=C_GRAY, markeredgewidth=1.0, markersize=5.2, label="Local Git (15)"),
        Line2D([0], [0], marker="D", color="w", markerfacecolor=C_M4, markeredgecolor="#005E44", markersize=5.2, label="Intrinsic (9)"),
        Line2D([0], [0], marker="s", color="w", markerfacecolor=C_GEMINI, markeredgecolor="#004670", markersize=5.2, label="Live DataHUB (15)"),
    ]
    axB.legend(handles=handles_b, loc="upper center", bbox_to_anchor=(0.45, -0.18), ncol=3, fontsize=5.6, columnspacing=0.6, handletextpad=0.3)
    add_panel_label(axB, "B", x=-0.42, y=1.06)

    save_pub_figure(fig, "Fig3_fair_maturity_audit")


def make_fig4():
    fig, (axA, axB) = plt.subplots(
        1, 2,
        figsize=(W_2COL, 84.0 * MM),
        facecolor="white",
        gridspec_kw={"width_ratios": [1.05, 1.0], "wspace": 0.34},
    )

    style_axes(axA, grid_axis="y")
    accs = ["#51585\nSDY1", "#85318\nPhage", "#73918\nBioLector", "#71968\npUX782", "#72729\nUX511"]
    xa = np.arange(len(accs))
    bw = 0.25

    son_m = [0.42, 0.58, 0.23, 0.37, 0.50]
    son_s = [0.13, 0.01, 0.03, 0.01, 0.03]
    glm_m = [0.41, 0.63, 0.27, 0.21, 0.16]
    glm_s = [0.07, 0.07, 0.02, 0.04, 0.02]
    gvm_m = [0.36, 0.56, 0.43, 0.19, 0.12]
    gvm_s = [0.00, 0.08, 0.01, 0.07, 0.05]

    err_kw = dict(lw=0.75, capsize=2.0, capthick=0.75, ecolor=C_INK)
    axA.bar(xa - bw, son_m, bw, yerr=son_s, error_kw=err_kw, color=C_GEMINI, edgecolor="#004670", linewidth=0.5, label="Claude Sonnet 5.5 (3x)", zorder=3)
    axA.bar(xa, glm_m, bw, yerr=glm_s, error_kw=err_kw, color=C_M4, edgecolor="#005E44", linewidth=0.5, hatch="..", label="Gemma-4-31B Local (3x)", zorder=3)
    axA.bar(xa + bw, gvm_m, bw, yerr=gvm_s, error_kw=err_kw, color=C_LIGHT_GRAY, edgecolor=C_GRAY, linewidth=0.5, hatch="///", label="Gemma-4-31B Cluster (3x)", zorder=3)

    axA.text(0.97, 0.94, "Median SD = ±0.03\n(v6 replicates, 15/15 ok)", transform=axA.transAxes,
             ha="right", va="top", fontsize=6.0, color=C_MUTED)

    axA.set_xticks(xa)
    axA.set_xticklabels(accs, fontsize=6.4)
    axA.set_ylim(0.0, 0.88)
    axA.set_yticks([0.0, 0.2, 0.4, 0.6, 0.8])
    axA.set_ylabel("Record-level F1 (mean ± SD)")
    axA.set_title("Run-to-Run Reproducibility (v6)", loc="left", pad=8)
    axA.legend(loc="upper center", bbox_to_anchor=(0.48, -0.18), ncol=2, fontsize=5.8, columnspacing=0.9, handlelength=1.4)
    add_panel_label(axA, "A", x=-0.18, y=1.06)

    style_axes(axB, grid_axis="both")
    r_grid = np.linspace(0.45, 1.04, 240)
    for f1_lvl in [0.60, 0.70, 0.80, 0.90, 0.95]:
        valid = (2.0 * r_grid - f1_lvl) > 0.02
        rg = r_grid[valid]
        pg = (f1_lvl * rg) / (2.0 * rg - f1_lvl)
        in_box = (pg >= 0.40) & (pg <= 1.04)
        if np.any(in_box):
            axB.plot(rg[in_box], pg[in_box], linestyle="--", linewidth=0.55, color="#CCCCCC", zorder=1)
            ly = pg[in_box][0]
            if ly > 1.00:
                axB.text(rg[in_box][-1] + 0.008, pg[in_box][-1], f"F1={f1_lvl:.2f}", fontsize=5.2, color="#888888", va="center", ha="left")
            else:
                axB.text(1.048, pg[in_box][-1], f"F1={f1_lvl:.2f}", fontsize=5.2, color="#888888", va="center", ha="left")

    trajectories = [
        ("Claude-Opus-5-5", C_OPUS, "#7D3600", "o", (0.986, 0.902), (0.957, 0.565)),
        ("Gemini-4-Neon",   C_GEMINI, "#004670", "s", (0.991, 0.873), (0.989, 0.468)),
        ("MiniMax-M3.1",    C_M31, C_M31_DARK, "^", (0.894, 0.872), (0.892, 0.483)),
    ]
    for _, col, edge, mk, (r5, p5), (r7, p7) in trajectories:
        axB.annotate(
            "", xy=(r7, p7), xytext=(r5, p5),
            arrowprops=dict(arrowstyle="->", color=edge, lw=0.75, ls=":", shrinkA=4, shrinkB=4),
            zorder=2,
        )
        axB.scatter([r5], [p5], s=38, c=col, edgecolors=edge, linewidths=0.7, marker=mk, zorder=4)
        axB.scatter([r7], [p7], s=38, c="white", edgecolors=edge, linewidths=1.1, marker=mk, zorder=4)

    axB.scatter([0.976], [0.828], s=36, c=C_M4, edgecolors="#005E44", linewidths=0.7, marker="D", zorder=4)
    axB.scatter([0.724], [0.951], s=38, c=C_INKLING, edgecolors="#5C2A49", linewidths=0.7, marker="v", zorder=4)
    axB.scatter([0.763], [0.654], s=34, c="white", edgecolors=C_M31_DARK, linewidths=1.0, marker="^", zorder=4)

    annots = [
        ("Opus v8 (5-ELN)", (0.986, 0.902), (-14, 18), "right", C_OPUS, True),
        ("Gemini v8 (5-ELN)", (0.991, 0.873), (-44, -16), "right", C_GEMINI, False),
        ("M4 v8", (0.976, 0.828), (12, -20), "left", "#005E44", False),
        ("M3.1 Auto†", (0.894, 0.872), (-12, 12), "right", C_M31_DARK, False),
        ("Inkling oMLX†", (0.724, 0.951), (-8, 6), "right", "#5C2A49", False),
        ("Opus (#70, 0.711)", (0.957, 0.565), (-22, 12), "right", C_OPUS, True),
        ("Gemini (#70, 0.636)", (0.989, 0.468), (-18, -16), "right", C_GEMINI, False),
        ("M3.1 Tho (#70, 0.626)", (0.892, 0.483), (-16, -6), "right", C_M31_DARK, False),
        ("M3.1 Auto† (#70, 0.705)", (0.763, 0.654), (0, 16), "center", C_M31_DARK, False),
    ]
    for txt, xy, ofs, ha, col, bold in annots:
        axB.annotate(
            txt, xy=xy, xytext=ofs, textcoords="offset points",
            ha=ha, va="center", fontsize=5.6, fontweight="bold" if bold else "normal",
            color=col,
            arrowprops=dict(arrowstyle="-", color="#AAAAAA", lw=0.45, shrinkA=1, shrinkB=2),
            zorder=5,
        )

    axB.set_xlim(0.55, 1.13)
    axB.set_ylim(0.40, 1.03)
    axB.set_xticks([0.6, 0.7, 0.8, 0.9, 1.0])
    axB.set_yticks([0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0])
    axB.set_xlabel("Strict cell recall")
    axB.set_ylabel("Strict cell precision")
    axB.set_title("Precision–Recall Shift on #70 Stress", loc="left", pad=8)

    handles_p = [
        Line2D([0], [0], marker="o", color="w", markerfacecolor=C_INK, markeredgecolor=C_INK, markersize=5.0, label="Filled: 5-ELN mean"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor="white", markeredgecolor=C_INK, markeredgewidth=1.0, markersize=5.0, label="Open: #70 stress (~6 mo)"),
    ]
    axB.legend(handles=handles_p, loc="upper center", bbox_to_anchor=(0.48, -0.18), ncol=2, fontsize=5.8, columnspacing=1.0)
    add_panel_label(axB, "B", x=-0.18, y=1.06)

    save_pub_figure(fig, "Fig4_reliability_pr_frontier")


def main():
    make_fig1()
    make_fig2()
    make_fig3()
    make_fig4()


if __name__ == "__main__":
    main()

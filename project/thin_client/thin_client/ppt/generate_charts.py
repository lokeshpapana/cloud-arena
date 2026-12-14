import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

OUT_DIR = r"C:\Users\rdeek\.gemini\antigravity\brain\2ca06ab3-b485-48a5-8f4f-a6b67aee8c05\scratch\charts"
os.makedirs(OUT_DIR, exist_ok=True)

WHITE = "#FFFFFF"
DARK_GREEN = "#1A473C"
MED_GREEN = "#4C796D"
LIGHT_GREEN = "#A5BDB4"
RUST = "#B85C44"
SLATE = "#5A6570"
TAN = "#DCD2C3"
DARK_GRAY = "#3C3C3C"
GRID_GRAY = "#E6E1D8"

plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["Arial", "DejaVu Sans"]
plt.rcParams["axes.edgecolor"] = "#C8C2B6"
plt.rcParams["axes.linewidth"] = 0.8

MUTATIONS = ["0%", "5%", "15%", "30%", "40%", "60%"]
X = np.arange(len(MUTATIONS))
BASELINE = 838.86

DRLE_PATCH = [0.01, 0.38, 1.12, 2.45, 3.90, 8.90]
DRLE_TRANS = [0.50, 31.80, 93.90, 205.60, 327.10, 746.60]
DRLE_COMP  = [12.10, 14.80, 18.40, 24.10, 31.50, 42.20]
DRLE_TOT   = [12.60, 46.60, 112.30, 229.70, 358.60, 788.80]

RIFD_PATCH = [0.01, 0.12, 0.28, 0.62, 1.05, 2.90]
RIFD_TRANS = [0.50, 10.10, 23.50, 52.00, 88.10, 243.30]
RIFD_COMP  = [6.20, 7.40, 8.20, 9.80, 11.20, 14.50]
RIFD_TOT   = [6.70, 17.50, 31.70, 61.80, 99.30, 257.80]


def style_ax(ax, bg=WHITE):
    ax.set_facecolor(bg)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", color=GRID_GRAY, linestyle="-", linewidth=0.7, zorder=0)
    ax.tick_params(colors=DARK_GRAY, labelsize=9.2)


# 1. Delta-RLE Chart (Slide 12)
fig, ax = plt.subplots(figsize=(5.4, 3.85), dpi=300)
fig.patch.set_facecolor(WHITE)
style_ax(ax, WHITE)

ax.bar(X, DRLE_TRANS, width=0.52, color=RUST, label="Transfer Time (ms)", zorder=3)
ax.bar(X, DRLE_COMP, width=0.52, bottom=DRLE_TRANS, color=TAN, edgecolor=DARK_GRAY, linewidth=0.4, label="Compute Time (ms)", zorder=3)
ax.axhline(BASELINE, color=SLATE, linestyle="--", linewidth=1.4, zorder=4)
ax.text(0.0, BASELINE + 22, "Full Resend Baseline: 838.86 ms", color=SLATE, fontsize=8.5, fontweight="bold")

for i, (tot, patch) in enumerate(zip(DRLE_TOT, DRLE_PATCH)):
    if i == 5:
        ax.text(i, tot + 72, f"{tot:.1f} ms\n({patch:.2f} MiB)", ha="center", va="bottom", fontsize=7.8, color=RUST, fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.2", facecolor=WHITE, edgecolor="none", alpha=0.85))
    else:
        ax.text(i, tot + 16, f"{tot:.1f} ms\n({patch:.2f} MiB)", ha="center", va="bottom", fontsize=7.8, color=DARK_GRAY, fontweight="bold")

ax.set_xticks(X)
ax.set_xticklabels(MUTATIONS, fontweight="bold")
ax.set_xlabel("State Mutation Level", fontsize=9.5, color=DARK_GRAY, labelpad=6)
ax.set_ylabel("Time (ms)", fontsize=9.5, color=DARK_GRAY)
ax.set_ylim(0, 1030)
ax.set_title("Delta-RLE: Transfer vs. Compute Across Mutation", fontsize=11, fontweight="bold", color=DARK_GREEN, pad=26, loc="left")
ax.legend(frameon=False, fontsize=8.5, ncol=2, loc="lower left", bbox_to_anchor=(-0.02, 1.00))
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, "chart_delta_rle.png"), dpi=300)
plt.close()

# 2. RIFD-DLT Chart (Slide 13)
fig, ax = plt.subplots(figsize=(5.4, 3.85), dpi=300)
fig.patch.set_facecolor(WHITE)
style_ax(ax, WHITE)

ax.bar(X, RIFD_TRANS, width=0.52, color=DARK_GREEN, label="Transfer Time (ms)", zorder=3)
ax.bar(X, RIFD_COMP, width=0.52, bottom=RIFD_TRANS, color=LIGHT_GREEN, edgecolor=DARK_GREEN, linewidth=0.4, label="Compute Time (ms)", zorder=3)
ax.axhline(BASELINE, color=SLATE, linestyle="--", linewidth=1.4, zorder=4)
ax.text(0.0, BASELINE + 22, "Full Resend Baseline: 838.86 ms", color=SLATE, fontsize=8.5, fontweight="bold")

ax.annotate(
    "Saves 581.06 ms\n(-69.3% vs baseline)",
    xy=(5, 365), xytext=(2.75, 540),
    arrowprops=dict(arrowstyle="->", color=DARK_GREEN, lw=1.3),
    fontsize=8.5, fontweight="bold", color=DARK_GREEN,
    bbox=dict(boxstyle="round,pad=0.35", facecolor="#EBF3F0", edgecolor=MED_GREEN, lw=0.8)
)

for i, (tot, patch) in enumerate(zip(RIFD_TOT, RIFD_PATCH)):
    ax.text(i, tot + 16, f"{tot:.1f} ms\n({patch:.2f} MiB)", ha="center", va="bottom", fontsize=7.8, color=DARK_GREEN, fontweight="bold")

ax.set_xticks(X)
ax.set_xticklabels(MUTATIONS, fontweight="bold")
ax.set_xlabel("State Mutation Level", fontsize=9.5, color=DARK_GRAY, labelpad=6)
ax.set_ylabel("Time (ms)", fontsize=9.5, color=DARK_GRAY)
ax.set_ylim(0, 1000)
ax.set_title("RIFD-DLT Hybrid: Stays Far Below Baseline", fontsize=11, fontweight="bold", color=DARK_GREEN, pad=26, loc="left")
ax.legend(frameon=False, fontsize=8.5, ncol=2, loc="lower left", bbox_to_anchor=(-0.02, 1.00))
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, "chart_rifd_dlt.png"), dpi=300)
plt.close()

# 3. TurboQuant Breakdown Chart (Slide 14)
fig, ax = plt.subplots(figsize=(5.6, 2.75), dpi=300)
fig.patch.set_facecolor(WHITE)
style_ax(ax, WHITE)
ax.grid(axis="y", visible=False)
ax.grid(axis="x", color=GRID_GRAY, linestyle="-", linewidth=0.7, zorder=0)

labels = ["RIFD-DLT (60%)", "Baseline (Full)", "TurboQuant (0%)", "TurboQuant (15%)", "TurboQuant (60%)"]
trans_vals = [243.3, 838.86, 352.3, 352.3, 352.3]
comp_vals  = [14.5, 0.0, 5980.0, 6110.0, 6420.0]
y_pos = np.arange(len(labels))

ax.barh(y_pos, trans_vals, height=0.54, color=MED_GREEN, label="Transfer Time (ms)", zorder=3)
ax.barh(y_pos, comp_vals, left=trans_vals, height=0.54, color=RUST, label="Compute Time (ms)", zorder=3)

for i, (tr, cp) in enumerate(zip(trans_vals, comp_vals)):
    tot = tr + cp
    col = DARK_GREEN if i == 0 else (SLATE if i == 1 else RUST)
    ax.text(tot + 110, i, f"{tot:,.1f} ms" if i != 1 else "838.86 ms", va="center", ha="left", fontsize=8.5, fontweight="bold", color=col)

ax.set_yticks(y_pos)
ax.set_yticklabels(labels, fontsize=8.8, fontweight="bold", color=DARK_GRAY)
ax.invert_yaxis()
ax.set_xlabel("Total End-to-End Time (ms)", fontsize=9, color=DARK_GRAY)
ax.set_xlim(0, 8250)
ax.set_title("Compute Overhead (~6 s) Swamps 4.20 MiB Patch", fontsize=10.5, fontweight="bold", color=DARK_GREEN, pad=10, loc="left")
ax.legend(frameon=False, fontsize=8.4, loc="upper right")
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, "chart_turboquant.png"), dpi=300)
plt.close()

# 4. Comparative Curves across Mutation Levels (Slide 15 Left)
fig, ax = plt.subplots(figsize=(4.8, 3.95), dpi=300)
fig.patch.set_facecolor(WHITE)
style_ax(ax, WHITE)

ax.plot(X, [BASELINE]*len(X), color=SLATE, linestyle="--", linewidth=2.0, marker="s", markersize=4.5, label="Full Resend (838.86 ms)", zorder=3)
ax.plot(X, DRLE_TOT, color=RUST, linewidth=2.4, marker="o", markersize=5.5, label="Delta-RLE", zorder=4)
ax.plot(X, RIFD_TOT, color=DARK_GREEN, linewidth=2.6, marker="o", markersize=6.0, label="RIFD-DLT (Winner)", zorder=5)

ax.text(4.78, 768, "788.8 ms", ha="right", fontsize=8.5, fontweight="bold", color=RUST)
ax.text(4.95, 257.8 + 34, "257.8 ms", ha="right", fontsize=8.8, fontweight="bold", color=DARK_GREEN)
ax.text(2.5, 862, "Full Resend Baseline: 838.86 ms", ha="center", fontsize=8.0, fontweight="bold", color=SLATE)

ax.text(
    0.04, 0.56,
    "Off the chart:\nTurboQuant = 6,332.3-6,772.3 ms\n(~7.5-8.1x slower than baseline)",
    transform=ax.transAxes, fontsize=7.9, color=RUST, fontweight="bold",
    bbox=dict(boxstyle="round,pad=0.38", facecolor="#FDF3F0", edgecolor=RUST, lw=0.9)
)

ax.set_xticks(X)
ax.set_xticklabels(MUTATIONS, fontweight="bold")
ax.set_xlabel("Mutation Level", fontsize=9.5, color=DARK_GRAY)
ax.set_ylabel("Total Time per Update (ms)", fontsize=9.5, color=DARK_GRAY)
ax.set_ylim(0, 960)
ax.set_title("Total Time vs. Mutation (0%-60%)", fontsize=10.5, fontweight="bold", color=DARK_GREEN, pad=28, loc="left")
ax.legend(frameon=False, fontsize=8.0, ncol=2, loc="lower left", bbox_to_anchor=(-0.02, 1.00))
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, "chart_comparative_curves.png"), dpi=300)
plt.close()

# 5. 60% Mutation Transfer + Compute Breakdown (Slide 15 Right Top)
fig, ax = plt.subplots(figsize=(4.8, 2.45), dpi=300)
fig.patch.set_facecolor(WHITE)
style_ax(ax, WHITE)
ax.grid(axis="y", visible=False)
ax.grid(axis="x", color=GRID_GRAY, linestyle="-", linewidth=0.7, zorder=0)

techs = ["RIFD-DLT", "Delta-RLE", "Full Resend", "TurboQuant*"]
t_vals = [243.3, 746.6, 838.86, 352.3]
c_vals = [14.5, 42.2, 0.0, 560.0]
y_idx = np.arange(len(techs))

ax.barh(y_idx[:3], t_vals[:3], height=0.52, color=MED_GREEN, zorder=3)
ax.barh(y_idx[:3], c_vals[:3], left=t_vals[:3], height=0.52, color=TAN, edgecolor=DARK_GRAY, linewidth=0.4, zorder=3)
ax.barh([2], [838.86], height=0.52, color=SLATE, zorder=3)

ax.barh([3], [352.3], height=0.52, color=MED_GREEN, zorder=3)
ax.barh([3], [540.0], left=[352.3], height=0.52, color=RUST, hatch="///", edgecolor=WHITE, zorder=3)
ax.text(352.3 + 540.0 + 22, 3, "6,772.3 ms (6,420 ms compute)", va="center", ha="left", fontsize=7.8, fontweight="bold", color=RUST)

ax.text(257.8 + 22, 0, "257.8 ms (-69.3%)", va="center", fontsize=8.2, fontweight="bold", color=DARK_GREEN)
ax.text(788.8 + 22, 1, "788.8 ms (-6.0%)", va="center", fontsize=8.2, fontweight="bold", color=RUST)
ax.text(838.86 + 22, 2, "838.86 ms (Baseline)", va="center", fontsize=8.2, fontweight="bold", color=SLATE)

ax.set_yticks(y_idx)
ax.set_yticklabels(techs, fontsize=8.5, fontweight="bold", color=DARK_GRAY)
ax.invert_yaxis()
ax.set_xlim(0, 1680)
ax.set_xlabel("Latency at 60% Mutation (ms) [*TurboQuant bar broken]", fontsize=7.6, color=DARK_GRAY)
ax.set_title("60% Mutation: Transfer + Compute Split", fontsize=10, fontweight="bold", color=DARK_GREEN, pad=22, loc="left")

p_tr = mpatches.Patch(color=MED_GREEN, label="Transfer (ms)")
p_cp = mpatches.Patch(facecolor=TAN, edgecolor=DARK_GRAY, linewidth=0.4, label="Compute (ms)")
p_tq = mpatches.Patch(facecolor=RUST, hatch="///", edgecolor=WHITE, label="TQ Compute (6,420 ms)")
ax.legend(handles=[p_tr, p_cp, p_tq], frameon=False, fontsize=7.5, ncol=3, loc="lower left", bbox_to_anchor=(-0.02, 1.00))

plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, "chart_60pct_breakdown.png"), dpi=300)
plt.close()

print("Regenerated all 5 charts cleanly.")

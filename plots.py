"""
plots.py - makes report figures from the results folders.   [AI-written support code]
Run evaluate.py first (and evaluate.py --sensor-missing 0.2 --out results_missing20
for figure 3).   python plots.py
Add your own caption in the report for every figure.
"""
import os
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# one fixed colour per policy, used in every figure
COLORS = {"AquaWise": "#257de0", "B2_rules": "#f47230", "B3_mdp_no_bn": "#00b894",
          "B1_fixed": "#f2a600", "Oracle": "#ee7fac"}
ORDER = ["B1_fixed", "B2_rules", "B3_mdp_no_bn", "AquaWise", "Oracle"]
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#999999", "axes.grid": True, "grid.color": "#e6e6e6",
                     "grid.linewidth": 0.6, "axes.axisbelow": True, "legend.frameon": False})

s = pd.read_csv("results/summary.csv")
os.makedirs("results/figures", exist_ok=True)
scenarios = list(dict.fromkeys(s.scenario))
noises = ["none", "low", "high"]


def top_legend(fig, ax):
    """One legend row above the panels, so it never covers a line."""
    h, l = ax.get_legend_handles_labels()
    fig.legend(h, l, fontsize=7, ncol=len(l), loc="upper center", frameon=False)
    fig.tight_layout(rect=(0, 0, 1, 0.9))


def save(fig, name):
    if not fig.legends:
        fig.tight_layout()
    fig.savefig(f"results/figures/{name}.png", dpi=200)
    fig.savefig(f"results/figures/{name}.pdf")
    plt.close(fig)


def line(ax, x, y, p):
    ax.plot(x, y, marker="o", markersize=5, linewidth=2, color=COLORS[p], label=p,
            linestyle="--" if p == "Oracle" else "-")


# Figure 1: water used per policy and scenario (averaged over noise levels)
fig, ax = plt.subplots(figsize=(7, 3.4))
w = 0.8 / len(ORDER)
for i, p in enumerate(ORDER):
    vals = [s[(s.policy == p) & (s.scenario == sc)].water_mm.mean() for sc in scenarios]
    ax.bar([k + i * w for k in range(len(scenarios))], vals, w * 0.9, label=p, color=COLORS[p])
ax.set_xticks([k + 0.4 - w / 2 for k in range(len(scenarios))])
ax.set_xticklabels(scenarios)
ax.set_ylabel("water used per season (mm)")
ax.grid(axis="x", visible=False)
ax.legend(fontsize=7, ncol=5, loc="upper center", bbox_to_anchor=(0.5, 1.12))
save(fig, "water_used")

# Figure 2: days in optimal band as sensor noise grows
fig, axes = plt.subplots(1, len(scenarios), figsize=(9, 3.3), sharey=True)
for ax, sc in zip(axes, scenarios):
    for p in ORDER:
        d = s[(s.policy == p) & (s.scenario == sc)].set_index("noise").reindex(noises)
        line(ax, noises, d.in_band_pct, p)
    ax.set_title(sc)
    ax.set_xlabel("noise level")
axes[0].set_ylabel("days in optimal band (%)")
top_legend(fig, axes[0])
save(fig, "in_band_vs_noise")

# Figure 3: season cost (the MDP objective) as noise grows, normal vs 20 % missing sensor
if os.path.exists("results_missing20/summary.csv"):
    m = pd.read_csv("results_missing20/summary.csv")
    fig, axes = plt.subplots(1, 2, figsize=(8, 3.3), sharey=True)
    for ax, (df, title) in zip(axes, [(s, "sensor always present"),
                                      (m, "difficult case: 20 % sensor readings missing")]):
        for p in ORDER:
            d = df[df.policy == p].groupby("noise").season_cost.mean().reindex(noises)
            line(ax, noises, d.values, p)
        ax.set_yscale("log")
        ax.set_title(title, fontsize=9)
        ax.set_xlabel("noise level")
    axes[0].set_ylabel("cost per season\n(log scale, lower is better)")
    top_legend(fig, axes[0])
    save(fig, "cost_vs_noise")

print("Saved figures to results/figures/")

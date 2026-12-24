"""
SaaSFlow India - Generates 5 executive-grade PNG charts in INR (Lakhs / Crores)
from docs/saas_analysis_summary.json into assets/ for the GitHub README.
"""

from pathlib import Path
import json
import numpy as np
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
DATA_JSON = ROOT / "docs" / "saas_analysis_summary.json"
ASSETS = ROOT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

data = json.loads(DATA_JSON.read_text(encoding="utf-8"))

BG = "#F6F7F9"
CARD = "#FFFFFF"
BLUE = "#1D4ED8"
TEAL = "#0F766E"
SLATE = "#64748B"
GREEN = "#107C41"
AMBER = "#D97706"
RED = "#C81E1E"
DARK = "#0F172A"
GRID = "#E2E8F0"

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "axes.facecolor": CARD,
        "figure.facecolor": BG,
        "axes.edgecolor": GRID,
        "axes.labelcolor": "#334155",
        "xtick.color": "#475569",
        "ytick.color": "#475569",
        "text.color": DARK,
        "axes.grid": True,
        "grid.color": GRID,
        "grid.linewidth": 0.6,
        "grid.alpha": 0.8,
    }
)


def fmt_lakh(v_inr: float) -> str:
    lakh = abs(v_inr) / 1e5
    if lakh >= 100:
        return f"₹{lakh/100:.2f} Cr"
    return f"₹{lakh:.1f} L"


# ------------------------------------------------------------------
# 1. MRR Bridge Waterfall (INR Lakhs) + Monthly Ending MRR vs Target
# ------------------------------------------------------------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.6, 4.9), gridspec_kw={"width_ratios": [1.2, 1.3]})
br = data["bridge"]
sb = br["starting_base"] / 1e5
nw = br["new_mrr"] / 1e5
ex = br["expansion_mrr"] / 1e5
co = br["contraction_mrr"] / 1e5
ch = br["churned_mrr"] / 1e5
en = br["dec_2025_mrr"] / 1e5

labels = ["Start Base\nJan '24", "New\nMRR", "Expansion\nMRR", "Contraction\nMRR", "Churned\nMRR", "Ending MRR\nDec '25"]
run1 = sb
run2 = run1 + nw
run3 = run2 + ex
run4 = run3 + co
bottoms = [0, run1, run2, run4, run4 + ch, 0]
heights = [sb, nw, ex, abs(co), abs(ch), en]
colors = [SLATE, GREEN, TEAL, AMBER, RED, BLUE]
bars = ax1.bar(labels, heights, bottom=bottoms, color=colors, width=0.62, edgecolor=CARD, linewidth=1)
texts = [
    fmt_lakh(br["starting_base"]),
    "+" + fmt_lakh(br["new_mrr"]),
    "+" + fmt_lakh(br["expansion_mrr"]),
    "−" + fmt_lakh(br["contraction_mrr"]),
    "−" + fmt_lakh(br["churned_mrr"]),
    fmt_lakh(br["dec_2025_mrr"]),
]
for b, bot, h, t in zip(bars, bottoms, heights, texts):
    ax1.text(b.get_x() + b.get_width() / 2, bot + h + 3.0, t, ha="center", va="bottom", fontsize=7.6, fontweight="bold")
ax1.set_ylim(0, max(run3, en) * 1.18)
ax1.set_ylabel("MRR (INR Lakhs, excl. GST)")
ax1.set_title("MRR Bridge Waterfall (Diff = ₹0.00)", fontweight="bold", pad=10)
ax1.tick_params(axis="x", labelsize=8)
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)
ax1.grid(axis="x", visible=False)

monthly = data["monthly"]
xs = np.arange(len(monthly))
m_labels = [m["billing_month"][2:7] for m in monthly]
m_act = [m["ending_mrr"] / 1e5 for m in monthly]
m_tgt = [m["target_mrr"] / 1e5 for m in monthly]
ax2.plot(xs, m_tgt, linestyle="--", color=SLATE, linewidth=1.8, label="Target MRR")
ax2.plot(xs, m_act, marker="o", markersize=4, color=BLUE, linewidth=2.4, label="Actual Ending MRR")
ax2.fill_between(xs, m_act, color=BLUE, alpha=0.07)
ax2.set_xticks(xs[::3])
ax2.set_xticklabels(m_labels[::3], fontsize=8.2)
ax2.set_ylabel("MRR (INR Lakhs)")
ax2.set_title("Monthly Ending MRR vs. Target (2024–2025)", fontweight="bold", pad=10)
ax2.legend(frameon=True, facecolor=CARD, edgecolor=GRID, loc="upper left")
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_visible(False)

fig.suptitle("SaaSFlow India — Executive MRR Movement & Targets (INR)", fontsize=13.5, fontweight="bold", y=1.01)
fig.tight_layout()
fig.savefig(ASSETS / "page1_mrr_bridge.png", dpi=160, bbox_inches="tight")
plt.close(fig)

# ------------------------------------------------------------------
# 2. Triangular Cohort Retention Heatmap (2024 Cohorts, Months 0-12)
# ------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(11.5, 5.4))
cohorts = data["cohorts"]
c_months = sorted(list({c["cohort_month"] for c in cohorts}))
ages = list(range(0, 13))
mat = np.full((len(c_months), len(ages)), np.nan)
c_sizes = {}
for c in cohorts:
    i = c_months.index(c["cohort_month"])
    j = c["cohort_age"]
    if 0 <= j <= 12:
        mat[i, j] = c["retention_pct"]
    if j == 0:
        c_sizes[c["cohort_month"]] = c["cohort_size"]

im = ax.imshow(mat, cmap="Blues", vmin=45, vmax=100, aspect="auto")
ax.set_xticks(np.arange(len(ages)))
ax.set_xticklabels([f"M{a}" for a in ages], fontsize=8.8, fontweight="semibold")
ax.set_yticks(np.arange(len(c_months)))
ax.set_yticklabels([f"{m} (n={c_sizes.get(m,0)})" for m in c_months], fontsize=8.5)
for i in range(len(c_months)):
    for j in range(len(ages)):
        val = mat[i, j]
        if not np.isnan(val):
            tc = "white" if val >= 78 else DARK
            ax.text(j, i, f"{val:.0f}%", ha="center", va="center", color=tc, fontsize=7.8, fontweight="semibold")
ax.set_xlabel("Cohort Age (Months Since Signup)")
ax.set_title("2024 Indian B2B Cohort Logo Retention Heatmap (% Active)", fontweight="bold", pad=12)
ax.grid(False)
cbar = fig.colorbar(im, ax=ax, fraction=0.025, pad=0.02)
cbar.set_label("Retention %")
fig.tight_layout()
fig.savefig(ASSETS / "page2_cohort_retention.png", dpi=160, bbox_inches="tight")
plt.close(fig)

# ------------------------------------------------------------------
# 3. Churn Reasons Pareto (INR Lakhs) + Feature Adoption
# ------------------------------------------------------------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 4.7), gridspec_kw={"width_ratios": [1.2, 1]})
cr = data["churn_reasons"][::-1]
cr_names = [r["churn_reason"] for r in cr]
cr_vals = [r["lost_mrr"] / 1e5 for r in cr]
bars = ax1.barh(cr_names, cr_vals, color=RED, alpha=0.82, height=0.58)
for b, r in zip(bars, cr):
    ax1.text(b.get_width() + 0.35, b.get_y() + b.get_height() / 2, f"₹{b.get_width():.1f}L ({r['share_pct']:.0f}%)", va="center", fontsize=8.1, fontweight="bold")
ax1.set_xlim(0, max(cr_vals) * 1.38)
ax1.set_xlabel("Lost MRR (INR Lakhs)")
ax1.set_title("Churned MRR by Stated Reason", fontweight="bold", pad=10)
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)
ax1.grid(axis="y", visible=False)

sigs = data["usage_signals"]
s_names = [s["mrr_movement_type"] for s in sigs]
s_adopt = [s["avg_adoption_pct"] for s in sigs]
s_colors = [RED, AMBER, BLUE, GREEN]
bars2 = ax2.bar(s_names, s_adopt, color=s_colors, width=0.56)
for b, s in zip(bars2, sigs):
    ax2.text(b.get_x() + b.get_width() / 2, b.get_height() + 2, f"{s['avg_adoption_pct']:.1f}%\n({s['avg_active_days']:.1f} days)", ha="center", va="bottom", fontsize=8, fontweight="bold")
ax2.set_ylim(0, 108)
ax2.set_ylabel("Avg Feature Adoption %")
ax2.set_title("Product Adoption & Active Days by Outcome", fontweight="bold", pad=10)
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_visible(False)
ax2.grid(axis="x", visible=False)

fig.suptitle("SaaSFlow India — Churn Drivers & Early Risk Indicators", fontsize=13.5, fontweight="bold", y=1.01)
fig.tight_layout()
fig.savefig(ASSETS / "page3_churn_drivers.png", dpi=160, bbox_inches="tight")
plt.close(fig)

# ------------------------------------------------------------------
# 4. Plan Tier Unit Economics (INR Tiers: Starter / Pro / Enterprise)
# ------------------------------------------------------------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.4))
plans = data["plans"]
p_labels = ["Starter\n(₹2,999/mo)", "Pro\n(₹11,999/mo)", "Enterprise\n(₹49,999/mo)"]
p_nrr = [p["nrr_monthly_avg_pct"] for p in plans]
p_churn = [p["monthly_logo_churn_pct"] for p in plans]

b1 = ax1.bar(p_labels, p_nrr, color=[AMBER, BLUE, GREEN], width=0.52)
ax1.axhline(100, color=DARK, linestyle="--", linewidth=1.1, label="100% Net Retention")
for b, v in zip(b1, p_nrr):
    ax1.text(b.get_x() + b.get_width() / 2, v + 0.45 if v > 99 else v + 0.3, f"{v:.2f}%", ha="center", va="bottom", fontsize=9, fontweight="bold")
ax1.set_ylim(min(p_nrr) - 4, max(p_nrr) + 2.8)
ax1.set_ylabel("Avg Monthly NRR %")
ax1.set_title("Net Revenue Retention % by Plan Tier", fontweight="bold", pad=10)
ax1.legend(loc="lower right", frameon=True, facecolor=CARD, edgecolor=GRID)
ax1.spines["top"].set_visible(False)
ax1.spines["right"].set_visible(False)
ax1.grid(axis="x", visible=False)

b2 = ax2.bar(p_labels, p_churn, color=[RED, AMBER, TEAL], width=0.52)
for b, v in zip(b2, p_churn):
    ax2.text(b.get_x() + b.get_width() / 2, v + 0.14, f"{v:.2f}%", ha="center", va="bottom", fontsize=9, fontweight="bold")
ax2.set_ylim(0, max(p_churn) * 1.28)
ax2.set_ylabel("Avg Monthly Logo Churn %")
ax2.set_title("Monthly Logo Churn Rate by Plan Tier", fontweight="bold", pad=10)
ax2.spines["top"].set_visible(False)
ax2.spines["right"].set_visible(False)
ax2.grid(axis="x", visible=False)

fig.suptitle("SaaSFlow India — Plan Tier Unit Economics", fontsize=13.5, fontweight="bold", y=1.01)
fig.tight_layout()
fig.savefig(ASSETS / "page4_plan_tier_nrr.png", dpi=160, bbox_inches="tight")
plt.close(fig)

# ------------------------------------------------------------------
# 5. Data Model Optimization
# ------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(7.2, 3.8))
opt = data["optimization"]
o_labels = [f"Flattened Join\n({opt['flat_cols']} cols)", "6 Normalized CSVs\n(Tableau Relationships)"]
o_vals = [opt["flat_csv_mb"], opt["rel_csv_mb"]]
bars = ax.bar(o_labels, o_vals, color=[SLATE, BLUE], width=0.48)
for b, v, pct in zip(bars, o_vals, [0, opt["size_reduction_pct"]]):
    txt = f"{v:.2f} MB" if pct == 0 else f"{v:.2f} MB\n(−{pct:.1f}%)"
    ax.text(b.get_x() + b.get_width() / 2, v + 0.08, txt, ha="center", va="bottom", fontsize=9.5, fontweight="bold")
ax.set_ylim(0, max(o_vals) * 1.28)
ax.set_ylabel("Measured CSV Footprint (MB)")
ax.set_title("Measured Model Footprint: Flat Join vs. Relationships", fontweight="bold", pad=10)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.grid(axis="x", visible=False)
fig.tight_layout()
fig.savefig(ASSETS / "data_model_optimization.png", dpi=160, bbox_inches="tight")
plt.close(fig)

print("All 5 SaaSFlow India PNG charts saved to:", ASSETS)

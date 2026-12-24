"""
SaaSFlow India - B2B SaaS Revenue, Churn & Cohort Data Generator (Tableau + SQL)
Localized for the Indian B2B SaaS market (INR pricing, Indian regions & hubs,
realistic startup/SMB/enterprise unit economics).

Creates 6 clean relational CSV tables (2024-01 to 2025-12) ready for Tableau
Relationships ("Noodle") modeling, LOD expressions, MRR Bridge, Cohort Retention,
and Account Health Drill-Through.
"""

from pathlib import Path
import numpy as np
import pandas as pd

SEED = 108
rng = np.random.default_rng(SEED)

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

months = pd.date_range("2024-01-01", "2025-12-01", freq="MS")

# ---------------------------------------------------------------------------
# 1. Accounts (1,200 Indian B2B SaaS Accounts)
# ---------------------------------------------------------------------------
n_accounts = 1200
industries = ["FinTech", "D2C / E-Commerce", "HealthTech", "EdTech", "Logistics", "Manufacturing"]
# Major Indian SaaS buying regions
regions = ["South (BLR/HYD/CHN)", "West (MUM/PNQ/AHM)", "North (Delhi NCR)", "East (KOL/BBI)", "Central (BPL/IDR)"]
region_weights = [0.34, 0.28, 0.22, 0.09, 0.07]
channels = ["Inbound SEO", "Outbound Sales", "CA / Partner Referral", "Product-Led Trial"]

signup_probs = np.linspace(1.6, 0.7, len(months))
signup_probs /= signup_probs.sum()
# Seed ~28% of accounts before 2024-01 so Month 1 already has Starting MRR
initial_pool = int(n_accounts * 0.28)
later_signups = rng.choice(months, size=n_accounts - initial_pool, p=signup_probs)
signup_months = np.concatenate([np.repeat(pd.Timestamp("2023-10-01"), initial_pool), pd.to_datetime(later_signups)])

plan_tiers = rng.choice(["Starter", "Pro", "Enterprise"], size=n_accounts, p=[0.48, 0.37, 0.15])
# Realistic Indian B2B SaaS monthly pricing (INR excl. GST)
plan_base_mrr = {"Starter": 2999.0, "Pro": 11999.0, "Enterprise": 49999.0}
plan_churn_prob = {"Starter": 0.055, "Pro": 0.028, "Enterprise": 0.012}

accounts_df = pd.DataFrame(
    {
        "account_id": [f"ACC-{i:04d}" for i in range(1, n_accounts + 1)],
        "company_name": [f"Client_{i:04d}" for i in range(1, n_accounts + 1)],
        "industry": rng.choice(industries, size=n_accounts),
        "region": rng.choice(regions, size=n_accounts, p=region_weights),
        "acquisition_channel": rng.choice(channels, size=n_accounts, p=[0.30, 0.24, 0.18, 0.28]),
        "initial_plan": plan_tiers,
        "signup_month": pd.to_datetime(signup_months).strftime("%Y-%m-%d"),
    }
)
accounts_df.to_csv(RAW_DIR / "accounts.csv", index=False)

# ---------------------------------------------------------------------------
# 2. Simulate Monthly Billing (MRR Movement), Usage & Support Tickets
# ---------------------------------------------------------------------------
billing_rows = []
usage_rows = []
ticket_rows = []
subs_rows = []

churn_reasons = ["Low Product Adoption", "Budget Cuts", "Switched to Competitor", "Missing GST / Local Features", "Poor Support"]

for _, acc in accounts_df.iterrows():
    aid = acc["account_id"]
    plan = acc["initial_plan"]
    s_month = pd.Timestamp(acc["signup_month"])
    mrr = float(plan_base_mrr[plan])
    seats = {"Starter": 3, "Pro": 12, "Enterprise": 45}[plan]
    contract = "Annual" if plan == "Enterprise" else rng.choice(["Monthly", "Annual"], p=[0.72, 0.28])
    active = True
    churn_dt = None
    prev_mrr = 0.0

    for m in months:
        if m < s_month:
            continue
        if not active:
            break

        if s_month < pd.Timestamp("2024-01-01") and m == pd.Timestamp("2024-01-01"):
            movement = "Starting Base"
            prev_mrr = mrr
            churn_flag = 0
            churn_reason = None
            ending_mrr = mrr
        elif m == s_month:
            movement = "New"
            prev_mrr = 0.0
            churn_flag = 0
            churn_reason = None
            ending_mrr = mrr
        else:
            prev_mrr = mrr
            roll = rng.random()
            c_prob = plan_churn_prob[plan] * (1.25 if contract == "Monthly" else 0.65)
            if m >= pd.Timestamp("2025-05-01") and plan == "Starter":
                c_prob *= 1.25

            if roll < c_prob:
                movement = "Churned"
                ending_mrr = 0.0
                churn_flag = 1
                churn_reason = rng.choice(churn_reasons, p=[0.34, 0.22, 0.20, 0.14, 0.10])
                active = False
                churn_dt = m
            elif roll < c_prob + 0.055:
                movement = "Expansion"
                upgrade = float(np.round(mrr * rng.uniform(0.18, 0.45) / 100) * 100)
                ending_mrr = mrr + max(500.0, upgrade)
                seats += int(rng.integers(2, 10))
                churn_flag = 0
                churn_reason = None
            elif roll < c_prob + 0.080:
                movement = "Contraction"
                drop = float(np.round(mrr * rng.uniform(0.15, 0.30) / 100) * 100)
                ending_mrr = max(1499.0, mrr - max(400.0, drop))
                seats = max(1, seats - int(rng.integers(1, 5)))
                churn_flag = 0
                churn_reason = None
            else:
                movement = "Retained"
                ending_mrr = mrr
                churn_flag = 0
                churn_reason = None

        mrr = ending_mrr
        m_str = m.strftime("%Y-%m-%d")

        if movement == "Churned":
            active_days = int(rng.integers(0, 7))
            adoption_pct = round(float(rng.uniform(8, 34)), 1)
            ticket_cnt = int(rng.integers(1, 6))
            csat = round(float(rng.uniform(1.8, 3.6)), 1)
        elif movement == "Expansion":
            active_days = int(rng.integers(18, 28))
            adoption_pct = round(float(rng.uniform(68, 97)), 1)
            ticket_cnt = int(rng.integers(0, 3))
            csat = round(float(rng.uniform(4.1, 5.0)), 1)
        else:
            active_days = int(rng.integers(7, 25))
            adoption_pct = round(float(rng.uniform(35, 88)), 1)
            ticket_cnt = int(rng.choice([0, 0, 1, 2, 3], p=[0.42, 0.25, 0.18, 0.10, 0.05]))
            csat = round(float(rng.uniform(3.2, 4.9)), 1)

        billing_rows.append(
            {
                "account_id": aid,
                "billing_month": m_str,
                "plan_tier": plan,
                "prev_mrr": round(prev_mrr, 2),
                "ending_mrr": round(ending_mrr, 2),
                "mrr_change": round(ending_mrr - prev_mrr, 2),
                "mrr_movement_type": movement,
                "is_churned": churn_flag,
                "churn_reason": churn_reason,
            }
        )

        usage_rows.append(
            {
                "account_id": aid,
                "usage_month": m_str,
                "active_days": active_days,
                "feature_adoption_pct": adoption_pct,
                "logins": int(active_days * rng.uniform(1.5, 4.8)),
            }
        )

        ticket_rows.append(
            {
                "account_id": aid,
                "ticket_month": m_str,
                "tickets_opened": ticket_cnt,
                "high_severity_tickets": int(min(ticket_cnt, rng.choice([0, 0, 1, 2], p=[0.65, 0.15, 0.15, 0.05]))),
                "avg_resolution_hrs": round(float(rng.uniform(2.5, 48.0 if ticket_cnt > 2 else 22.0)), 1) if ticket_cnt > 0 else 0.0,
                "csat_score": csat if ticket_cnt > 0 else None,
            }
        )

    subs_rows.append(
        {
            "account_id": aid,
            "current_plan": plan,
            "contract_type": contract,
            "seats": seats,
            "status": "Active" if active else "Churned",
            "churn_month": churn_dt.strftime("%Y-%m-%d") if churn_dt is not None else None,
            "latest_mrr": round(prev_mrr if not active else mrr, 2),
        }
    )

billing_df = pd.DataFrame(billing_rows)
usage_df = pd.DataFrame(usage_rows)
tickets_df = pd.DataFrame(ticket_rows)
subs_df = pd.DataFrame(subs_rows)

billing_df.to_csv(RAW_DIR / "monthly_billing.csv", index=False)
usage_df.to_csv(RAW_DIR / "product_usage.csv", index=False)
tickets_df.to_csv(RAW_DIR / "support_tickets.csv", index=False)
subs_df.to_csv(RAW_DIR / "subscriptions.csv", index=False)

# ---------------------------------------------------------------------------
# 3. Revenue Targets by Month x Plan Tier (INR)
# ---------------------------------------------------------------------------
mrr_by_mp = billing_df.groupby(["billing_month", "plan_tier"], as_index=False)["ending_mrr"].sum()
plan_target_mult = {"Starter": 1.03, "Pro": 0.98, "Enterprise": 0.97}
mrr_by_mp["target_mrr"] = mrr_by_mp.apply(
    lambda r: round(r["ending_mrr"] * plan_target_mult[r["plan_tier"]] * rng.uniform(0.96, 1.05), -3), axis=1
)
mrr_by_mp["target_nrr_pct"] = mrr_by_mp["plan_tier"].map({"Starter": 92.0, "Pro": 103.0, "Enterprise": 108.0})
mrr_by_mp[["billing_month", "plan_tier", "target_mrr", "target_nrr_pct"]].rename(
    columns={"billing_month": "target_month"}
).to_csv(RAW_DIR / "revenue_targets.csv", index=False)

# ---------------------------------------------------------------------------
# 4. Ground-Truth MRR Reconciliation Summary (INR)
# ---------------------------------------------------------------------------
start_base = billing_df[billing_df["mrr_movement_type"] == "Starting Base"]["ending_mrr"].sum()
new_mrr = billing_df[billing_df["mrr_movement_type"] == "New"]["mrr_change"].sum()
exp_mrr = billing_df[billing_df["mrr_movement_type"] == "Expansion"]["mrr_change"].sum()
con_mrr = billing_df[billing_df["mrr_movement_type"] == "Contraction"]["mrr_change"].sum()
ch_mrr = billing_df[billing_df["mrr_movement_type"] == "Churned"]["mrr_change"].sum()
dec_2025_mrr = billing_df[billing_df["billing_month"] == "2025-12-01"]["ending_mrr"].sum()
bridge_check = start_base + new_mrr + exp_mrr + con_mrr + ch_mrr

docs_dir = BASE_DIR.parent / "docs"
docs_dir.mkdir(parents=True, exist_ok=True)
summary = f"""# Expected SaaSFlow India Metrics (Tableau Reconciliation)

Verify your Tableau **Relationships**, **LODs**, and **MRR Bridge** against these exact INR figures:

| Metric | Value (INR) |
|---|---|
| Total Accounts | {len(accounts_df):,} |
| Monthly Billing Rows | {len(billing_df):,} |
| Starting Base MRR (Jan 2024) | ₹{start_base:,.2f} |
| + New MRR (2024–2025) | ₹{new_mrr:,.2f} |
| + Expansion MRR | ₹{exp_mrr:,.2f} |
| − Contraction MRR | ₹{abs(con_mrr):,.2f} |
| − Churned MRR | ₹{abs(ch_mrr):,.2f} |
| **Bridge Ending MRR (Check)** | **₹{bridge_check:,.2f}** |
| **Actual Dec 2025 Ending MRR** | **₹{dec_2025_mrr:,.2f}** |
| **Bridge Difference** | **₹{bridge_check - dec_2025_mrr:,.2f}** |
"""
(docs_dir / "expected_saas_metrics.md").write_text(summary, encoding="utf-8")

print("SaaSFlow India data generated successfully!")
print(f"Accounts: {len(accounts_df)} | Billing rows: {len(billing_df)} | Dec 2025 MRR: INR {dec_2025_mrr:,.2f} | Bridge diff: INR {bridge_check - dec_2025_mrr:,.2f}")

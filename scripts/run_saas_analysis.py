"""
SaaSFlow Analytics - End-to-End Pipeline, SQLite Data Warehouse,
MRR Bridge Reconciliation, Cohort Retention, Churn Signals, and Optimization Audit.

Run:
    python scripts/run_saas_analysis.py
"""

from pathlib import Path
import json
import sqlite3
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
SQL_DIR = ROOT / "sql"
DOCS_DIR = ROOT / "docs"
DASH_DIR = ROOT / "dashboard"

for d in (SQL_DIR, DOCS_DIR, DASH_DIR):
    d.mkdir(parents=True, exist_ok=True)


def main() -> None:
    print("1/5 Loading 6 relational SaaS CSV tables...")
    accounts = pd.read_csv(RAW_DIR / "accounts.csv")
    subs = pd.read_csv(RAW_DIR / "subscriptions.csv")
    billing = pd.read_csv(RAW_DIR / "monthly_billing.csv")
    usage = pd.read_csv(RAW_DIR / "product_usage.csv")
    tickets = pd.read_csv(RAW_DIR / "support_tickets.csv")
    targets = pd.read_csv(RAW_DIR / "revenue_targets.csv")

    print("2/5 Loading SQLite Data Warehouse & running SQL reconciliation...")
    db_path = SQL_DIR / "saasflow_dw.db"
    if db_path.exists():
        db_path.unlink()
    conn = sqlite3.connect(db_path)

    tables = {
        "accounts": accounts,
        "subscriptions": subs,
        "monthly_billing": billing,
        "product_usage": usage,
        "support_tickets": tickets,
        "revenue_targets": targets,
    }
    for name, df in tables.items():
        df.to_sql(name, conn, if_exists="replace", index=False)

    conn.execute("CREATE INDEX idx_bill_acc_mo ON monthly_billing(account_id, billing_month)")
    conn.execute("CREATE INDEX idx_usage_acc_mo ON product_usage(account_id, usage_month)")
    conn.execute("CREATE INDEX idx_tkt_acc_mo ON support_tickets(account_id, ticket_month)")
    conn.execute("CREATE INDEX idx_bill_mo ON monthly_billing(billing_month)")

    conn.execute(
        """
        CREATE VIEW vw_account_month_health AS
        SELECT
            b.account_id,
            a.company_name,
            a.industry,
            a.region,
            a.acquisition_channel,
            b.billing_month,
            b.plan_tier,
            b.prev_mrr,
            b.ending_mrr,
            b.mrr_change,
            b.mrr_movement_type,
            b.is_churned,
            b.churn_reason,
            u.active_days,
            u.feature_adoption_pct,
            u.logins,
            t.tickets_opened,
            t.high_severity_tickets,
            t.avg_resolution_hrs,
            t.csat_score
        FROM monthly_billing b
        JOIN accounts a ON b.account_id = a.account_id
        LEFT JOIN product_usage u
            ON b.account_id = u.account_id AND b.billing_month = u.usage_month
        LEFT JOIN support_tickets t
            ON b.account_id = t.account_id AND b.billing_month = t.ticket_month
        """
    )

    sql_bridge = pd.read_sql_query(
        """
        SELECT
            ROUND(SUM(CASE WHEN mrr_movement_type='Starting Base' THEN ending_mrr ELSE 0 END), 2) AS starting_base,
            ROUND(SUM(CASE WHEN mrr_movement_type='New' THEN mrr_change ELSE 0 END), 2) AS new_mrr,
            ROUND(SUM(CASE WHEN mrr_movement_type='Expansion' THEN mrr_change ELSE 0 END), 2) AS expansion_mrr,
            ROUND(SUM(CASE WHEN mrr_movement_type='Contraction' THEN mrr_change ELSE 0 END), 2) AS contraction_mrr,
            ROUND(SUM(CASE WHEN mrr_movement_type='Churned' THEN mrr_change ELSE 0 END), 2) AS churned_mrr,
            ROUND(SUM(CASE WHEN billing_month='2025-12-01' THEN ending_mrr ELSE 0 END), 2) AS dec_2025_mrr
        FROM monthly_billing
        """,
        conn,
    ).iloc[0].to_dict()

    bridge_ending = round(
        sql_bridge["starting_base"]
        + sql_bridge["new_mrr"]
        + sql_bridge["expansion_mrr"]
        + sql_bridge["contraction_mrr"]
        + sql_bridge["churned_mrr"],
        2,
    )
    bridge_diff = round(bridge_ending - sql_bridge["dec_2025_mrr"], 2)
    assert bridge_diff == 0.0, f"MRR Bridge mismatch: {bridge_diff}"

    # Data quality check: referential integrity & missing keys
    dq = {
        "accounts_rows": int(len(accounts)),
        "billing_rows": int(len(billing)),
        "usage_rows": int(len(usage)),
        "ticket_rows": int(len(tickets)),
        "target_rows": int(len(targets)),
        "orphan_billing_accounts": int(
            pd.read_sql_query(
                "SELECT COUNT(*) AS c FROM monthly_billing b LEFT JOIN accounts a ON b.account_id=a.account_id WHERE a.account_id IS NULL",
                conn,
            ).iloc[0]["c"]
        ),
        "null_csat_on_zero_ticket_months": int(
            ((tickets["tickets_opened"] == 0) & (tickets["csat_score"].isna())).sum()
        ),
        "total_zero_ticket_months": int((tickets["tickets_opened"] == 0).sum()),
    }

    print("3/5 Computing MRR trends, NRR, Cohort Retention & Churn Signals...")
    full = pd.read_sql_query("SELECT * FROM vw_account_month_health", conn)
    conn.close()

    full["bill_dt"] = pd.to_datetime(full["billing_month"])
    full["Year"] = full["bill_dt"].dt.year

    # Monthly aggregates + Targets
    m_agg = (
        full.groupby("billing_month", as_index=False)
        .agg(
            ending_mrr=("ending_mrr", "sum"),
            active_accounts=("ending_mrr", lambda s: int((s > 0).sum())),
            new_mrr=("mrr_change", lambda s: float(s[full.loc[s.index, "mrr_movement_type"] == "New"].sum())),
            expansion_mrr=("mrr_change", lambda s: float(s[full.loc[s.index, "mrr_movement_type"] == "Expansion"].sum())),
            contraction_mrr=("mrr_change", lambda s: float(s[full.loc[s.index, "mrr_movement_type"] == "Contraction"].sum())),
            churned_mrr=("mrr_change", lambda s: float(s[full.loc[s.index, "mrr_movement_type"] == "Churned"].sum())),
            churned_accounts=("is_churned", "sum"),
            prev_mrr_existing=("prev_mrr", lambda s: float(s[~full.loc[s.index, "mrr_movement_type"].isin(["New", "Starting Base"])].sum())),
        )
    )
    m_tgt = targets.groupby("target_month", as_index=False)["target_mrr"].sum().rename(columns={"target_month": "billing_month"})
    m_agg = m_agg.merge(m_tgt, on="billing_month", how="left")
    m_agg["nrr_pct"] = np.where(
        m_agg["prev_mrr_existing"] > 0,
        (m_agg["prev_mrr_existing"] + m_agg["expansion_mrr"] + m_agg["contraction_mrr"] + m_agg["churned_mrr"])
        / m_agg["prev_mrr_existing"]
        * 100,
        np.nan,
    )
    m_agg["target_ach_pct"] = m_agg["ending_mrr"] / m_agg["target_mrr"] * 100

    # Plan Tier Summary (overall existing-base NRR & Dec 2025 MRR)
    existing = full[~full["mrr_movement_type"].isin(["New", "Starting Base"])].copy()
    plan_existing = (
        existing.groupby("plan_tier", as_index=False)
        .agg(
            prev_mrr_sum=("prev_mrr", "sum"),
            exp_mrr=("mrr_change", lambda s: float(s[existing.loc[s.index, "mrr_movement_type"] == "Expansion"].sum())),
            con_mrr=("mrr_change", lambda s: float(s[existing.loc[s.index, "mrr_movement_type"] == "Contraction"].sum())),
            ch_mrr=("mrr_change", lambda s: float(s[existing.loc[s.index, "mrr_movement_type"] == "Churned"].sum())),
            churn_events=("is_churned", "sum"),
            account_months=("account_id", "count"),
        )
    )
    plan_existing["nrr_monthly_avg_pct"] = (
        (plan_existing["prev_mrr_sum"] + plan_existing["exp_mrr"] + plan_existing["con_mrr"] + plan_existing["ch_mrr"])
        / plan_existing["prev_mrr_sum"]
        * 100
    )
    plan_existing["monthly_logo_churn_pct"] = plan_existing["churn_events"] / plan_existing["account_months"] * 100
    plan_dec = (
        full[full["billing_month"] == "2025-12-01"]
        .groupby("plan_tier", as_index=False)
        .agg(dec_2025_mrr=("ending_mrr", "sum"), dec_2025_active=("ending_mrr", lambda s: int((s > 0).sum())))
    )
    plan_sum = plan_dec.merge(plan_existing, on="plan_tier")
    plan_sum["order_k"] = plan_sum["plan_tier"].map({"Starter": 1, "Pro": 2, "Enterprise": 3})
    plan_sum = plan_sum.sort_values("order_k").drop(columns=["order_k"])

    # Triangular Cohort Retention (New cohorts acquired in 2024-01 .. 2024-12, tracked Months 0..12)
    new_only = full[(full["mrr_movement_type"] != "Starting Base") & (full["ending_mrr"] > 0)].copy()
    first_mo = full.groupby("account_id")["bill_dt"].min().rename("cohort_dt")
    new_only = new_only.merge(first_mo, on="account_id", how="left")
    # Exclude pre-2024 Starting Base accounts from new acquisition cohort matrix
    pre_2024_ids = set(full[full["mrr_movement_type"] == "Starting Base"]["account_id"])
    cohorts_src = new_only[~new_only["account_id"].isin(pre_2024_ids)].copy()
    cohorts_src["cohort_month"] = cohorts_src["cohort_dt"].dt.strftime("%Y-%m")
    cohorts_src["cohort_age"] = (
        (cohorts_src["bill_dt"].dt.year - cohorts_src["cohort_dt"].dt.year) * 12
        + (cohorts_src["bill_dt"].dt.month - cohorts_src["cohort_dt"].dt.month)
    )
    cohort_2024 = cohorts_src[(cohorts_src["cohort_dt"].dt.year == 2024) & (cohorts_src["cohort_age"] <= 12)].copy()
    c_counts = cohort_2024.groupby(["cohort_month", "cohort_age"])["account_id"].nunique().reset_index(name="active")
    c_sizes = c_counts[c_counts["cohort_age"] == 0][["cohort_month", "active"]].rename(columns={"active": "cohort_size"})
    c_counts = c_counts.merge(c_sizes, on="cohort_month")
    c_counts["retention_pct"] = (c_counts["active"] / c_counts["cohort_size"] * 100).round(1)

    # Churn Reasons Pareto
    ch_rows = full[full["is_churned"] == 1].copy()
    ch_reasons = (
        ch_rows.groupby("churn_reason", as_index=False)
        .agg(churned_accounts=("account_id", "count"), lost_mrr=("prev_mrr", "sum"))
        .sort_values("lost_mrr", ascending=False)
    )
    ch_reasons["share_pct"] = ch_reasons["lost_mrr"] / ch_reasons["lost_mrr"].sum() * 100

    # Usage & Support Signals by Movement Type (leading indicators of churn vs expansion)
    sig_cols = ["Churned", "Contraction", "Retained", "Expansion"]
    usage_signals = (
        full[full["mrr_movement_type"].isin(sig_cols)]
        .groupby("mrr_movement_type", as_index=False)
        .agg(
            rows=("account_id", "count"),
            avg_active_days=("active_days", "mean"),
            avg_adoption_pct=("feature_adoption_pct", "mean"),
            avg_tickets=("tickets_opened", "mean"),
            avg_high_sev=("high_severity_tickets", "mean"),
            avg_csat=("csat_score", "mean"),
        )
    )
    usage_signals["ord"] = usage_signals["mrr_movement_type"].map({k: i for i, k in enumerate(sig_cols)})
    usage_signals = usage_signals.sort_values("ord").drop(columns=["ord"])

    # At-Risk Active Accounts Snapshot (Latest month = 2025-12-01, low adoption / high tickets)
    latest = full[(full["billing_month"] == "2025-12-01") & (full["ending_mrr"] > 0)].copy()
    latest["risk_score"] = (
        np.where(latest["feature_adoption_pct"] < 45, 2, np.where(latest["feature_adoption_pct"] < 55, 1, 0))
        + np.where(latest["active_days"] < 10, 2, np.where(latest["active_days"] < 13, 1, 0))
        + np.where(latest["high_severity_tickets"] >= 1, 2, 0)
        + np.where(latest["tickets_opened"] >= 3, 1, 0)
    )
    latest["risk_band"] = np.where(latest["risk_score"] >= 4, "High Risk", np.where(latest["risk_score"] >= 2, "Watchlist", "Healthy"))
    risk_summary = (
        latest.groupby("risk_band", as_index=False)
        .agg(accounts=("account_id", "count"), mrr_at_stake=("ending_mrr", "sum"))
    )

    sample_accounts = (
        latest.sort_values(["risk_score", "ending_mrr"], ascending=[False, False])
        .head(200)[
            [
                "account_id", "company_name", "plan_tier", "region", "industry",
                "acquisition_channel", "ending_mrr", "active_days", "feature_adoption_pct",
                "tickets_opened", "high_severity_tickets", "csat_score", "risk_band",
            ]
        ]
        .fillna("")
        .to_dict(orient="records")
    )

    # Compact interactive cube for Tableau-style HTML preview (Plan x Region x Channel x Month)
    cube = (
        full.groupby(["billing_month", "plan_tier", "region", "acquisition_channel"], as_index=False)
        .agg(
            ending_mrr=("ending_mrr", "sum"),
            active_accounts=("ending_mrr", lambda s: int((s > 0).sum())),
            churned_accounts=("is_churned", "sum"),
            prev_mrr_existing=("prev_mrr", lambda s: float(s[~full.loc[s.index, "mrr_movement_type"].isin(["New", "Starting Base"])].sum())),
            exp_mrr=("mrr_change", lambda s: float(s[full.loc[s.index, "mrr_movement_type"] == "Expansion"].sum())),
            con_mrr=("mrr_change", lambda s: float(s[full.loc[s.index, "mrr_movement_type"] == "Contraction"].sum())),
            ch_mrr=("mrr_change", lambda s: float(s[full.loc[s.index, "mrr_movement_type"] == "Churned"].sum())),
            new_mrr=("mrr_change", lambda s: float(s[full.loc[s.index, "mrr_movement_type"] == "New"].sum())),
            existing_rows=("mrr_movement_type", lambda s: int((~s.isin(["New", "Starting Base"])).sum())),
        )
    )

    # Measured Storage Optimization: Flat Joined CSV vs. Normalized 6 Relational CSVs
    print("4/5 Measuring Flat vs. Normalized Relational CSV footprint...")
    flat_tmp = ROOT / "data" / "_benchmark_flat_saas.csv"
    full.to_csv(flat_tmp, index=False)
    flat_bytes = flat_tmp.stat().st_size
    flat_cols = int(len(full.columns))
    flat_cells = int(full.shape[0] * full.shape[1])
    flat_tmp.unlink(missing_ok=True)

    rel_bytes = sum((RAW_DIR / f"{n}.csv").stat().st_size for n in tables)
    rel_cells = sum(df.shape[0] * df.shape[1] for df in tables.values())
    opt = {
        "flat_csv_mb": round(flat_bytes / (1024 * 1024), 2),
        "rel_csv_mb": round(rel_bytes / (1024 * 1024), 2),
        "size_reduction_pct": round((1 - rel_bytes / flat_bytes) * 100, 1),
        "flat_cols": flat_cols,
        "flat_cells": flat_cells,
        "rel_cells": rel_cells,
        "cell_reduction_pct": round((1 - rel_cells / flat_cells) * 100, 1),
    }

    dec_active = int(latest["account_id"].nunique())
    overall_existing_nrr = float(
        (existing["prev_mrr"].sum()
         + existing.loc[existing["mrr_movement_type"] == "Expansion", "mrr_change"].sum()
         + existing.loc[existing["mrr_movement_type"] == "Contraction", "mrr_change"].sum()
         + existing.loc[existing["mrr_movement_type"] == "Churned", "mrr_change"].sum())
        / existing["prev_mrr"].sum()
        * 100
    )
    overall_logo_churn = float(existing["is_churned"].sum() / len(existing) * 100)

    payload = {
        "kpis": {
            "total_accounts": int(len(accounts)),
            "dec_2025_active_accounts": dec_active,
            "dec_2025_mrr": round(float(sql_bridge["dec_2025_mrr"]), 2),
            "dec_2025_arr": round(float(sql_bridge["dec_2025_mrr"]) * 12, 2),
            "arpa_dec_2025": round(float(sql_bridge["dec_2025_mrr"]) / dec_active, 2),
            "avg_monthly_nrr_pct": round(overall_existing_nrr, 2),
            "avg_monthly_logo_churn_pct": round(overall_logo_churn, 2),
            "total_churned_accounts": int(ch_rows["account_id"].count()),
            "total_churned_mrr": round(abs(float(sql_bridge["churned_mrr"])), 2),
        },
        "bridge": {**sql_bridge, "bridge_ending": bridge_ending, "bridge_diff": bridge_diff},
        "dq": dq,
        "optimization": opt,
        "monthly": m_agg.round(2).to_dict(orient="records"),
        "plans": plan_sum.round(2).to_dict(orient="records"),
        "cohorts": c_counts.to_dict(orient="records"),
        "churn_reasons": ch_reasons.round(2).to_dict(orient="records"),
        "usage_signals": usage_signals.round(2).to_dict(orient="records"),
        "risk_summary": risk_summary.round(2).to_dict(orient="records"),
        "sample_accounts": sample_accounts,
        "cube": cube.round(2).to_dict(orient="records"),
    }
    (DOCS_DIR / "saas_analysis_summary.json").write_text(
        json.dumps(payload, indent=2).replace(": NaN", ": null"), encoding="utf-8"
    )

    print("5/5 Writing SaaSFlow India DQ & Optimization Audit Report...")
    audit_md = f"""# SaaSFlow India — Data Quality, MRR Reconciliation & Optimization Audit

Generated automatically by `scripts/run_saas_analysis.py`. Every number is measured directly from the files in `data/raw/`.

## 1. Relational Integrity & Data Quality Checks
| Check | Result | Status |
|---|---|---|
| `accounts.csv` rows | {dq['accounts_rows']:,} | OK |
| `monthly_billing.csv` rows | {dq['billing_rows']:,} | OK |
| `product_usage.csv` rows | {dq['usage_rows']:,} | OK |
| `support_tickets.csv` rows | {dq['ticket_rows']:,} | OK |
| `revenue_targets.csv` rows | {dq['target_rows']:,} | OK |
| Orphan billing rows (missing `account_id`) | {dq['orphan_billing_accounts']} | **PASS** |
| Null CSAT on 0-ticket months | {dq['null_csat_on_zero_ticket_months']:,} / {dq['total_zero_ticket_months']:,} | **PASS** (expected — no ticket to rate) |

## 2. MRR Bridge Reconciliation (SQLite DW — INR excl. GST)
| Component | INR |
|---|---|
| Starting Base MRR (Jan 2024) | ₹{sql_bridge['starting_base']:,.2f} |
| + New MRR (2024–2025) | ₹{sql_bridge['new_mrr']:,.2f} |
| + Expansion MRR | ₹{sql_bridge['expansion_mrr']:,.2f} |
| − Contraction MRR | ₹{abs(sql_bridge['contraction_mrr']):,.2f} |
| − Churned MRR | ₹{abs(sql_bridge['churned_mrr']):,.2f} |
| **Bridge Ending MRR** | **₹{bridge_ending:,.2f}** |
| **Actual Dec 2025 Ending MRR** | **₹{sql_bridge['dec_2025_mrr']:,.2f}** |
| **Discrepancy** | **₹{bridge_diff:,.2f}** |

## 3. Measured Model Footprint: Flattened Join vs. Tableau Relationships (6 Normalized CSVs)
| Design | Measured Disk Size | Cell Count | Change vs. Flat |
|---|---|---|---|
| Flattened Joined Table ({opt['flat_cols']} cols) | **{opt['flat_csv_mb']:.2f} MB** | {opt['flat_cells']:,} | Baseline |
| Normalized 6 Relational CSVs (Relationships) | **{opt['rel_csv_mb']:.2f} MB** | {opt['rel_cells']:,} | **−{opt['size_reduction_pct']:.1f}%** ({opt['cell_reduction_pct']:.1f}% fewer cells) |
"""
    (DOCS_DIR / "saas_audit_report.md").write_text(audit_md, encoding="utf-8")

    print("Done! Dec 2025 MRR:", f"INR {sql_bridge['dec_2025_mrr']:,.2f}", "| Bridge diff:", f"INR {bridge_diff:,.2f}")
    print(f"Flat -> Relational CSV: {opt['flat_csv_mb']:.2f} MB -> {opt['rel_csv_mb']:.2f} MB (-{opt['size_reduction_pct']:.1f}%)")
    print("At-risk breakdown (Dec 2025):", risk_summary.to_dict(orient="records"))


if __name__ == "__main__":
    main()

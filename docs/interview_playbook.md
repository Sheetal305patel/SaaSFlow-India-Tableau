# SaaSFlow India — Honest Interview Playbook & Role Guide

Every digit below is pulled directly from `sql/saasflow_dw.db` and `docs/saas_audit_report.md` (**₹0.00** MRR bridge discrepancy, **INR excl. GST**).

---

## 1. Your 60-Second Project Pitch
> "I built **SaaSFlow India** in **Tableau and SQL** to analyze **1,200 Indian B2B SaaS clients** (Starter ₹2,999 / Pro ₹11,999 / Enterprise ₹49,999) across **14,929 account-month records** from Jan 2024 to Dec 2025. I used **Tableau Relationships** rather than a flattened join to prevent double-counting monthly targets, built an exact **INR MRR Bridge** (**₹41.5 L** base + **₹1.16 Cr** new + **₹34.1 L** expansion − **₹13.7 L** contraction − **₹45.0 L** churn = **₹1.33 Cr MRR / ₹15.96 Cr ARR**, **₹0.00** discrepancy), a **2024 cohort retention heatmap**, and an **at-risk health table** flagging **38 High-Risk accounts (₹7.12 L MRR)** driven by low product adoption (**21.1%** vs. **82.9%** for expanding accounts)."

---

## 2. How to Pitch This Across Roles

| Role | Lead With These Concrete Details |
|---|---|
| **Product Analyst** | 2024 cohort retention decay (M0–M12), **leading indicator gap**: Churned clients average **21.1% feature adoption / 3.0 active days** vs. Retained **61.4% / 15.5 days** vs. Expansion **82.9% / 22.4 days**, plus **₹6.7 L (15%)** lost MRR to Missing GST / Local Features. |
| **Business Analyst** | **INR MRR Bridge** (`₹41.5 L → ₹1.33 Cr`, `₹0.00` diff), Plan-tier economics (**Starter 6.12%** churn / **95.18%** NRR vs. **Enterprise 1.04%** / **99.71%** NRR), Churn Reason Pareto (**Low Product Adoption 34% / ₹15.5 L**). |
| **Data Analyst / SQL** | SQLite DW (`sql/saasflow_dw.db`), 6 analytical SQL queries (`01_saas_analytical_queries.sql`), orphan-key & null-CSAT validation (`9,471 / 9,471` expected nulls on 0-ticket months). |
| **BI / Tableau Developer** | **Relationships ("Noodle")** vs. flattened joins (`2.21 MB → 1.91 MB`, preventing `target_mrr` fan-out), `{FIXED}` / `{INCLUDE}` / `{EXCLUDE}` LODs, Parameter KPI switcher, Go-to-Sheet drill-through, Viz-in-Tooltip. |
| **Customer Success / Growth Analyst** | Active Dec 2025 risk scoring: **38 High-Risk accounts (₹7.12 L MRR)** + **240 Watchlist (₹52.96 L MRR)** prioritized by low adoption, low active days, and high-severity tickets. |

---

## 3. Honest Resume Bullets (Copy-Paste Ready)

> **SaaSFlow India | B2B SaaS Revenue, Churn & Cohort Storyboard** | *Tableau, SQL, Python*  
> - Modeled 6 relational SaaS tables (1,200 Indian B2B clients, 14,929 account-months) using Tableau Relationships and verified an exact INR MRR Bridge (`₹41.5L` base → `₹1.33Cr` Dec 2025 MRR / `₹15.96Cr` ARR, `₹0.00` discrepancy) against SQL.  
> - Built `{FIXED}` cohort retention tracking (M0–M12), dynamic Parameter KPI switching, plan-tier NRR/churn economics (`Starter 6.12%` vs. `Enterprise 1.04%` monthly churn), and account-health drill-through views.  
> - Identified Low Product Adoption (`34%`, `₹15.5L`) and Missing GST/Local Features (`15%`, `₹6.7L`) as top churn drivers, flagging `38` High-Risk active accounts (`₹7.12L` MRR) for Customer Success outreach.

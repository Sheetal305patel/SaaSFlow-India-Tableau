# SaaSFlow India — B2B SaaS Revenue, Churn & Cohort Storyboard (Tableau + SQL)

> Interactive **Tableau** & **SQL** analytics project built for the **Indian B2B SaaS market** — covering **1,200 Indian clients** across **24 months (Jan 2024 – Dec 2025)** in **INR (excl. GST)**, with **`₹0.00` MRR bridge discrepancy**.

---

## Executive Summary (Verified Dec 2025 Metrics — INR)
| KPI | Value | Notes |
|---|---|---|
| **Ending MRR (Dec 2025)** | **`₹1.33 Cr`** (`₹13,299,233`) | ARR: **`₹15.96 Cr`** across **`667` active clients** (`₹19,939/mo` ARPA) |
| **MRR Bridge Check** | **`₹0.00` diff** | `₹41.5L` base + `₹1.16Cr` new + `₹34.1L` exp − `₹13.7L` con − `₹45.0L` churn |
| **Avg Monthly NRR %** | **`98.91%`** | Starter `95.18%` · Pro `98.46%` · Enterprise `99.71%` |
| **Avg Monthly Logo Churn** | **`3.88%`** | Starter `6.12%` · Pro `2.84%` · Enterprise `1.04%` |
| **#1 Churn Reason** | **Low Product Adoption** | **`₹15.5 L` (`34%` of `₹45.0 L` lost MRR)** |
| **India-Specific Churn Driver** | **Missing GST / Local Features** | **`₹6.7 L` (`15%` of lost MRR)** |
| **Active Risk Watch (Dec '25)** | **`38` High Risk** | `₹7.12 L` MRR at stake (+ `240` Watchlist / `₹52.96 L` MRR) |

---

## Visual Walkthrough

### 1. Executive MRR Bridge & Actual vs. Target Trend (INR)
![MRR Bridge Waterfall](assets/page1_mrr_bridge.png)

### 2. 2024 Indian B2B Cohort Logo Retention Heatmap (M0–M12)
![Cohort Retention Heatmap](assets/page2_cohort_retention.png)

### 3. Churn Drivers & Product Adoption Early-Warning Signal
![Churn Drivers](assets/page3_churn_drivers.png)

### 4. Plan Tier Unit Economics (Starter ₹2,999 · Pro ₹11,999 · Enterprise ₹49,999)
![Plan Tier Unit Economics](assets/page4_plan_tier_nrr.png)

### 5. Measured Model Footprint (Flat Join vs. Tableau Relationships)
![Data Model Optimization](assets/data_model_optimization.png)

*(Open [`dashboard/index.html`](dashboard/index.html) in any browser for the **offline interactive storyboard** with live Indian Region/Plan/Channel filters, a Tableau-style Parameter KPI switcher, cohort heatmap, and drill-through account-health table!)*

---

## Key Analytical Findings & Actions
1. **Low Product Adoption Drives Churn:** Churned clients average **21.1% feature adoption (3.0 active days/month)** vs. Retained **61.4% (15.5 days)** and Expansion **82.9% (22.4 days)**. Trigger automated onboarding outreach whenever adoption drops below **45%**.
2. **Localize for Indian Compliance:** **Missing GST / Local Features** drives **₹6.7 L (`15%`)** of lost MRR — prioritizing GST-ready invoicing & e-way/compliance features protects mid-market retention.
3. **Fix Starter Plan Churn:** Starter (`₹2,999/mo`) churns at **6.12%/month** vs. Enterprise (`₹49,999/mo`) at **1.04%/month** — annual-plan incentives & guided activation lift overall NRR above **100%**.
4. **Immediate CS Priority (Dec 2025):** Focus outreach on the **38 High-Risk active accounts (`₹7.12 L` MRR)** flagged by low adoption, low active days, and high-severity support tickets.

---

## Run Locally
```powershell
python data\generate_saas_data.py
python scripts\run_saas_analysis.py
python scripts\generate_saas_charts.py
python scripts\build_saas_dashboard_html.py
```

## Project Structure
- `dashboard/index.html` — offline interactive Tableau-style storyboard (INR)
- `sql/saasflow_dw.db` & `sql/01_saas_analytical_queries.sql` — SQLite DW + 6 verified SQL queries
- `data/raw/` — 6 normalized relational CSVs (`14,929` billing rows, `0` orphan keys)
- `tableau/calculated_fields_and_lods.md` — copy-paste `{FIXED}`, `{INCLUDE}`, `{EXCLUDE}`, Parameters & Actions
- `docs/tableau_build_guide.md` — click-by-click Tableau Public build & `.hyper` optimization guide
- `docs/saas_audit_report.md` — relational integrity, MRR bridge reconciliation & footprint benchmark
- `docs/interview_playbook.md` — plain-English Q&A, role mapping & copy-paste resume bullets

# Tableau Public / Desktop Step-by-Step Build Guide — SaaSFlow Analytics

Follow these exact clicks to rebuild the **interactive Tableau storyboard** from `data/raw/` and publish it live to **Tableau Public**.

---

## Step 1: Connect Data with **Relationships ("Noodle")**
1. Open **Tableau Public** (free) → **Connect → Text file** → open `data/raw/accounts.csv`.
2. Drag the other 5 CSVs onto the canvas next to `accounts` (do **NOT** double-click into physical join mode — keep the orange "noodle" line!):
   - `accounts` ↔ `subscriptions` on `account_id = account_id`
   - `accounts` ↔ `monthly_billing` on `account_id = account_id`
   - `monthly_billing` ↔ `product_usage` on `account_id = account_id` **AND** `billing_month = usage_month`
   - `monthly_billing` ↔ `support_tickets` on `account_id = account_id` **AND** `billing_month = ticket_month`
   - `monthly_billing` ↔ `revenue_targets` on `billing_month = target_month` **AND** `plan_tier = plan_tier`
3. Verify totals match `docs/saas_audit_report.md` (`Dec 2025 Ending MRR = ₹13,299,233.00`).

---

## Step 2: Create the 4 Core Sheets

### Sheet 1 — `MRR_Bridge_Waterfall`
- Use a small **Gantt Bar** waterfall technique on `mrr_movement_type` (custom sort: `Starting Base`, `New`, `Expansion`, `Contraction`, `Churned`).
- Create `Waterfall Value`: `IF [Mrr Movement Type] = "Starting Base" THEN [Ending Mrr] ELSE [Mrr Change] END`.
- Put **Running Total** of `SUM([Waterfall Value])` on **Rows**, **Mark Type = Gantt Bar**, and **Size** = `-SUM([Waterfall Value])`.
- Add Column Grand Totals to show **`₹13,299,233`** (`₹1.33 Cr`) Ending MRR!

### Sheet 2 — `Cohort_Retention_Heatmap`
- Create `Cohort First Month`: `{FIXED [Account Id] : MIN(DATETRUNC('month', [Billing Month]))}`
- Create `Cohort Age`: `DATEDIFF('month', [Cohort First Month], DATETRUNC('month', [Billing Month]))`
- Filter: `mrr_movement_type <> "Starting Base"`, `YEAR([Cohort First Month]) = 2024`, `Cohort Age <= 12`, `Ending Mrr > 0`.
- **Rows:** `MONTH/YEAR(Cohort First Month)` | **Columns:** `Cohort Age` (Discrete)
- **Color & Label:** `COUNTD([Account Id]) / SUM({FIXED [Cohort First Month] : COUNTD([Account Id])})` formatted as `%`.
- **Mark Type:** Square (Blue diverging palette).

### Sheet 3 — `Churn_Reasons_and_Adoption`
- Bar chart of `SUM([Prev Mrr])` by `churn_reason` (filter `is_churned = 1`), sorted descending.
- Companion scatter plot (`avg(feature_adoption_pct)` vs `avg(active_days)`) colored by `mrr_movement_type`.

### Sheet 4 — `Account_Health_DrillThrough` *(Target Sheet)*
- Filter `Billing Month = 2025-12-01` and `Ending Mrr > 0`.
- Columns: `account_id`, `plan_tier`, `region`, `ending_mrr`, `active_days`, `feature_adoption_pct`, `tickets_opened`, `high_severity_tickets`, `csat_score`.
- Add **Viz-in-Tooltip** sparkline sheet (`Tooltip_UsageSparkline`) showing `usage_month` vs `feature_adoption_pct`.

---

## Step 3: Wire Parameter + Dashboard Actions
1. Create String Parameter **`pSelectedKPI`**: `"Ending MRR"`, `"ARR"`, `"Active Accounts"`, `"NRR %"`, `"Logo Churn %"`.
2. Build **Dashboard Actions → Filter Action** (`Cohort_Retention_Heatmap` → filters `Account_Health_DrillThrough`).
3. Build **Dashboard Actions → Go to Sheet** (click any Plan Tier or Risk Band → jumps straight to `Account_Health_DrillThrough`).

## Step 4: Optimize & Record Before/After
1. Run **Help → Settings and Performance → Start Performance Recording**.
2. Click **Hide All Unused Fields**, switch to **Extract (`.hyper`)**, convert `Year(Billing Month)` to a **Context Filter**.
3. Re-run Performance Recording, screenshot the timeline for your README, and **Server → Tableau Public → Save to Tableau Public**.

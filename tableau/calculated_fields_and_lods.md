# Tableau Calculated Fields, LOD Expressions & Actions — SaaSFlow Analytics

## 1. Data Model (Use **Relationships / "Noodle"**, NOT Flattened Joins!)
Connect CSVs from `data/raw/` inside Tableau Desktop / Tableau Public:
- `accounts.csv` ↔ `subscriptions.csv` on `account_id`
- `accounts.csv` ↔ `monthly_billing.csv` on `account_id`
- `monthly_billing.csv` ↔ `product_usage.csv` on `account_id` = `account_id` AND `billing_month` = `usage_month`
- `monthly_billing.csv` ↔ `support_tickets.csv` on `account_id` = `account_id` AND `billing_month` = `ticket_month`
- `monthly_billing.csv` ↔ `revenue_targets.csv` on `billing_month` = `target_month` AND `plan_tier` = `plan_tier`

> **Interview Tip:** Explain why Relationships prevented double-counting `target_mrr` across thousands of account rows!

---

## 2. Core Calculated Fields & LOD Expressions

### Cohort First Active Month (`{FIXED}`)
```tableau
{FIXED [Account Id] : MIN(DATETRUNC('month', [Billing Month]))}
```

### Cohort Age (Months)
```tableau
DATEDIFF('month', [Cohort First Month], DATETRUNC('month', [Billing Month]))
```

### Cohort Retention % (Use in Triangular Heatmap!)
```tableau
COUNTD([Account Id])
/
SUM({FIXED [Cohort First Month] : COUNTD([Account Id])})
```
*(Filter out `Starting Base` rows when showing new-acquisition cohorts starting Jan 2024.)*

### MRR Bridge Components
- **New MRR:** `IF [Mrr Movement Type] = "New" THEN [Mrr Change] ELSE 0 END`
- **Expansion MRR:** `IF [Mrr Movement Type] = "Expansion" THEN [Mrr Change] ELSE 0 END`
- **Contraction MRR:** `IF [Mrr Movement Type] = "Contraction" THEN [Mrr Change] ELSE 0 END`
- **Churned MRR:** `IF [Mrr Movement Type] = "Churned" THEN [Mrr Change] ELSE 0 END`
- **Net New MRR:** `SUM([New MRR]) + SUM([Expansion MRR]) + SUM([Contraction MRR]) + SUM([Churned MRR])`

### Net Revenue Retention (NRR %)
```tableau
(SUM([Prev Mrr]) + SUM([Expansion MRR]) + SUM([Contraction MRR]) + SUM([Churned MRR]))
/
NULLIF(SUM([Prev Mrr]), 0)
```
*(Exclude `Mrr Movement Type = "New"` and `"Starting Base"` via filter or conditional `IF`.)*

### Logo Churn %
```tableau
SUM([Is Churned]) / COUNTD(IF [Mrr Movement Type] <> "New" THEN [Account Id] END)
```

### Dynamic Parameter KPI Switcher
Create Parameter `pSelectedKPI` (String list: `"Ending MRR"`, `"ARR"`, `"Active Accounts"`, `"NRR %"`, `"Logo Churn %"`):
```tableau
CASE [pSelectedKPI]
    WHEN "Ending MRR" THEN SUM([Ending Mrr])
    WHEN "ARR" THEN SUM([Ending Mrr]) * 12
    WHEN "Active Accounts" THEN COUNTD(IF [Ending Mrr] > 0 THEN [Account Id] END)
    WHEN "NRR %" THEN [NRR %]
    WHEN "Logo Churn %" THEN [Logo Churn %]
END
```

### `{INCLUDE}` / `{EXCLUDE}` Example (Avg Usage per Account & Share of Plan MRR)
```tableau
// INCLUDE: Account-level average even if sheet shows only Plan Tier
AVG({INCLUDE [Account Id] : AVG([Active Days])})

// EXCLUDE: % of Total MRR across Plan Tiers
SUM([Ending Mrr]) / SUM({EXCLUDE [Plan Tier] : SUM([Ending Mrr])})
```

---

## 3. Interactivity & Drill-Through Setup
1. **Dashboard Actions → Filter Action:** Click any `Plan Tier` or `Cohort Row` → filters & highlights the adjacent charts.
2. **Dashboard Actions → Go to Sheet (Drill-Through):** Click an Account/Segment → jumps to **Account Health Detail** view showing MRR, `Active Days`, `Feature Adoption %`, `High Severity Tickets`, and `CSAT`.
3. **Viz-in-Tooltip:** Build a small sheet `Tooltip_UsageSparkline` (`Usage Month` vs `Feature Adoption %`), then insert `<Sheet name="Tooltip_UsageSparkline" maxwidth="280" maxheight="140" filter="<Account Id>">` inside your scatter/table tooltip!

## 4. Tableau Optimization Checklist
- [ ] Run **Help → Settings and Performance → Start Performance Recording** before & after optimization.
- [ ] Click **Hide All Unused Fields** and switch connection to **Extract (`.hyper`)**.
- [ ] Convert `Year(Billing Month)` to a **Context Filter** on heavy views.
- [ ] Avoid string concatenation inside row-level `IF` filters.

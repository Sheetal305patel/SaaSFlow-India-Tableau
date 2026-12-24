-- =====================================================================
-- SaaSFlow Analytics | Analytical SQL Queries (SQLite / Standard SQL)
-- Database: sql/saasflow_dw.db
-- Covers SaaS interview classics: MRR Bridge, NRR %, Logo Churn %,
-- Cohort Retention Matrix, and At-Risk Active Account Detection.
-- =====================================================================

-- 1. Overall MRR Bridge Reconciliation (Jan 2024 -> Dec 2025)
SELECT
    ROUND(SUM(CASE WHEN mrr_movement_type = 'Starting Base' THEN ending_mrr ELSE 0 END), 2) AS starting_base_mrr,
    ROUND(SUM(CASE WHEN mrr_movement_type = 'New' THEN mrr_change ELSE 0 END), 2) AS new_mrr,
    ROUND(SUM(CASE WHEN mrr_movement_type = 'Expansion' THEN mrr_change ELSE 0 END), 2) AS expansion_mrr,
    ROUND(SUM(CASE WHEN mrr_movement_type = 'Contraction' THEN mrr_change ELSE 0 END), 2) AS contraction_mrr,
    ROUND(SUM(CASE WHEN mrr_movement_type = 'Churned' THEN mrr_change ELSE 0 END), 2) AS churned_mrr,
    ROUND(SUM(CASE WHEN billing_month = '2025-12-01' THEN ending_mrr ELSE 0 END), 2) AS actual_dec_2025_mrr
FROM monthly_billing;

-- 2. Monthly MRR vs Target & Net Revenue Retention (NRR %)
WITH monthly_actual AS (
    SELECT
        billing_month,
        ROUND(SUM(ending_mrr), 2) AS ending_mrr,
        SUM(CASE WHEN ending_mrr > 0 THEN 1 ELSE 0 END) AS active_accounts,
        SUM(CASE WHEN mrr_movement_type NOT IN ('New', 'Starting Base') THEN prev_mrr ELSE 0 END) AS start_existing_mrr,
        SUM(CASE WHEN mrr_movement_type IN ('Expansion', 'Contraction', 'Churned') THEN mrr_change ELSE 0 END) AS net_existing_change
    FROM monthly_billing
    GROUP BY billing_month
),
monthly_tgt AS (
    SELECT target_month, ROUND(SUM(target_mrr), 2) AS target_mrr
    FROM revenue_targets
    GROUP BY target_month
)
SELECT
    a.billing_month,
    a.active_accounts,
    a.ending_mrr,
    t.target_mrr,
    ROUND(a.ending_mrr * 100.0 / t.target_mrr, 2) AS target_ach_pct,
    ROUND((a.start_existing_mrr + a.net_existing_change) * 100.0 / NULLIF(a.start_existing_mrr, 0), 2) AS monthly_nrr_pct
FROM monthly_actual a
JOIN monthly_tgt t ON a.billing_month = t.target_month
ORDER BY a.billing_month;

-- 3. Plan-Tier Retention Economics (Avg Monthly NRR % & Logo Churn %)
SELECT
    plan_tier,
    COUNT(*) AS existing_account_months,
    SUM(is_churned) AS churn_events,
    ROUND(SUM(is_churned) * 100.0 / COUNT(*), 2) AS monthly_logo_churn_pct,
    ROUND(
        (SUM(prev_mrr) + SUM(CASE WHEN mrr_movement_type IN ('Expansion','Contraction','Churned') THEN mrr_change ELSE 0 END))
        * 100.0 / NULLIF(SUM(prev_mrr), 0),
        2
    ) AS monthly_nrr_pct
FROM monthly_billing
WHERE mrr_movement_type NOT IN ('New', 'Starting Base')
GROUP BY plan_tier
ORDER BY monthly_nrr_pct DESC;

-- 4. Churn Reasons Pareto (Lost MRR & Share %)
SELECT
    churn_reason,
    COUNT(*) AS churned_accounts,
    ROUND(SUM(prev_mrr), 2) AS lost_mrr,
    ROUND(SUM(prev_mrr) * 100.0 / SUM(SUM(prev_mrr)) OVER (), 2) AS lost_mrr_share_pct
FROM monthly_billing
WHERE is_churned = 1
GROUP BY churn_reason
ORDER BY lost_mrr DESC;

-- 5. Leading Indicator Comparison: Churned vs Retained vs Expansion
SELECT
    mrr_movement_type,
    COUNT(*) AS rows,
    ROUND(AVG(active_days), 1) AS avg_active_days,
    ROUND(AVG(feature_adoption_pct), 1) AS avg_adoption_pct,
    ROUND(AVG(tickets_opened), 2) AS avg_tickets_opened,
    ROUND(AVG(csat_score), 2) AS avg_csat
FROM vw_account_month_health
WHERE mrr_movement_type IN ('Churned', 'Contraction', 'Retained', 'Expansion')
GROUP BY mrr_movement_type
ORDER BY avg_adoption_pct ASC;

-- 6. Top 15 High-Value At-Risk Active Accounts (Dec 2025)
SELECT
    account_id,
    company_name,
    plan_tier,
    region,
    ending_mrr,
    active_days,
    feature_adoption_pct,
    tickets_opened,
    high_severity_tickets
FROM vw_account_month_health
WHERE billing_month = '2025-12-01'
  AND ending_mrr > 0
  AND (feature_adoption_pct < 45 OR active_days < 10 OR high_severity_tickets >= 1)
ORDER BY ending_mrr DESC, feature_adoption_pct ASC
LIMIT 15;

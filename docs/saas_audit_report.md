# SaaSFlow India — Data Quality, MRR Reconciliation & Optimization Audit

Generated automatically by `scripts/run_saas_analysis.py`. Every number is measured directly from the files in `data/raw/`.

## 1. Relational Integrity & Data Quality Checks
| Check | Result | Status |
|---|---|---|
| `accounts.csv` rows | 1,200 | OK |
| `monthly_billing.csv` rows | 14,929 | OK |
| `product_usage.csv` rows | 14,929 | OK |
| `support_tickets.csv` rows | 14,929 | OK |
| `revenue_targets.csv` rows | 72 | OK |
| Orphan billing rows (missing `account_id`) | 0 | **PASS** |
| Null CSAT on 0-ticket months | 9,471 / 9,471 | **PASS** (expected — no ticket to rate) |

## 2. MRR Bridge Reconciliation (SQLite DW — INR excl. GST)
| Component | INR |
|---|---|
| Starting Base MRR (Jan 2024) | ₹4,153,664.00 |
| + New MRR (2024–2025) | ₹11,604,136.00 |
| + Expansion MRR | ₹3,412,500.00 |
| − Contraction MRR | ₹1,370,700.00 |
| − Churned MRR | ₹4,500,367.00 |
| **Bridge Ending MRR** | **₹13,299,233.00** |
| **Actual Dec 2025 Ending MRR** | **₹13,299,233.00** |
| **Discrepancy** | **₹0.00** |

## 3. Measured Model Footprint: Flattened Join vs. Tableau Relationships (6 Normalized CSVs)
| Design | Measured Disk Size | Cell Count | Change vs. Flat |
|---|---|---|---|
| Flattened Joined Table (22 cols) | **2.21 MB** | 328,438 | Baseline |
| Normalized 6 Relational CSVs (Relationships) | **1.91 MB** | 315,668 | **−13.7%** (3.9% fewer cells) |

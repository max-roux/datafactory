---
name: platform-reconcile-builds
description: Prove a new or consolidated data product gives the same answers as the existing build(s) it replaces - row counts, key sets both ways, column-by-column differences with tolerances, and key aggregates - and produce a reconciliation report for the sign-off gate. Use when merging existing builds into one product (e.g. a fast-track v1), migrating, or refactoring a published mart.
---

# Reconcile builds

Goal: v1 delivers **the same service as today**, and every difference is either
fixed or explained and accepted by the owner. Run everything with the read-only
role, comparing your dev build against the existing build(s).

## 0. Agree the comparison first (ask, don't assume)

- Which existing build(s) are the reference, and which one wins where they
  disagree with each other?
- The grain and **key** of the product, e.g. one row per portfolio per date.
- The comparison window: a stable past period, not today's moving data.
- Tolerances: numeric (absolute or relative), timestamps (timezone), text
  (case, whitespace).

Write these into `specs/<product>/reconciliation.md` before running anything.

## 1. Counts and keys

```sql
-- counts per period
SELECT '<new>' AS build, <period>, COUNT(*) FROM <new> WHERE <window> GROUP BY 1, 2
UNION ALL
SELECT '<ref>', <period>, COUNT(*) FROM <ref> WHERE <window> GROUP BY 1, 2;

-- keys in one and not the other (run both directions)
SELECT <key> FROM <new> WHERE <window>
EXCEPT
SELECT <key> FROM <ref> WHERE <window>;
```

## 2. Column by column, on matching keys

```sql
SELECT n.<key>,
       n.<col> AS new_value, r.<col> AS ref_value
FROM <new> n JOIN <ref> r USING (<key>)
WHERE <window>
  AND NOT (n.<col> = r.<col> OR (n.<col> IS NULL AND r.<col> IS NULL))  -- add the tolerance for numbers
LIMIT 50;
```
Count the mismatches per column first (`COUNT_IF(...)`), then sample the worst
columns. Look for patterns (one source, one date, one code value) before reading
single rows.

## 3. Aggregates the consumers rely on

Recompute the two or three numbers the main consumer actually uses (totals per
portfolio, the count of eligible brokers per customer, …) on both builds and show
them side by side.

## 4. Report and gate

```
Window: 2026-11-01..2026-11-30   key: portfolio_id, as_of_date
Rows: new 12 480 / ref A 12 480 / ref B 12 466
Keys only in ref B: 14 (closed portfolios, B keeps them; agreed: exclude)
Column mismatches: market_value 3 rows (rounding < 0.01, within tolerance); all others 0
Consumer aggregates: identical
```
Every difference is **fixed**, **explained and accepted** (by whom), or **open**.
Open items block the reconciliation sign-off gate. Record the sign-off with
`factory.py record gate-reconciliation --status passed --note "<who>, <date>"`
only after the owner agrees.

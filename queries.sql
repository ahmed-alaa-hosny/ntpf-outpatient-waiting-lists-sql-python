-- NTPF outpatient waiting lists, 2026. SQLite. Run with: sqlite3 ntpf.db < queries.sql
-- All queries use ADULT rows only. "12+ months" = m12_18 + m18_plus.
.headers on
.mode column

-- Q1. National adult 12+ month share by month, with month-over-month change (window function LAG).
.print '--- Q1: month-over-month change, adult, national'
WITH monthly AS (
  SELECT snapshot_date,
         SUM(total) AS total_waiting,
         SUM(m12_18 + m18_plus) AS waiting_12plus
  FROM op_hospital WHERE adult_child = 'Adult'
  GROUP BY snapshot_date)
SELECT snapshot_date, total_waiting, waiting_12plus,
       ROUND(100.0 * waiting_12plus / total_waiting, 2) AS share_12plus_pct,
       ROUND(100.0 * waiting_12plus / total_waiting
             - LAG(100.0 * waiting_12plus / total_waiting) OVER (ORDER BY snapshot_date), 2) AS share_change_pts,
       total_waiting - LAG(total_waiting) OVER (ORDER BY snapshot_date) AS total_change
FROM monthly ORDER BY snapshot_date;

-- Q2. Reconcile the hospital file against the specialty file (they should describe the same lists).
.print '--- Q2: hospital vs specialty totals, adult'
SELECT h.snapshot_date, h.total AS hospital_total, s.total AS specialty_total, s.total - h.total AS difference
FROM (SELECT snapshot_date, SUM(total) AS total FROM op_hospital  WHERE adult_child='Adult' GROUP BY 1) h
JOIN (SELECT snapshot_date, SUM(total) AS total FROM op_specialty WHERE adult_child='Adult' GROUP BY 1) s
  USING (snapshot_date) ORDER BY 1;

-- Q3a. Duplicate keys (should return no rows except where the source repeats a name).
.print '--- Q3a: duplicate (date, adult/child, name) keys'
SELECT 'hospital' AS tbl, snapshot_date, adult_child, hospital AS name, COUNT(*) AS n
FROM op_hospital GROUP BY 2,3,4 HAVING COUNT(*) > 1
UNION ALL
SELECT 'specialty', snapshot_date, adult_child, specialty, COUNT(*)
FROM op_specialty GROUP BY 2,3,4 HAVING COUNT(*) > 1
ORDER BY 2,1,4;

-- Q3b. Bands should add up to the total (source rounding allows 1 person).
.print '--- Q3b: rows where bands differ from total by more than 1'
SELECT 'hospital' AS tbl, COUNT(*) AS bad_rows FROM op_hospital
 WHERE ABS(m0_6+m6_12+m12_18+m18_plus-total) > 1
UNION ALL
SELECT 'specialty', COUNT(*) FROM op_specialty
 WHERE ABS(m0_6+m6_12+m12_18+m18_plus-total) > 1;

-- Q3c. Rolled-up cells: NTPF groups lists under 20 people as "Small Volume". Kept as published.
.print '--- Q3c: rolled-up Small Volume rows, adult'
SELECT snapshot_date, specialty, total FROM op_specialty
WHERE adult_child='Adult' AND specialty LIKE 'Small Volume%' ORDER BY 1;

-- Q4. Top 10 hospitals by adult 12+ month share in the latest snapshot.
-- Hospitals with fewer than 1,000 adults waiting are excluded because shares on small lists swing widely.
.print '--- Q4: top 10 hospitals by 12+ month share, latest snapshot, lists >= 1,000'
SELECT hospital, total AS waiting, m12_18 + m18_plus AS waiting_12plus,
       ROUND(100.0 * (m12_18 + m18_plus) / total, 1) AS share_12plus_pct,
       RANK() OVER (ORDER BY 1.0 * (m12_18 + m18_plus) / total DESC) AS rnk
FROM op_hospital
WHERE adult_child='Adult' AND total >= 1000
  AND snapshot_date = (SELECT MAX(snapshot_date) FROM op_hospital)
ORDER BY rnk LIMIT 10;

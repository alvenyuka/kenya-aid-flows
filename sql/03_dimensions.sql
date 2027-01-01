-- One row per activity, with a single donor name, a single sector group, and flags for
-- publishers whose budgets cannot be compared with their disbursements.

-- One sector group per activity. An activity can have money in several sectors and its
-- budget and transaction sectors do not always agree, so the rule is:
-- the group with the most disbursed money; if it never disbursed, the group with the
-- most planned money; if neither, 'Unknown'.
CREATE OR REPLACE TABLE activity_sector AS
WITH disbursed_by_group AS (
    SELECT aid, sector_group, SUM(usd) AS usd
    FROM stg_disbursements
    GROUP BY aid, sector_group
),
planned_by_group AS (
    SELECT aid, sector_group, SUM(budget_usd) AS usd
    FROM stg_budget_lines
    GROUP BY aid, sector_group
),
disbursed_ranked AS (
    SELECT aid, sector_group,
        ROW_NUMBER() OVER (PARTITION BY aid ORDER BY usd DESC, sector_group) AS rank_in_activity
    FROM disbursed_by_group
),
planned_ranked AS (
    SELECT aid, sector_group,
        ROW_NUMBER() OVER (PARTITION BY aid ORDER BY usd DESC, sector_group) AS rank_in_activity
    FROM planned_by_group
)
SELECT
    a.aid,
    COALESCE(d.sector_group, p.sector_group, 'Unknown') AS sector_group
FROM stg_activities AS a
LEFT JOIN disbursed_ranked AS d ON d.aid = a.aid AND d.rank_in_activity = 1
LEFT JOIN planned_ranked AS p ON p.aid = a.aid AND p.rank_in_activity = 1;

-- Donors whose budgets cannot be compared with their payments. I chose the limits after seeing the data.
--   budget_mirrors_actuals: the budget is a copy of the payments (Gates Foundation)
--   budget_partial: the budget covers only part of the spending (CGIAR)
--   budget_needs_based: the budget describes needs, not a plan (UNHCR)
-- Each rule is worked out twice: on all years, and on the years before 2020 for the simple rule in baseline/,
-- so that rule never uses the years it is tested on.
CREATE OR REPLACE TABLE dim_donor AS
WITH periods AS (
    SELECT * FROM (VALUES ('all', 2024), ('before 2020', 2019)) AS p(period, last_year)
),
plan_match AS (
    SELECT
        p.period,
        a.reporting_ref,
        COUNT(*) AS n,
        AVG(CAST(abs(f.ratio - 1) <= 0.01 AS INTEGER)) AS share_within_1pct,
        quantile_cont(f.ratio, 0.5) AS median_ratio
    FROM fact_activity_year AS f
    INNER JOIN stg_activities AS a ON a.aid = f.aid
    INNER JOIN periods AS p ON f.year <= p.last_year
    WHERE f.planned_usd > 0 AND f.disbursement_rows > 0
    GROUP BY p.period, a.reporting_ref
),
yearly AS (
    SELECT
        a.reporting_ref,
        f.year,
        SUM(f.planned_usd) AS planned_usd,
        SUM(f.disbursed_usd) AS disbursed_usd,
        SUM(f.planned_untyped_usd) AS planned_untyped_usd
    FROM fact_activity_year AS f
    INNER JOIN stg_activities AS a ON a.aid = f.aid
    WHERE f.is_comparable
    GROUP BY a.reporting_ref, f.year
),
needs AS (
    SELECT
        p.period,
        y.reporting_ref,
        COUNT(*) AS years,
        MAX(y.disbursed_usd / y.planned_usd) AS highest_yearly_ratio,
        SUM(y.planned_untyped_usd) / SUM(y.planned_usd) AS untyped_share
    FROM yearly AS y
    INNER JOIN periods AS p ON y.year <= p.last_year
    GROUP BY p.period, y.reporting_ref
),
spending AS (
    SELECT
        p.period,
        a.reporting_ref,
        SUM(CASE WHEN t.trans_code = 'E' THEN t.trans_usd ELSE 0 END) AS expenditure_usd,
        SUM(CASE WHEN t.trans_code = 'D' THEN t.trans_usd ELSE 0 END) AS disbursed_usd
    FROM raw_transactions AS t
    INNER JOIN stg_activities AS a ON a.aid = t.aid
    INNER JOIN periods AS p ON t.trans_year BETWEEN 2010 AND p.last_year
    GROUP BY p.period, a.reporting_ref
),
flags AS (
    SELECT
        m.period,
        m.reporting_ref,
        m.n,
        m.share_within_1pct,
        m.median_ratio,
        m.n >= 100 AND m.share_within_1pct >= 0.95 AS mirrors,
        m.n >= 100 AND m.median_ratio > 3 AS partial,
        COALESCE(n.years >= 3 AND n.highest_yearly_ratio < 0.30 AND n.untyped_share >= 0.7
                 AND s.expenditure_usd > s.disbursed_usd, FALSE) AS needs_based
    FROM plan_match AS m
    LEFT JOIN needs AS n ON n.period = m.period AND n.reporting_ref = m.reporting_ref
    LEFT JOIN spending AS s ON s.period = m.period AND s.reporting_ref = m.reporting_ref
),
donors AS (
    SELECT reporting_ref, mode(reporting) AS donor_name
    FROM stg_activities
    GROUP BY reporting_ref
)
SELECT
    d.reporting_ref,
    d.donor_name,
    COALESCE(f.n, 0) AS activity_years_with_plan_and_disbursement,
    f.share_within_1pct,
    f.median_ratio,
    COALESCE(f.mirrors, FALSE) AS budget_mirrors_actuals,
    COALESCE(f.partial, FALSE) AS budget_partial,
    COALESCE(f.needs_based, FALSE) AS budget_needs_based,
    COALESCE(b.mirrors, FALSE) AS budget_mirrors_actuals_pre2020,
    COALESCE(b.partial, FALSE) AS budget_partial_pre2020,
    COALESCE(b.needs_based, FALSE) AS budget_needs_based_pre2020
FROM donors AS d
LEFT JOIN flags AS f ON f.reporting_ref = d.reporting_ref AND f.period = 'all'
LEFT JOIN flags AS b ON b.reporting_ref = d.reporting_ref AND b.period = 'before 2020';

-- Which activities report disbursements (D) in any year, and which report only
-- expenditure (E). An E-only activity has no disbursement rows, which does not mean
-- nothing was spent.
CREATE OR REPLACE TABLE activity_reporting AS
SELECT
    a.aid,
    EXISTS (SELECT 1 FROM raw_transactions AS t WHERE t.aid = a.aid AND t.trans_code = 'D') AS reports_disbursements,
    EXISTS (SELECT 1 FROM raw_transactions AS t WHERE t.aid = a.aid AND t.trans_code = 'E') AS reports_expenditure
FROM stg_activities AS a;

CREATE OR REPLACE TABLE dim_activity AS
SELECT
    a.aid,
    a.title,
    a.reporting_ref,
    d.donor_name,
    (d.budget_mirrors_actuals OR d.budget_partial OR d.budget_needs_based) AS publisher_left_out,
    -- The headline set with only the mirror and partial rules, for the "UNHCR put back" sensitivity.
    (d.budget_mirrors_actuals OR d.budget_partial) AS publisher_left_out_without_needs_rule,
    d.budget_needs_based,
    -- Used by the baseline: the Gates copy rule uses all years (a copied budget is a feature of
    -- the budget, not of the outcome); CGIAR and UNHCR use only years before 2020.
    (d.budget_mirrors_actuals OR d.budget_partial_pre2020 OR d.budget_needs_based_pre2020) AS publisher_left_out_baseline,
    r.reports_disbursements,
    r.reports_expenditure,
    s.sector_group,
    COALESCE(n.sector_group_name, s.sector_group) AS sector_group_name
FROM stg_activities AS a
INNER JOIN dim_donor AS d ON d.reporting_ref = a.reporting_ref
INNER JOIN activity_reporting AS r ON r.aid = a.aid
INNER JOIN activity_sector AS s ON s.aid = a.aid
LEFT JOIN dim_sector_group AS n ON n.sector_group = s.sector_group;

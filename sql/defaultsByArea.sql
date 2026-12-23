-- Default = the loan was ever 90 or more days late, or the lender took the home.

-- 1. All of Texas
WITH loan_outcomes AS (
    SELECT
        loan_id,
        max(CASE WHEN months_late >= 3 OR delinquency_status = 'RA'
                 THEN 1 ELSE 0 END) AS defaulted
    FROM payments
    GROUP BY loan_id
)
SELECT
    count(*)                                    AS loans,
    sum(defaulted)                              AS defaults,
    round(100.0 * sum(defaulted) / count(*), 2) AS default_rate_pct
FROM loan_outcomes;

-- 2. By area (first three digits of the ZIP code)
WITH loan_outcomes AS (
    SELECT
        loan_id,
        max(CASE WHEN months_late >= 3 OR delinquency_status = 'RA'
                 THEN 1 ELSE 0 END) AS defaulted
    FROM payments
    GROUP BY loan_id
)
SELECT
    loans.zip3,
    count(*)                                    AS loans,
    sum(defaulted)                              AS defaults,
    round(100.0 * sum(defaulted) / count(*), 2) AS default_rate_pct
FROM loans
JOIN loan_outcomes ON loan_outcomes.loan_id = loans.loan_id
WHERE loans.zip3 BETWEEN '750' AND '799'
   OR loans.zip3 IN ('733', '885')
GROUP BY loans.zip3
ORDER BY default_rate_pct DESC;
-- How many loans are missing key facts?
SELECT
    count(*)                       AS loans,
    count(*) - count(credit_score) AS missing_credit_score,
    count(*) - count(dti)          AS missing_dti,
    count(*) - count(zip3)         AS missing_zip3
FROM loans;

-- How many monthly rows are on time, and how many are late?
SELECT
    delinquency_status,
    count(*) AS monthly_rows
FROM payments
GROUP BY delinquency_status
ORDER BY monthly_rows DESC;
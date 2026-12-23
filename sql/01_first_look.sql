-- How many loans are there, and how many monthly rows?
SELECT count(*) AS loans FROM loans;

SELECT count(*) AS monthly_rows FROM payments;

-- How many loans were made in each quarter, and what did they look like on average?
SELECT
    quarter,
    count(*)                       AS loans,
    round(avg(credit_score))       AS avg_credit_score,
    round(avg(interest_rate), 2)   AS avg_interest_rate
FROM loans
GROUP BY quarter
ORDER BY quarter;

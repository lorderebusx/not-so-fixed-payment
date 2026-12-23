-- Every number here except the first should be 0, or very close to it.
SELECT
    count(*)                                                      AS loans,
    count(*) - count(DISTINCT loan_id)                            AS duplicate_loans,
    count(*) FILTER (WHERE state <> 'TX')                         AS not_texas,
    count(*) FILTER (WHERE zip3 NOT BETWEEN '750' AND '799'
                       AND zip3 NOT IN ('733', '885'))            AS zip_outside_texas,
    count(*) FILTER (WHERE credit_score NOT BETWEEN 300 AND 850)  AS bad_credit_score,
    count(*) FILTER (WHERE interest_rate NOT BETWEEN 1 AND 10)    AS bad_interest_rate
FROM loans;

-- How many loans have no monthly rows at all?
SELECT count(*) AS loans_without_payments
FROM loans
LEFT JOIN payments ON payments.loan_id = loans.loan_id
WHERE payments.loan_id IS NULL;

-- Does any loan have the same month twice?
SELECT count(*) - count(DISTINCT (loan_id, month)) AS repeated_months
FROM payments;
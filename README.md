# The Not-So-Fixed Payment: Insurance Costs and Hidden Mortgage Risk in Texas

A fixed-rate mortgage fixes the loan payment. The full monthly bill also includes home insurance and property taxes, and both can rise. The average Texas homeowners premium went from $1,961 in 2019 to $3,489 in 2025 ([Texas Department of Insurance](https://www.tdi.texas.gov/general/texas-homeowners-insurance-market-overview.html), 2025 preliminary).

**This project asks: do standard mortgage default models underestimate risk in the Texas areas where home insurance costs rose most?**

> **Status: Phase 1 (small database) is done.** The method below is a plan. There are no results yet.

## Why it matters

A lender usually judges a loan on facts such as credit score, debt-to-income ratio and loan-to-value ratio, recorded when the loan is made. If insurance costs climb later, those facts go stale. A model built on them could then understate risk, and the errors could cluster in the same places.

Earlier research by Ge, Johnson and Tzur-Ilan ([Dallas Fed Working Paper 2505](https://www.dallasfed.org/research/papers/2025/wp2505)) finds that higher premiums raise mortgage delinquencies. This project takes the lender's side: how far off is a standard model, where, and does adding insurance costs fix it?

## Planned method

1. **Build a baseline.** Train a default model on loans outside Texas, using only what a lender normally sees.
2. **Test it on Texas.** Compare predicted and actual defaults across areas with low and high premium growth.
3. **Add insurance costs.** Check whether they improve the predictions after controlling for home prices, unemployment, storms and property taxes, including the 2023 increase in the homestead exemption.
4. **Stress test.** Estimate what further premium increases of 20% and 40% would do to defaults.
5. **Look closer at Dallas-Fort Worth.** Compare Collin and Denton counties with other suburbs, using home purchase application records.

**What counts as a default:** a loan that is current today and becomes 90 or more days late within the next 12 months. If there are too few of these, the fallback is 60 days.

**Main period:** 2022 onward.

## Data

| Source | Used for |
|---|---|
| [Freddie Mac Single-Family Loan-Level Dataset](https://www.freddiemac.com/research/datasets/sf-loanlevel-dataset) | Loan details and monthly payment status: all Texas loans, plus a sample from other states |
| [Texas Department of Insurance](https://www.tdi.texas.gov/general/texas-homeowners-insurance-market-overview.html) | Average homeowners premium by county, 2019 to 2025 |
| [FHFA House Price Index](https://www.fhfa.gov/data/hpi/datasets) | Home prices by three-digit ZIP code and county |
| County unemployment, storm and property tax records | Controls (exact sources to be chosen) |
| Home Mortgage Disclosure Act (HMDA) records | Dallas-Fort Worth section |

No loan data is stored in this repository, because Freddie Mac's terms do not allow it to be shared. [data/README.md](data/README.md) covers the rules and where to put the files.

## Known limitations

- **Coarse locations.** Freddie Mac gives only the first three digits of a ZIP code, while premiums are by county. County premiums have to be blended into larger areas, which hides local differences.
- **Average premiums.** The insurance data gives an area's average, so what each borrower pays is unknown.
- **One type of loan.** The data covers mortgages that Freddie Mac bought or guaranteed. The results may not carry over to other loans, such as FHA loans.
- **Cause and effect.** Areas with fast premium growth differ in other ways too. Controls help, but a link between premiums and defaults would not prove that one caused the other.

## Roadmap

- [x] **Phase 0: Setup.** Folders, Python environment, data rules
- [x] **Phase 1: Small database.** One year of Texas loans in DuckDB, with basic SQL
- [ ] **Phase 2: Feasibility check.** All Texas years plus premiums. Are there enough defaults and enough variation?
- [ ] **Phase 3: Basic model.** Logistic regression trained outside Texas and tested on Texas
- [ ] **Phase 4: Basic web app.** A risk map, live on GitHub Pages
- [ ] **Phase 5: Full analysis.** XGBoost, insurance costs and controls
- [ ] **Phase 6: Larger features.** Stress test slider, payment explorer and Dallas-Fort Worth section
- [ ] **Phase 7: Polish.** Findings, charts, tests and full instructions

## Repository layout

```
data/       Data files, kept on your computer only
  raw/        Files exactly as downloaded
  processed/  Files the code creates, such as the DuckDB database
sql/        SQL queries
analysis/   Python scripts
web/        React app (starts in Phase 4)
```

## Set up

You need [uv](https://docs.astral.sh/uv/getting-started/installation/), which installs Python packages at the exact versions in `uv.lock`.

```
git clone https://github.com/lorderebusx/not-so-fixed-payment.git
cd not-so-fixed-payment
uv sync
uv run python analysis/checkSetup.py
```

The last command should end with `Setup works.`

## Build the loan database

Download the 2022 loan files into `data/raw/freddieMac/` ([instructions](data/README.md#getting-the-loan-files)), then run:

```
uv run python analysis/loadLoans.py 2022
uv run python analysis/runSql.py sql/firstLook.sql
```

The first command keeps only Texas loans and creates two tables: `loans` (one row per loan) and `payments` (one row per loan per month). The second runs a file of SQL queries and prints the results.

## License

The code is under the [MIT License](LICENSE). The license does not cover the data, which stays under each provider's own terms.

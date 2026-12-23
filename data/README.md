# Data

Everything in this folder stays on your computer. Git ignores all of it except the README files.

- `raw/` holds files exactly as downloaded. Never edit them.
- `processed/` holds files the code creates. It should always be safe to delete and rebuild.

## Freddie Mac rules

Checked on 2026-12-23 against Freddie Mac's [terms](https://capitalmarkets.freddiemac.com/crt/docs/pdfs/fre_terms_conditions_sflld.pdf) and [FAQ](https://www.freddiemac.com/fmac-resources/research/pdf/faq.pdf). This is a plain-language summary, so the terms themselves decide any close call.

**Allowed**
- Using the data for academic or research purposes.
- Publishing the results, if this is noncommercial and nobody could use them to recreate any part of the dataset or identify a person.

**Not allowed**
- Sharing the data, in any format, without a separate license from Freddie Mac.
- Linking the data to other information to identify a person.

**What this project does to follow them**
- Loan records are never committed, uploaded or shown in the web app. That includes single example rows and sample files.
- The README and web app show only grouped results, such as a default rate for an area. Groups with very few loans are combined or hidden. The cutoff will be set in Phase 2, once we can see the counts.
- Outside data is joined by area and date only. Loans are never matched one by one to HMDA or property records.
- The project stays noncommercial. Any commercial use would need a new look at the terms.

## Getting the loan files

1. Register on the [dataset page](https://www.freddiemac.com/research/datasets/sf-loanlevel-dataset) and accept the terms. Each user needs their own account.
2. Save the downloads in `raw/freddie_mac/`.

3. For Phase 1, download the 2022 Standard Dataset. Leave the zip as it is, because the loading script reads inside it.

The script expects the file layout Freddie Mac introduced in July 2026. It stops with a message if a file has a different number of columns.

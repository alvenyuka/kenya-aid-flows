# Technical notes

How the figures are worked out, and the full tables. The findings are in the [README](../README.md).

## What is compared

One **case** is one project in one calendar year. A case is compared only when:

- the donor's first yearly budgets cover the whole year, and the plan is above zero;
- at least one payment is reported in that year;
- the donor is not one of the three left out below.

That leaves 2,901 cases from 1,416 projects, out of 46,232.

| Word | Meaning here |
|---|---|
| Planned | The first budget. A budget with no type counts as a first budget, as the [IATI standard](https://iatistandard.org/en/iati-standard/203/activity-standard/iati-activities/iati-activity/budget/) says |
| Paid | Payments by the donor (code D) dated in that year |
| Arrived | Paid, but never more than the plan |
| Fell short | Paid less than 70% of the plan. The 70% line is my choice |

The code uses longer names: a case is an `activity_year`, a donor is a `publisher`, and falling short is `slippage` or `under_70`.

The idea comes from an official measure of how predictable aid is ([GPEDC indicator 5a](https://www.effectivecooperation.org/system/files/2021-02/Global%20Partnership%20Monitoring_Indicator%20Framework.pdf)). Mine uses calendar years, single projects and charities as well as governments, so the two can't be compared directly.

## Results by year

"Paid / planned" counts extra money too, so it can go above 1.

| Year | Cases | Planned ($m) | Paid ($m) | Arrived | With UNHCR | Paid / planned | Middle case | Fell short |
|---|---|---|---|---|---|---|---|---|
| 2010 | 90 | 145 | 137 | 68% | 68% | 0.94 | 1.05 | 15.6% |
| 2011 | 107 | 197 | 212 | 74% | 74% | 1.07 | 1.16 | 11.2% |
| 2012 | 169 | 256 | 291 | 78% | 78% | 1.14 | 1.03 | 13.0% |
| 2013 | 157 | 255 | 261 | 77% | 77% | 1.02 | 1.09 | 22.3% |
| 2014 | 141 | 244 | 208 | 66% | 66% | 0.85 | 1.00 | 25.5% |
| 2015 | 151 | 238 | 233 | 78% | 78% | 0.98 | 0.93 | 27.2% |
| 2016 | 181 | 219 | 203 | 68% | 43% | 0.93 | 0.92 | 34.8% |
| 2017 | 189 | 249 | 255 | 74% | 50% | 1.02 | 0.95 | 29.6% |
| 2018 | 225 | 304 | 347 | 71% | 51% | 1.14 | 0.96 | 32.9% |
| 2019 | 228 | 322 | 320 | 80% | 60% | 0.99 | 0.95 | 34.2% |
| 2020 | 240 | 363 | 327 | 75% | 58% | 0.90 | 0.93 | 35.0% |
| 2021 | 270 | 412 | 331 | 73% | 73% | 0.80 | 0.91 | 41.1% |
| 2022 | 200 | 417 | 376 | 68% | 68% | 0.90 | 0.88 | 32.5% |
| 2023 | 275 | 420 | 406 | 71% | 56% | 0.97 | 0.93 | 29.1% |
| 2024 | 278 | 591 | 545 | 77% | 63% | 0.92 | 0.93 | 24.1% |

The spread of single cases is in [this chart](../figures/ratio_distribution.png).

## Weakest donors and sectors

Only groups with at least 10 cases are ranked (27 donors and 27 sectors). Several rest on little money, so read the planned column first.

| Reporting organisation | Cases | Planned ($m) | Arrived | Paid / planned |
|---|---|---|---|---|
| Diakonia | 11 | 1 | 1% | 0.01 |
| International Trade Centre (ITC) | 30 | 13 | 3% | 0.03 |
| Stichting Agriterra | 52 | 4 | 15% | 0.15 |
| International Organization for Migration (IOM) | 10 | 7 | 38% | 0.52 |
| HelpAge International | 28 | 20 | 44% | 0.44 |
| Global Environment Facility | 47 | 33 | 54% | 0.79 |
| Hivos | 17 | 38 | 55% | 0.57 |
| Mensen met een Missie | 11 | 6 | 57% | 0.62 |
| AFD | 38 | 55 | 60% | 0.75 |
| Liverpool School of Tropical Medicine | 11 | 2 | 66% | 0.71 |

| Sector group | Cases | Planned ($m) | Arrived | Paid / planned |
|---|---|---|---|---|
| Unknown | 16 | 27 | 13% | 0.14 |
| Unallocated or unspecified | 14 | 7 | 18% | 0.20 |
| Energy generation, renewable sources | 41 | 19 | 25% | 0.35 |
| Energy policy | 31 | 461 | 49% | 0.75 |
| Basic education | 75 | 75 | 50% | 0.60 |
| Post-secondary education | 84 | 65 | 55% | 0.79 |
| Industry | 41 | 25 | 59% | 0.73 |
| Health, general | 147 | 70 | 68% | 0.97 |
| Population and reproductive health | 101 | 101 | 68% | 0.92 |
| Other social infrastructure | 95 | 89 | 72% | 0.78 |

Almost all the energy policy money ($460.7 million) is four power projects of the African Development Bank, so read it with the note on that bank below.

## How the answer changes

Each row changes one choice.

| Version | Cases | Arrived | Paid / planned |
|---|---:|---:|---:|
| Main result | 2,901 | 73% | 0.96 |
| UNHCR put back | 2,909 | 61% | 0.79 |
| Without the African Development Bank | 2,690 | 75% | 0.88 |
| Direct spending counted as payments | 2,901 | 76% | 1.00 |
| Only budgets that state their type | 2,000 | 73% | 0.98 |
| Plans covering part of a year | 3,527 | 72% | 1.08 |
| Budgets of several years, split evenly | 532 | 77% | 2.90 |
| No payment counted as zero | 3,611 | 63% | 0.82 |

The African Development Bank is 211 cases and $2.38 billion, 51% of the planned money. In all 45 of its projects, every budget line is the same amount in the bank's own currency unit. Among other donors, 9% of budgets with more than one line look like that, counting each project and sector separately. The notebook works this out. So its plan looks like a loan total split evenly. Without it, 64% of projects fell short again after a bad year, against 12% after a good one.

The last row adds 710 cases from projects that report payments in other years. Another 2,687 come from projects that never report a payment, and I left those out.

## Donors left out

| Donor | Why | The rule |
|---|---|---|
| Gates Foundation | All 1,090 cases are within 1% of the plan, so the budget looks copied from the payments | At least 100 cases, 95% within 1% |
| CGIAR | Usually pays 4.47 times its budget, so the budget covers only part of its work | At least 100 cases, typical ratio above 3 |
| UNHCR | Its budget describes needs. Only 20% of $1.35 billion arrived | At least 3 years, under 30% paid every year, most budgets without a type, and more direct spending than payments |

I set these limits after seeing the numbers. The UNHCR rule is written to fit UNHCR.

## Cleaning

| Table and rule | Rows removed | USD removed ($m) |
|---|---|---|
| activities: duplicates | 9 | 0 |
| transactions: incoming funds (codes IF and 11) | 102,089 | 11,153 |
| transactions: non-ODA flow types | 5,863 | 14,453 |
| transactions: impossible dates | 824 | 2,284 |
| transactions: exact duplicates | 7,403 | 4,095 |
| transactions: negative commitments and disbursements | 18,815 | -3,691 |
| transactions: no matching activity | 1 | 0 |
| budgets: planned-disbursement rows | 24,209 | 3,479 |
| budgets: impossible dates | 5,217 | 9,567 |
| budgets: exact duplicates | 2,753 | 23,239 |
| budgets: negative budgets | 1,386 | -294 |

The receiver's copy of a payment is removed so money isn't counted twice. "Non-ODA" means money that isn't aid, such as private investment. Rows with no sector are kept and marked "Unknown".

## Does the missing money arrive later?

`baseline/follow_up.py` puts each case beside the same project's next year.

- 771 cases before 2024 fell short, and 354 have a next year that can be compared. The rest often have no payment or no yearly budget the next year, so nobody can tell from this data what happened to them.
- The 354 cases were missing $698 million. The next year, 11% of that was paid on top of the new plan. The African Development Bank is 67% of the missing money. Without it, the 11% is 8%.
- If every dollar paid the next year was late money, it would cover 57%.

## Can a shortfall be predicted?

All tests use 2020 to 2024, and only the years before each case.

| | Flags | Flags that were right | Shortfalls found |
|---|---:|---:|---:|
| Simple rule: got under 70% in earlier years | 192 | 67% | 59% |
| Logistic regression, same number of flags | 192 | 65% | 58% |

- 706 cases have an earlier year, and 31% of them fell short.
- The model learns from 779 cases before 2020. Ranked over every possible cut-off, it scores 0.70 against 0.66 for the rule (PR-AUC). The model ranks slightly better, but with 706 cases the gap could be chance.
- 332 cases from 2020 on were the first year a project was ever paid. For 281 of them the donor had a record on other projects. Flagging donors under 70% raised 35 flags, 30 of them right, out of 92 shortfalls. Seven of the flags are one donor, the International Trade Centre.

## Mistakes I found and fixed

- **Splitting long budgets evenly made no sense.** Those cases paid 2.90 times the plan. I now compare only years covered by yearly budgets.
- **2025 looked like a collapse.** Payments were 25% below 2024. Donors report late, so I stop at 2024.
- **My first table rounded dates to the nearest year.** A payment in August 2019 counted as 2020. It only affected the table before cleaning.

## Other limits

- If a donor and its partner both report the same payment as their own, both are counted.
- Negative amounts are corrections. I removed them, because the payment they correct is often missing.
- Overlapping budgets are added together. That is 0.2% of the planned money.
- Sector names come from a list I typed from the OECD codes.
- I have not compared the yearly totals with official figures for Kenya.

## How it is checked

Ten SQL checks run after the tables are built, for example that no payment is lost between steps. The tests cover each cleaning rule with small hand-made tables, and compare the README with the results files. GitHub runs the tests on every change, and is set to download fresh data and rebuild everything each month.

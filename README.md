# Kenya Aid Flows

Donors tell Kenya how much money they plan to send each year. I used their public records to check how much of it arrives on time.

**73% does. And when a project gets less than 70% of its plan, it usually does so again the next year.**

[![tests](https://github.com/alvenyuka/kenya-aid-flows/actions/workflows/refresh.yml/badge.svg)](https://github.com/alvenyuka/kenya-aid-flows/actions/workflows/refresh.yml)

![Bar chart of aid planned for Kenya each year from 2010 to 2024, and how much of it arrived in its year, for the 2,901 cases I could compare](figures/planned_vs_disbursed_by_year.png)

**See the results page:** [kenya-aid-flows.vercel.app](https://kenya-aid-flows.vercel.app)

## The problem

Suppose a donor plans to pay for a clinic this year. The county hires builders, but only half the money comes, so the work stops.

Donors publish their budgets and payments in a shared format called IATI, but the records are messy. I cleaned them and compared the plan with the payments, year by year.

## What I found

I could fairly compare 2,901 cases between 2010 and 2024. One case is one project in one year.

**1. How much of the planned money arrived on time?** 73%. Donors planned $4.63 billion, and $3.40 billion of it came in its year. I did not count money above a project's plan, so one project's extra cannot hide another's gap. Counting everything, $4.45 billion was paid out.

**2. Is it just a few bad projects?** No, it is common. In 28.9% of cases, less than 70% of the planned money arrived. I call that falling short.

**3. Does the missing money arrive a year later?** Little of it shows up as extra. I could follow 354 of 771 shortfalls into the next year. After a year that fell short, 64% of projects fell short again. After a year that went fine, 13% did. Only 11% of the missing money came on top of the next year's plan. At most 57% could have come that year, because I can't see late money hidden inside the new plan.

![Bar chart. After a year that went fine, 13% of projects fell short the next year. After a year that fell short, 64% did](figures/after_a_short_year.png)

**4. Can you see a shortfall coming?** Often. I flagged projects that got under 70% of their plan in earlier years, and tested this on 706 later cases. 67% of the flags were right, and they found 59% of the shortfalls. Flagging every case would be right 31% of the time. With the same number of flags, a machine learning model did no better.

**5. What about a project that was never paid before?** The donor's other projects help a little. Out of 281 new projects, this raised 35 flags, and 30 were right. But 92 fell short, so it missed most of them.

**One exception changes the answer.** I left out three organisations whose budgets can't be compared with their payments. The main one is UNHCR, the UN refugee agency, whose budget describes what refugees need. With UNHCR included, the 73% falls to 61%.

## What I would do with this

- **A county or ministry:** don't treat a project's yearly plan as certain. About 3 in 10 got under 70% of it. After a bad year, plan for another.
- **A donor:** publish the payments you expect each year, not the total split into equal parts. Only then can a county plan around them.

## How I built it

1. **Download.** Python collects the Kenya records from the d-portal website: 469,065 transactions and 113,136 budget lines.
2. **Inspect.** Before cleaning, I built the simplest table of planned against paid. Payments were nearly five times the plan in one year and a fifth of it in another, so the raw data could not be trusted. In 2018, one organisation had repeated its budgets, adding nearly $12 billion that was never planned.
3. **Clean.** I removed 102,089 records where the receiver reported the same money again, 7,403 exact duplicates and 824 records with impossible dates, among others. Every rule records how many rows it removed.
4. **Compare.** SQL queries in DuckDB, a small database in one file, match each project's plan to its payments.
5. **Check.** Ten SQL checks look for mistakes, such as money lost between steps. If one fails, the pipeline stops.
6. **Report.** The last step writes the charts and the web page.

The [notebook](https://nbviewer.org/github/alvenyuka/kenya-aid-flows/blob/main/Kenya_Aid_Flows.ipynb) walks through it from the raw data to the answers.

## Choices I made

- **I compare payments with the first budget rather than the revised one.** A revised budget can hide the fact that the plan was missed.
- **The latest year is not included.** Payments for 2025 looked like a sudden collapse, which I treated as late reporting, so the analysis stops at 2024.
- **I tried a simple rule first instead of going straight to machine learning.** It turned out to be just as good at raising flags.

## Limits

- **One donor is half of the planned money.** The African Development Bank publishes each project as equal instalments, which look like a loan total divided up and not a real yearly plan. Without it, 75% arrived and the pattern in question 3 stays the same.
- Only 2,901 of 46,232 cases had enough information to compare. The donors who report well may not be typical.
- Projects with a budget but no reported payment are left out, because I cannot tell "not paid" from "not reported". Counting the ones I could check as zero gives 63% instead of 73%.
- A project can look short because its plan changed, not because the donor failed.
- I decided which organisations to leave out after seeing their numbers. The reasons are in the technical notes.

## How to run it

You need Python 3.13.

```bash
pip install -r requirements.txt
python -m pytest               # runs the tests on the saved results
python run_all.py --refresh   # downloads today's records and rebuilds everything
```

The download takes about a quarter of an hour. Donors keep updating their records, so a new run gives slightly different figures from the ones here.

## Where things are

The folders follow the order of the work: `ingest/`, `clean/`, `warehouse/`, `sql/`, `checks/`, `model/`, `report/`, `site/`. The [technical notes](docs/TECHNICAL_NOTES.md) have the tables by year, donor and sector.

## License

MIT, see [LICENSE](LICENSE). Data: IATI publishers via d-portal.org, retrieved 2026-10-19.

Alven Yuka · [LinkedIn](https://www.linkedin.com/in/alven-yuka-610b78174/) · [Email](mailto:alvenyuka2@gmail.com)

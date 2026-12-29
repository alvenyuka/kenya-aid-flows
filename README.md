# Kenya Aid Flows

Donors plan to send Kenya money every year. I used public aid records to check how much of it arrives in the year it was planned for.

[![tests](https://github.com/alvenyuka/kenya-aid-flows/actions/workflows/refresh.yml/badge.svg)](https://github.com/alvenyuka/kenya-aid-flows/actions/workflows/refresh.yml)

![Bar chart of aid planned and aid paid out for Kenya each year from 2010 to 2024](figures/planned_vs_disbursed_by_year.png)

**See the results page:** [kenya-aid-flows.vercel.app](https://kenya-aid-flows.vercel.app)

## The problem

Suppose a donor plans to pay for a clinic this year. The county hires builders, but only half the money comes. The work stops, whether or not the rest arrives next year.

Donors publish their budgets and payments in an open standard called IATI, but the records are messy. I built a pipeline that cleans them and compares the plan with the payments, year by year.

## What I found

I could fairly compare 2,901 cases between 2010 and 2024. One case is one project in one year.

**1. How much of the planned money arrived on time?** 73%. Donors planned $4.63 billion, and $3.40 billion of it came in its year. I did not count money above a project's plan, so one project's extra cannot hide another's gap. Counting everything, $4.45 billion was paid out.

**2. Is it just a few bad projects?** No, it is common. In 28.9% of cases, less than 70% of the planned money arrived.

**3. Can you see a shortfall coming?** Partly. I flagged projects that had already fallen short in earlier years and tested this on 706 cases, 31% of which fell short. 67% of the flags were right, and they found 59% of the shortfalls. Projects with no history cannot be judged this way. A machine learning model did no better when it raised the same number of flags.

**4. Where are the gaps biggest?** Energy policy stands out for its size: $461 million was planned and 49% arrived.

**One exception changes the answer.** I left out three organisations whose budgets cannot be compared with their payments. The main one is UNHCR, the UN refugee agency, whose budget describes what refugees need. With UNHCR included, the 73% falls to 61%.

![Histogram of the share of planned money that arrived: many cases sit near 100%, with a long tail of shortfalls](figures/ratio_distribution.png)

## How I built it

1. **Download.** Python collects the Kenya records from the d-portal website: 469,065 transactions and 113,136 budget lines.
2. **Inspect.** Before cleaning, I built the simplest table of planned against paid. It swung wildly from year to year, which told me the raw data could not be trusted.
3. **Clean.** I removed 102,089 payments that the receiver had reported a second time, 7,403 exact duplicates and 824 impossible dates, among others. Every rule records how many rows it removed.
4. **Compare.** SQL queries in DuckDB, a small database in one file, match each project's plan to its payments.
5. **Check.** Ten SQL checks look for mistakes, such as money lost between steps. If one fails, the pipeline stops.
6. **Report.** The last step writes the charts and the web page.

## Choices I made

- **I compare payments with the first budget rather than the revised one.** A revised budget can hide the fact that the plan was missed.
- **The latest year is not included.** Payments for 2025 looked like a sudden collapse, which I treated as late reporting, so the analysis stops at 2024.
- **I tried a simple rule first instead of going straight to machine learning.** It turned out to be just as good at raising flags.

## Limits

- Only 2,901 of 46,232 cases had enough information to compare. The donors who report well may not be typical.
- Projects with a budget but no reported payment are left out, because I cannot tell "not paid" from "not reported". The true share that arrived could be lower.
- A project can look short because its plan changed, not because the donor failed.
- I decided which organisations to leave out after seeing their numbers. The reasons are in the technical notes.

## How to run it

You need Python 3.13.

```bash
pip install -r requirements.txt
python run_all.py     # runs everything; the first download takes about 14 minutes
python -m pytest      # runs the tests
```

## Where things are

The folders follow the order of the work: `ingest/`, `clean/`, `warehouse/`, `sql/`, `checks/`, `model/`, `report/`, `site/`. For the tables by year, donor and sector, and every exception, see the [technical notes](docs/TECHNICAL_NOTES.md).

## License

MIT, see [LICENSE](LICENSE). Data: IATI publishers via d-portal.org, retrieved 2026-10-19.

Alven Yuka · [LinkedIn](https://www.linkedin.com/in/alven-yuka-610b78174/) · [Email](mailto:alvenyuka2@gmail.com)

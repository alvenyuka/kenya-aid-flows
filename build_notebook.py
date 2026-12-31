"""Write Kenya_Aid_Flows.ipynb. Edit this file, not the notebook, then run:

    python run_all.py          (once, to download the data and build the database)
    python build_notebook.py
    python -m jupyter nbconvert --to notebook --execute --inplace Kenya_Aid_Flows.ipynb
"""
import nbformat as nbf

NOTEBOOK = "Kenya_Aid_Flows.ipynb"
cells = []


def md(text):
    cells.append(nbf.v4.new_markdown_cell(text.strip()))


def code(text):
    cells.append(nbf.v4.new_code_cell(text.strip()))


md("""
# Does aid to Kenya arrive in the year it was planned for?

Donors publish what they plan to spend and what they pay. I compare the two for 2010 to 2024.

**Result:** 73% of the planned money arrived in its year. A project that falls short usually falls short again the next year.

## 1. Inspect the data

Donors report in a shared format called IATI. I downloaded the Kenya records from d-portal.org on 19 October 2026.
""")
code("""
import json
import sys
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd

sys.path += ["clean", "baseline"]
pd.options.display.float_format = "{:,.2f}".format

def newest(name):
    return sorted(Path("data/raw").glob(f"{name}_*.csv"))[-1]


activities = pd.read_csv(newest("act"), low_memory=False)
payments = pd.read_csv(newest("trans"), low_memory=False, dtype={"trans_code": str, "trans_flow_code": str})
budgets = pd.read_csv(newest("budget"), low_memory=False)
print("Projects:", len(activities), " Transactions:", len(payments), " Budget lines:", len(budgets))
payments[["aid", "trans_day", "trans_code", "trans_flow_code", "trans_currency", "trans_value", "trans_usd", "trans_sector"]].head()
""")
code("""
payments["date"] = pd.to_datetime(payments["trans_day"], unit="D", errors="coerce")
print("Earliest and latest date:", payments["date"].min().date(), payments["date"].max().date())
print("Dated after 2026:", (payments["date"].dt.year > 2026).sum())
print("Negative amounts:", (payments["trans_usd"] < 0).sum())
print("Budget lines with no type:", budgets["budget_type"].isna().sum())
print("Kinds of row in the budget table:", budgets["budget"].value_counts().to_dict())
payments["trans_code"].value_counts().head(5).to_frame("rows")
""")
md("""
Several things need care:

- `D` is a payment by the donor. `IF` is the receiver reporting the **same** money, and `11` is money the receiver was promised. Adding them would count money twice.
- Some dates are impossible, and some amounts are negative.
- The budget table mixes budgets with a second kind of row, called `plan`.

## 2. What happens without cleaning?

I add up first budgets and payments by year, as they are.
""")
code("""
first_budgets = budgets[budgets["budget_type"] == 1].copy()
first_budgets["year"] = pd.to_datetime(first_budgets["budget_day_start"], unit="D", errors="coerce").dt.year
paid_rows = payments[payments["trans_code"] == "D"]

raw = pd.DataFrame({
    "planned, $m": first_budgets.groupby("year")["budget_usd"].sum() / 1e6,
    "paid, $m": paid_rows.groupby(paid_rows["date"].dt.year)["trans_usd"].sum() / 1e6,
})
raw["paid / planned"] = raw["paid, $m"] / raw["planned, $m"]
raw.index = raw.index.astype(int)
raw.loc[2015:2024]
""")
md("""
**This can't be right.** Payments go from three times the plan in one year to a fifth of it in another. Donors don't behave like that, so I look at the $14 billion planned in 2018.

""")
code("""
in_2018 = first_budgets[first_budgets["year"] == 2018]
same = ["aid", "budget_day_start", "budget_day_end", "budget_sector", "budget_usd"]
repeats = in_2018[in_2018.duplicated(same)]
print(f"Repeated budget lines: {len(repeats)} of {len(in_2018)}, worth ${repeats['budget_usd'].sum() / 1e9:.1f} billion")
repeats["aid"].str[:15].value_counts().head(3).to_frame("repeats by donor code")
""")
md("""
**Found it.** One Dutch organisation, Nuffic (`NL-KVK-41150085`), published the same budget lines again and again. The copies add nearly $12 billion that was never planned.

## 3. Clean it

Each rule is a small function in `clean/`. It prints how many rows it removes, so nothing disappears quietly.
""")
code("""
from clean_activities import clean_activities
from clean_budgets import clean_budgets
from clean_transactions import clean_transactions

project_ids = set(clean_activities(activities)["aid"])
clean_payments = clean_transactions(payments, project_ids)
clean_plans = clean_budgets(budgets, project_ids)
""")
md("""
The biggest removal is the receivers' copies: 102,089 rows.

## 4. Match each plan to its payments

Budgets often cover a July to June year, so each budget is split over calendar years by days. The SQL files do this for every project. Here is one of them.
""")
code("""
database = duckdb.connect("data/aid_flows.duckdb", read_only=True)
database.execute('''
    SELECT year, donor_name, planned_usd, disbursed_usd AS paid_usd, ratio AS paid_over_planned
    FROM comparable_activity_years
    WHERE aid = '47122-KEN-HSS'
    ORDER BY year
''').df()
""")
md("""
I compare a project and a year only when yearly budgets cover the whole year and at least one payment is reported. I call that one **case**.

## 5. Can every donor be compared?

For each donor, I look at how close payments are to plans.
""")
code("""
database.execute('''
    SELECT donor_name, activity_years_with_plan_and_disbursement AS cases,
           share_within_1pct * 100 AS "within 1% of plan, %", median_ratio AS "typical paid / planned"
    FROM dim_donor
    WHERE budget_mirrors_actuals OR budget_partial OR budget_needs_based
    ORDER BY donor_name
''').df()
""")
md("""
These three can't.

- **Gates Foundation:** every payment matches its budget, so the budget looks copied from the payments.
- **CGIAR:** payments are usually more than four times the budget, so the budget covers only part of the work.
- **UNHCR:** its budget is what refugees need, not what it expects to receive.

I leave them out. UNHCR changes the answer a lot, so I show both results.

## 6. How much arrived?

Money above a project's plan is not counted, so one project's extra can't hide another's gap.
""")
code("""
cases = database.execute("SELECT * FROM comparable_activity_years").df()
with_unhcr = database.execute("SELECT * FROM comparable_with_needs_based").df()

print(f"Cases: {len(cases):,}")
print(f"Planned: ${cases['planned_usd'].sum() / 1e9:.2f} billion")
print(f"Arrived in its year: ${cases['arrived_usd'].sum() / 1e9:.2f} billion, {cases['arrived_usd'].sum() / cases['planned_usd'].sum():.0%}")
print(f"With UNHCR: {with_unhcr['arrived_usd'].sum() / with_unhcr['planned_usd'].sum():.0%}")
print(f"Cases that got under 70% of the plan: {cases['is_under_70'].mean():.1%}")

ax = cases["ratio"].clip(upper=3).plot.hist(bins=60, figsize=(8, 3.2), color="#1f4e79")
ax.axvline(0.7, color="#d98c1f", linestyle="--", label="70% of plan")
ax.set_xlabel("Paid out divided by planned (above 3 shown at 3)")
ax.set_ylabel("Cases")
ax.legend()
plt.show()
""")
md("""
From here on, **falling short** means getting under 70% of the plan.

Before going further, I check whether one donor carries the result.
""")
code("""
by_donor = cases.groupby("donor_name")["planned_usd"].sum().sort_values(ascending=False) / 1e6
print(by_donor.head(3).round(0))

bank = cases["donor_name"] == "African Development Bank"
others = cases[~bank]
print(f"\\nThe bank's share of the planned money: {cases.loc[bank, 'planned_usd'].sum() / cases['planned_usd'].sum():.0%}")
print(f"Arrived without it: {others['arrived_usd'].sum() / others['planned_usd'].sum():.0%}")

bank_budgets = budgets[(budgets["budget"] == "budget") & budgets["aid"].isin(cases.loc[bank, "aid"])]
sizes = bank_budgets.groupby(["aid", "budget_sector"])["budget_value"].nunique()
print(f"Bank projects where every budget line is the same amount: {(sizes == 1).sum()} of {len(sizes)}")

other_budgets = budgets[(budgets["budget"] == "budget") & budgets["aid"].isin(others["aid"])]
groups = other_budgets.groupby(["aid", "budget_sector"])["budget_value"].agg(["size", "nunique"])
groups = groups[groups["size"] > 1]
print(f"Same check on the other donors' budgets: {(groups['nunique'] == 1).mean():.0%}")
""")
md("""
**One donor is half of the money.** The African Development Bank splits each project into equal amounts, so its budget looks like a loan total divided up, not a real yearly plan.
Without it the answer barely moves, so I keep it in and say so.

## 7. Does the missing money arrive a year later?

I look at the same project one year after it fell short.
""")
code("""
from follow_up import add_next_year, load_cases, next_year_results

pairs = add_next_year(load_cases())
print(pairs.groupby("short")["short_next"].agg(["size", "mean"]).rename(columns={"size": "cases", "mean": "short the next year"}))

next_year = next_year_results(load_cases())
print(f"\\nMissing money: ${next_year['missing_usd'] / 1e6:,.0f} million")
print(f"Paid the next year on top of that year's plan: {next_year['share_made_up']:.0%} of it")
print(f"If every dollar paid the next year was late money: {next_year['share_made_up_at_most']:.0%}")
""")
md("""
**A project that falls short usually does it again:** 64%, against 13% after a year that went fine. Little of the missing money shows up as extra. Some may be inside the next
year's plan, and I can't see that. But for these 354 shortfalls, at least 43% did not arrive the next year.

## 8. Can a shortfall be predicted?

That suggests a simple rule: flag a project that got under 70% of its plan in earlier years. I test it on 2020 to 2024, using only the years before each case, and
compare it with a logistic regression that also knows the donor's record, the sector and the size of the plan.
""")
code("""
model = json.load(open("outputs/model_results.json"))
scores = pd.DataFrame({
    "Simple rule": model["baseline"]["flags"],
    "Model, same number of flags": model["model"]["same_number_of_flags_as_baseline"],
}).T
scores.columns = ["flags", "flags that were right", "shortfalls found"]
print(f"{model['test_rows']} cases, {model['test_base_rate_under_70']:.0%} fell short")
scores
""")
md("""
At the same number of flags the model is no better, so I would use the rule. Anyone can check it by hand.

The rule needs a history. For a project that was never paid before, I try the donor's record on its other projects.
""")
code("""
json.load(open("outputs/follow_up.json"))["new_projects"]
""")
md("""
30 of the 35 flags were right, but they found only 30 of the 92 shortfalls. It is a useful warning, not a full answer.

## 9. What I take from this

- A project's yearly plan is not certain. About 3 in 10 got under 70% of it.
- After one bad year, plan for another.
- Check a donor's record before counting on a new project.

**Limits**

- Half of the planned money is one bank, whose budgets look like loan totals split evenly, not real yearly plans.
- Only 2,901 of 46,232 project-years could be compared. Donors who report this well may not be typical.
- Projects with a plan and no reported payment are left out. Counting them as zero gives 63% instead of 73%.
- A project can look short because its plan changed.
- I chose which donors to leave out after seeing their numbers.
""")

notebook = nbf.v4.new_notebook(cells=cells)
notebook.metadata["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
for number, cell in enumerate(notebook.cells):
    cell["id"] = f"cell-{number:02d}"
nbf.write(notebook, NOTEBOOK)
print(f"wrote {NOTEBOOK} with {len(cells)} cells")

"""Two questions about shortfalls. Writes outputs/follow_up.json.

1. When a project falls short, does the missing money arrive the next year?
2. For a project that was never paid before, does the donor's record on other projects help?

Both are also worked out without the largest donor, which is half of the planned money.
"""
import json
import sys
from pathlib import Path

import duckdb

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "report"))
from rounding import round_numbers  # noqa: E402

PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "data" / "aid_flows.duckdb"
OUTPUT_PATH = PROJECT_DIR / "outputs" / "follow_up.json"

THRESHOLD = 0.7
TEST_FIRST_YEAR = 2020
LARGEST_DONOR = "XM-DAC-46002"  # African Development Bank


def load_cases():
    """One row per project and year, for the cases that can be compared."""
    connection = duckdb.connect(str(DB_PATH), read_only=True)
    cases = connection.execute(
        """
        SELECT c.aid, c.reporting_ref AS donor, c.year, c.planned_usd AS planned, c.disbursed_usd AS paid,
               p.first_payment_year
        FROM comparable_activity_years AS c
        INNER JOIN (
            SELECT aid, MIN(trans_year) AS first_payment_year
            FROM raw_transactions
            WHERE trans_code = 'D'
            GROUP BY aid
        ) AS p ON p.aid = c.aid
        ORDER BY c.aid, c.year
        """
    ).df()
    connection.close()
    cases["short"] = cases["paid"] < THRESHOLD * cases["planned"]
    return cases


def add_next_year(cases):
    """Put each case beside the same project's next year. Cases with no next year are left out."""
    next_year = cases[["aid", "year", "planned", "paid", "short"]].copy()
    next_year["year"] = next_year["year"] - 1
    return cases.merge(next_year, on=["aid", "year"], suffixes=("", "_next"))


def next_year_results(cases):
    pairs = add_next_year(cases)
    after_short = pairs[pairs["short"]]
    after_fine = pairs[~pairs["short"]]

    missing = after_short["planned"] - after_short["paid"]
    # Money above next year's own plan, up to the amount that was missing.
    extra = (after_short["paid_next"] - after_short["planned_next"]).clip(lower=0)
    made_up = extra.clip(upper=missing)
    # The most that could be late money: every dollar paid next year.
    at_most = after_short["paid_next"].clip(upper=missing)

    last_year = cases["year"].max()
    return {
        "short_cases_before_last_year": int((cases["short"] & (cases["year"] < last_year)).sum()),
        "short_cases_with_next_year": len(after_short),
        "projects_with_next_year": int(after_short["aid"].nunique()),
        "short_again_after_short_year": float(after_short["short_next"].mean()),
        "fine_cases_with_next_year": len(after_fine),
        "short_after_fine_year": float(after_fine["short_next"].mean()),
        "missing_usd": float(missing.sum()),
        "share_made_up": float(made_up.sum() / missing.sum()),
        "share_made_up_at_most": float(at_most.sum() / missing.sum()),
    }


def new_project_results(cases):
    """Flag a new project when the donor's other projects got under 70% of plan in earlier years.

    New means its first payment came in the year of the case.
    """
    outcomes = []
    flags = []
    flags_by_donor = {}
    new_projects = 0
    for case in cases[cases["year"] >= TEST_FIRST_YEAR].itertuples():
        if case.first_payment_year < case.year:
            continue
        new_projects = new_projects + 1
        earlier = cases[cases["year"] < case.year]
        donor_cases = earlier[earlier["donor"] == case.donor]
        if len(donor_cases) == 0:
            continue
        outcomes.append(case.short)
        flag = donor_cases["paid"].sum() < THRESHOLD * donor_cases["planned"].sum()
        flags.append(flag)
        if flag:
            flags_by_donor[case.donor] = flags_by_donor.get(case.donor, 0) + 1

    right = 0
    for outcome, flag in zip(outcomes, flags):
        if outcome and flag:
            right = right + 1
    return {
        "new_projects": new_projects,
        "donor_has_record": len(outcomes),
        "fell_short": int(sum(outcomes)),
        "flagged": int(sum(flags)),
        "flags_right": right,
        "most_flags_for_one_donor": max(flags_by_donor.values(), default=0),
    }


def main():
    cases = load_cases()
    others = cases[cases["donor"] != LARGEST_DONOR]
    arrived = others["paid"].clip(upper=others["planned"])
    results = {
        "next_year": next_year_results(cases),
        "new_projects": new_project_results(cases),
        "without_largest_donor": {
            "largest_donor_share_of_planned": 1 - others["planned"].sum() / cases["planned"].sum(),
            "cases": len(others),
            "arrived_share": arrived.sum() / others["planned"].sum(),
            "paid_over_planned": others["paid"].sum() / others["planned"].sum(),
            "share_short": others["short"].mean(),
            "next_year": next_year_results(others),
        },
    }
    results = round_numbers(results)
    OUTPUT_PATH.write_text(json.dumps(results, indent=2))
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()

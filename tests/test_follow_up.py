import pandas as pd
import pytest

import follow_up


def make_cases(rows):
    cases = pd.DataFrame(rows, columns=["aid", "donor", "year", "planned", "paid"])
    cases["first_payment_year"] = cases.groupby("aid")["year"].transform("min")
    cases["short"] = cases["paid"] < 0.7 * cases["planned"]
    return cases


def test_next_year_by_hand():
    cases = make_cases([
        ("A", "D", 2018, 100.0, 40.0),   # 60 missing
        ("A", "D", 2019, 100.0, 130.0),  # 30 above plan, so half is made up
        ("B", "D", 2018, 100.0, 100.0),
        ("B", "D", 2019, 100.0, 10.0),   # the last year has no next year
    ])
    results = follow_up.next_year_results(cases)
    assert results["short_cases_with_next_year"] == 1
    assert results["share_made_up"] == pytest.approx(0.5)
    assert results["share_made_up_at_most"] == 1
    assert results["short_again_after_short_year"] == 0
    assert results["short_after_fine_year"] == 1


def test_a_gap_year_is_not_the_next_year():
    cases = make_cases([("A", "D", 2016, 100.0, 40.0), ("A", "D", 2018, 100.0, 40.0)])
    assert len(follow_up.add_next_year(cases)) == 0


def test_new_projects_use_only_the_donors_earlier_years():
    cases = make_cases([
        ("A", "Bad", 2019, 100.0, 10.0),
        ("B", "Bad", 2020, 100.0, 20.0),   # flagged, and right
        ("C", "New", 2020, 100.0, 10.0),   # the donor has no earlier year
        ("D", "New", 2020, 100.0, 10.0),   # same year, so C does not count as history
        ("A", "Bad", 2021, 100.0, 90.0),   # not a new project
    ])
    results = follow_up.new_project_results(cases)
    cases.loc[cases["aid"] == "B", "first_payment_year"] = 2015  # paid before, so B is not new
    assert follow_up.new_project_results(cases)["new_projects"] == 2
    assert results == {"new_projects": 3, "donor_has_record": 1, "fell_short": 1, "flagged": 1, "flags_right": 1,
                       "most_flags_for_one_donor": 1}

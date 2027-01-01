"""The numbers in the README and notes must match the files in outputs/."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load(name):
    return json.loads((ROOT / "outputs" / name).read_text())


def assert_says(file_name, phrases):
    text = " ".join((ROOT / file_name).read_text(encoding="utf-8").split())
    for phrase in phrases:
        assert phrase in text, f"{file_name} should say: {phrase}"


def test_readme():
    results = load("results.json")
    headline = results["headline"]
    follow_up = load("follow_up.json")
    next_year, new = follow_up["next_year"], follow_up["new_projects"]
    rule = load("baseline_results.json")["headline"]
    others = follow_up["without_largest_donor"]
    unhcr = results["sensitivity_needs_based_publisher_included"]
    zero = results["sensitivity_zero_disbursed_lower_bound"]
    assert_says("README.md", [
        f"**{headline['arrived_share']:.0%} does.",
        f"compare {headline['activity_years']:,} cases",
        f"planned ${headline['planned_usd'] / 1e9:.2f} billion, and ${headline['arrived_usd'] / 1e9:.2f} billion",
        f"In {headline['share_under_70']:.1%} of cases",
        f"{next_year['short_again_after_short_year']:.0%} of projects fell short again",
        f"went fine, {next_year['short_after_fine_year']:.0%} did",
        f"Only {next_year['share_made_up']:.0%} of the missing money",
        f"on {rule['activity_years_scored']} later cases",
        f"{rule['precision']:.0%} of the flags were right, and they found {rule['recall']:.0%}",
        f"Flagging every case would be right {rule['flag_everything_precision']:.0%} of the time",
        f"Out of {new['donor_has_record']} new projects, this raised {new['flagged']} flags, and {new['flags_right']} were right",
        f"follow {next_year['short_cases_with_next_year']} of {next_year['short_cases_before_last_year']} shortfalls",
        f"At most {next_year['share_made_up_at_most']:.0%} could have come",
        f"But {new['fell_short']} fell short",
        f"the {headline['arrived_share']:.0%} falls to {unhcr['arrived_share']:.0%}",
        f"Without it, {others['arrived_share']:.0%} arrived",
        f"gives {zero['arrived_share']:.0%} instead of",
    ])


def test_notes_year_table():
    results = load("results.json")
    with_unhcr = {}
    for row in results["by_year_with_needs_based_publisher"]:
        with_unhcr[row["year"]] = row["arrived_share"]
    phrases = []
    for row in results["by_year"]:
        phrases.append(f"| {row['year']} | {row['comparable_activity_years']} | {row['planned_usd'] / 1e6:.0f} | "
                       f"{row['disbursed_usd'] / 1e6:.0f} | {row['arrived_share']:.0%} | {with_unhcr[row['year']]:.0%} | "
                       f"{row['ratio']:.2f} | {row['median_ratio']:.2f} | {row['share_under_70']:.1%} |")
    assert_says("docs/TECHNICAL_NOTES.md", phrases)


def test_notes_follow_up_and_model():
    follow_up = load("follow_up.json")
    next_year, new, others = follow_up["next_year"], follow_up["new_projects"], follow_up["without_largest_donor"]
    assert new["most_flags_for_one_donor"] == 7  # "Seven of the flags are one donor"
    model = load("model_results.json")
    rule, same = model["baseline"]["flags"], model["model"]["same_number_of_flags_as_baseline"]
    assert_says("docs/TECHNICAL_NOTES.md", [
        f"{next_year['short_cases_before_last_year']} cases before 2024 fell short, and {next_year['short_cases_with_next_year']} have",
        f"missing ${next_year['missing_usd'] / 1e6:.0f} million. The next year, {next_year['share_made_up']:.0%} of that",
        f"is {1 - others['next_year']['missing_usd'] / next_year['missing_usd']:.0%} of the missing money. "
        f"Without it, the {next_year['share_made_up']:.0%} is {others['next_year']['share_made_up']:.0%}",
        f"it would cover {next_year['share_made_up_at_most']:.0%}",
        f"| {rule['flagged']} | {rule['precision']:.0%} | {rule['recall']:.0%} |",
        f"| {same['flagged']} | {same['precision']:.0%} | {same['recall']:.0%} |",
        f"| Without the African Development Bank | {others['cases']:,} | {others['arrived_share']:.0%} | "
        f"{others['paid_over_planned']:.2f} |",
        f"{others['largest_donor_share_of_planned']:.0%} of the planned money",
        f"{others['next_year']['short_again_after_short_year']:.0%} of projects fell short again after a bad year, "
        f"against {others['next_year']['short_after_fine_year']:.0%}",
        f"- {new['new_projects']} cases from 2020 on",
        f"raised {new['flagged']} flags, {new['flags_right']} of them right, out of {new['fell_short']} shortfalls",
        f"{model['model']['pr_auc']:.2f} against {model['baseline']['pr_auc']:.2f}",
    ])

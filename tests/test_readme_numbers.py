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
    energy = None
    for sector in results["lowest_arrived_share_sectors"]:
        if sector["sector_group_name"] == "Energy policy":
            energy = sector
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
        f"Out of {new['donor_has_record']} new projects, this raised {new['flagged']} flags, and {new['flags_right']} were right",
        f"But {new['fell_short']} fell short",
        f"the {headline['arrived_share']:.0%} falls to {unhcr['arrived_share']:.0%}",
        f"${energy['planned_usd'] / 1e6:.0f} million was planned there and {energy['arrived_share']:.0%} arrived",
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
    next_year = load("follow_up.json")["next_year"]
    model = load("model_results.json")
    rule, same = model["baseline"]["flags"], model["model"]["same_number_of_flags_as_baseline"]
    assert_says("docs/TECHNICAL_NOTES.md", [
        f"{next_year['short_cases_before_last_year']} cases before 2024 fell short, and {next_year['short_cases_with_next_year']} have",
        f"missing ${next_year['missing_usd'] / 1e6:.0f} million. The next year, {next_year['share_made_up']:.0%} of that",
        f"it would cover {next_year['share_made_up_at_most']:.0%}",
        f"| {rule['flagged']} | {rule['precision']:.0%} | {rule['recall']:.0%} |",
        f"| {same['flagged']} | {same['precision']:.0%} | {same['recall']:.0%} |",
        f"{model['model']['pr_auc']:.2f} against {model['baseline']['pr_auc']:.2f}",
    ])

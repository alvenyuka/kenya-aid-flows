"""The charts, written to figures/."""
import json
from pathlib import Path

import duckdb
import matplotlib

matplotlib.use("Agg")  # draw to files, no window
import matplotlib.pyplot as plt

PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "data" / "aid_flows.duckdb"
FIGURES_DIR = PROJECT_DIR / "figures"

PLANNED_COLOUR = "#1f4e79"
ARRIVED_COLOUR = "#d98c1f"
RATIO_CAP = 3.0


def planned_vs_disbursed_by_year(connection):
    by_year = connection.execute(
        "SELECT year, comparable_activity_years AS cases, planned_usd / 1e6 AS planned_m, arrived_usd / 1e6 AS arrived_m "
        "FROM mart_by_year ORDER BY year"
    ).df()

    figure, axis = plt.subplots(figsize=(10, 5))
    width = 0.4
    positions = list(range(len(by_year)))
    left_positions = []
    right_positions = []
    for position in positions:
        left_positions.append(position - width / 2)
        right_positions.append(position + width / 2)
    axis.bar(left_positions, by_year["planned_m"], width, label="Planned", color=PLANNED_COLOUR)
    axis.bar(right_positions, by_year["arrived_m"], width, label="Arrived in its year", color=ARRIVED_COLOUR)
    axis.set_xticks(positions)
    axis.set_xticklabels(by_year["year"].astype(int), rotation=45)
    axis.set_ylabel("US dollars, millions")
    axis.set_title(f"Aid to Kenya: how much arrived in its planned year ({by_year['cases'].sum():,} cases I could compare)")
    axis.legend()
    figure.tight_layout()
    figure.savefig(FIGURES_DIR / "planned_vs_disbursed_by_year.png", dpi=150)
    plt.close(figure)


def ratio_distribution(connection):
    ratios = connection.execute("SELECT ratio FROM comparable_activity_years").df()["ratio"]
    above_cap = int((ratios > RATIO_CAP).sum())
    shown = ratios.clip(upper=RATIO_CAP)

    figure, axis = plt.subplots(figsize=(10, 5))
    axis.hist(shown, bins=60, color=PLANNED_COLOUR)
    axis.axvline(1.0, color="black", linestyle="--", label="exactly as planned")
    axis.axvline(0.7, color=ARRIVED_COLOUR, linestyle="--", label="70% of plan")
    axis.set_xlabel(f"Paid out divided by planned ({above_cap} cases above {RATIO_CAP:.0f} are shown at {RATIO_CAP:.0f})")
    axis.set_ylabel("Cases (one project in one year)")
    axis.set_title("How close each project came to its plan for the year")
    axis.legend()
    figure.tight_layout()
    figure.savefig(FIGURES_DIR / "ratio_distribution.png", dpi=150)
    plt.close(figure)


def after_a_short_year():
    results = json.loads((PROJECT_DIR / "outputs" / "follow_up.json").read_text())["next_year"]
    labels = ["After a year that went fine", "After a year that fell short"]
    shares = [results["short_after_fine_year"] * 100, results["short_again_after_short_year"] * 100]

    figure, axis = plt.subplots(figsize=(8, 2.8))
    bars = axis.barh(labels, shares, color=[PLANNED_COLOUR, ARRIVED_COLOUR])
    axis.bar_label(bars, fmt="%.0f%%", padding=4)
    axis.set_xlim(0, 100)
    axis.set_xlabel("Projects that fell short the next year, %")
    axis.set_title("A project that falls short usually does it again", loc="left")
    axis.spines[["top", "right"]].set_visible(False)
    figure.tight_layout()
    figure.savefig(FIGURES_DIR / "after_a_short_year.png", dpi=150)
    plt.close(figure)


def main():
    FIGURES_DIR.mkdir(exist_ok=True)
    connection = duckdb.connect(str(DB_PATH), read_only=True)
    planned_vs_disbursed_by_year(connection)
    ratio_distribution(connection)
    after_a_short_year()
    connection.close()
    print(f"wrote charts to {FIGURES_DIR}")


if __name__ == "__main__":
    main()

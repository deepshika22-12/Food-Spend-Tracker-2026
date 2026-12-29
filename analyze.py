"""Analyse the CSV downloaded from the food spend tracker.

Usage: python analyze.py food-spend-2026.csv
Creates charts/*.png and findings.md.
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
DAYS = "Mon Tue Wed Thu Fri Sat Sun".split()


def save(ax, title, name):
    ax.set_title(title)
    ax.set_xlabel("")
    ax.figure.tight_layout()
    ax.figure.savefig(Path("charts") / name, dpi=150)
    plt.close(ax.figure)


def main(path):
    df = pd.read_csv(path, parse_dates=["date"])
    if df.empty:
        sys.exit("The CSV has no entries yet.")
    if df["date"].dt.year.nunique() > 1:
        sys.exit("Use one year per CSV.")
    Path("charts").mkdir(exist_ok=True)

    total = df["amount"].sum()
    exact = df[df["type"] == "exact"]
    est_total = total - exact["amount"].sum()
    by_place = df.groupby("place")["amount"].sum().sort_values(ascending=False)
    monthly = df.groupby([df["date"].dt.month, "type"])["amount"].sum().unstack(fill_value=0)
    monthly = monthly.reindex(range(1, 13), fill_value=0)
    monthly.index = MONTHS

    save(by_place.plot.bar(figsize=(8, 4), rot=0, ylabel="Rupees"),
         "Spend by place", "by_place.png")
    save(monthly.plot.bar(figsize=(9, 4), rot=0, stacked=True, ylabel="Rupees"),
         "Spend by month", "by_month.png")

    lines = [
        "# Findings", "",
        f"- Entries: {len(df)}",
        f"- Total recorded: Rs {total:,.0f}",
        f"- Estimated share: {est_total / total:.0%} (from memory, not transactions)",
        f"- Highest spend by place: {by_place.index[0]} "
        f"(Rs {by_place.iloc[0]:,.0f}, {by_place.iloc[0] / total:.0%})",
        f"- Highest spend by month: {monthly.sum(axis=1).idxmax()}",
    ]
    charts = ["by_place", "by_month"]

    # Estimates have no real date or bill size, so only exact entries are used here.
    if len(exact):
        lines.append(f"- Median exact bill: Rs {exact['amount'].median():,.0f} "
                     f"({len(exact)} entries)")
        weekday = exact.groupby(exact["date"].dt.dayofweek)["amount"].sum()
        weekday = weekday.reindex(range(7), fill_value=0)
        weekday.index = DAYS
        save(weekday.plot.bar(figsize=(8, 4), rot=0, ylabel="Rupees"),
             "Spend by weekday (exact entries only)", "by_weekday.png")
        charts.append("by_weekday")
    if len(exact) < 30:
        lines.append(f"- Caution: only {len(exact)} exact entries, too few to claim a pattern.")

    lines += [""] + [f"![{c}](charts/{c}.png)" for c in charts]
    Path("findings.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("Done: see findings.md and the charts folder.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python analyze.py food-spend-2026.csv")
    main(sys.argv[1])

"""Generate nba_analysis.ipynb. Run `python scripts/build_notebook.py`, then execute it with nbconvert."""

import nbformat as nbf

md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell

cells = [
    md("""# 2022-23 NBA season: scraping and analysis

Three questions, answered with data scraped from [Basketball-Reference](https://www.basketball-reference.com) using `requests` and BeautifulSoup:

1. Which colleges produced the most players on 2022-23 NBA rosters?
2. Which age group scores the most points per game?
3. Who had the best field goal percentage at each position?

The notebook reads a saved snapshot in `data/` so it runs offline and gives the same answers every time. To re-scrape, set `REFRESH = True` (it takes about two minutes because the site is rate-limited)."""),
    code("""import matplotlib.pyplot as plt

from nba import analysis, scraper

SEASON = 2023        # the season ending in 2023, i.e. 2022-23
REFRESH = False      # True: re-scrape Basketball-Reference into data/

if REFRESH:
    scraper.refresh_snapshot(SEASON, analysis.DATA_DIR)

totals, colleges = analysis.load(SEASON)
plt.rcParams.update({"figure.dpi": 110, "axes.spines.top": False, "axes.spines.right": False})
ACCENT, BASE = "#2563eb", "#cbd5e1"
print(f"{len(totals)} players with stats, {len(colleges)} players on rosters")"""),
    md("""## How the scraper works

Every stat cell on Basketball-Reference has a `data-stat` attribute (`pts`, `age`, `college`, ...). The scraper looks cells up by that name instead of by column number, so it keeps working when the site adds or reorders columns. Traded players appear once with a combined row (team `2TM`), so nobody is double-counted."""),
    code("""totals.head()"""),
    md("""## Q1. Which colleges produced the most NBA players?

Each player on a 2022-23 roster counts once and is credited to the last college he attended."""),
    code("""q1 = analysis.top_colleges(colleges)
print(f"{q1.attrs['no_college']} of {q1.attrs['total_players']} rostered players did not play college basketball in the US.")
q1"""),
    code("""fig, ax = plt.subplots(figsize=(8, 4.5))
colors = [ACCENT if i < 2 else BASE for i in range(len(q1))]
bars = ax.barh(q1["college"][::-1], q1["players"][::-1], color=colors[::-1])
ax.bar_label(bars, padding=3)
ax.set_xlabel("Players on 2022-23 NBA rosters")
ax.set_title("Kentucky and Duke produce about twice as many NBA players as anyone else", loc="left")
fig.tight_layout()
fig.savefig("figures/q1_top_colleges.png")"""),
    md("""**Answer:** Kentucky (27) and Duke (26) are far ahead. Arizona is third with 14, and five schools tie at 11."""),
    md("""## Q2. Which age group scores the most points per game?

Points per game for each player with at least 20 games, averaged within age groups (age as of Feb 1, 2023)."""),
    code("""q2 = analysis.points_by_age_group(totals)
q2"""),
    code("""fig, ax = plt.subplots(figsize=(8, 4))
top = q2["avg_ppg"].idxmax()
bars = ax.bar(q2["age_group"].astype(str), q2["avg_ppg"],
              color=[ACCENT if i == top else BASE for i in range(len(q2))])
ax.bar_label(bars, fmt="%.1f", padding=3)
for i, (bar, n) in enumerate(zip(bars, q2["players"])):
    ax.text(bar.get_x() + bar.get_width() / 2, 0.4, f"n={n}", ha="center", fontsize=8,
            color="white" if i == top else "#334155")
ax.set_ylabel("Average points per game")
ax.set_xlabel("Age group")
ax.set_title("Players aged 31-34 average the most points per game", loc="left")
fig.tight_layout()
fig.savefig("figures/q2_points_by_age.png")"""),
    md("""**Answer:** Players aged 31-34 average the most (11.4 PPG), just ahead of 27-30 (10.9) and 23-26 (10.7). The 31-34 group is small (56 players), and its median is lower than the 27-30 group's, so the lead comes from a few veteran stars (Curry, Lillard, Durant, Butler). Survivorship matters too: only good players are still in the league in their thirties."""),
    md("""## Q3. Best field goal percentage at each position

Only players who made at least 300 field goals qualify (the NBA's own minimum for the FG% title), so a 3-for-3 bench player can't win."""),
    code("""q3 = analysis.best_fg_pct_by_position(totals)
q3"""),
    code("""fig, ax = plt.subplots(figsize=(8, 3.8))
labels = [f"{p}  {n}" for p, n in zip(q3["pos"], q3["player"])]
bars = ax.barh(labels[::-1], q3["fg_pct"][::-1], color=BASE)
bars[0].set_color(ACCENT)  # the center, listed last
ax.bar_label(bars, labels=[f"{v:.1%}" for v in q3["fg_pct"][::-1]], padding=3)
ax.set_xlim(0, 0.8)
ax.xaxis.set_major_formatter(lambda x, _: f"{x:.0%}")
ax.set_title("Field goal % leaders by position (min. 300 made)", loc="left")
fig.tight_layout()
fig.savefig("figures/q3_fg_pct_by_position.png")"""),
    md("""**Answer:** Nic Claxton (C, 70.5%), Aaron Gordon (PF, 56.4%), KJ Martin (SF, 56.9%), Jalen Williams (SG, 52.1%) and Markelle Fultz (PG, 51.4%). Big men shoot close to the rim, which is why the center leads by a wide margin."""),
]

nb = nbf.v4.new_notebook(cells=cells, metadata={"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"}})
nbf.write(nb, "nba_analysis.ipynb")

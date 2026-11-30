# NBA 2022-23: Web Scraping with BeautifulSoup

Scrapes the 2022-23 NBA season from [Basketball-Reference](https://www.basketball-reference.com) with `requests` and BeautifulSoup, then uses pandas to answer three questions.

| Question | Answer |
|---|---|
| Which colleges produced the most players on 2022-23 rosters? | **Kentucky (27)** and **Duke (26)**, about twice as many as third-place Arizona (14) |
| Which age group scores the most points per game? | **31-34** (11.4 PPG on average), narrowly ahead of 27-30 (10.9). The lead comes from a few veteran stars; the 27-30 group has the higher median. |
| Best field goal % at each position (min. 300 made)? | PG Markelle Fultz 51.4% · SG Jalen Williams 52.1% · SF KJ Martin 56.9% · PF Aaron Gordon 56.4% · C **Nic Claxton 70.5%** |

![Top colleges](figures/q1_top_colleges.png)

The full walkthrough with all three charts is in [`nba_analysis.ipynb`](nba_analysis.ipynb).

## Run it

```bash
git clone https://github.com/rishikkolli/nba-web-scraping.git
cd nba-web-scraping
pip install -r requirements.txt
jupyter notebook nba_analysis.ipynb
```

The notebook reads a saved snapshot in `data/`, so it runs offline and always gives the same results. To re-scrape (about two minutes, because the site allows ~20 requests a minute):

```bash
python -m nba.scraper --season 2023     # 2023 = the 2022-23 season; any season works
```

## Layout

```
nba/scraper.py                  requests + BeautifulSoup scraper (reads cells by data-stat name)
nba/analysis.py                 the three questions as small pandas functions
nba_analysis.ipynb              walkthrough with charts
data/player_totals_2023.csv     season totals, one row per player (539 players)
data/player_colleges_2023.csv   colleges for every rostered player (541 players)
figures/                        charts saved by the notebook
tests/                          parser tests on sample HTML + checks on the answers
scripts/build_notebook.py       regenerates the notebook
```

## Method notes

- **Robust parsing.** Each cell on Basketball-Reference has a `data-stat` attribute (`pts`, `age`, `college`, ...). The scraper reads cells by that name, not by column position. The original 2023 code used fixed column positions and broke when the site added columns.
- **No double counting.** A traded player appears once (with his combined `2TM` row in the totals, and once in the college counts even though he was on two rosters).
- **Colleges.** Each player is credited to the last college he attended. 63 of 541 rostered players didn't play US college basketball.
- **Fair comparisons.** Q2 only counts players with 20+ games. Q3 uses the NBA's own 300-made-field-goals minimum, so a 3-for-3 bench player can't top the list.

## Changes from the original 2023 version

This started in April 2023 as a hands-on Beautiful Soup workshop: participants learned to navigate HTML, extract data and store it in a structured format, using NBA stats as the example. The first version was three overlapping notebooks plus Word documents that copied the same code. This version:

- merges them into one notebook backed by a small, tested `nba` package
- removes the hard-coded team-abbreviation fixes scraped from a third-party site, and uses the 30 official Basketball-Reference team codes instead
- fixes the age analysis, which counted traded players more than once and errored partway through `nbaAnalysis.ipynb`
- adds minimum-games and minimum-shots thresholds so the leaders are meaningful
- saves the scraped data so the results are reproducible

## Resources

- Original presentation: [Prezi](https://prezi.com/view/PrB2SQi1GBfzQ5xwwCZW/)
- [Beautiful Soup crash course (YouTube)](https://youtu.be/XVv6mJpFOb0)

Data © Sports Reference LLC, used for non-commercial educational analysis.

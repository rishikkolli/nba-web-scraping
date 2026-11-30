"""Scrape season data from Basketball-Reference with requests + BeautifulSoup.

Cells are read by their ``data-stat`` attribute rather than by column position, so the
parser keeps working when the site adds or reorders columns (which broke the original
2023 notebooks).

Basketball-Reference allows about 20 requests a minute, so team pages are fetched with a
delay. Please keep it.
"""

from __future__ import annotations

import time
from pathlib import Path

import pandas as pd
import requests
from bs4 import BeautifulSoup

BASE = "https://www.basketball-reference.com"
HEADERS = {"User-Agent": "Mozilla/5.0 (educational NBA analysis project)"}
REQUEST_DELAY_S = 3.5

TEAMS = (
    "ATL BOS BRK CHI CHO CLE DAL DEN DET GSW HOU IND LAC LAL MEM "
    "MIA MIL MIN NOP NYK OKC ORL PHI PHO POR SAC SAS TOR UTA WAS"
).split()

TOTALS_COLUMNS = {
    "name_display": "player",
    "age": "age",
    "team_name_abbr": "team",
    "pos": "pos",
    "games": "g",
    "mp": "mp",
    "fg": "fg",
    "fga": "fga",
    "pts": "pts",
}
NUMERIC = ["age", "g", "mp", "fg", "fga", "pts"]


def _get(url: str) -> BeautifulSoup:
    resp = requests.get(url, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    return BeautifulSoup(resp.content, "html.parser")


def _cell(row, stat: str) -> str:
    cell = row.find(attrs={"data-stat": stat})
    return cell.get_text(strip=True) if cell else ""


def parse_player_totals(soup: BeautifulSoup) -> pd.DataFrame:
    """One row per player. Traded players keep only their combined row (team '2TM', '3TM', ...)."""
    table = soup.find("table", id="totals_stats")
    if table is None:
        raise ValueError("totals_stats table not found; the page layout may have changed")
    records = []
    for row in table.tbody.find_all("tr"):
        name_cell = row.find("td", attrs={"data-stat": "name_display"})
        if name_cell is None or not name_cell.get("data-append-csv"):
            continue  # repeated header rows and the 'League Average' row
        rec = {"player_id": name_cell["data-append-csv"]}
        rec.update({col: _cell(row, stat) for stat, col in TOTALS_COLUMNS.items()})
        records.append(rec)
    df = pd.DataFrame(records)
    # A traded player has a combined row first, then one row per team; keep the first.
    df = df.drop_duplicates("player_id", keep="first").reset_index(drop=True)
    df[NUMERIC] = df[NUMERIC].apply(pd.to_numeric, errors="coerce").fillna(0).astype(int)
    return df


def parse_roster_colleges(soup: BeautifulSoup) -> pd.DataFrame:
    """Players on a team roster page with every college they attended, in order."""
    table = soup.find("table", id="roster")
    if table is None:
        raise ValueError("roster table not found")
    records = []
    for row in table.tbody.find_all("tr"):
        player = row.find(attrs={"data-stat": "player"})
        if player is None:
            continue
        pid = player.get("data-append-csv")
        if not pid and player.a:
            pid = player.a["href"].rsplit("/", 1)[-1].removesuffix(".html")
        college = row.find(attrs={"data-stat": "college"})
        names = [a.get_text(strip=True) for a in college.find_all("a")] if college else []
        records.append({
            "player_id": pid,
            "player": player.get_text(strip=True).replace("(TW)", "").strip(),
            "colleges": "; ".join(names),
        })
    return pd.DataFrame(records)


def fetch_player_totals(season: int) -> pd.DataFrame:
    """Season totals; ``season`` is the year the season ends (2023 = 2022-23)."""
    return parse_player_totals(_get(f"{BASE}/leagues/NBA_{season}_totals.html"))


def fetch_colleges(season: int, teams=TEAMS, delay: float = REQUEST_DELAY_S) -> pd.DataFrame:
    """Colleges for every player on any roster that season (one row per player)."""
    frames = []
    for i, team in enumerate(teams):
        if i:
            time.sleep(delay)
        frames.append(parse_roster_colleges(_get(f"{BASE}/teams/{team}/{season}.html")))
    return pd.concat(frames).drop_duplicates("player_id", keep="first").reset_index(drop=True)


def refresh_snapshot(season: int, data_dir: Path | str = "data") -> None:
    """Re-scrape a season and overwrite the CSVs in ``data_dir``."""
    data_dir = Path(data_dir)
    data_dir.mkdir(exist_ok=True)
    fetch_player_totals(season).to_csv(data_dir / f"player_totals_{season}.csv", index=False)
    fetch_colleges(season).to_csv(data_dir / f"player_colleges_{season}.csv", index=False)


if __name__ == "__main__":
    import argparse

    p = argparse.ArgumentParser(description="Re-scrape a season from Basketball-Reference into data/.")
    p.add_argument("--season", type=int, default=2023, help="year the season ends (default 2023)")
    refresh_snapshot(p.parse_args().season)

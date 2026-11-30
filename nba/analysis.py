"""The three questions, answered from the season snapshot in data/."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
POSITIONS = ["PG", "SG", "SF", "PF", "C"]
AGE_BINS = [18, 22, 26, 30, 34, 45]
AGE_LABELS = ["19-22", "23-26", "27-30", "31-34", "35+"]
MIN_GAMES = 20          # Q2: ignore players with only a handful of games
MIN_FG_MADE = 300       # Q3: the NBA's qualifying minimum for the field goal % title


def load(season: int = 2023, data_dir: Path = DATA_DIR) -> tuple[pd.DataFrame, pd.DataFrame]:
    totals = pd.read_csv(data_dir / f"player_totals_{season}.csv")
    colleges = pd.read_csv(data_dir / f"player_colleges_{season}.csv", keep_default_na=False)
    return totals, colleges


def top_colleges(colleges: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    """Q1: Which colleges produced the most players on 2022-23 NBA rosters?

    Each player counts once (traded players appear on two rosters), credited to the last
    college they attended. Players who went straight from high school or overseas are
    reported separately.
    """
    last = colleges["colleges"].str.split("; ").str[-1]
    counted = last[last != ""]
    out = counted.value_counts().rename_axis("college").reset_index(name="players")
    out = out.sort_values(["players", "college"], ascending=[False, True]).head(n).reset_index(drop=True)
    out.attrs["no_college"] = int((last == "").sum())
    out.attrs["total_players"] = len(colleges)
    return out


def points_by_age_group(totals: pd.DataFrame, min_games: int = MIN_GAMES) -> pd.DataFrame:
    """Q2: Which age group scores the most points per game on average?"""
    df = totals[totals["g"] >= min_games].copy()
    df["ppg"] = df["pts"] / df["g"]
    df["age_group"] = pd.cut(df["age"], AGE_BINS, labels=AGE_LABELS)
    out = (
        df.groupby("age_group", observed=True)
        .agg(players=("player", "size"), avg_ppg=("ppg", "mean"), median_ppg=("ppg", "median"))
        .round(2)
        .reset_index()
    )
    return out


def best_fg_pct_by_position(totals: pd.DataFrame, min_fg: int = MIN_FG_MADE) -> pd.DataFrame:
    """Q3: Highest field goal % at each position, among players who made at least 300 shots."""
    df = totals[(totals["fg"] >= min_fg) & totals["pos"].isin(POSITIONS)].copy()
    df["fg_pct"] = (df["fg"] / df["fga"]).round(3)
    best = df.loc[df.groupby("pos")["fg_pct"].idxmax(), ["pos", "player", "team", "fg", "fga", "fg_pct"]]
    best["pos"] = pd.Categorical(best["pos"], POSITIONS, ordered=True)
    return best.sort_values("pos").reset_index(drop=True)

from bs4 import BeautifulSoup

from nba import analysis
from nba.scraper import parse_player_totals, parse_roster_colleges

TOTALS_HTML = """
<table id="totals_stats"><tbody>
<tr><th data-stat="ranker">1</th><td data-stat="name_display" data-append-csv="doejo01">John Doe</td>
 <td data-stat="age">24</td><td data-stat="team_name_abbr">2TM</td><td data-stat="pos">SG</td>
 <td data-stat="games">60</td><td data-stat="mp">1800</td><td data-stat="fg">300</td><td data-stat="fga">600</td>
 <td data-stat="new_column">x</td><td data-stat="pts">900</td></tr>
<tr><td data-stat="name_display" data-append-csv="doejo01">John Doe</td><td data-stat="age">24</td>
 <td data-stat="team_name_abbr">BOS</td><td data-stat="pos">SG</td><td data-stat="games">30</td>
 <td data-stat="mp">900</td><td data-stat="fg">150</td><td data-stat="fga">300</td><td data-stat="pts">450</td></tr>
<tr class="thead"><th>Rk</th></tr>
<tr><td data-stat="name_display">League Average</td><td data-stat="age"></td></tr>
</tbody></table>"""

ROSTER_HTML = """
<table id="roster"><tbody>
<tr><td data-stat="player" data-append-csv="smithja01"><a href="/players/s/smithja01.html">Jay Smith</a> (TW)</td>
 <td data-stat="college"><a>Texas</a>, <a>Kansas</a></td></tr>
<tr><td data-stat="player"><a href="/players/l/leeka01.html">Kai Lee</a></td><td data-stat="college"></td></tr>
</tbody></table>"""


def test_totals_parsed_by_data_stat_and_deduplicated():
    df = parse_player_totals(BeautifulSoup(TOTALS_HTML, "html.parser"))
    assert len(df) == 1                      # split row, header and league average dropped
    row = df.iloc[0]
    assert (row.player, row.team, row.age, row.pts) == ("John Doe", "2TM", 24, 900)


def test_roster_colleges():
    df = parse_roster_colleges(BeautifulSoup(ROSTER_HTML, "html.parser"))
    assert df.to_dict("records") == [
        {"player_id": "smithja01", "player": "Jay Smith", "colleges": "Texas; Kansas"},
        {"player_id": "leeka01", "player": "Kai Lee", "colleges": ""},
    ]


def test_snapshot_answers():
    totals, colleges = analysis.load()
    assert totals["player_id"].is_unique and colleges["player_id"].is_unique
    q1 = analysis.top_colleges(colleges)
    assert list(q1["college"][:2]) == ["Kentucky", "Duke"]
    q2 = analysis.points_by_age_group(totals)
    assert q2.loc[q2["avg_ppg"].idxmax(), "age_group"] == "31-34"
    q3 = analysis.best_fg_pct_by_position(totals)
    assert dict(zip(q3["pos"], q3["player"]))["C"] == "Nic Claxton"

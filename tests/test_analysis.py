"""
Module: test_analysis.py
Authors: Daniel Liss, Sergio Espinal
Course: AAI/CPE/EE 551 - Python Programming
Description: Unit tests validating promotion/relegation set detection,
             survival thresholds, and survival probability calculations.
"""

import pytest
from modules.club import Club
from modules.league import League
from modules.analysis import (
    identify_movement,
    calculate_survival_threshold,
    calculate_survival_rate,
)


def _build_two_season_league() -> League:
    """Helper to build a small 6-team test league across two consecutive seasons."""
    league = League("Premier League")

    # Season 1: 6 clubs
    s1 = [
        Club("Arsenal", "2020-2021", 1, 80, 40),
        Club("Chelsea", "2020-2021", 2, 74, 30),
        Club("Liverpool", "2020-2021", 3, 69, 25),
        Club("Everton", "2020-2021", 4, 45, -5),
        Club("Watford", "2020-2021", 5, 30, -25),
        Club("Norwich City", "2020-2021", 6, 22, -40),
    ]
    # Season 2: Watford & Norwich relegated; Fulham & Brentford promoted
    s2 = [
        Club("Arsenal", "2021-2022", 1, 84, 45),
        Club("Liverpool", "2021-2022", 2, 78, 38),
        Club("Chelsea", "2021-2022", 3, 70, 22),
        Club("Brentford", "2021-2022", 4, 46, -4),   # Promoted -> Survived
        Club("Everton", "2021-2022", 5, 39, -15),
        Club("Fulham", "2021-2022", 6, 28, -30),     # Promoted -> Relegated
    ]

    for c in s1 + s2:
        league.add_club(c)
    return league


def test_identify_movement() -> None:
    """Validates set difference correctly detects promoted and relegated clubs."""
    league = _build_two_season_league()
    movement = identify_movement(
        league.get_season_standings("2020-2021"),
        league.get_season_standings("2021-2022"),
    )
    assert movement["promoted"] == {"Brentford", "Fulham"}
    assert movement["relegated"] == {"Watford", "Norwich City"}


def test_survival_threshold_and_rate() -> None:
    """Validates survival threshold tuple and promoted survival percentage."""
    league = League("Premier League")
    # Build a full 20-team Premier League season where 17th place has 37 pts, -18 GD
    teams = [
        Club(f"Club_{pos}", "2021-2022", pos, 90 - pos * 3, 40 - pos * 3)
        for pos in range(1, 21)
    ]
    # Override 17th place (cutoff) and mark 2 promoted clubs (one safe at 14th, one relegated at 19th)
    teams[16] = Club("Leeds United", "2021-2022", 17, 37, -18)
    teams[13] = Club("Brentford", "2021-2022", 14, 46, -8)
    teams[18] = Club("Watford", "2021-2022", 19, 23, -43)

    for c in teams:
        league.add_club(c)

    pts_thresh, gd_thresh = calculate_survival_threshold(
        "Premier League", "2021-2022", league.get_season_standings("2021-2022")
    )
    assert (pts_thresh, gd_thresh) == (37, -18)

    # 1 of 2 promoted clubs (Brentford) finished <= 17th -> 50.0% survival rate
    rate = calculate_survival_rate(league, "2021-2022", {"Brentford", "Watford"})
    assert rate == pytest.approx(50.0)

"""
Module: analysis.py
Authors: Daniel Liss, Sergio Espinal
Course: AAI/CPE/EE 551 - Python Programming
Description: Core statistical and historical analysis engine for evaluating
             newly promoted club survival probabilities, survival point/goal
             thresholds, and cross-league trends over time.
"""

from typing import Generator
import numpy as np
import pandas as pd

from modules.club import Club
from modules.league import League
from modules.leagueRules import get_survival_cutoff_position
from modules.teamMapping import standardize_team_name


def iter_consecutive_seasons(
    league: League,
) -> Generator[tuple[str, list[Club], str, list[Club]], None, None]:
    """
    Generator function yielding consecutive season pairs (prev_season, prev_clubs,
    curr_season, curr_clubs) in chronological order (satisfies Part 2, Req 3).
    """
    ordered_seasons = sorted(league.seasons)
    for idx in range(1, len(ordered_seasons)):
        prev_season = ordered_seasons[idx - 1]
        curr_season = ordered_seasons[idx]
        yield (
            prev_season,
            league.get_season_standings(prev_season),
            curr_season,
            league.get_season_standings(curr_season),
        )


def identify_movement(
    prev_season_clubs: list[Club],
    curr_season_clubs: list[Club],
) -> dict[str, set[str]]:
    """
    Compares two consecutive seasons using set operations to identify
    newly promoted (entering) and relegated (departing) clubs.

    Args:
        prev_season_clubs (list[Club]): Club objects from season N-1.
        curr_season_clubs (list[Club]): Club objects from season N.

    Returns:
        dict[str, set[str]]: Dictionary with keys 'promoted', 'relegated', and 'retained'.
    """
    prev_teams: set[str] = {standardize_team_name(c.name) for c in prev_season_clubs}
    curr_teams: set[str] = {standardize_team_name(c.name) for c in curr_season_clubs}

    promoted_teams = curr_teams - prev_teams
    relegated_teams = prev_teams - curr_teams
    retained_teams = prev_teams & curr_teams

    # Update Club flags in-place so objects reflect their movement status
    for club in curr_season_clubs:
        clean_name = standardize_team_name(club.name)
        club.is_promoted = clean_name in promoted_teams

    for club in prev_season_clubs:
        clean_name = standardize_team_name(club.name)
        club.is_relegated = clean_name in relegated_teams

    return {
        "promoted": promoted_teams,
        "relegated": relegated_teams,
        "retained": retained_teams,
    }


def calculate_survival_threshold(
    league_name: str,
    season: str,
    standings: list[Club],
) -> tuple[int, int]:
    """
    Determines the minimum points and goal difference required to survive
    relegation in a given league season (defined by the lowest-ranking safe club).

    Returns:
        tuple[int, int]: (survival_points_threshold, survival_gd_threshold).

    Raises:
        ValueError: If standings are empty or cutoff position exceeds table size.
    """
    if not standings:
        raise ValueError(f"Cannot compute survival threshold: empty standings for {league_name} {season}.")

    sorted_table = sorted(standings, key=lambda c: c.position)
    cutoff_pos = get_survival_cutoff_position(league_name, season)

    if cutoff_pos > len(sorted_table) or cutoff_pos < 1:
        raise ValueError(
            f"Invalid cutoff position {cutoff_pos} for table size {len(sorted_table)}."
        )

    # Mark clubs finishing below cutoff as relegated for this season
    for club in sorted_table:
        if club.position > cutoff_pos:
            club.is_relegated = True
        else:
            club.is_relegated = False

    safe_cutoff_club = sorted_table[cutoff_pos - 1]
    return (safe_cutoff_club.points, safe_cutoff_club.goal_difference)


def calculate_survival_rate(
    league: League,
    season: str,
    promoted_names: set[str],
) -> float:
    """
    Calculates the percentage (0.0 to 100.0) of newly promoted clubs that
    survived relegation in their first season back in the top division.
    """
    if not promoted_names:
        return 0.0

    standings = league.get_season_standings(season)
    cutoff_pos = get_survival_cutoff_position(league.name, season)

    promoted_clubs = [
        club for club in standings
        if standardize_team_name(club.name) in promoted_names
    ]

    if not promoted_clubs:
        return 0.0

    survivors = [club for club in promoted_clubs if club.position <= cutoff_pos]
    rate = (len(survivors) / len(promoted_clubs)) * 100.0
    return round(float(rate), 2)


def get_historical_results(league: League) -> pd.DataFrame:
    """
    Processes all consecutive seasons in a League using a generator and
    organizes season-by-season survival metrics into a Pandas DataFrame.
    """
    records: list[dict] = []

    for prev_season, prev_clubs, curr_season, curr_clubs in iter_consecutive_seasons(league):
        movement = identify_movement(prev_clubs, curr_clubs)
        promoted_set = movement["promoted"]

        pts_thresh, gd_thresh = calculate_survival_threshold(
            league.name, curr_season, curr_clubs
        )
        survival_pct = calculate_survival_rate(league, curr_season, promoted_set)

        # Separate newly promoted vs. established clubs for performance comparison
        promoted_objs = [
            c for c in curr_clubs if standardize_team_name(c.name) in promoted_set
        ]
        established_objs = [
            c for c in curr_clubs if standardize_team_name(c.name) not in promoted_set
        ]

        avg_promoted_pts = (
            float(np.mean([c.points for c in promoted_objs])) if promoted_objs else np.nan
        )
        avg_established_pts = (
            float(np.mean([c.points for c in established_objs])) if established_objs else np.nan
        )
        points_gap = (
            round(avg_established_pts - avg_promoted_pts, 2)
            if not np.isnan(avg_promoted_pts)
            else np.nan
        )

        records.append(
            {
                "league": league.name,
                "season": curr_season,
                "promoted_count": len(promoted_objs),
                "survival_rate_pct": survival_pct,
                "survival_points_threshold": pts_thresh,
                "survival_gd_threshold": gd_thresh,
                "avg_promoted_points": round(avg_promoted_pts, 2) if not np.isnan(avg_promoted_pts) else None,
                "avg_established_points": round(avg_established_pts, 2) if not np.isnan(avg_established_pts) else None,
                "competitive_points_gap": points_gap,
            }
        )

    return pd.DataFrame(records)


def calculate_average_statistics(league: League) -> dict[str, float]:
    """
    Computes overall historical summary statistics across all analyzed seasons
    for a single League using NumPy.
    """
    history_df = get_historical_results(league)
    if history_df.empty:
        return {
            "mean_survival_rate": 0.0,
            "mean_points_threshold": 0.0,
            "std_points_threshold": 0.0,
            "mean_gd_threshold": 0.0,
            "mean_competitive_gap": 0.0,
        }

    survival_rates = history_df["survival_rate_pct"].dropna().to_numpy(dtype=float)
    pts_thresholds = history_df["survival_points_threshold"].dropna().to_numpy(dtype=float)
    gd_thresholds = history_df["survival_gd_threshold"].dropna().to_numpy(dtype=float)
    comp_gaps = history_df["competitive_points_gap"].dropna().to_numpy(dtype=float)

    return {
        "mean_survival_rate": round(float(np.mean(survival_rates)), 2),
        "mean_points_threshold": round(float(np.mean(pts_thresholds)), 2),
        "std_points_threshold": round(float(np.std(pts_thresholds)), 2),
        "mean_gd_threshold": round(float(np.mean(gd_thresholds)), 2),
        "mean_competitive_gap": round(float(np.mean(comp_gaps)), 2),
    }


def compare_leagues(leagues: list[League]) -> pd.DataFrame:
    """
    Compares historical survival probabilities, point thresholds, and
    competitive gaps across multiple League objects using zip().
    """
    league_names = [lg.name for lg in leagues]
    league_stats = [calculate_average_statistics(lg) for lg in leagues]

    comparison_rows: list[dict] = []
    for name, stats in zip(league_names, league_stats):
        row = {"league": name}
        row.update(stats)
        comparison_rows.append(row)

    return pd.DataFrame(comparison_rows).sort_values(
        by="mean_survival_rate", ascending=True
    ).reset_index(drop=True)


if __name__ == "__main__":
    # Quick standalone verification using synthetic consecutive seasons
    test_league = League("Premier League")
    s1_teams = [
        ("Arsenal", 1, 78, 42), ("Chelsea", 2, 75, 35), ("Liverpool", 3, 70, 28),
        ("Leeds United", 4, 65, 18), ("Man Utd", 5, 62, 15), ("Aston Villa", 6, 58, 10),
        ("Tottenham", 7, 55, 5), ("West Ham", 8, 52, 2), ("Everton", 9, 50, 0),
        ("Newcastle", 10, 48, -3), ("Southampton", 11, 46, -5), ("Leicester", 12, 45, -6),
        ("Middlesbrough", 13, 44, -8), ("Sunderland", 14, 43, -10), ("Derby", 15, 41, -12),
        ("Coventry", 16, 40, -14), ("Bradford", 17, 36, -20),
        ("Wimbledon", 18, 33, -24), ("Sheffield Wed", 19, 31, -28), ("Watford", 20, 24, -35),
    ]
    s2_teams = [
        ("Man Utd", 1, 80, 48), ("Arsenal", 2, 70, 25), ("Liverpool", 3, 69, 32),
        ("Leeds United", 4, 68, 21), ("Ipswich Town", 5, 66, 15), ("Chelsea", 6, 61, 23),
        ("Sunderland", 7, 57, 5), ("Aston Villa", 8, 54, 3), ("Charlton Athletic", 9, 52, -7),
        ("Southampton", 10, 52, -8), ("Newcastle", 11, 51, -6), ("Tottenham", 12, 49, -7),
        ("Leicester", 13, 48, -12), ("Middlesbrough", 14, 42, 0), ("West Ham", 15, 42, -5),
        ("Everton", 16, 42, -14), ("Derby", 17, 42, -23),
        ("Manchester City", 18, 34, -24), ("Coventry", 19, 34, -27), ("Bradford", 20, 26, -40),
    ]

    for team, pos, pts, gd in s1_teams:
        test_league.add_club(Club(team, "1999-2000", pos, pts, gd))
    for team, pos, pts, gd in s2_teams:
        test_league.add_club(Club(team, "2000-2001", pos, pts, gd))

    df_res = get_historical_results(test_league)
    print(df_res.to_string(index=False))
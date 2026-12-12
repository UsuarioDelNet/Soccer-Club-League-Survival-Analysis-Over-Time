"""
Module: league_rules.py
Authors: Daniel Liss, Sergio Espinal
Course: AAI/CPE/EE 551 - Python Programming
Description: Centralizes historical league sizes, standard relegation counts,
             and season-specific restructuring exceptions for the top 5
             European soccer leagues (1992-2026).

Notable Historical Rule Exceptions Documented:
    - Premier League (1994-1995): 22-team league reduced to 20 teams -> 4 relegated.
    - La Liga (1996-1997): 22-team league reduced to 20 teams -> 4 relegated
      (plus 18th-place relegation playoff).
    - Serie A (2003-2004): 18-team league expanded to 20 teams -> only 3 relegated
      directly (15th played playoff vs 6th in Serie B).
    - Serie A (2005-2006): Calciopoli scandal resulted in administrative relegation
      of Juventus (and initial demotions/point deductions).
    - Ligue 1 (2019-2020): Season curtailed early due to COVID-19; 2 teams relegated
      (Amiens and Toulouse).
    - Ligue 1 (2022-2023): 20-team league reduced to 18 teams -> 4 relegated directly.
    - Bundesliga (2008-2009 onward): Reintroduced relegation play-off for 16th place
      (2 automatic relegation spots + 1 playoff spot).
"""

# Default modern format rules for each of the top 5 European leagues
DEFAULT_LEAGUE_RULES: dict[str, dict[str, int]] = {
    "Premier League": {"league_size": 20, "relegation_spots": 3},
    "La Liga": {"league_size": 20, "relegation_spots": 3},
    "Bundesliga": {"league_size": 18, "relegation_spots": 2},  # +16th place playoff
    "Serie A": {"league_size": 20, "relegation_spots": 3},
    "Ligue 1": {"league_size": 18, "relegation_spots": 2},     # +16th place playoff
}

# Season-specific overrides where league size or relegated club count differed
SEASON_RULE_OVERRIDES: dict[str, dict[str, dict[str, int]]] = {
    "Premier League": {
        "1992-1993": {"league_size": 22, "relegation_spots": 3},
        "1993-1994": {"league_size": 22, "relegation_spots": 3},
        "1994-1995": {"league_size": 22, "relegation_spots": 4},  # Downsized to 20
    },
    "La Liga": {
        "1995-1996": {"league_size": 22, "relegation_spots": 2},
        "1996-1997": {"league_size": 22, "relegation_spots": 4},  # Downsized to 20
    },
    "Bundesliga": {
        "1992-1993": {"league_size": 18, "relegation_spots": 3},
        # 1993-1994 through 2007-2008 had 3 automatic relegation spots
        **{
            f"{yr}-{yr + 1}": {"league_size": 18, "relegation_spots": 3}
            for yr in range(1993, 2008)
        },
    },
    "Serie A": {
        # 1992-1993 through 2003-2004 were 18-team seasons
        **{
            f"{yr}-{yr + 1}": {"league_size": 18, "relegation_spots": 4}
            for yr in range(1992, 2003)
        },
        "2003-2004": {"league_size": 18, "relegation_spots": 3},  # Expanded to 20
    },
    "Ligue 1": {
        # 1997-1998 through 2001-2002 were 18-team seasons
        **{
            f"{yr}-{yr + 1}": {"league_size": 18, "relegation_spots": 3}
            for yr in range(1997, 2002)
        },
        # 2002-2003 through 2021-2022 were 20-team seasons (mostly 3 relegated)
        **{
            f"{yr}-{yr + 1}": {"league_size": 20, "relegation_spots": 3}
            for yr in range(2002, 2022)
        },
        "2019-2020": {"league_size": 20, "relegation_spots": 2},  # COVID-19 shortened
        "2022-2023": {"league_size": 20, "relegation_spots": 4},  # Downsized to 18
    },
}


def get_relegation_count(league_name: str, season: str) -> int:
    """
    Retrieves the number of relegated clubs for a specific league and season.

    Args:
        league_name (str): Standardized league name (e.g., "Premier League").
        season (str): Season string (e.g., "1994-1995").

    Returns:
        int: Number of clubs relegated in that league and season.

    Raises:
        KeyError: If the league_name is not recognized.
    """
    if league_name not in DEFAULT_LEAGUE_RULES:
        raise KeyError(f"Unknown league '{league_name}'. Valid leagues: {list(DEFAULT_LEAGUE_RULES.keys())}")

    league_overrides = SEASON_RULE_OVERRIDES.get(league_name, {})
    if season in league_overrides:
        return league_overrides[season]["relegation_spots"]

    return DEFAULT_LEAGUE_RULES[league_name]["relegation_spots"]


def get_league_size(league_name: str, season: str) -> int:
    """
    Retrieves the expected total number of teams in a league for a given season.

    Raises:
        KeyError: If the league_name is not recognized.
    """
    if league_name not in DEFAULT_LEAGUE_RULES:
        raise KeyError(f"Unknown league '{league_name}'.")

    league_overrides = SEASON_RULE_OVERRIDES.get(league_name, {})
    if season in league_overrides:
        return league_overrides[season]["league_size"]

    return DEFAULT_LEAGUE_RULES[league_name]["league_size"]


def get_survival_cutoff_position(league_name: str, season: str) -> int:
    """
    Returns the lowest safe table position (e.g., 17th in a 20-team league
    with 3 relegation spots) required to survive relegation.
    """
    size = get_league_size(league_name, season)
    relegated = get_relegation_count(league_name, season)
    return size - relegated


if __name__ == "__main__":
    # Quick standalone verification of normal vs. exceptional seasons
    test_cases = [
        ("Premier League", "1999-2000"),
        ("Premier League", "1994-1995"),
        ("Ligue 1", "2022-2023"),
        ("Bundesliga", "2015-2016"),
    ]
    for league, yr in test_cases:
        spots = get_relegation_count(league, yr)
        cutoff = get_survival_cutoff_position(league, yr)
        print(f"{league} ({yr}): {spots} relegated | Safe cutoff position: #{cutoff}")

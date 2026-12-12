"""
Module: team_mapping.py
Authors: Daniel Liss, Sergio Espinal
Course: AAI/CPE/EE 551 - Python Programming
Description: Standardizes historical club names across seasons to prevent
             false-positive promotion/relegation detection caused by spelling
             variations, sponsor changes, or club rebrandings.

Historical Exceptions Documented:
    1. Wimbledon -> Milton Keynes Dons (2004 relocation/rebranding; AFC Wimbledon
       treated separately in lower tiers).
    2. Racing Santander / Real Racing Club -> standardized to "Racing Santander".
    3. Paris SG / Paris Saint Germain -> standardized to "Paris Saint-Germain".
    4. Bayern Munich / Bayern München -> standardized to "Bayern Munich".
    5. Internazionale / Inter Milan -> standardized to "Inter Milan".
    6. Administrative/bankruptcy demotions (e.g., Juventus 2006 Calciopoli,
       Rangers/Parma/Bordeaux financial relegations) are kept as standard
       relegation events in set comparisons unless otherwise noted in analysis.
"""

import pandas as pd


# Dictionary mapping historical/variant club names to a single canonical name
TEAM_ALIASES: dict[str, str] = {
    # Premier League
    "Man Utd": "Manchester United",
    "Manchester Utd": "Manchester United",
    "Man City": "Manchester City",
    "Spurs": "Tottenham Hotspur",
    "Tottenham": "Tottenham Hotspur",
    "Newcastle": "Newcastle United",
    "West Ham": "West Ham United",
    "Wolves": "Wolverhampton Wanderers",
    "Nott'm Forest": "Nottingham Forest",
    "Sheffield Utd": "Sheffield United",
    "Leicester": "Leicester City",
    "Leeds": "Leeds United",
    "Wimbledon": "Milton Keynes Dons",
    # La Liga
    "Atlético Madrid": "Atletico Madrid",
    "Athletic Bilbao": "Athletic Club",
    "Deportivo": "Deportivo La Coruña",
    "Real Betis": "Betis",
    "Celta": "Celta Vigo",
    "Real Sociedad": "Sociedad",
    "Racing": "Racing Santander",
    "Real Racing Club": "Racing Santander",
    # Bundesliga
    "Bayern München": "Bayern Munich",
    "FC Bayern Munich": "Bayern Munich",
    "Dortmund": "Borussia Dortmund",
    "M'gladbach": "Borussia Mönchengladbach",
    "Borussia Monchengladbach": "Borussia Mönchengladbach",
    "FC Köln": "1. FC Köln",
    "FC Koln": "1. FC Köln",
    "Leverkusen": "Bayer Leverkusen",
    # Serie A
    "Internazionale": "Inter Milan",
    "Inter": "Inter Milan",
    "AC Milan": "Milan",
    "ChievoVerona": "Chievo Verona",
    "Chievo": "Chievo Verona",
    "Hellas Verona": "Verona",
    # Ligue 1
    "Paris SG": "Paris Saint-Germain",
    "Paris Saint Germain": "Paris Saint-Germain",
    "PSG": "Paris Saint-Germain",
    "St-Étienne": "Saint-Étienne",
    "Saint-Etienne": "Saint-Étienne",
    "Olympique Lyonnais": "Lyon",
    "Olympique de Marseille": "Marseille",
}


def standardize_team_name(name: str, aliases: dict[str, str] | None = None) -> str:
    """
    Converts a raw club name string into its standardized canonical name.

    Args:
        name (str): Raw club name from a CSV standings row.
        aliases (dict[str, str] | None): Optional custom alias dictionary.
                                         Defaults to TEAM_ALIASES.

    Returns:
        str: Standardized club name with extra whitespace removed.

    Raises:
        TypeError: If name is None or not convertible to a valid string.
    """
    if name is None or (isinstance(name, float) and pd.isna(name)):
        raise TypeError("Club name cannot be None or NaN.")

    lookup = aliases if aliases is not None else TEAM_ALIASES
    cleaned_name = " ".join(str(name).strip().split())
    return lookup.get(cleaned_name, cleaned_name)


def apply_team_mapping(
    df: pd.DataFrame,
    column: str = "club",
    aliases: dict[str, str] | None = None,
) -> pd.DataFrame:
    """
    Applies standardize_team_name() across an entire DataFrame column.

    Args:
        df (pd.DataFrame): Standings DataFrame containing a club name column.
        column (str): Name of the column containing club names (default 'club').
        aliases (dict[str, str] | None): Optional custom alias dictionary.

    Returns:
        pd.DataFrame: Copy of the DataFrame with standardized club names.

    Raises:
        KeyError: If the specified club column does not exist in the DataFrame.
    """
    if column not in df.columns:
        raise KeyError(f"Column '{column}' not found in DataFrame.")

    mapped_df = df.copy()
    mapped_df[column] = mapped_df[column].apply(
        lambda raw_name: standardize_team_name(raw_name, aliases=aliases)
    )
    return mapped_df


if __name__ == "__main__":
    # Quick standalone test of alias standardization
    sample_names = ["Man Utd", "  Paris SG ", "Internazionale", "Deportivo La Coruña"]
    standardized = [standardize_team_name(team) for team in sample_names]
    for raw, clean in zip(sample_names, standardized):
        print(f"'{raw}' -> '{clean}'")

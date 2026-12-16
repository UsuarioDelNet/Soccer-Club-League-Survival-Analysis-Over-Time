"""
leagueRules.py
Author: Daniel Liss
CPE/EE 551 Final Project

This code gets historical league sizes/relegation counts for the top 5 leagues

Applicable exceptions:
    Premier League [https://en.wikipedia.org/wiki/Premier_League]
        (1994-1995): 22 teams --> 20 teams  (4 relegated)
    LaLiga [https://en.wikipedia.org/wiki/La_Liga]
        (1996-1997): 22 teams --> 20 teams (4 relegated + 18th-place relegation playoff)
    Serie A [https://en.wikipedia.org/wiki/Serie_A]
        (2003-2004): 18 teams --> 20 teams (3 relegated directly + 15th played relegation playoff vs 6th in Serie B)
        (2005-2006): Administrative relegation of Juventus, and a lot of teams recieved point deductions [https://en.wikipedia.org/wiki/Calciopoli]
    Ligue 1 [https://en.wikipedia.org/wiki/Ligue_1]
        (2019-2020): 2 teams relegated directly due to COVID (Amiens and Toulouse)
        (2022-2023): 20 teams --> 18 teams (4 relegated directly)
    Bundesliga [https://en.wikipedia.org/wiki/Bundesliga]
        (2008-2009): Relegation play-off for 16th place (2 relegated + 1 relegation playoff)
"""

# the default rules for the top 5 leagues currently
LEAGUERULESDEFAULT = {
    "premier-league": {"size": 20, "relSpot": 3},
    "la-liga": {"size": 20, "relSpot": 3},
    "bundesliga": {"size": 18, "relSpot": 2},  # has a 16th place playoff, so either 2 or 3 teams can be relegated each year
    "serie-a": {"size": 20, "relSpot": 3},
    "ligue-1": {"size": 18, "relSpot": 2},     # also has a 16th place playoff
}

# season overrides where either the league size or number of relegations differed
SZNOVERRIDES = {
    "premier-league": {
        # 1992-1995 it was 22 teams w/3 relegation spots
        "1992-1993": {"size": 22, "relSpot": 3},
        "1993-1994": {"size": 22, "relSpot": 3},
        "1994-1995": {"size": 22, "relSpot": 4}, # they did 4 relegations this year, and afterwards it was 20 teams
    },
    "la-liga": {
        # due to a clerical error, 22 teams were in LaLiga from 1995-1997
        "1995-1996": {"size": 22, "relSpot": 2},
        "1996-1997": {"size": 22, "relSpot": 4}, # 4 relegation spots to get rid of the extras + after this it was downsized to 20 teams
    },
        "bundesliga": {
        # 1992-2008, it was 18 teams w/3 relegation spots
        "1992-1993": {"size": 18, "relSpot": 3},
        "1993-1994": {"size": 18, "relSpot": 3},
        "1994-1995": {"size": 18, "relSpot": 3},
        "1995-1996": {"size": 18, "relSpot": 3},
        "1996-1997": {"size": 18, "relSpot": 3},
        "1997-1998": {"size": 18, "relSpot": 3},
        "1998-1999": {"size": 18, "relSpot": 3},
        "1999-2000": {"size": 18, "relSpot": 3},
        "2000-2001": {"size": 18, "relSpot": 3},
        "2001-2002": {"size": 18, "relSpot": 3},
        "2002-2003": {"size": 18, "relSpot": 3},
        "2003-2004": {"size": 18, "relSpot": 3},
        "2004-2005": {"size": 18, "relSpot": 3},
        "2005-2006": {"size": 18, "relSpot": 3},
        "2006-2007": {"size": 18, "relSpot": 3},
        "2007-2008": {"size": 18, "relSpot": 3},
    },
    "serie-a": {
        # 1992-2004 were 18-team seasons
        "1992-1993": {"size": 18, "relSpot": 4},
        "1993-1994": {"size": 18, "relSpot": 4},
        "1994-1995": {"size": 18, "relSpot": 4},
        "1995-1996": {"size": 18, "relSpot": 4},
        "1996-1997": {"size": 18, "relSpot": 4},
        "1997-1998": {"size": 18, "relSpot": 4},
        "1998-1999": {"size": 18, "relSpot": 4},
        "1999-2000": {"size": 18, "relSpot": 4},
        "2000-2001": {"size": 18, "relSpot": 4},
        "2001-2002": {"size": 18, "relSpot": 4},
        "2002-2003": {"size": 18, "relSpot": 4},
        "2003-2004": {"size": 18, "relSpot": 3}, # because the next year was 20 teams, only 3 were relegated
    },
    "ligue-1": {
        # 1997-2002 had 18 teams
        "1997-1998": {"size": 18, "relSpot": 3},
        "1998-1999": {"size": 18, "relSpot": 3},
        "1999-2000": {"size": 18, "relSpot": 3},
        "2000-2001": {"size": 18, "relSpot": 3},
        "2001-2002": {"size": 18, "relSpot": 3},
        # 2002-2023 had 20 teams
        "2002-2003": {"size": 20, "relSpot": 3},
        "2003-2004": {"size": 20, "relSpot": 3},
        "2004-2005": {"size": 20, "relSpot": 3},
        "2005-2006": {"size": 20, "relSpot": 3},
        "2006-2007": {"size": 20, "relSpot": 3},
        "2007-2008": {"size": 20, "relSpot": 3},
        "2008-2009": {"size": 20, "relSpot": 3},
        "2009-2010": {"size": 20, "relSpot": 3},
        "2010-2011": {"size": 20, "relSpot": 3},
        "2011-2012": {"size": 20, "relSpot": 3},
        "2012-2013": {"size": 20, "relSpot": 3},
        "2013-2014": {"size": 20, "relSpot": 3},
        "2014-2015": {"size": 20, "relSpot": 3},
        "2015-2016": {"size": 20, "relSpot": 3},
        "2016-2017": {"size": 20, "relSpot": 3},
        "2017-2018": {"size": 20, "relSpot": 3},
        "2018-2019": {"size": 20, "relSpot": 3},
        "2019-2020": {"size": 20, "relSpot": 2}, # COVID-19 shortened this season, with 2 automatic relegations
        "2020-2021": {"size": 20, "relSpot": 3},
        "2021-2022": {"size": 20, "relSpot": 3},
        "2022-2023": {"size": 20, "relSpot": 4}, # after this year it normalized to the defaults
    },

}

def relCount(league, season):
    """
    Retrieves the number of relegated clubs for a specific league and season
    Returns the number of clubs relegated in that season
    If the league name is not recognized, it raises a KeyError
    """
    if league not in LEAGUERULESDEFAULT:
        raise KeyError(f"Unknown league {league}")

    overrides = SZNOVERRIDES.get(league, {})
    if season in overrides:
        return overrides[season]["relSpot"]

    return LEAGUERULESDEFAULT[league]["relSpot"]


def leagueSize(league, season):
    """
    For a given season, it finds the expected length of the league
    The overrides are then checked to see if specific one-off rules exist
    If there's an error with the league, it raises a KeyError
    """
    if league not in LEAGUERULESDEFAULT:
        raise KeyError(f"Unknown league {league}")

    overrides = SZNOVERRIDES.get(league, {})
    if season in overrides:
        return overrides[season]["size"]

    return LEAGUERULESDEFAULT[league]["size"]


def survivalPos(league, season):
    """
    Using the size of the league and its relegation positions it returns the first survival position
    (for a league of 20 w/3 relegations, survival is at position 17)
    """
    table = leagueSize(league, season)
    relegation = relCount(league, season)
    size = table - relegation
    return size


if __name__ == "__main__":
    # quick test that prints league, year, size, number of relegated, and size
    testCases = [
        ("premier-league", "1994-1995"),
        ("premier-league", "1999-2000"),
        ("ligue-1", "2022-2023"),
        ("bundesliga", "2015-2016"),
    ]
    for league, year in testCases:
        numOfRel = relCount(league, year)
        leagSize = leagueSize(league, year)
        posOfSurv = survivalPos(league, year)
        print(f"{league} ({year}):\n - League Size: {leagSize}\n - Number of Relegations: {numOfRel}\n - Survival Threshhold: #{posOfSurv}")
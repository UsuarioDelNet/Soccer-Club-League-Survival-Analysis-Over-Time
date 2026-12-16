"""
analysis.py
Author: Daniel Liss
CPE/EE 551 Final Project

Evaluates newly promoted club survival probabilities and survival point/goal thresholds, and compares these threshholds across eras and leagues
"""

import numpy as np
import pandas as pd

from modules.club import Club
from modules.league import League
from modules.leagueRules import survivalPos

def consecSznGen(league):
    """
    Generator yielding (prevSeason, prevClubs, currSeason, currClubs) in chronological order.
    """
    sortedSzn = sorted(league.szn)
    sznCount = len(sortedSzn)
    for szn in range(1, sznCount):
        prevSzn = sortedSzn[szn - 1]
        newSzn = sortedSzn[szn]
        yield (
            prevSzn,
            league.seasonStandings(prevSzn),
            newSzn,
            league.seasonStandings(newSzn),
        )


def identifyMovement(prevSznClubs, newSznClubs):
    """
    Compares two consecutive seasons with set operations to find
    - promoted clubs (only new season)
    - relegated clubs (only prev season)
    - surviving clubs (both seasons)
    """
    prevClubs = {club.name for club in prevSznClubs}
    newClubs = {club.name for club in newSznClubs}

    promotedClubs = newClubs - prevClubs
    relegatedClubs = prevClubs - newClubs
    survivedClubs = prevClubs & newClubs

    # Update Club object flags in-place using actual season-to-season movement
    for club in newSznClubs:
        club.promoted = club.name in promotedClubs

    for club in prevSznClubs:
        club.relegated = club.name in relegatedClubs

    return {
        "promoted": promotedClubs,
        "relegated": relegatedClubs,
        "survived": survivedClubs,
    }


def survivalThreshold(league, season, standings):
    """
    Determines the minimum points and goal difference required to survive
    relegation in a given league season (defined by the lowest-ranking safe club).
    """
    if not standings:
        raise ValueError(f"Empty standings for {league} {season}.")

    sortedTable = sorted(standings, key=lambda c: c.position)
    survPos = survivalPos(league, season)

    if survPos > len(sortedTable) or survPos < 1:
        raise ValueError(
            f"Invalid cutoff position {survPos} for table size {len(sortedTable)}."
        )

    safeSurvClub = sortedTable[survPos - 1]
    return (safeSurvClub.pts, safeSurvClub.gd)


def survivalRate(league, season, whosPromoted, nextSeasonClubs=None):
    """
    Calculates the percentage (0.0 to 100.0) of newly promoted clubs that
    survived relegation in their first season back in the top division.
    """
    if not whosPromoted:
        return 0.0

    standings = league.seasonStandings(season)
    promotedClubs = [
        club for club in standings
        if club.name in whosPromoted
    ]

    if not promotedClubs:
        return 0.0

    if nextSeasonClubs is not None:
        nextSeasonTeams = {c.name for c in nextSeasonClubs}
        survivors = [
            club for club in promotedClubs
            if club.name in nextSeasonTeams
        ]
    else:
        cutoffPos = survivalPos(league.name, season)
        survivors = [club for club in promotedClubs if club.position <= cutoffPos]

    rate = (len(survivors) / len(promotedClubs)) * 100.0
    return round(float(rate), 2)


def getHistoricalResults(league):
    """
    Processes all consecutive seasons in a League and organizes
    season-by-season survival metrics into a Pandas DataFrame.
    """
    records = []
    sortedSeasons = sorted(league.seasons)

    for idx, (prevSeason, prevClubs, currSeason, currClubs) in enumerate(consecSznGen(league)):
        movement = identifyMovement(prevClubs, currClubs)
        promotedSet = movement["promoted"]

        nextIdx = idx + 2
        nextClubs = (
            league.seasonStandings(sortedSeasons[nextIdx])
            if nextIdx < len(sortedSeasons)
            else None
        )

        ptsThresh, gdThresh = calculateSurvivalThreshold(
            league.name, currSeason, currClubs
        )
        survivalPct = calculateSurvivalRate(
            league, currSeason, promotedSet, nextSeasonClubs=nextClubs
        )

        promotedObjs = [
            c for c in currClubs if c.name in promotedSet
        ]
        establishedObjs = [
            c for c in currClubs if c.name not in promotedSet
        ]

        avgPromotedPts = (
            float(np.mean([c.pts for c in promotedObjs])) if promotedObjs else np.nan
        )
        avgEstablishedPts = (
            float(np.mean([c.pts for c in establishedObjs])) if establishedObjs else np.nan
        )
        pointsGap = (
            round(avgEstablishedPts - avgPromotedPts, 2)
            if not np.isnan(avgPromotedPts)
            else np.nan
        )

        records.append(
            {
                "league": league.name,
                "season": currSeason,
                "promoted_count": len(promotedObjs),
                "survival_rate_pct": survivalPct,
                "survival_points_threshold": ptsThresh,
                "survival_gd_threshold": gdThresh,
                "avg_promoted_points": round(avgPromotedPts, 2) if not np.isnan(avgPromotedPts) else None,
                "avg_established_points": round(avgEstablishedPts, 2) if not np.isnan(avgEstablishedPts) else None,
                "competitive_points_gap": pointsGap,
            }
        )

    return pd.DataFrame(records)


def calculateAverageStatistics(league):
    """
    Computes overall historical summary statistics across all analyzed seasons
    for a single League using NumPy.
    """
    historyDf = getHistoricalResults(league)
    if historyDf.empty:
        return {
            "mean_survival_rate": 0.0,
            "mean_points_threshold": 0.0,
            "std_points_threshold": 0.0,
            "mean_gd_threshold": 0.0,
            "mean_competitive_gap": 0.0,
        }

    survivalRates = historyDf["survival_rate_pct"].dropna().to_numpy(dtype=float)
    ptsThresholds = historyDf["survival_points_threshold"].dropna().to_numpy(dtype=float)
    gdThresholds = historyDf["survival_gd_threshold"].dropna().to_numpy(dtype=float)
    compGaps = historyDf["competitive_points_gap"].dropna().to_numpy(dtype=float)

    return {
        "mean_survival_rate": round(float(np.mean(survivalRates)), 2),
        "mean_points_threshold": round(float(np.mean(ptsThresholds)), 2),
        "std_points_threshold": round(float(np.std(ptsThresholds)), 2),
        "mean_gd_threshold": round(float(np.mean(gdThresholds)), 2),
        "mean_competitive_gap": round(float(np.mean(compGaps)), 2),
    }


def compareLeagues(leagues):
    """
    Compares historical survival probabilities, point thresholds, and
    competitive gaps across multiple League objects using zip().
    """
    leagueNames = [lg.name for lg in leagues]
    leagueStats = [calculateAverageStatistics(lg) for lg in leagues]

    comparisonRows = []
    for name, stats in zip(leagueNames, leagueStats):
        row = {"league": name}
        row.update(stats)
        comparisonRows.append(row)

    return pd.DataFrame(comparisonRows).sort_values(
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

    df_res = getHistoricalResults(test_league)
    print(df_res.to_string(index=False))
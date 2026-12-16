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
    A generator that yields
    - the previous season
    - the clubs in that season
    - the current season
    - the clubs in this season
    in chronological order
    """
    sortedSzn = sorted(league.seasons)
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


def findProRel(prevSznClubs, newSznClubs):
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

    # updates the self.promoted and self.relegated from club.py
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
    Determines the minimum points and goal difference required to survive in a league based on the season's great escape club
    Returns both the points threshold and the gd threshold
    """
    if not standings:
        raise ValueError(f"Empty standings for {league} {season}.")

    sortedTable = sorted(standings, key=lambda club: club.position)
    survPos = survivalPos(league, season)

    if survPos > len(sortedTable) or survPos < 1:
        raise ValueError(
            f"Invalid survival position {survPos} (table size {len(sortedTable)})"
        )

    safeSurvClub = sortedTable[survPos - 1]
    return (safeSurvClub.pts, safeSurvClub.gd) 


def survivalRate(league, season, whosPromoted, nextSeasonClubs=None):
    """
    Calculates the percentage from 0.0-100.0 of newly promoted clubs that survived relegation in their first season after promotion
    """

    # for no promoted teams, its 0%
    if not whosPromoted:
        return 0.0

    standings = league.seasonStandings(season)
    promotedClubs = [
        club for club in standings
        if club.name in whosPromoted
    ]
    if not promotedClubs:
        return 0.0

    if nextSeasonClubs:
        nextSeasonTeams = {club.name for club in nextSeasonClubs}
        survivors = [
            club for club in promotedClubs
            if club.name in nextSeasonTeams
        ]
    else: # needed bc the dataset ends at 2024-25
        cutoffPos = survivalPos(league.name, season)
        survivors = [club for club in promotedClubs if club.position <= cutoffPos]

    survRate = (len(survivors) / len(promotedClubs)) * 100.0
    survRate = round(survRate, 2)
    return survRate


def compileResults(league):
    """
    Processes all the league seasons puts their survival metrics into a Pandas DataFrame
    source consulted: https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html
    """
    statsCompiler = []
    sortedSeasons = sorted(league.seasons)

    for seasons, (prevSeason, prevClubs, newSeason, newClubs) in enumerate(consecSznGen(league)):
        proRel = findProRel(prevClubs, newClubs)
        promotedSet = proRel["promoted"]

        nextSzn = seasons + 2
        nextClubs = (
            league.seasonStandings(sortedSeasons[nextSzn])
            if nextSzn < len(sortedSeasons)
            else None
        )

        ptsThresh, gdThresh = survivalThreshold(league.name, newSeason, newClubs)
        survivalPerc = survivalRate(league, newSeason, promotedSet, nextSeasonClubs=nextClubs)

        promotedClubs = [club for club in newClubs if club.name in promotedSet]
        establishedClubs = [club for club in newClubs if club.name not in promotedSet]
        
        avgPromotedPts = (float(np.mean([club.pts for club in promotedClubs])) if promotedClubs else np.nan) # just because of the years with odd pro/rel rules (COVID, etc), non-promotion years count as NaN
        avgEstablishedPts = (float(np.mean([club.pts for club in establishedClubs])) if establishedClubs else np.nan)

        estVsProm = round((avgEstablishedPts - avgPromotedPts), 2) # how far behind the average points of established teams the promoted teams were
        pointsGap = (estVsProm if not np.isnan(avgPromotedPts) else np.nan)


        statsCompiler.append(
            { # have to use underscores for graphing :(
                "league": league.name,
                "season": newSeason,
                "promoted_count": len(promotedClubs),
                "survival_rate_percent": survivalPerc,
                "survival_points_threshold": ptsThresh,
                "survival_gd_threshold": gdThresh,
                "avg_promoted_points": round(avgPromotedPts, 2) if not np.isnan(avgPromotedPts) else None, # prevents NaN from crashing the graphing.py
                "avg_established_points": round(avgEstablishedPts, 2) if not np.isnan(avgEstablishedPts) else None,
                "competitive_points_gap": pointsGap,
            }
        )

    return pd.DataFrame(statsCompiler)


def avgStatsForLeague(league):
    """
    Computes the summary stats for all the seasons in data for a single league w/ Numpy
    """
    historyDf = compileResults(league)
    if historyDf.empty:
        return {
            # GAHHH UNDERSCORES
            "mean_survival_rate": 0.0,
            "mean_points_threshold": 0.0,
            "std_points_threshold": 0.0,
            "mean_gd_threshold": 0.0,
            "mean_competitive_gap": 0.0,
        }

    # the % of teams that stay up
    survivalRates = historyDf["survival_rate_percent"].dropna().to_numpy(dtype=float)
    survivalRates = round(float(np.mean(survivalRates)), 2)

    # pts to survive (mean and standard dev)
    ptsThresholds = historyDf["survival_points_threshold"].dropna().to_numpy(dtype=float)
    meanPts = round(float(np.mean(ptsThresholds)), 2)
    stdPts = round(float(np.std(ptsThresholds)), 2)

    # gd to survive
    gdThresholds = historyDf["survival_gd_threshold"].dropna().to_numpy(dtype=float)
    gdThresholds = round(float(np.mean(gdThresholds)), 2)

    # competitive gap (read above lol)
    compGaps = historyDf["competitive_points_gap"].dropna().to_numpy(dtype=float)
    compGaps = round(float(np.mean(compGaps)), 2)

    return {
        "mean_survival_rate": survivalRates,
        "mean_points_threshold": meanPts,
        "std_points_threshold": stdPts,
        "mean_gd_threshold": gdThresholds,
        "mean_competitive_gap": compGaps,
    }



def compareLeagues(leagues):
    """
    Compares the survival thresholds and pro/rel between leagues w/zip()
    """
    if not leagues:
        return pd.DataFrame() # for 2024-25 

    leagueNames = [league.name for league in leagues]
    leagueStats = [avgStatsForLeague(league) for league in leagues]

    comparisonRows = []
    for name, stats in zip(leagueNames, leagueStats):
        row = {"league": name}
        row.update(stats)
        comparisonRows.append(row)

    return pd.DataFrame(comparisonRows).sort_values(
        by="mean_survival_rate", ascending=True
    ).reset_index(drop=True)

if __name__ == "__main__":
    # just a test to see if pro/rel works properly
    prem = League("premier-league")

    # s1: 17 clubs stay up, bottom 3 drop out
    s1 = [f"{pos}" for pos in range(1, 18)] + ["Burnley", "Watford", "Norwich"]
    # s2: 2 promoted clubs survive (15-16), 1 gets relegated (pos 18)
    s2 = [f"{pos}" for pos in range(1, 15)] + ["Fulham", "Bournemouth", "15", "Nottingham Forest", "16", "17"]

    for pos, name in enumerate(s1, start=1): #iterate from 1-20
        prem.addClub(Club(name, "2021-22", pos, 80 - 2*pos, 40 - 3*pos)) # pts is 80 - 2(pos) and gd is 40 - 3(pos)
    for pos, name in enumerate(s2, start=1):
        prem.addClub(Club(name, "2022-23", pos, 80 - 2*pos, 40 - 3*pos))

    print(compileResults(prem))
    print("\nAverage Stats:", avgStatsForLeague(prem))
    print("\nLeague Compare:\n", compareLeagues([prem])) #formatting is weird :/
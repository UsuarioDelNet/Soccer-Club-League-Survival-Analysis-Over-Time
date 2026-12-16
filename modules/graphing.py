"""
graphing.py
Author: Daniel Liss
CPE/EE 551 Final Project

Numbers are boring!!!
This generates Matplotlib graphs for the analysis done in analysis.py w/its dataframes
Sources consulted (used quite a few for this one lol):
    https://www.geeksforgeeks.org/python/python-introduction-matplotlib/
    https://www.geeksforgeeks.org/python/how-to-rotate-x-axis-tick-label-text-in-matplotlib/
    https://matplotlib.org/cheatsheets/_images/cheatsheets-1.png
"""

import matplotlib.pyplot as plt
import pandas as pd

# colors each of the 5 leagues with their logo hex: https://teamcolorcodes.com/soccer/
LEAGUECOLORS = {
    "premier-league": "#38003c", # https://www.color-hex.com/color-palette/44426
    "la-liga": "#FF4B44", # https://www.brandcolorcode.com/la-liga-logo
    "bundesliga": "#D3010C", # https://www.schemecolor.com/bundesliga-logo-colors.php
    "serie-a": "#0578FF", # https://www.brandcolorcode.com/serie-a
    "ligue-1": "#091C3E", #https://www.brandcolorcode.com/ligue-1
}

LEAGUELABELS = {
    "premier-league": "Premier League",
    "la-liga": "LaLiga",
    "bundesliga": "Bundesliga",
    "serie-a": "Serie A",
    "ligue-1": "Ligue 1",
}


def plotSurvivalPoints(historyDf):
    """
    Creates a line plot of the minimum points needed to survive relegation each season
    Uses the compileResults(league) DataFrame
    """
    league = historyDf["league"].iloc[0]
    titleName = LEAGUELABELS.get(league, league)
    color = LEAGUECOLORS.get(league, "blue")

    plt.figure(figsize=(10, 4))
    plt.plot(historyDf["season"], historyDf["survival_points_threshold"], marker="o", color=color)

    avgPts = historyDf["survival_points_threshold"].mean()
    plt.axhline(avgPts, color="gray", linestyle="--", label=f"Average ({avgPts:.1f} pts)")

    plt.title(f"{titleName}: Survival Points Threshold Over Time")
    plt.xlabel("Season")
    plt.ylabel("Minimum Points to Survive")
    plt.xticks(rotation=45)
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.show()


def plotSurvivalGd(historyDf):
    """
    Creates a line plot of the survival goal difference threshold each season
    Uses the compileResults(league) DataFrame
    """
    league = historyDf["league"].iloc[0]
    titleName = LEAGUELABELS.get(league, league)
    color = LEAGUECOLORS.get(league, "blue")

    plt.figure(figsize=(10, 4))
    plt.plot(historyDf["season"], historyDf["survival_gd_threshold"], marker="o", color=color)

    avgGd = historyDf["survival_gd_threshold"].mean()
    plt.axhline(avgGd, color="gray", linestyle="--", label=f"Average ({avgGd:.1f} GD)")

    plt.title(f"{titleName}: Survival Goal Difference Over Time")
    plt.xlabel("Season")
    plt.ylabel("Goal Difference")
    plt.xticks(rotation=45)
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.show()


def plotLeagueComparison(comparisonDf):
    """
    Bar graph for all the leagues together comparing their survival points/gd thresholds and competitive points gap
    Uses the compileResults(league) DataFrame
    """
    leagueAll = comparisonDf["league"].tolist()
    labels = [LEAGUELABELS.get(league, league) for league in leagueAll]
    colors = [LEAGUECOLORS.get(league, "blue") for league in leagueAll]

    plt.figure(figsize=(12, 4))

    # 1. Promoted Club Survival Rate (%)
    plt.subplot(1, 3, 1)
    plt.bar(labels, comparisonDf["mean_survival_rate"], color=colors)
    plt.title("Promoted Survival Rate (%)")
    plt.ylabel("Survival Rate (%)")
    plt.xticks(rotation=30)

    # 2. Average Survival Points Threshold
    plt.subplot(1, 3, 2)
    plt.bar(labels, comparisonDf["mean_points_threshold"], color=colors)
    plt.title("Avg. Survival Points")
    plt.ylabel("Points")
    plt.xticks(rotation=30)

    # 3. Competitive Points Gap
    plt.subplot(1, 3, 3)
    plt.bar(labels, comparisonDf["mean_competitive_gap"], color=colors)
    plt.title("Competitive Points Gap")
    plt.ylabel("Points Difference")
    plt.xticks(rotation=30)

    plt.tight_layout()
    plt.show()


def plotClubPos(clubDf, clubName=None):
    """
    Line plot of a single club's final league position each season (1st at the top)
    Uses the compileResults(league) DataFrame
    """
    if clubName is None:
        clubName = clubDf["club"].iloc[0]
    league = clubDf["league"].iloc[0]
    color = LEAGUECOLORS.get(league, "blue")

    plt.figure(figsize=(10, 4))
    plt.plot(clubDf["season"], clubDf["position"], marker="o", color=color)

    avgPos = clubDf["position"].mean()
    plt.axhline(avgPos, color="gray", linestyle="--", label=f"Average ({avgPos:.1f})")

    plt.gca().invert_yaxis()  # Puts 1st place at the top of the chart
    plt.title(f"{clubName}: League Position Over Time")
    plt.xlabel("Season")
    plt.ylabel("Table Position")
    plt.xticks(rotation=45)
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.show()


def plotClubPoints(clubDf, clubName=None):
    """
    Line plot of a single club's points each season
    Takes a club-level DataFrame with 'season' and 'points' columns
    """
    if clubName is None:
        clubName = clubDf["club"].iloc[0]
    league = clubDf["league"].iloc[0]
    color = LEAGUECOLORS.get(league, "blue")

    plt.figure(figsize=(10, 4))
    plt.plot(clubDf["season"], clubDf["points"], marker="o", color=color)

    avgPts = clubDf["points"].mean()
    plt.axhline(avgPts, color="gray", linestyle="--", label=f"Average ({avgPts:.1f} pts)")

    plt.title(f"{clubName}: Points Over Time")
    plt.xlabel("Season")
    plt.ylabel("Points")
    plt.xticks(rotation=45)
    plt.grid(True)
    plt.legend()
    plt.tight_layout()
    plt.show()

# ill do tests in the main itself
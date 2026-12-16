"""
graphing.py
Author: Daniel Liss
CPE/EE 551 Final Project

Numbers are boring!!!
This generates Matplotlib graphs for the analysis done in analysis.py w/its dataframes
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
    Line plot of the minimum points needed to survive relegation each season.
    Takes the DataFrame returned by compileResults(league).
    """
    if historyDf.empty:
        raise ValueError("Cannot plot an empty DataFrame.")

    slug = historyDf["league"].iloc[0]
    titleName = LEAGUELABELS.get(slug, slug)
    color = LEAGUECOLORS.get(slug, "#1f77b4")

    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.plot(
        historyDf["season"],
        historyDf["survival_points_threshold"],
        marker="o",
        color=color,
        linewidth=2,
        label="Survival Points Threshold",
    )

    avgPts = historyDf["survival_points_threshold"].mean()
    ax.axhline(
        avgPts,
        color="#555555",
        linestyle="--",
        label=f"Average ({avgPts:.1f} pts)",
    )

    ax.set_title(f"{titleName}: Survival Points Threshold Over Time", fontweight="bold")
    ax.set_xlabel("Season")
    ax.set_ylabel("Minimum Points to Survive")
    ax.grid(True, linestyle=":", alpha=0.6)
    ax.legend()

    # Space out x-axis labels so they don't overlap on long histories
    step = max(1, len(historyDf) // 12)
    ax.set_xticks(range(0, len(historyDf), step))
    ax.set_xticklabels(historyDf["season"].iloc[::step], rotation=45, ha="right")

    fig.tight_layout()
    return fig


def plotSurvivalGd(historyDf):
    """
    Line plot of the survival goal difference threshold each season.
    Takes the DataFrame returned by compileResults(league).
    """
    if historyDf.empty:
        raise ValueError("Cannot plot an empty DataFrame.")

    slug = historyDf["league"].iloc[0]
    titleName = LEAGUELABELS.get(slug, slug)
    color = LEAGUECOLORS.get(slug, "#1f77b4")

    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.plot(
        historyDf["season"],
        historyDf["survival_gd_threshold"],
        marker="o",
        color=color,
        linewidth=2,
        label="Survival GD Threshold",
    )

    ax.axhline(0, color="black", linewidth=1, alpha=0.6)
    avgGd = historyDf["survival_gd_threshold"].mean()
    ax.axhline(
        avgGd,
        color="#555555",
        linestyle="--",
        label=f"Average ({avgGd:+.1f} GD)",
    )

    ax.set_title(f"{titleName}: Survival Goal Difference Over Time", fontweight="bold")
    ax.set_xlabel("Season")
    ax.set_ylabel("Goal Difference")
    ax.grid(True, linestyle=":", alpha=0.6)
    ax.legend()

    step = max(1, len(historyDf) // 12)
    ax.set_xticks(range(0, len(historyDf), step))
    ax.set_xticklabels(historyDf["season"].iloc[::step], rotation=45, ha="right")

    fig.tight_layout()
    return fig


def plotLeagueComparison(comparisonDf):
    """
    Side-by-side bar charts comparing leagues across survival rate,
    survival points threshold, and competitive points gap.
    Takes the DataFrame returned by compareLeagues(leagues).
    """
    if comparisonDf.empty:
        raise ValueError("Cannot plot an empty comparison DataFrame.")

    slugs = comparisonDf["league"].tolist()
    labels = [LEAGUELABELS.get(s, s) for s in slugs]
    colors = [LEAGUECOLORS.get(s, "#4a6fe3") for s in slugs]

    fig, axes = plt.subplots(1, 3, figsize=(14, 4.5))

    # 1. Promoted Club Survival Rate (%)
    axes[0].bar(labels, comparisonDf["mean_survival_rate"], color=colors)
    axes[0].set_title("Promoted Survival Rate (%)", fontweight="bold")
    axes[0].set_ylabel("Survival Rate (%)")
    axes[0].set_ylim(0, 100)

    # 2. Average Survival Points Threshold
    axes[1].bar(labels, comparisonDf["mean_points_threshold"], color=colors)
    axes[1].set_title("Avg. Survival Points", fontweight="bold")
    axes[1].set_ylabel("Points")

    # 3. Competitive Points Gap
    axes[2].bar(labels, comparisonDf["mean_competitive_gap"], color=colors)
    axes[2].set_title("Competitive Points Gap", fontweight="bold")
    axes[2].set_ylabel("Points Difference")

    for ax in axes:
        ax.tick_params(axis="x", rotation=25)
        ax.grid(True, axis="y", linestyle=":", alpha=0.6)

    fig.suptitle("European Leagues: Relegation Survival Comparison", fontsize=13, fontweight="bold")
    fig.tight_layout()
    return fig


if __name__ == "__main__":
    # Quick test for all 3 plots
    sampleHistory = pd.DataFrame(
        {
            "league": ["premier-league"] * 4,
            "season": ["2020-21", "2021-22", "2022-23", "2023-24"],
            "survival_points_threshold": [35, 38, 36, 32],
            "survival_gd_threshold": [-18, -14, -19, -22],
        }
    )

    sampleComp = pd.DataFrame(
        {
            "league": ["premier-league", "serie-a", "ligue-1", "la-liga", "bundesliga"],
            "mean_survival_rate": [55.2, 58.0, 61.4, 63.8, 66.5],
            "mean_points_threshold": [36.8, 37.5, 38.2, 39.1, 34.0],
            "mean_competitive_gap": [18.4, 17.9, 15.2, 14.8, 16.1],
        }
    )

    plotSurvivalPoints(sampleHistory)
    plotSurvivalGd(sampleHistory)
    plotLeagueComparison(sampleComp)
    plt.show()

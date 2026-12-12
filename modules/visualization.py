"""
Module: visualization.py
Authors: Daniel Liss, Sergio Espinal
Course: AAI/CPE/EE 551 - Python Programming
Description: Generates Matplotlib visualizations for relegation survival
             thresholds, goal differences, newly promoted club survival rates,
             and cross-league comparisons using DataFrames from analysis.py.
"""

import matplotlib.pyplot as plt
from matplotlib.figure import Figure
import numpy as np
import pandas as pd

# Consistent color palette for the top 5 European leagues
LEAGUE_COLORS: dict[str, str] = {
    "Premier League": "#38003c",
    "La Liga": "#ee8707",
    "Bundesliga": "#d20515",
    "Serie A": "#024494",
    "Ligue 1": "#dae025",
}


def plot_survival_thresholds(
    history_df: pd.DataFrame,
    league_name: str | None = None,
) -> Figure:
    """
    Plots a line graph of the minimum points required to survive relegation
    over time, including a horizontal mean reference line.

    Args:
        history_df (pd.DataFrame): Output DataFrame from get_historical_results().
        league_name (str | None): Optional title override; inferred if None.

    Returns:
        matplotlib.figure.Figure: Generated Matplotlib figure object.

    Raises:
        ValueError: If the DataFrame is empty or missing required columns.
    """
    required = {"season", "survival_points_threshold"}
    if history_df.empty or not required.issubset(history_df.columns):
        raise ValueError("DataFrame is empty or missing required threshold columns.")

    title_league = league_name or (
        history_df["league"].iloc[0] if "league" in history_df.columns else "League"
    )
    color = LEAGUE_COLORS.get(title_league, "#1f77b4")

    fig, ax = plt.subplots(figsize=(11, 5))
    ax.plot(
        history_df["season"],
        history_df["survival_points_threshold"],
        marker="o",
        linewidth=2,
        color=color,
        label="Survival Points Threshold",
    )

    mean_pts = float(history_df["survival_points_threshold"].mean())
    ax.axhline(
        mean_pts,
        color="#555555",
        linestyle="--",
        linewidth=1.5,
        label=f"Historical Average ({mean_pts:.1f} pts)",
    )

    ax.set_title(f"{title_league}: Relegation Survival Points Threshold Over Time", fontsize=13, fontweight="bold")
    ax.set_xlabel("Season", fontsize=11)
    ax.set_ylabel("Minimum Points to Survive", fontsize=11)
    ax.grid(True, linestyle=":", alpha=0.6)
    ax.legend()

    # Thin out x-axis ticks if plotting 20+ seasons so labels stay readable
    step = max(1, len(history_df) // 12)
    ax.set_xticks(range(0, len(history_df), step))
    ax.set_xticklabels(history_df["season"].iloc[::step], rotation=45, ha="right")

    fig.tight_layout()
    return fig


def plot_survival_rates(
    history_df: pd.DataFrame,
    league_name: str | None = None,
) -> Figure:
    """
    Plots season-by-season survival rates (%) of newly promoted clubs alongside
    a rolling 5-season trend line to highlight historical shifts.
    """
    required = {"season", "survival_rate_pct"}
    if history_df.empty or not required.issubset(history_df.columns):
        raise ValueError("DataFrame is empty or missing 'survival_rate_pct'.")

    title_league = league_name or (
        history_df["league"].iloc[0] if "league" in history_df.columns else "League"
    )
    color = LEAGUE_COLORS.get(title_league, "#2ca02c")

    fig, ax = plt.subplots(figsize=(11, 5))
    x_indices = np.arange(len(history_df))

    ax.bar(
        x_indices,
        history_df["survival_rate_pct"],
        color=color,
        alpha=0.55,
        label="Single-Season Survival Rate (%)",
    )

    # 5-season rolling average trend line
    rolling_rate = history_df["survival_rate_pct"].rolling(window=5, min_periods=1).mean()
    ax.plot(
        x_indices,
        rolling_rate,
        color="#111111",
        linewidth=2.2,
        label="5-Season Rolling Average (%)",
    )

    ax.set_ylim(0, 105)
    ax.set_title(f"{title_league}: Newly Promoted Club Survival Rate Over Time", fontsize=13, fontweight="bold")
    ax.set_xlabel("Season", fontsize=11)
    ax.set_ylabel("Survival Rate (%)", fontsize=11)
    ax.grid(True, axis="y", linestyle=":", alpha=0.6)
    ax.legend()

    step = max(1, len(history_df) // 12)
    ax.set_xticks(x_indices[::step])
    ax.set_xticklabels(history_df["season"].iloc[::step], rotation=45, ha="right")

    fig.tight_layout()
    return fig


def plot_goal_differences(
    history_df: pd.DataFrame,
    league_name: str | None = None,
) -> Figure:
    """
    Plots the goal-difference survival threshold over time, shading positive
    vs. negative goal differentials relative to zero.
    """
    required = {"season", "survival_gd_threshold"}
    if history_df.empty or not required.issubset(history_df.columns):
        raise ValueError("DataFrame is empty or missing 'survival_gd_threshold'.")

    title_league = league_name or (
        history_df["league"].iloc[0] if "league" in history_df.columns else "League"
    )

    fig, ax = plt.subplots(figsize=(11, 5))
    gd_values = history_df["survival_gd_threshold"].to_numpy(dtype=float)
    x_indices = np.arange(len(history_df))

    bar_colors = ["#2e7d32" if val >= 0 else "#c62828" for val in gd_values]
    ax.bar(x_indices, gd_values, color=bar_colors, alpha=0.8)
    ax.axhline(0, color="black", linewidth=1)

    mean_gd = float(np.mean(gd_values))
    ax.axhline(
        mean_gd,
        color="#1565c0",
        linestyle="--",
        linewidth=1.5,
        label=f"Mean Survival GD ({mean_gd:+.1f})",
    )

    ax.set_title(f"{title_league}: Goal Difference Survival Threshold Over Time", fontsize=13, fontweight="bold")
    ax.set_xlabel("Season", fontsize=11)
    ax.set_ylabel("Cutoff Club Goal Difference", fontsize=11)
    ax.grid(True, axis="y", linestyle=":", alpha=0.6)
    ax.legend()

    step = max(1, len(history_df) // 12)
    ax.set_xticks(x_indices[::step])
    ax.set_xticklabels(history_df["season"].iloc[::step], rotation=45, ha="right")

    fig.tight_layout()
    return fig


def plot_league_comparison(comparison_df: pd.DataFrame) -> Figure:
    """
    Creates a side-by-side multi-panel bar chart comparing all five leagues
    across average survival rate (%), survival points threshold, and
    competitive points gap between established and newly promoted clubs.

    Args:
        comparison_df (pd.DataFrame): Output DataFrame from compare_leagues().

    Returns:
        matplotlib.figure.Figure: Multi-panel comparison figure.
    """
    required = {
        "league",
        "mean_survival_rate",
        "mean_points_threshold",
        "mean_competitive_gap",
    }
    if comparison_df.empty or not required.issubset(comparison_df.columns):
        raise ValueError("Comparison DataFrame is empty or missing required summary columns.")

    leagues = comparison_df["league"].tolist()
    colors = [LEAGUE_COLORS.get(lg, "#4a6fe3") for lg in leagues]

    fig, axes = plt.subplots(1, 3, figsize=(15, 5))

    # Panel 1: Mean Promoted Club Survival Rate (%)
    axes[0].bar(leagues, comparison_df["mean_survival_rate"], color=colors)
    axes[0].set_title("Promoted Club Survival Rate (%)", fontweight="bold")
    axes[0].set_ylabel("Survival Rate (%)")
    axes[0].set_ylim(0, 100)

    # Panel 2: Mean Points Threshold to Survive
    axes[1].bar(leagues, comparison_df["mean_points_threshold"], color=colors)
    axes[1].set_title("Avg. Survival Points Threshold", fontweight="bold")
    axes[1].set_ylabel("Points")

    # Panel 3: Competitive Gap (Established vs. Promoted Avg. Points)
    axes[2].bar(leagues, comparison_df["mean_competitive_gap"], color=colors)
    axes[2].set_title("Competitive Points Gap", fontweight="bold")
    axes[2].set_ylabel("Points Difference")

    for ax in axes:
        ax.tick_params(axis="x", rotation=25)
        ax.grid(True, axis="y", linestyle=":", alpha=0.6)

    fig.suptitle("Top 5 European Soccer Leagues: Survival & Competitiveness Comparison", fontsize=14, fontweight="bold")
    fig.tight_layout()
    return fig


if __name__ == "__main__":
    # Quick standalone verification with mock comparison data
    sample_comp = pd.DataFrame(
        {
            "league": ["Premier League", "Serie A", "Ligue 1", "La Liga", "Bundesliga"],
            "mean_survival_rate": [55.2, 58.0, 61.4, 63.8, 66.5],
            "mean_points_threshold": [36.8, 37.5, 38.2, 39.1, 34.0],
            "mean_competitive_gap": [18.4, 17.9, 15.2, 14.8, 16.1],
        }
    )
    fig = plot_league_comparison(sample_comp)
    plt.show()

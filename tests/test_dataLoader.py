"""
test_dataLoader.py
Author: Daniel Liss
CPE/EE 551 Final Project

PyTest 2, testing for the dataLoader class
"""

from pathlib import Path
import pandas as pd
import pytest
from modules.dataLoader import loadSeason, validateData


def test_load_season_valid_csv(tmp_path: Path) -> None:
    """
    Tests that it can load and standardize a valid season CSV file
    """
    league_dir = tmp_path / "premier-league"
    league_dir.mkdir()
    csv_file = league_dir / "1999-2000.csv"
    csv_file.write_text(
        "position,team_name,played,wins,draws,losses,goals_for,goals_against,goal_difference,points\n"
        "1,Man United,38,28,7,3,97,45,52,91\n"
        "2,Arsenal,38,22,7,9,73,43,30,73\n",
        encoding="utf-8",
    )

    df = loadSeason("premier-league", "1999-2000", dataLocation=tmp_path)
    assert len(df) == 2
    assert df.loc[0, "team_name"] == "Manchester United FC"
    assert df.loc[0, "points"] == 91


def test_load_season_missing_file(tmp_path: Path) -> None:
    """Verifies FileNotFoundError is raised when league or season file is missing."""
    with pytest.raises(FileNotFoundError):
        loadSeason("non-existent-league", "1999-2000", dataLocation=tmp_path)


def test_validate_data_corrupted_values() -> None:
    """Verifies ValueError is raised on missing columns or non-numeric points."""
    bad_cols_df = pd.DataFrame({"team": ["Arsenal"], "pts": [70]})
    with pytest.raises(ValueError, match="is missing"):
        validateData(bad_cols_df, sourceName="bad_cols.csv")

    bad_numeric_df = pd.DataFrame(
        {
            "position": [1],
            "team_name": ["Arsenal"],
            "played": [38],
            "wins": [20],
            "draws": [10],
            "losses": [8],
            "goals_for": [50],
            "goals_against": [40],
            "goal_difference": [10],
            "points": ["STRING"],
        }
    )

    with pytest.raises(ValueError, match="Error in column points"):
        validateData(bad_numeric_df, sourceName="bad_num.csv")

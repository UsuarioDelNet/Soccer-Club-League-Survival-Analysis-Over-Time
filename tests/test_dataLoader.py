"""
Module: test_data_loader.py
Authors: Daniel Liss, Sergio Espinal
Course: AAI/CPE/EE 551 - Python Programming
Description: Unit tests for CSV loading, data validation, and exception
             handling in data_loader.py.
"""

from pathlib import Path
import pandas as pd
import pytest
from modules.dataLoader import load_season, validate_data


def test_load_season_valid_csv(tmp_path: Path) -> None:
    """Tests loading and standardizing a valid season CSV file."""
    league_dir = tmp_path / "premier-league"
    league_dir.mkdir()
    csv_file = league_dir / "1999-2000.csv"
    csv_file.write_text(
        "Pos,Team,Pts,GD\n"
        "1,Man Utd,91,52\n"
        "2,Arsenal,73,30\n",
        encoding="utf-8",
    )

    df = load_season("premier-league", "1999-2000", base_dir=tmp_path)
    assert len(df) == 2
    # Confirms team_mapping standardized "Man Utd" -> "Manchester United"
    assert df.loc[0, "club"] == "Manchester United"
    assert df.loc[0, "points"] == 91


def test_load_season_missing_file(tmp_path: Path) -> None:
    """Verifies FileNotFoundError is raised when league or season file is missing."""
    with pytest.raises(FileNotFoundError):
        load_season("non-existent-league", "1999-2000", base_dir=tmp_path)


def test_validate_data_corrupted_values() -> None:
    """Verifies ValueError is raised on missing columns or non-numeric points."""
    bad_cols_df = pd.DataFrame({"team": ["Arsenal"], "pts": [70]})
    with pytest.raises(ValueError, match="missing required columns"):
        validate_data(bad_cols_df, source_name="bad_cols.csv")

    bad_numeric_df = pd.DataFrame(
        {
            "position": [1],
            "club": ["Arsenal"],
            "points": ["INVALID_NUMBER"],
            "goal_difference": [10],
        }
    )

    with pytest.raises(ValueError, match="Invalid or missing numeric values"):
        validate_data(bad_numeric_df, source_name="bad_num.csv")

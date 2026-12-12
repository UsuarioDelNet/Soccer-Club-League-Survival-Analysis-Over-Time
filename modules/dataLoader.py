"""
dataLoader.py
Author: Daniel Liss
CPE/EE 551 Final Project

Locates, loads, cleans, and validates the data from the CSV files in the "data" folder using pathlib and Pandas.
"""

from pathlib import Path
import pandas as pd

# if one of the club names changed, run teamMapping to normalize the names across all seasons
try:
    from modules.teamMapping import normalizeName
except ImportError:
    def normalizeName(name):
        return str(name).strip()


# the default path to the data folder
# all in caps bc its a constant variable
DATALOC = Path(__file__).resolve().parent.parent/"data"

# all the columns in the csv [position,team_name,played,wins,draws,losses,goals_for,goals_against,goal_difference,points]
ALLCOLUMNS = [
    "position",
    "team_name",
    "played",
    "wins",
    "draws",
    "losses",
    "goals_for",
    "goals_against",
    "goal_difference",
    "points",
]

# only the columns with numeric values [position,played,wins,draws,losses,goals_for,goals_against,goal_difference,points] to validate and convert to int
NUMERICCOLUMNS = [
    "position",
    "played",
    "wins",
    "draws",
    "losses",
    "goals_for",
    "goals_against",
    "goal_difference",
    "points",
]


def validateData(df, sourceName="dataset"):
    """
    Makes sure the loaded dataset is valid and clean, raising ValueErrors for any issues
    """
    # total dataset has like 150 files lmao this catches if any of them are empty/missing columns
    if df is None or df.empty:
        raise ValueError(f"The dataset '{sourceName}' is empty")

    df = df.copy() # i dont want to ruin the original data
    df.columns = [col.strip().lower() for col in df.columns] # just to get rid of whitespace and capitals to simplify the column names

    # make sure no columns are missing
    missingCols = set(ALLCOLUMNS) - set(df.columns)
    if missingCols:
        raise ValueError(
            f"The '{sourceName}' dataset is missing the columns: {sorted(missingCols)}"
        )

    # if any team row is missing data drop it and raise an error
    df = df.dropna(subset=["team_name"]).copy()
    if df.empty:
        raise ValueError(f"The '{sourceName}' dataset has no valid team rows") # only raise this if the entire dataset had to be dropped

    # make all stat columns ints
    for col in NUMERICCOLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce")
        if df[col].isna().any():
            raise ValueError(
                f"Error in column '{col}' of '{sourceName}'"
            )
        df[col] = df[col].astype(int)

    # run the normalizeName to standardize team names across all seasons
    df["team_name"] = df["team_name"].apply(normalizeName)

    return df.sort_values(by="position").reset_index(drop=True)


def load_season(league_slug, season, base_dir=DATALOC):
    """
    Locates and loads a single season's CSV standings file (e.g., data/standings/premier-league/2000-2001.csv).
    """
    csv_path = Path(base_dir) / league_slug / f"{season}.csv"

    if not csv_path.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")

    try:
        raw_df = pd.read_csv(csv_path)
    except pd.errors.EmptyDataError as exc:
        raise ValueError(f"CSV file is completely empty: {csv_path}") from exc
    except Exception as exc:
        raise ValueError(f"Failed to read CSV file '{csv_path}': {exc}") from exc

    return validateData(raw_df, sourceName=csv_path.name)


def load_league_data(league_slug, base_dir=DATALOC):
    """
    Generator function that yields (season, DataFrame) pairs chronologically
    for every CSV file in a league's folder.
    """
    league_dir = Path(base_dir) / league_slug
    if not league_dir.exists() or not league_dir.is_dir():
        raise FileNotFoundError(f"League directory not found: {league_dir}")

    csv_files = sorted(league_dir.glob("*.csv"))
    if not csv_files:
        raise FileNotFoundError(f"No CSV files found in {league_dir}")

    for csv_file in csv_files:
        season_name = csv_file.stem
        df = load_season(league_slug, season_name, base_dir=base_dir)
        yield (season_name, df)


if __name__ == "__main__":
    print(f"Default dataset path: {DATALOC}")
    try:
        sample_df = load_season("premier-league", "2000-2001")
        print(sample_df.head())
    except (FileNotFoundError, ValueError) as err:
        print(f"Handled expected data loading error: {err}")

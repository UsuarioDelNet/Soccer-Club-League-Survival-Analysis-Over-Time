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
        raise ValueError(f"The {sourceName} dataset is empty")

    df = df.copy() # i dont want to ruin the original data
    df.columns = [col.strip().lower() for col in df.columns] # just to get rid of whitespace and capitals to simplify the column names

    # make sure no columns are missing
    missingCols = set(ALLCOLUMNS) - set(df.columns)
    if missingCols:
        raise ValueError(
            f"The {sourceName} dataset is missing the columns: {sorted(missingCols)}"
        )

    # if any team row is missing data drop it and raise an error
    df = df.dropna(subset=["team_name"]).copy()
    if df.empty:
        raise ValueError(f"The {sourceName} dataset has no valid team rows") # only raise this if the entire dataset had to be dropped

    # make all stat columns ints
    # source consulted: https://pandas.pydata.org/docs/reference/api/pandas.to_numeric.html
    for col in NUMERICCOLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce") # any non-numeric values are converted to NaN
        # and this catches those NaN values + raises an error
        if df[col].isna().any():
            raise ValueError(f"Error in column {col} of {sourceName}")
        df[col] = df[col].astype(int)

    # run the normalizeName to standardize team names across all seasons
    df["team_name"] = df["team_name"].apply(normalizeName)

    return df.sort_values(by="position").reset_index(drop=True)


def loadSeason(subfolder, season, dataLocation=DATALOC):
    """
    Locates and loads a single season's CSV file
    data/premier-league/2000-2001.csv, for example
    """
    csvPath = Path(dataLocation)/subfolder/f"{season}.csv"

    # in case i messed up somewhere
    if not csvPath.exists():
        raise FileNotFoundError(f"CSV file not found: {csvPath}")

    # reads the csv and checks for errors in the file (empty, unreadable)
    try:
        rawDF = pd.read_csv(csvPath)
    except pd.errors.EmptyDataError as exc:
        raise ValueError(f"CSV file is completely empty: {csvPath}") from exc
    except Exception as exc:
        raise ValueError(f"Failed to read CSV file {csvPath}: {exc}") from exc

    return validateData(rawDF, sourceName=csvPath.name)


def loadLeagueData(subfolder, base_dir=DATALOC):
    """
    Generator function that yields (season, DataFrame) pairs in year order
    Iterates through every season csv file in a league subfolder
    """
    # gets to a league folder and checks that the folder exists and has csv files in it
    leagueDir = Path(base_dir)/subfolder
    if not leagueDir.exists() or not leagueDir.is_dir():
        raise FileNotFoundError(f"League directory not found: {leagueDir}")
    csvFiles = sorted(leagueDir.glob("*.csv")) # compiles every csv file in the league folder and sorts them by name (which is chronological)
    if not csvFiles:
        raise FileNotFoundError(f"No CSV files found in {leagueDir}")

    for yearFile in csvFiles:
        seasonYr = yearFile.stem
        df = loadSeason(subfolder, seasonYr, dataLocation=base_dir)
        yield (seasonYr, df)


if __name__ == "__main__":
    print(f"Default dataset path: {DATALOC}")
    try:
        example = loadSeason("premier-league", "2000-2001")
        print(example.to_string())
    except (FileNotFoundError, ValueError) as err:
        print(f"Error: {err}")

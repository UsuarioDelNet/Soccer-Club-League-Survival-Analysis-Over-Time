"""
A quick script to check the unique team names in the CSV files in order to finish teamMapping.py
This script isn't intended to be run as part of the main program
Kept it in to show the process but you won't see this unless you look into the folder directly
--Daniel Liss
"""

from pathlib import Path
import pandas as pd

# to get to data
dataFiles = Path(__file__).resolve().parent.parent/"data"

for league in sorted(dataFiles.iterdir()):
    if league.is_dir():
        # makes a set to avoid duplicates and count club names
        unseenClubs = set()
        clubNum = 1 # aesthetic :D
        # parses thru the csv and adds clubs to the set
        for csvFile in league.glob("*.csv"):
            df = pd.read_csv(csvFile)
            unseenClubs.update(df["team_name"].dropna().str.strip())
        # prints the league name followed by the clubs
        print(f"\n{league.name}: {len(unseenClubs)}/{len(unseenClubs)}")
        for club in sorted(unseenClubs):
            print(f"{clubNum}/{len(unseenClubs)}: {club}")
            clubNum += 1

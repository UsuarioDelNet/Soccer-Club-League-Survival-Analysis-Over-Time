# Soccer-Club-League-Survival-Analysis-Over-Time
## EE/CPE/AAI 551 Final Project
Group 17:
- Daniel Liss (dliss@stevens.edu) | CWID 20014993
- Sergio Espinal (sespinal@stevens.edu) | CWID [        ] 


## What is it?
### Project Overview | [click here](./miscSetup/soccerTerms.md) for relevant soccer terminology
Unlike American sports leagues such as the NFL and NBA, professional soccer leagues utilize a multi-division league system that rewards success and punishes failure. Clubs that perform the worst each season and finish at the bottom of the league table are relegated to a lower division, and the top clubs in that lower division are promoted in their stead.</br>
Relegation is a killer of clubs, and it's exceedingly difficult for a relegated club to claw their way back to contention. And once they do, they must once again compete with the long-time established clubs in the league. This creates a competitive gap in experience and team performance. However, the extent of this gap may differ between the top leagues and even between the same league in different eras. </br>
The goal of this program is to examine these differences, which can help determine whether newly promoted clubs are becoming less competitive relative to established clubs, as well as their chances of surviving relegation.</br>
A [dataset](https://github.com/Kenzo911/european-football-standings) compiling the past 30+ seasons of the top 5 leagues was used.

### Functionalities
- It uses pathlib and pandas in order to read the CSV files containing the data and processes it in the code (so as to standardize the naming conventions of the clubs)
- With set operations it looks at two consecutive seasons and determines what clubs were promoted and relegated
- Via analysis.py it computes the minimum points and goal difference thresholds required to avoid relegation, the percentage of promoted teams who survive in their first season in the top flight, and the competitive points gap between established and promoted teams
- It graphs the data based on league trends (as well as a bar chart for cross-league comparisons)
- It also can focus on individual clubs ([Super Depor!!](https://www.deportivo-la-coruna.com/history/super-depor/)) that allows for users to see how an inputted club performed from the beginning of the dataset until today

### Data
The data linked above ([and here again](https://github.com/Kenzo911/european-football-standings)) is a free to use football dataset consisting of the league tables from 1992 to 2025 for the top 5 leagues, compiled by Kenzo911. I picked leagues and years at random within the dataset to verify their accuracy (as there were ~165 CSV files to parse through, I wasn't able to personally verify each separate season).

### Structure
- data
  - bundesliga
  - la-liga
  - ligue-1
  - premier-league
  - serie-a
- miscSetup <-- this is just miscellaneous stuff I used to set up, it's mostly unimportant
  - __init__.py
  - checkClubs.py
  - clubNames.txt
  - soccerTerms.md
- modules:
  - __init__.py
  - club.py
  - league.py
  - clubMapping.py
  - nameNormalization.py
  - leagueRules.py
  - dataLoader.py
  - analysis.py
  - graphing.py
- tests:
  - __init__.py
  - test_club.py
  - test_dataLoader.py
- main.ipynb
- README.md
- .gitignore
- requirements.txt


### Dependencies/Libraries
Python Version: Python 3.14 (that's what I ran it on) </br>
Required Libraries:
- [pandas](https://pandas.pydata.org/)
- [numpy](https://numpy.org/)
- [matplotlib](https://matplotlib.org/)
- [pytest](https://docs.pytest.org/)

## INSTRUCTIONS
Or: how do I install this thing?!</br>
I ran these commands thru the terminal in VS Code (I only know Windows)

### Make sure Git is installed!
winget install --id Git.Git</br>
$evn:Path += ";C:\Program Files\Git\cmd"
### 1. Clone the repository (the dataset is too big to download normally)
git clone https://github.com/UsuarioDelNet/Soccer-Club-League-Survival-Analysis-Over-Time.git</br>
cd Soccer-Club-League-Survival-Analysis-Over-Time
### 2. Install the libraries!
python -m pip install -r requirements.txt
### 3. Now, to run the Notebook itself
1. Launch Jupyter Notebook (or open the project folder in VS Code which is how I made it)
2. Make sure to select the proper kernel! The one I found worked was Python 3.14 (64-bit)
3. In Notebook, hit Restart Kernel and Run All Cells | In VS Code, hit Restart and then hit Run All
4. Most of the code runs automatically BUT the final two cells look for user input
   - Pick a league
   - Pick one of the teams it prints
   - Check out its average position + average points!
### 4. PyTest....
1. From the terminal in VS Code (in the project folder) run pytest
2. All the tests should come back completed!


## Meetingthe Project Requirements

### Part 1:
1. Have at least two meaningful, well-defined classes that have constructors, attributes, methods, and instance objects. These two classes must have a relationship: either inheritance or composition. Meaningful classes contain functional logic relevant to the problem (not empty or trivial structures).
   - club.py and league.py are connected via composition. Just like in real life, a single league object is made up of many club objects and uses the data stored in them to calculate the metrics like survival threshold.
2. Define at least two meaningful, well-defined functions that contribute directly to solving the identified problem.
   - Quite frankly, there are too many to name. Two meaningful ones are survivalRate (part of analysis.py that calculates the percentage of teams that are relegated the year after promotion) as well as loadSeason (part of dataLoader.py that loads a season CSV in order to read and store the data).
3. Use at least two advanced Python libraries for data and processing, such as matplotlib, PyTorch, NumPy, or Pandas. The libraries must provide critical functionality to the program and cannot be used in a superfluous way.
   - I used 3! Pandas was used for DataFrame construction and to parse through the CSV, NumPy was used for calculation in analysis.py, and Matplotlib was used for the graphs.
4. Include at least two distinct exception-handling scenarios (e.g., invalid input, file/data loading errors, type errors, runtime/math errors) and at least two functional Pytest test cases validating program logic.
   - There are maybe 1-2 exception-handling scenarios per script, just because there was so much data that I didn't know if any CSV files were missing data/incomplete/corrupted. For instance in club.py I instantly raise a ValueError in the case that any of the data is incomplete or incorrect (a position out of the bounds of the league, for instance), and in dataLoader.py I call a FileNotFoundError in case any of the files just cease to exist when the dataset is being downloaded. I also have two test_ scripts to test dataLoader.py and club.py.
5. Perform some meaningful data I/O, such as reading from a file or from a database, etc.
   - This entire program was about meaningful data I/O. It reads from the 165 CSV league files and uses the data within to analyze relegation and promotion.
6. Use at least two loop statements (for or while) and at least two if statements demonstrating logical control flow.
   - Just looking at club.py alone, it uses if statements in order to raise errors, as well as to change the promoted and relegated bools to catch what teams were relegated in which years. analysis.py and leagueRules.py (and especially dataLoader.py) used a lot of for loops in order to iterate through all the possible CSV files and clubs in a league at once.
7. Use at least two mutable types (list, dict, set) and two immutable types (number, string, tuple)
   - EVERY single file uses two different immutable types (strings and ints). My league.py uses a dict to match a list of club objects to the string that is their year from the CSV file (eg. "2000-2001" would be the key in the dict for a list of all the clubs in 2000-2001 for that league). I use sets in analysis.py in order to calculate the pro/rel for 2 consecutive seasons (the teams missing from the first were promoted, the teams missing from the second were relegated, and the teams in both were established).
8. Implement __str__() and at least one additional operator overload, e.g., __add__(), __len__(), or __eq__().
   - I used __str__() in club.py to format the data when output so it was readable, and I used __eq__() so two clubs could be compared based on their name and season (which is checked in league.py to make sure a club isn't added twice for the same season). 
9. Include a proper docstring, header information, and meaningful comments for each module, class, and function. Docstrings must be placed immediately below the definition (class, function) or at the very beginning of a module.
   - Yeah.
10. __name__()
    - Most of my files use a simple if __name__() == "main" setup because I wanted to test if they worked while coding them (as opposed to only trying them in the Notebook and discovering none of them worked).

### Part 2:
1. Comprehension of at least one core data type, e.g., list comprehension
   - I used list comprehension in analysis.py for Pro/Rel to create a new list with only clubs that were promoted.
2. One built-in library/module
   - Because the data is within my folder, I use pathlib.Path to find the path.
3. One generator function or generator expression
   - I used a generator in analysis.py and dataLoader.py in order to yield consecutive seasons.
4. One special function, e.g., map, zip, filter, lambda, or reduce
   - In order to sort the clubs in a league by position, I used lambda in both league.py and analysis.py.
5. Set operations
   - I used set operations for Pro/Rel in analysis.py to find what clubs were promoted/relegated.

## Group Contributions:
Daniel Liss
- miscSetup
  - checkClubs.py
  - clubNames.txt
  - soccerTerms.md
- modules:
  - club.py
  - league.py
  - clubMapping.py
  - nameNormalization.py
  - leagueRules.py
  - dataLoader.py
  - analysis.py
  - graphing.py
- tests:
  - test_club.py
  - test_dataLoader.py
- main.ipynb
- README.md

Project Video: <Paste your Unlisted YouTube URL here>

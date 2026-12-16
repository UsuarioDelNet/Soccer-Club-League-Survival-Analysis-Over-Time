"""
club.py
Author: Daniel Liss
CPE/EE 551 Final Project

Club is a football club instance containing its performance over a season
"""

from modules.nameNormalization import normalizeName
from modules.clubMapping import mapClubNames

class Club:
    """
    Represents a football club's performance during one league season

    Attributes:

        name(str): name of the football club as appearing in the data
        season(str): the league season that the data draws from
        position(int): final ranking in the table for the season (1-table bottom)
        pts(int): total points earned by the team in a season (3 for a win, 1 for a draw, 0 for a loss)
        gf(int): total goals scored by the team
        ga(int): total goals conceded by the team
        gd(int): season goal differential (gf - ga)
        played(int): total matches played by the team in the season
        promoted(bool): was the club promoted at the start of this season?
        relegated(bool): was the club relegated at the end of this season?
    """

    def __init__(self, name, season, position, pts, gd, gf = 0, ga = 0, played = 38, promoted = False, relegated = False):
        """
        Creates a club object with the given attributes for a single season
        If there's no name/season, or if points/position are invalid, it raises a ValueError
        The average number of matches played in a league season is 38, but can vary by league
        """

        if not name or not str(name).strip():
            raise ValueError("Club name cannot be empty.")
        if not season or not str(season).strip():
            raise ValueError("Season cannot be empty.")
        if position < 1:
            raise ValueError("Table positions start at 1.")
        if pts < 0:
            raise ValueError("Points must be at least 0.")

        self.name = mapClubNames(normalizeName(str(name).strip()))
        self.season = str(season).strip()
        self.position = int(position)
        self.pts = int(pts)
        self.gf = int(gf)
        self.ga = int(ga)
        self.gd = int(gd)
        self.played = int(played)
        self.promoted = bool(promoted)
        self.relegated = bool(relegated)

    def ppg(self):
        """
        Calculates the average points earned by the team per match played
        """
        if self.played <= 0:
            raise ZeroDivisionError("Matches played must be greater than 0")
        avgPts = round(self.pts/self.played, 2) # rounded up to 2 just in case
        return avgPts

    def survived(self):
        """
        Returns True if the club avoided relegation at the end of the season (was above the bottom 3)
        """
        if self.relegated == False:
            return True
        else:
            return False

    def seasonStats(self):
        """
        Returns a tuple of the stats in the format:
        [Name, Season, Position, Points, Goal Differential]
        """
        return (self.name, self.season, self.position, self.pts, self.gd)

    def __str__(self):
        """
        Returns a season summary for the club in a readable format:
        Club Name (Season) | Position: Position | 
        Points: Points | Goal Differential: Goal Differential |
        [priorSeason -> seasonEnd]
        """
        # checks for whether the club was promoted at the start of the season
        if self.promoted == True:
            priorSeason = "Promoted"
        else:
            priorSeason = "Established" # established clubs are ones that have been in the league for more than one season

        # was the club relegated at the end?
        if self.relegated == True:
            seasonEnd = "Relegated"
        else:
            seasonEnd = "Survived"
        
        return (
            f"[{self.name} ({self.season}) | Position: {self.position}] \n"
            f"[Points: {self.pts} | Goal Differential: {self.gd:+d}] \n" # +d makes sure the goal difference has a sign (+/-)
            f"[{priorSeason} -> {seasonEnd}]"
        )

    def __eq__(self, comparatorClub):
        """
        Compares two Club instances for equality based on club name and season
        """
        # checks that the other object being compared is also a Club object
        if not isinstance(comparatorClub, Club):
            return NotImplemented
        return self.name == comparatorClub.name and self.season == comparatorClub.season


if __name__ == "__main__":
    # just a quick Club object test (deportivo campeones de laliga!!)
    deportivo = Club(
        name="La Coruna",
        season="1999-2000",
        position=1,
        pts=69,
        gd=22,
    )
    print(deportivo)
    print(f"Deportivo's average points per game: {deportivo.ppg()}")

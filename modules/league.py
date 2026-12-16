"""
league.py
Author: Daniel Liss
CPE/EE 551 Final Project

League is a European football league instance that manages seasons and its Club objects
"""


from modules.club import Club # clubs inbound !!!!


class League:
    """
    This creates a football league across multiple historical seasons 
    It stores and manages Club instances (composition)

    Attributes:
        name(str): league name as appearing in the data
        seasons(list[str]): the list of seasons in the league, in ascending order
        clubs(dict[str, list[Club]]): for every club, it stores a dictionary with the season as the key and a list of Club instances as the value
    """

    def __init__(self, name):
        """
        Initializes a League instance with an empty collection of seasons and clubs
        If the league name is empty, it raises a ValueError
        """
        # makes sure the league name is not empty
        if not name or not str(name).strip():
            raise ValueError("League name cannot be empty")

        self.name = str(name).strip()
        self.seasons = []
        self.clubs = {}

    def addClub(self, club):
        """
        Adds a Club object to its corresponding season in the league
        If the object is not a Club instance, it raises a TypeError
        """

        if not isinstance(club, Club):
            raise TypeError("Must be a Club object to add to the league")

        # if the season isnt registered yet, add it
        if club.season not in self.clubs:
            self.clubs[club.season] = []
            self.seasons.append(club.season)
            self.seasons.sort()

        # make sure the club + season don't already exist
        if club not in self.clubs[club.season]:
            self.clubs[club.season].append(club)

    def seasonStandings(self, season):
        """
        Gets the standings of a league for a given season
        If the season does not exist, it raises a KeyError
        """
        if season not in self.clubs:
            raise KeyError(f"The {season} season does not exist in the {self.name}")

        return sorted(self.clubs[season], key=lambda club: club.position) # sorts the clubs by their league position 

    def promotedClubs(self, season):
        """
        Returns the clubs in a season that were promoted
        """
        standings = self.seasonStandings(season)
        return [club for club in standings if club.promoted]

    def calculateAvgSurvivalPts(self):
        """
        Calculates the average points earned by the lowest-finishing surviving club over all seasons
        
        Returns:
            avgPts(float): the average points earned by the lowest-finishing surviving club over all seasons
        """
        ptThreshhold = []

        for season in self.seasons:
            standings = self.seasonStandings(season)
            survivors = [club for club in standings if club.survived()]
            if survivors:
                # greatEscape is the club that barely survived relegation
                greatEscape = survivors[-1]
                ptThreshhold.append(greatEscape.pts)

        if not ptThreshhold:
            return 0.0

        avgPts = round(sum(ptThreshhold)/len(ptThreshhold),2)
        return avgPts

    def __len__(self):
        """
        Returns the total number of seasons stored in this league
        """
        return len(self.seasons)

    def __str__(self):
        """
        Returns a summary of the league and its stored data in a readable format:
        [League Name | Total Seasons: season count]
        [Season Club Totals: total records]
        """
        recordTotal = sum(len(sznClubs) for sznClubs in self.clubs.values())
        return (
            f"[{self.name} | Total Seasons: {len(self)}] \n"
            f"[Total Seasons (All Clubs): {recordTotal}]"
        )


if __name__ == "__main__":
    # test to verify the league class works
    premierLeague = League("Premier League")
    laLiga = League("LaLiga")
    bundesliga = League("Bundesliga")
    serieA = League("Serie A")
    ligue1 = League("Ligue 1")

    deportivo = Club("Deportivo A Coruna", "1999-2000", 1, 69, 22)
    laLiga.addClub(deportivo)

    print(laLiga)
    print(f"Seasons in LaLiga: {len(laLiga)}")

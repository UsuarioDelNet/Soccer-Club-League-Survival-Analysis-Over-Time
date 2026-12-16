"""
nameNormalization.py
Author: Daniel Liss
CPE/EE 551 Final Project

A few clubs in the code were duplicated (spelling errors, misnaming)
This code normalizes them so they all point to the same club when gathering data
(separate from clubMapping.py because this gets rid of duplicates before mapping to the official name)
(and also because clubMapping.py is so long loool)
"""

CLUBDUPES = {
    # Bundesliga
    "Dusseldorf": "Fortuna Dusseldorf",
    "M'Gladbach": "M'gladbach",
    # Leipzig is repeated in the data (RB Leipzig), but RB Leipzig and VfL Leipzig are distinct clubs
    # LaLiga
    "Villareal": "Villarreal",
}


def normalizeName(name):
    """
    Gets rid of whitespace and merges duplicate clubs in the CSV into a single consistent name
    """
    clubRaw = str(name).strip()
    return CLUBDUPES.get(clubRaw, clubRaw)

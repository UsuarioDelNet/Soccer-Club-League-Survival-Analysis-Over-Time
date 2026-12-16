"""
test_club.py
Author: Daniel Liss
CPE/EE 551 Final Project

PyTest 1, testing for the Club class + its underscore methods
"""

import pytest
from modules.club import Club


def test_clubCreation():
    """creates a club, and checks ppg() and __str__()."""
    deportivo = Club(
        name="La Coruna",
        season="1999-2000",
        position=1,
        pts=69,
        gd=22,
    )
    assert deportivo.name == "Deportivo La Coruña"
    assert deportivo.ppg() == 1.82
    assert deportivo.survived() is True
    assert "Deportivo La Coruña (1999-2000)" in str(deportivo)


def test_clubEq():
    """ 
    tests __eq__() (which compares clubs by name and season) to make sure it functions properly and can discern distinct seasons
    """
    c1 = Club("Arsenal", "2003-2004", 1, 90, 47)
    c2 = Club("Arsenal", "2003-2004", 1, 90, 47)
    c3 = Club("Arsenal", "2004-2005", 2, 83, 51)

    assert c1 == c2
    assert c1 != c3


def test_clubNull():
    """
    tests invalid inputs (the Value/ZeroDivision Errors I had put in the code)
    """
    with pytest.raises(ValueError):
        Club(name="", season="2020-2021", position=1, pts=80, gd=40)

    with pytest.raises(ValueError):
        Club(name="Chelsea", season="2020-2021", position=0, pts=-5, gd=10)

    valErClub = Club("I Dont Exist", "2020-2021", 10, 0, 0, played=0)
    with pytest.raises(ZeroDivisionError):
        valErClub.ppg()

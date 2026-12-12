"""
Module: test_club.py
Authors: Daniel Liss, Sergio Espinal
Course: AAI/CPE/EE 551 - Python Programming
Description: Unit tests for the Club class methods, dunder methods,
             and input validation exceptions.
"""

import pytest
from modules.club import Club


def test_club_creation_and_methods() -> None:
    """Validates Club initialization, points_per_game(), and __str__()."""
    deportivo = Club(
        name="Deportivo La Coruña",
        season="2000-2001",
        position=2,
        points=73,
        goal_difference=23,
        matches_played=38,
    )
    assert deportivo.name == "Deportivo La Coruña"
    assert deportivo.points_per_game() == 1.92
    assert deportivo.did_survive() is True
    assert "Deportivo La Coruña (2000-2001)" in str(deportivo)


def test_club_equality() -> None:
    """Validates __eq__() compares clubs by name and season."""
    c1 = Club("Arsenal", "2003-2004", 1, 90, 47)
    c2 = Club("Arsenal", "2003-2004", 1, 90, 47)
    c3 = Club("Arsenal", "2004-2005", 2, 83, 51)

    assert c1 == c2
    assert c1 != c3


def test_club_invalid_inputs() -> None:
    """Ensures ValueError and ZeroDivisionError are raised on bad inputs."""
    with pytest.raises(ValueError):
        Club(name="", season="2020-2021", position=1, points=80, goal_difference=40)

    with pytest.raises(ValueError):
        Club(name="Chelsea", season="2020-2021", position=0, points=-5, goal_difference=10)

    zero_matches_club = Club("Test FC", "2020-2021", 10, 0, 0, matches_played=0)
    with pytest.raises(ZeroDivisionError):
        zero_matches_club.points_per_game()

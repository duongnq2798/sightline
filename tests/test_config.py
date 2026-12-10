from sightline.config import DEFAULT_HOME_TEAMS, parse_home_teams


def test_home_teams_default_to_cloud9():
    assert parse_home_teams(None) == DEFAULT_HOME_TEAMS
    assert parse_home_teams("  ") == DEFAULT_HOME_TEAMS


def test_home_teams_from_the_environment_format():
    assert parse_home_teams("111=Team A, 222=Team A Academy") == {"111": "Team A", "222": "Team A Academy"}
    assert parse_home_teams("333") == {"333": "333"}
    assert parse_home_teams(",,=nameless") == DEFAULT_HOME_TEAMS

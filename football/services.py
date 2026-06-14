from django.utils.dateparse import parse_datetime

from football.models import Competition, Match, Team


def import_competition(data: dict) -> Competition:
    comp = data["competition"]
    season = data["season"]

    fields = {
        "name": comp["name"],
        "code": comp.get("code"),
        "emblem": comp.get("emblem"),
        "start_date": season["startDate"],
        "end_date": season["endDate"],
        "current_matchday": season.get("currentMatchday", 1),
    }

    defaults = {k: v for k, v in fields.items() if v is not None}

    competition, _ = Competition.objects.update_or_create(
        fd_season_id=season["id"],
        fd_competition_id=comp["id"],
        defaults=defaults,
    )
    return competition


def save_teams(data: dict, competition: Competition) -> tuple[list[Team], int, int]:
    teams = []
    created_count = 0
    updated_count = 0
    for team_data in data["teams"]:
        team, created = Team.objects.update_or_create(
            fd_id=team_data["id"],
            defaults={
                "name": team_data["name"],
                "short_name": team_data["shortName"],
                "tla": team_data["tla"],
                "crest": team_data.get("crest"),
            },
        )
        team.seasons.add(competition)
        teams.append(team)
        if created:
            created_count += 1
        else:
            updated_count += 1

    return teams, created_count, updated_count


def save_matches(data: dict, competition: Competition) -> tuple[list[Match], int, int]:
    matches = []
    created_count = 0
    updated_count = 0
    for match_data in data["matches"]:
        score = match_data["score"]
        full_time = score.get("fullTime", {})

        home_team = Team.objects.filter(fd_id=match_data["homeTeam"]["id"]).first()
        away_team = Team.objects.filter(fd_id=match_data["awayTeam"]["id"]).first()

        fields = {
            "competition": competition,
            "start_dt": (
                parse_datetime(match_data["utcDate"])
                if match_data.get("utcDate")
                else None
            ),
            "matchday": match_data.get("matchday"),
            "status": match_data.get("status"),
            "stage": match_data.get("stage"),
            "group": match_data.get("group"),
            "home_team": home_team,
            "away_team": away_team,
            "winner": score.get("winner"),
            "home_score": full_time.get("home"),
            "away_score": full_time.get("away"),
            "duration": score.get("duration"),
            "last_updated": (
                parse_datetime(match_data["lastUpdated"])
                if match_data.get("lastUpdated")
                else None
            ),
        }

        defaults = {k: v for k, v in fields.items() if v is not None}

        match, created = Match.objects.update_or_create(
            fd_id=match_data["id"],
            defaults=defaults,
        )
        matches.append(match)
        if created:
            created_count += 1
        else:
            updated_count += 1

    return matches, created_count, updated_count

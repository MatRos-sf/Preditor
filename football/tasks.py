import json
from datetime import datetime, time

from celery import shared_task
from django.conf import settings
from django.db import transaction
from django.db.models import F
from django.utils import timezone
from django_celery_beat.models import CrontabSchedule, PeriodicTask

from football.models import Match, StatusMatch
from football.services import import_competition, save_matches, save_teams
from tools.client import FootballDataClient


# # atom ?
def finish_predictions(match) -> None:
    """
    Points per match:
      - correct winner / draw: +1
      - exact score (implies correct winner): +1 + 3 = 4 total
    """
    for prediction in match.predictions.select_related("player"):
        player = prediction.player

        if prediction.chose_winner == match.winner:
            points = 1
            player.correct_winners = F("correct_winners") + 1

            if (
                prediction.predicted_home == match.home_score
                and prediction.predicted_away == match.away_score
            ):
                points += 3
                player.exact_scores = F("exact_scores") + 1

            player.total_points = F("total_points") + points
            player.save()
            prediction.point_awarded = points
            prediction.save(update_fields=["point_awarded"])


@shared_task
def check_predictions() -> str:
    matches = Match.objects.filter(status=StatusMatch.FINISHED, is_confirmed=False)
    confirmed = 0
    for match in matches:
        with transaction.atomic():
            finish_predictions(match)
            match.is_confirmed = True
            match.save(update_fields=["is_confirmed"])
        confirmed += 1
    return f"{confirmed} matches confirmed"


@shared_task
def sync_matches(competition_id: int = 2000) -> str:
    client = FootballDataClient(api_key=settings.FD_API_KEY)

    teams_data = client.get_teams(competition_id)
    if not teams_data:
        return f"Failed to fetch teams for competition {competition_id}"

    competition = import_competition(teams_data)
    save_teams(teams_data, competition)

    matches_data = client.get_matches(competition_id)
    if not matches_data:
        return f"Failed to fetch matches for competition {competition_id}"

    _, created, updated = save_matches(matches_data, competition)
    check_predictions.delay()

    return f"Matches synced: {created} created, {updated} updated"


def schedule_match_sync(competition_id: int, start_date, end_date) -> PeriodicTask:
    schedule, _ = CrontabSchedule.objects.get_or_create(
        hour=23,
        minute=51,
        day_of_week="*",
        day_of_month="*",
        month_of_year="*",
        timezone="Europe/Warsaw",
    )

    start_dt = timezone.make_aware(datetime.combine(start_date, time.min))
    end_dt = timezone.make_aware(datetime.combine(end_date, time.max))

    task, _ = PeriodicTask.objects.update_or_create(
        name=f"sync-matches-{competition_id}",
        defaults={
            "crontab": schedule,
            "task": "football.tasks.sync_matches",
            "kwargs": json.dumps({"competition_id": competition_id}),
            "start_time": start_dt,
            "expires": end_dt,
            "enabled": True,
        },
    )
    return task

from django.db import models


class CompetitionType(models.TextChoices):
    LEAGUE = "LEAGUE"
    CUP = "CUP"


class Competition(models.Model):
    fd_competition_id = models.IntegerField(help_text="ID from football-data.org")
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=10, blank=True, null=True)
    competition_type = models.CharField(
        choices=CompetitionType.choices, default=CompetitionType.LEAGUE, max_length=10
    )
    emblem = models.URLField(blank=True, null=True)

    fd_season_id = models.IntegerField(help_text="ID season from football-data.org")
    start_date = models.DateField()
    end_date = models.DateField()
    current_matchday = models.IntegerField(default=1)
    winner = models.ForeignKey("Team", on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        unique_together = ("fd_competition_id", "fd_season_id")


class Team(models.Model):
    fd_id = models.IntegerField(unique=True, help_text="ID team from football-data.org")
    name = models.CharField(max_length=200)
    short_name = models.CharField(max_length=100)
    crest = models.URLField(blank=True, null=True)
    tla = models.CharField(max_length=3)

    seasons = models.ManyToManyField(Competition)


class StatusMatch(models.TextChoices):
    SCHEDULED = "SCHEDULED", "Scheduled"
    TIMED = "TIMED", "Timed"
    LIVE = "LIVE", "Live"
    IN_PLAY = "IN_PLAY", "In Play"
    PAUSED = "PAUSED", "Paused"
    FINISHED = "FINISHED", "Finished"
    POSTPONED = "POSTPONED", "Postponed"
    SUSPENDED = "SUSPENDED", "Suspended"
    CANCELLED = "CANCELLED", "Cancelled"


class MatchStage(models.TextChoices):
    FINAL = "FINAL", "Final"
    THIRD_PLACE = "THIRD_PLACE", "Third Place"
    SEMI_FINALS = "SEMI_FINALS", "Semi Finals"
    QUARTER_FINALS = "QUARTER_FINALS", "Quarter Finals"
    LAST_16 = "LAST_16", "Last 16"
    LAST_32 = "LAST_32", "Last 32"
    LAST_64 = "LAST_64", "Last 64"
    ROUND_4 = "ROUND_4", "Round 4"
    ROUND_3 = "ROUND_3", "Round 3"
    ROUND_2 = "ROUND_2", "Round 2"
    ROUND_1 = "ROUND_1", "Round 1"
    GROUP_STAGE = "GROUP_STAGE", "Group Stage"
    PRELIMINARY_ROUND = "PRELIMINARY_ROUND", "Preliminary Round"
    QUALIFICATION = "QUALIFICATION", "Qualification"
    QUALIFICATION_ROUND_1 = "QUALIFICATION_ROUND_1", "Qualification Round 1"
    QUALIFICATION_ROUND_2 = "QUALIFICATION_ROUND_2", "Qualification Round 2"
    QUALIFICATION_ROUND_3 = "QUALIFICATION_ROUND_3", "Qualification Round 3"
    PLAYOFF_ROUND_1 = "PLAYOFF_ROUND_1", "Playoff Round 1"
    PLAYOFF_ROUND_2 = "PLAYOFF_ROUND_2", "Playoff Round 2"
    PLAYOFFS = "PLAYOFFS", "Playoffs"
    REGULAR_SEASON = "REGULAR_SEASON", "Regular Season"
    CLAUSURA = "CLAUSURA", "Clausura"
    APERTURA = "APERTURA", "Apertura"
    CHAMPIONSHIP = "CHAMPIONSHIP", "Championship"
    RELEGATION = "RELEGATION", "Relegation"
    RELEGATION_ROUND = "RELEGATION_ROUND", "Relegation Round"


class WinnerMatch(models.TextChoices):
    HOME_TEAM = "HOME_TEAM", "Home Team"
    AWAY_TEAM = "AWAY_TEAM", "Away Team"
    DRAW = "DRAW", "Draw"


class DurationMatch(models.TextChoices):
    REGULAR = "REGULAR", "Regular"
    # TODO: find more


class Match(models.Model):
    fd_id = models.IntegerField(unique=True)
    competition = models.ForeignKey(
        Competition, on_delete=models.CASCADE, related_name="matches"
    )
    matchday = models.IntegerField(blank=True, null=True)
    start_dt = models.DateTimeField(blank=True, null=True)
    status = models.CharField(choices=StatusMatch.choices, max_length=20)
    stage = models.CharField(choices=MatchStage.choices, max_length=40)
    group = models.CharField(blank=True, null=True, max_length=100)
    home_team = models.ForeignKey(
        Team,
        on_delete=models.CASCADE,
        related_name="home_matches",
        null=True,
        blank=True,
    )
    away_team = models.ForeignKey(
        Team,
        on_delete=models.CASCADE,
        related_name="away_matches",
        null=True,
        blank=True,
    )
    winner = models.CharField(
        choices=WinnerMatch.choices, max_length=20, blank=True, null=True
    )
    home_score = models.IntegerField(blank=True, null=True)
    away_score = models.IntegerField(blank=True, null=True)
    duration = models.CharField(
        max_length=20, choices=DurationMatch.choices, blank=True, null=True
    )

    last_updated = models.DateTimeField(blank=True, null=True)
    is_confirmed = models.BooleanField(default=False)

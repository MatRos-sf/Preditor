from django.contrib.auth.models import User
from django.db import models

from football.models import Competition, Match, Team, WinnerMatch


class WorkTeam(models.TextChoices):
    RND_A = "RND_A", "R&D A"
    RND_B = "RND_B", "R&D B"
    RND_C = "RND_C", "R&D C"
    RND_D = "RND_D", "R&D D"
    REST_OF_THE_WORLD = "REST_OF_THE_WORLD", "Rest of the World"


class Player(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    total_points = models.IntegerField(default=0)
    exact_scores = models.IntegerField(default=0)
    correct_winners = models.IntegerField(default=0)
    team = models.CharField(
        choices=WorkTeam.choices, max_length=20, blank=True, null=True
    )


class PredictionMatch(models.Model):
    player = models.ForeignKey(
        Player, on_delete=models.CASCADE, related_name="match_predictions"
    )
    match = models.ForeignKey(
        Match, on_delete=models.CASCADE, related_name="predictions"
    )
    chose_winner = models.CharField(
        choices=WinnerMatch.choices, max_length=20, blank=True, null=True
    )
    predicted_home = models.IntegerField(default=0)
    predicted_away = models.IntegerField(default=0)
    point_awarded = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("player", "match")


class PredictionCompetition(models.Model):
    player = models.ForeignKey(Player, on_delete=models.CASCADE)
    competition = models.ForeignKey(Competition, on_delete=models.CASCADE)
    teams = models.ManyToManyField(Team)

    class Meta:
        unique_together = ("player", "competition")

from datetime import timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from football.models import Match, StatusMatch
from prediction.forms import RegisterForm
from prediction.models import Player, PredictionMatch


@login_required
def match_list(request):
    now = timezone.now()
    matches = (
        Match.objects.filter(status__in=[StatusMatch.SCHEDULED, StatusMatch.TIMED])
        .exclude(home_team__isnull=True, away_team__isnull=True)
        .select_related("home_team", "away_team", "competition")
        .order_by("start_dt")
    )

    player, _ = Player.objects.get_or_create(user=request.user)

    predictions = {
        p.match_id: p
        for p in PredictionMatch.objects.filter(player=player, match__in=matches)
    }

    cutoff = now + timedelta(minutes=15)
    match_data = [
        {
            "match": match,
            "prediction": predictions.get(match.id),
            "is_open": match.start_dt is not None and match.start_dt > cutoff,
        }
        for match in matches
    ]

    return render(request, "prediction/match_list.html", {"match_data": match_data})


@login_required
@require_POST
def submit_prediction(request, match_id):
    match = get_object_or_404(Match, id=match_id)

    cutoff = timezone.now() + timedelta(minutes=15)
    is_open = match.start_dt is not None and match.start_dt > cutoff

    if not is_open:
        return render(
            request,
            "prediction/partials/prediction_form.html",
            {"match": match, "prediction": None, "is_open": False},
        )

    player, _ = Player.objects.get_or_create(user=request.user)

    predicted_home = max(0, int(request.POST.get("predicted_home", 0)))
    predicted_away = max(0, int(request.POST.get("predicted_away", 0)))

    if predicted_home > predicted_away:
        chose_winner = "HOME_TEAM"
    elif predicted_away > predicted_home:
        chose_winner = "AWAY_TEAM"
    else:
        chose_winner = "DRAW"

    prediction, _ = PredictionMatch.objects.update_or_create(
        player=player,
        match=match,
        defaults={
            "predicted_home": predicted_home,
            "predicted_away": predicted_away,
            "chose_winner": chose_winner,
        },
    )

    return render(
        request,
        "prediction/partials/prediction_form.html",
        {"match": match, "prediction": prediction, "is_open": True, "just_saved": True},
    )


@login_required
def leaderboard(request):
    players = (
        Player.objects.select_related("user")
        .order_by("-total_points", "-exact_scores")
        .exclude(user__username="root")
        .annotate(
            sum_wait_predict=Count("match_predictions"),
            pending_predictions=Count(
                "match_predictions",
                filter=~Q(match_predictions__match__status=StatusMatch.FINISHED),
            ),
        )
    )
    return render(request, "prediction/leaderboard.html", {"players": players})


@login_required
def my_predictions(request):
    player, _ = Player.objects.get_or_create(user=request.user)

    predictions = (
        PredictionMatch.objects.filter(player=player)
        .select_related("match", "match__home_team", "match__away_team")
        .order_by("-match__start_dt")
    )

    return render(
        request, "prediction/my_predictions.html", {"predictions": predictions}
    )


def register(request):
    if request.user.is_authenticated:
        return redirect("prediction:match_list")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            # signal already created the Player — just update the team
            user.player.team = form.cleaned_data["team"]
            user.player.save(update_fields=["team"])
            messages.success(
                request,
                "Your account has been created. An administrator will activate it soon.",
            )
            return redirect("login")
    else:
        form = RegisterForm()

    return render(request, "registration/register.html", {"form": form})

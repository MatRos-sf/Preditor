from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User

from prediction.models import Player, PredictionCompetition, PredictionMatch


@admin.register(Player)
class PlayerAdmin(admin.ModelAdmin):
    list_display = ("user", "team", "total_points", "exact_scores", "correct_winners")
    ordering = ("-total_points", "-exact_scores")
    readonly_fields = ("total_points", "exact_scores", "correct_winners")


@admin.register(PredictionMatch)
class PredictionMatchAdmin(admin.ModelAdmin):
    list_display = (
        "player",
        "match",
        "predicted_home",
        "predicted_away",
        "chose_winner",
        "point_awarded",
    )


@admin.register(PredictionCompetition)
class PredictionCompetitionAdmin(admin.ModelAdmin):
    list_display = ("player", "competition")


class CustomUserAdmin(UserAdmin):
    list_display = ("username", "email", "is_active", "is_staff")
    list_editable = ("is_active",)


admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)

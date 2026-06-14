from django.urls import path

from prediction import views

app_name = "prediction"

urlpatterns = [
    path("", views.match_list, name="match_list"),
    path("leaderboard/", views.leaderboard, name="leaderboard"),
    path("my/", views.my_predictions, name="my_predictions"),
    path("<int:match_id>/", views.submit_prediction, name="submit"),
    path("register/", views.register, name="register"),
]

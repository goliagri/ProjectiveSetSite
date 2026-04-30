from django.urls import path
from . import views

app_name = "game_board"
urlpatterns = [
    path("create_game/", views.create_game, name="create_game"),
    path("", views.render_board, name="board"),
    path("<int:card_id>/select/", views.card_selected, name="card_selected"),
    path("claim_set/", views.claim_set, name="claim_set"),
]

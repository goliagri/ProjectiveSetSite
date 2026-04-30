from django.db import models


class Game(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    num_points_on_cards = models.PositiveSmallIntegerField(default=6)
    num_cards_in_play = models.PositiveSmallIntegerField(default=7)
    score = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)


class Card(models.Model):
    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name="cards")
    points = models.CharField(max_length=30)  # binary encoding of points present on card in reading order
    loc = models.CharField(max_length=30)  # currently meaningful vals are 'deck' 'play' 'discard'
    selected = models.BooleanField(default=False)  # is the card currently selected by the player


class PlayPosition(models.Model):
    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name="play_positions")
    card = models.ForeignKey(Card, null=True, on_delete=models.SET_NULL)  # Which card is currently at this position
    pos_id = models.IntegerField()  # Where is this position in the ordering

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["game", "pos_id"], name="unique_position_per_game"),
        ]

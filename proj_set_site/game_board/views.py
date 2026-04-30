from django.contrib import messages
from django.db import transaction
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from .models import Card, Game, PlayPosition

import random


def _build_point_string(value, width):
    return format(value, f"0{width}b")


def _current_game_id(request):
    return request.session.get("active_game_id")


def _current_game(request):
    game_id = _current_game_id(request)
    if not game_id:
        return None
    return Game.objects.filter(id=game_id, is_active=True).first()


def create_game(request):
    num_points_on_cards, num_cards_in_play = 6, 7

    with transaction.atomic():
        Game.objects.filter(id=_current_game_id(request)).update(is_active=False)
        game = Game.objects.create(
            num_points_on_cards=num_points_on_cards,
            num_cards_in_play=num_cards_in_play,
            score=0,
            is_active=True,
        )

        # create deck of cards
        for i in range(1, 2 ** num_points_on_cards):
            Card.objects.create(
                game=game,
                points=_build_point_string(i, num_points_on_cards),
                loc='deck',
                selected=False,
            )

        # create empty play positions
        for i in range(num_cards_in_play):
            PlayPosition.objects.create(game=game, pos_id=i)

        _fill_empty_pos(game)

    request.session["active_game_id"] = game.id
    return HttpResponseRedirect(reverse("game_board:board"))


def render_board(request):
    game = _current_game(request)
    if game is None:
        messages.info(request, "Start a game to view the board.")
        return redirect("menu:main_menu")

    play_positions = game.play_positions.select_related("card").order_by("pos_id")
    deck_size = game.cards.filter(loc='deck').count()
    selected_count = game.cards.filter(loc='play', selected=True).count()

    context = {
        'game': game,
        'play_positions': play_positions,
        'deck_size': deck_size,
        'selected_count': selected_count,
    }
    return render(request, 'game_board/board.html', context)


def _fill_empty_pos(game):
    empty_positions = list(game.play_positions.filter(card__isnull=True).order_by("pos_id"))
    if not empty_positions:
        return

    cards_in_deck = list(game.cards.filter(loc='deck'))
    if not cards_in_deck:
        return

    num_to_draw = min(len(empty_positions), len(cards_in_deck))
    cards_on_top = random.sample(cards_in_deck, k=num_to_draw)

    for pos, card_on_top in zip(empty_positions, cards_on_top):
        pos.card = card_on_top
        card_on_top.loc = 'play'
        pos.save(update_fields=["card"])
        card_on_top.save(update_fields=["loc"])


@require_POST
def card_selected(request, card_id):
    game = _current_game(request)
    if game is None:
        messages.error(request, "No active game found.")
        return HttpResponseRedirect(reverse("menu:main_menu"))

    card = get_object_or_404(Card, id=card_id, game=game, loc='play')
    card.selected = not card.selected
    card.save(update_fields=["selected"])
    return HttpResponseRedirect(reverse("game_board:board"))


@require_POST
def claim_set(request):
    game = _current_game(request)
    if game is None:
        messages.error(request, "No active game found.")
        return HttpResponseRedirect(reverse("menu:main_menu"))

    selected_cards = list(game.cards.filter(loc='play', selected=True))
    if len(selected_cards) != 3:
        messages.error(request, "Select exactly 3 cards to claim a set.")
        return HttpResponseRedirect(reverse("game_board:board"))

    if _is_valid_set(selected_cards, game.num_points_on_cards):
        selected_ids = [card.id for card in selected_cards]
        game.cards.filter(id__in=selected_ids).update(loc='discard', selected=False)
        game.score += 1
        game.save(update_fields=["score"])

        game.play_positions.filter(card_id__in=selected_ids).update(card=None)
        _fill_empty_pos(game)
        messages.success(request, "Valid set claimed.")
    else:
        game.cards.filter(id__in=[card.id for card in selected_cards]).update(selected=False)
        messages.error(request, "Those cards do not form a set.")

    return HttpResponseRedirect(reverse("game_board:board"))


def _is_valid_set(cards, width):
    if len(cards) != 3:
        return False

    xor_total = 0
    for card in cards:
        xor_total ^= int(card.points[:width], 2)
    return xor_total == 0

from django.shortcuts import render
from django.http import HttpResponseRedirect
from django.urls import reverse


def main_menu(request):
    return render(request, "menu/main_menu.html")


def start_game(request):
    return HttpResponseRedirect(reverse("game_board:create_game", args=()))


def open_settings(request):
    return HttpResponseRedirect(reverse("settings:home", args=()))

import json
import random

import pygame

from deck import get_rank, get_suit
from utils import card_costs, compare, getCardFront, getHalfCardFront, user_data_path


class PlayScreen:
    def __init__(self, width, height):
        self.higher_button = pygame.Rect(width / 2 - 80, height / 2 + 50, 50, 50)
        self.lower_button = pygame.Rect(width / 2 - 25, height / 2 + 50, 50, 50)
        self.same_button = pygame.Rect(width / 2 + 30, height / 2 + 50, 50, 50)
        self.next_button = pygame.Rect(width / 2 - 25, height / 2 - 25, 50, 50)
        self.view_deck_button = pygame.Rect(width / 2 - 40, height / 2 + 105, 80, 30)

    def draw(self, game):
        game.display.blit(game.background, (0, 0))

        # Display rules
        game.display.blit(
            game.small_font.render('Choose wether the next card is higher, lower or same in rank.',
            True, (1, 1, 1)), (game.width / 4 + 50, game.height - 55))
        game.display.blit(
            game.small_font.render('Ace is the lowest card, King the highest.',
            True, (1, 1, 1)), (game.width / 4 + 50, game.height - 45))
        game.display.blit(
            game.small_font.render('Streak of 2 = 2 Score, streak 5 = 3, streak 10 = 5.',
            True, (1, 1, 1)), (game.width / 4 + 50, game.height - 35))
        game.display.blit(
            game.small_font.render('Correct "same" bet gives 10 Score times streak multiplier.',
            True, (1, 1, 1)), (game.width / 4 + 50, game.height - 25))
        game.display.blit(
            game.small_font.render('You can spend Score in the shop for upgrades.',
            True, (1, 1, 1)), (game.width / 4 + 50, game.height - 15))

        # Old card underneath the new card
        if game.old_card is not False:
            game.display.blit(
                game.card_front,
                dest=(game.width / 2 - 20, game.height / 4),
                area=getHalfCardFront(get_suit(game.old_card), get_rank(game.old_card)))
        # New card second, so it is on top of the old card
        game.display.blit(
            game.card_front,
            dest=(game.width / 2 - 20, game.height / 4 + 15),
            area=getCardFront(get_suit(game.new_card), get_rank(game.new_card)))

        # Higher button
        pygame.draw.rect(game.display, (100, 255, 100), self.higher_button)
        game.display.blit(game.font.render('Higher', True, (1, 1, 1)), (game.width / 2 - 77, game.height / 2 + 65))

        # Lower button
        pygame.draw.rect(game.display, (255, 100, 100), self.lower_button)
        game.display.blit(game.font.render('Lower', True, (1, 1, 1)), (game.width / 2 - 20, game.height / 2 + 65))

        # Same button
        pygame.draw.rect(game.display, (128, 50, 128), self.same_button)
        game.display.blit(game.font.render('Same', True, (1, 1, 1)), (game.width / 2 + 35, game.height / 2 + 65))

        # Highscore display
        game.display.blit(
            game.font.render(f'Highscore: {"69 nice" if game.highscore == 69 else game.highscore}',
                             True, (1, 1, 1)), (game.width / 2 - 63, 20))

        # Cards left display
        game.display.blit(
            game.font.render(f'Cards left: {len(game.deck.cards) - len(game.deck.played_cards)}',
                             True, (1, 1, 1)), (game.width / 2 - 59, 40))

        # Score display
        game.display.blit(
            game.font.render(f'Score: {"69 nice" if game.score == 69 else game.score}',
                             True, (1, 1, 1)), (game.width / 2 - 35, 60))

        # Streak display
        game.display.blit(game.font.render(f'Streak: {game.streak}', True, (1, 1, 1)),
                          (game.width / 2 - 38, 80))

        # Played cards displayed from top left to bottom left
        if game.deck.played_cards:
            sorted_played_cards = sorted(game.deck.played_cards)
            for i, value in enumerate(sorted_played_cards[:-1]):
                if i < 32:
                    game.display.blit(
                        game.card_front,
                        dest=(0, i * 15),
                        area=getHalfCardFront(get_suit(value), get_rank(value)))
                else:
                    game.display.blit(
                        game.card_front,
                        dest=(40, (i * 15) - 32 * 15),
                        area=getHalfCardFront(get_suit(value), get_rank(value)))
            if len(game.deck.played_cards) > 32:
                game.display.blit(
                    game.card_front,
                    dest=(40, len(game.deck.played_cards) * 15 - 32 * 15 - 15),
                    area=getCardFront(get_suit(sorted_played_cards[-1]), get_rank(sorted_played_cards[-1])))
            else:
                game.display.blit(
                    game.card_front,
                    dest=(0, len(game.deck.played_cards) * 15 - 15),
                    area=getCardFront(get_suit(sorted_played_cards[-1]), get_rank(sorted_played_cards[-1])))

        # Next button
        if len(game.deck.cards) - len(game.deck.played_cards) == 0:
            pygame.draw.rect(game.display, (100, 100, 255), self.next_button)
            game.display.blit(game.font.render('Next', True, (1, 1, 1)),
                              (game.width / 2 - 17, game.height / 2 - 10))

        # View Deck button
        pygame.draw.rect(game.display, (255, 255, 100), self.view_deck_button)
        game.display.blit(game.font.render('View Deck', True, (1, 1, 1)),
                          (game.width / 2 - 35, game.height / 2 + 110))

    def handle_click(self, game, mouse_pos: list):
        mouse_x = mouse_pos[0] * game.width / game.screen_width
        mouse_y = mouse_pos[1] * game.height / game.screen_height

        # Next button must be checked first so the out-of-cards state is handled.
        if len(game.deck.cards) - len(game.deck.played_cards) == 0: #noqa
            if self.next_button and self.next_button.collidepoint(mouse_x, mouse_y):
                game.old_card = False
                game.streak = 0
                game.audio_shuffle.play()
                game.highscore = max(game.highscore, game.score)
                game.cards_to_remove = random.sample(game.deck.cards, 4)
                game.cards_to_add = random.sample(range(52), 4)
                game.times_cards_rerolled = 1
                game.times_upgrades_rerolled = 1
                with open(user_data_path("savegame.json"), "w", encoding="utf-8") as file:
                    json.dump({
                        "saved": True,
                        "score": game.score,
                        "deck": game.deck.cards,
                        "times added": card_costs["times added"],
                        "times removed": card_costs["times removed"],
                        "cards to remove": game.cards_to_remove,
                        "cards to add": game.cards_to_add
                    }, file)
                game.play_state = "shop"

        cards_left = len(game.deck.cards) - len(game.deck.played_cards)
        if self.higher_button.collidepoint(mouse_x, mouse_y) and cards_left > 0:
            game_bet_click(game, "higher")

        if self.lower_button.collidepoint(mouse_x, mouse_y) and cards_left > 0:
            game_bet_click(game, "lower")

        if self.same_button.collidepoint(mouse_x, mouse_y) and cards_left > 0:
            game_bet_click(game, "same")

        if self.view_deck_button.collidepoint(mouse_x, mouse_y):
            game.deck_background = game.display.copy()
            game.previous_state = game.play_state
            game.play_state = "deck"


def game_bet_click(game, bet: str):
    if game.new_card is not None:
        game.old_card = game.new_card
    game.new_card = game.deck.draw()
    game.audio_card_place.play()
    game.score, game.streak = compare(game, bet)
    if len(game.deck.cards) - len(game.deck.played_cards) == 0 and game.highscore < game.score:
        with open(user_data_path("highscore.json"), "w", encoding="utf-8") as file:
            file.write(json.dumps({"highscore": game.score}))

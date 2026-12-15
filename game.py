import pygame

from deck import get_rank, get_suit
from utils import getCardFront, getHalfCardFront


class PlayScreen:
    def __init__(self, width, height):
        center_x = width / 2
        center_y = height / 2
        self.higher_button = pygame.Rect(center_x - 80, center_y + 50, 50, 50)
        self.lower_button = pygame.Rect(center_x - 25, center_y + 50, 50, 50)
        self.same_button = pygame.Rect(center_x + 30, center_y + 50, 50, 50)
        self.next_button = pygame.Rect(center_x - 25, center_y - 25, 50, 50)
        self.view_deck_button = pygame.Rect(
            center_x - 40, center_y + 105, 80, 30,
        )

    def draw(self, context):
        session = context.session
        display = context.display
        display.blit(context.background, (0, 0))

        # Display rules.
        rules = (
            'Choose wether the next card is higher, lower or same in rank.',
            'Ace is the lowest card, King the highest.',
            'Streak of 2 = 2 Score, streak 5 = 3, streak 10 = 5.',
            'Correct "same" bet gives 10 Score times streak multiplier.',
            'You can spend Score in the shop for upgrades.',
        )
        for line, text in enumerate(rules):
            display.blit(
                context.small_font.render(text, True, (1, 1, 1)),
                (context.width / 4 + 50, context.height - 55 + line * 10),
            )

        # Draw the old card underneath the new card.
        if session.old_card is not False:
            display.blit(
                context.card_front,
                dest=(context.width / 2 - 20, context.height / 4),
                area=getHalfCardFront(
                    get_suit(session.old_card),
                    get_rank(session.old_card),
                ),
            )
        # Draw the new card on top of the old card.
        display.blit(
            context.card_front,
            dest=(context.width / 2 - 20, context.height / 4 + 15),
            area=getCardFront(
                get_suit(session.new_card),
                get_rank(session.new_card),
            ),
        )

        # Higher button.
        self._draw_button(
            context, self.higher_button, (100, 255, 100), "Higher",
            (context.width / 2 - 77, context.height / 2 + 65),
        )
        # Lower button.
        self._draw_button(
            context, self.lower_button, (255, 100, 100), "Lower",
            (context.width / 2 - 20, context.height / 2 + 65),
        )
        # Same button.
        self._draw_button(
            context, self.same_button, (128, 50, 128), "Same",
            (context.width / 2 + 35, context.height / 2 + 65),
        )

        # Highscore display.
        highscore_text = session.highscore
        if session.highscore == 69:
            highscore_text = "69 nice"
        display.blit(
            context.font.render(
                f'Highscore: {highscore_text}',
                True,
                (1, 1, 1),
            ),
            (context.width / 2 - 63, 20),
        )
        # Cards left display.
        display.blit(
            context.font.render(
                f'Cards left: {session.cards_left}',
                True,
                (1, 1, 1),
            ),
            (context.width / 2 - 59, 40),
        )
        # Score display.
        score_text = "69 nice" if session.score == 69 else session.score
        display.blit(
            context.font.render(f'Score: {score_text}', True, (1, 1, 1)),
            (context.width / 2 - 35, 60),
        )
        # Streak display.
        display.blit(
            context.font.render(
                f'Streak: {session.streak}',
                True,
                (1, 1, 1),
            ),
            (context.width / 2 - 38, 80),
        )

        # Display played cards from top left to bottom left.
        if session.deck.played_cards:
            self._draw_played_cards(context)

        # Show Next only after the deck is empty.
        if session.cards_left == 0:
            self._draw_button(
                context, self.next_button, (100, 100, 255), "Next",
                (context.width / 2 - 17, context.height / 2 - 10),
            )
        # View Deck button.
        self._draw_button(
            context, self.view_deck_button, (255, 255, 100), "View Deck",
            (context.width / 2 - 35, context.height / 2 + 110),
        )

    @staticmethod
    def _draw_button(context, rect, color, label, label_position):
        pygame.draw.rect(context.display, color, rect)
        context.display.blit(
            context.font.render(label, True, (1, 1, 1)),
            label_position,
        )

    @staticmethod
    def _draw_played_cards(context):
        cards = sorted(context.session.deck.played_cards)
        for index, card in enumerate(cards[:-1]):
            x = 0 if index < 32 else 40
            y = index * 15 if index < 32 else (index - 32) * 15
            context.display.blit(
                context.card_front,
                dest=(x, y),
                area=getHalfCardFront(
                    get_suit(card),
                    get_rank(card),
                ),
            )
        last_card = cards[-1]
        if len(cards) > 32:
            position = (40, len(cards) * 15 - 32 * 15 - 15)
        else:
            position = (0, len(cards) * 15 - 15)
        context.display.blit(
            context.card_front,
            dest=position,
            area=getCardFront(
                get_suit(last_card),
                get_rank(last_card),
            ),
        )

    def handle_event(self, event, context):
        if event.type != pygame.MOUSEBUTTONDOWN:
            return None

        session = context.session
        mouse_pos = context.game_position(event.pos)

        # Check Next first so the out-of-cards state is handled.
        if session.cards_left == 0: #noqa
            if self.next_button.collidepoint(mouse_pos):
                session.prepare_shop()
                context.audio_shuffle.play()
                return "shop"

        # Higher, lower, and same bets.
        if session.cards_left > 0:
            for button, bet in (
                (self.higher_button, "higher"),
                (self.lower_button, "lower"),
                (self.same_button, "same"),
            ):
                if button.collidepoint(mouse_pos):
                    session.place_bet(bet)
                    context.audio_card_place.play()
                    break

        # View Deck button.
        if self.view_deck_button.collidepoint(mouse_pos):
            return "deck"
        return None

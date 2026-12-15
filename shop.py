import pygame

from deck import get_rank, get_suit
from utils import getCardFront


class ShopScreen:
    def __init__(self, width, height):
        self.remove_card_rects = []
        self.add_card_rects = []
        self.remove_button = pygame.Rect(65, 100, 84, 30)
        self.add_button = pygame.Rect(65, 240, 84, 30)
        self.reroll_cards_button = pygame.Rect(80, 290, 50, 50)
        center_x = width / 2
        self.view_deck_button = pygame.Rect(
            center_x - 40, height - 120, 80, 30,
        )
        self.next_button = pygame.Rect(
            center_x - 25, height - 75, 50, 50,
        )

    def draw(self, context):
        session = context.session
        display = context.display
        display.blit(context.background, (0, 0))
        # Reset these each frame so the hitboxes don't accumulate.
        self.remove_card_rects = []
        self.add_card_rects = []

        # Score display.
        display.blit(
            context.font.render(f'Score: {session.score}', True, (1, 1, 1)),
            (context.width / 2 - 30, 20),
        )
        # Deck size display.
        display.blit(
            context.font.render(
                f'Deck size: {len(session.deck.cards)}',
                True,
                (1, 1, 1),
            ),
            (context.width / 2 - 57, 40),
        )

        # Cards to remove.
        display.blit(
            context.font.render(
                'Select a card to remove from the deck',
                True,
                (1, 1, 1),
            ),
            (5, 5),
        )
        for index, card in enumerate(session.cards_to_remove):
            rect = pygame.Rect(10 + 50 * index, 30, 40, 60)
            self.remove_card_rects.append(rect)
            self._draw_card(context, card, rect)
            if card in session.removed_cards:
                self._draw_overlay(display, rect)
            if index == session.selected_remove_card:
                pygame.draw.rect(
                    display, (255, 220, 40), rect.inflate(4, 4), 2,
                )

        # Remove card button.
        remove_cost = session.cost("remove")
        if remove_cost > session.score:
            remove_color = (100, 100, 100)
            display.blit(
                context.small_font.render('Not enough Score', True, (1, 1, 1)),
                (65, 130),
            )
        elif len(session.deck.cards) <= session.MIN_DECK_SIZE:
            remove_color = (100, 100, 100)
            display.blit(
                context.small_font.render(
                    'Deck cannot be smaller than 4 cards',
                    True,
                    (1, 1, 1),
                ),
                (25, 130),
            )
        else:
            remove_color = (255, 0, 0)
        pygame.draw.rect(display, remove_color, self.remove_button)
        display.blit(
            context.font.render(f'Remove: {remove_cost}', True, (1, 1, 1)),
            (67, 105),
        )

        # Cards to add.
        display.blit(
            context.font.render(
                'Select a card to add to the deck',
                True,
                (1, 1, 1),
            ),
            (5, 145),
        )
        for index, card in enumerate(session.cards_to_add):
            rect = pygame.Rect(10 + 50 * index, 170, 40, 60)
            self.add_card_rects.append(rect)
            self._draw_card(context, card, rect)
            if card in session.added_cards:
                self._draw_overlay(display, rect)
            if index == session.selected_add_card:
                pygame.draw.rect(
                    display, (255, 220, 40), rect.inflate(4, 4), 2,
                )

        # Add card button.
        add_cost = session.cost("add")
        if add_cost > session.score:
            add_color = (100, 100, 100)
            display.blit(
                context.small_font.render('Not enough Score', True, (1, 1, 1)),
                (65, 270),
            )
        elif len(session.deck.cards) >= session.MAX_DECK_SIZE:
            add_color = (100, 100, 100)
            display.blit(
                context.small_font.render(
                    'Deck cannot be larger than 64 cards',
                    True,
                    (1, 1, 1),
                ),
                (25, 270),
            )
        else:
            add_color = (0, 255, 0)
        pygame.draw.rect(display, add_color, self.add_button)
        display.blit(
            context.font.render(f'Add: {add_cost}', True, (1, 1, 1)),
            (82, 245),
        )

        # Reroll cards button.
        reroll_cost = (
            session.REROLL_COSTS["cards"] * session.times_cards_rerolled
        )
        reroll_color = (
            (100, 100, 100)
            if reroll_cost > session.score
            else (100, 100, 255)
        )
        pygame.draw.rect(display, reroll_color, self.reroll_cards_button)
        display.blit(
            context.font.render('Reroll:', True, (1, 1, 1)),
            (84, 294),
        )
        display.blit(
            context.font.render(f'{reroll_cost}', True, (1, 1, 1)),
            (94, 310),
        )

        # View Deck button.
        pygame.draw.rect(display, (255, 255, 100), self.view_deck_button)
        display.blit(
            context.font.render('View Deck', True, (1, 1, 1)),
            (context.width / 2 - 34, context.height - 115),
        )
        # Rules display.
        display.blit(
            context.small_font.render(
                'Your deck can never be smaller than 4 cards '
                'or larger than 64 cards.',
                True,
                (1, 1, 1),
            ),
            (context.width / 4 + 5, context.height - 90),
        )
        # Next button.
        pygame.draw.rect(display, (100, 100, 255), self.next_button)
        display.blit(
            context.font.render('Next', True, (1, 1, 1)),
            (context.width / 2 - 17, context.height - 60),
        )

    @staticmethod
    def _draw_card(context, card, rect):
        context.display.blit(
            context.card_front,
            dest=rect.topleft,
            area=getCardFront(get_suit(card), get_rank(card)),
        )

    @staticmethod
    def _draw_overlay(display, rect):
        overlay = pygame.Surface(rect.size, pygame.SRCALPHA)
        overlay.fill((128, 128, 128, 150))
        display.blit(overlay, rect.topleft)

    def handle_event(self, event, context):
        if event.type != pygame.MOUSEBUTTONDOWN:
            return None

        session = context.session
        mouse_pos = context.game_position(event.pos)

        # Select a card to add.
        for index, rect in enumerate(self.add_card_rects):
            if rect.collidepoint(mouse_pos):
                session.selected_add_card = index
                return None
        # Select a card to remove.
        for index, rect in enumerate(self.remove_card_rects):
            if rect.collidepoint(mouse_pos):
                session.selected_remove_card = index
                return None

        # Add selected card.
        if self.add_button.collidepoint(mouse_pos): #noqa
            if session.add_card(session.selected_add_card):
                context.audio_chip.play()

        # Remove selected card.
        if self.remove_button.collidepoint(mouse_pos): #noqa
            if session.remove_card(session.selected_remove_card):
                context.audio_chip.play()

        # Continue to the next round.
        if self.next_button.collidepoint(mouse_pos):
            session.begin_next_round()
            context.audio_shuffle.play()
            return "play"

        # View Deck button.
        if self.view_deck_button.collidepoint(mouse_pos):
            return "deck"

        # Reroll the shop's card options.
        if self.reroll_cards_button.collidepoint(mouse_pos): #noqa
            if session.reroll_cards():
                context.audio_shuffle.play()
        return None

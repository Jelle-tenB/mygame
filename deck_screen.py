import pygame

from deck import get_rank, get_suit
from utils import getCardFront, getHalfCardFront


class DeckScreen:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.background = None

    def capture_background(self, display):
        self.background = display.copy()

    def draw(self, context):
        if self.background is not None:
            context.display.blit(self.background, (0, 0))
        # Display the full deck from the top right downwards.
        context.display.blit(
            context.background,
            (self.width - 80, 0),
            area=(self.width - 80, 0, 80, self.height),
        )
        overlay = pygame.Surface(
            (self.width - 80, self.height),
            pygame.SRCALPHA,
        )
        overlay.fill((128, 128, 128, 150))
        context.display.blit(overlay, (0, 0))

        cards = sorted(context.session.deck.cards)
        # Draw all but the last card as half-cards.
        for index, card in enumerate(cards[:-1]):
            if index < 32:
                position = (self.width - 80, index * 15)
            else:
                position = (self.width - 40, (index - 32) * 15)
            context.display.blit(
                context.card_front,
                dest=position,
                area=getHalfCardFront(get_suit(card), get_rank(card)),
            )

        # Draw the last card face-up.
        if cards:
            if len(cards) > 32:
                position = (self.width - 40, len(cards) * 15 - 32 * 15 - 15)
            else:
                position = (self.width - 80, len(cards) * 15 - 15)
            context.display.blit(
                context.card_front,
                dest=position,
                area=getCardFront(get_suit(cards[-1]), get_rank(cards[-1])),
            )

    def handle_event(self, event, context):
        if event.type != pygame.MOUSEBUTTONDOWN:
            return None
        x, _ = context.game_position(event.pos)
        if x < self.width - 80:
            return "back"
        return None

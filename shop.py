import random

import pygame

from deck import get_rank, get_suit
from utils import card_costs, getCardFront, getCosts, reroll_costs


def drawShop(self):
    self.display.blit(self.background, (0, 0))

    #Needs to be reset each time, otherwise it will keep growing forever.
    self.remove_card_rects = []
    self.add_card_rects = []
    
    #Score display
    self.display.blit(self.font.render(f'Score: {self.score}', True, (1, 1, 1)), (self.width / 2 - 30, 20))
    
    #Deck size display
    self.display.blit(self.font.render(f'Deck size: {len(self.deck.cards)}', True, (1, 1, 1)), (self.width / 2 - 57, 40))

    #Cards to remove display
    for i, card in enumerate(self.cards_to_remove):
        card_rect = pygame.Rect(10 + 50 * i, 30, 40, 60)
        self.remove_card_rects.append(card_rect)
        if i == self.selected_remove_card:
            pygame.draw.rect(self.display, (255, 220, 40), card_rect.inflate(4, 4), 2)
        if card in self.removed_cards:
            self.display.blit(self.card_front, dest=card_rect.topleft, area=getCardFront(get_suit(card), get_rank(card)))
            overlay = pygame.Surface(card_rect.size, pygame.SRCALPHA)
            overlay.fill((128, 128, 128, 150))
            self.display.blit(overlay, card_rect.topleft)
        else:
            self.display.blit(self.card_front, dest=card_rect.topleft, area=getCardFront(get_suit(card), get_rank(card)))
    self.display.blit(self.font.render('Select a card to remove from the deck', True, (1, 1, 1)), (5, 5))
    
    #Remove card button
    self.remove_button = pygame.Rect(65, 100, 84, 30)
    if getCosts("remove") > self.score:
        pygame.draw.rect(self.display, (100, 100, 100), self.remove_button)
        self.display.blit(self.small_font.render('Not enough Score', True, (1, 1, 1)), (65, 130))
    elif len(self.deck.cards) <= 4:
        pygame.draw.rect(self.display, (100, 100, 100), self.remove_button)
        self.display.blit(self.small_font.render('Deck cannot be smaller than 4 cards', True, (1, 1, 1)), (25, 130))
    else:
        pygame.draw.rect(self.display, (255, 0, 0), self.remove_button)
    self.display.blit(self.font.render(f'Remove: {getCosts("remove")}', True, (1, 1, 1)), (67, 105))
    
    #Cards to add display
    for i, card in enumerate(self.cards_to_add):
        card_rect = pygame.Rect(10 + 50 * i, 170, 40, 60)
        self.add_card_rects.append(card_rect)
        if i == self.selected_add_card:
            pygame.draw.rect(self.display, (255, 220, 40), card_rect.inflate(4, 4), 2)
        if card in self.added_cards:
            self.display.blit(self.card_front, dest=card_rect.topleft, area=getCardFront(get_suit(card), get_rank(card)))
            overlay = pygame.Surface(card_rect.size, pygame.SRCALPHA)
            overlay.fill((128, 128, 128, 150))
            self.display.blit(overlay, card_rect.topleft)
        else:
            self.display.blit(self.card_front, dest=card_rect.topleft, area=getCardFront(get_suit(card), get_rank(card)))
    self.display.blit(self.font.render('Select a card to add to the deck', True, (1, 1, 1)), (5, 145))
    
    #Add card button
    self.add_button = pygame.Rect(65, 240, 84, 30)
    if getCosts("add") > self.score:
        pygame.draw.rect(self.display, (100, 100, 100), self.add_button)
        self.display.blit(self.small_font.render('Not enough Score', True, (1, 1, 1)), (65, 270))
    elif len(self.deck.cards) >= 64:
        pygame.draw.rect(self.display, (100, 100, 100), self.add_button)
        self.display.blit(self.small_font.render('Deck cannot be larger than 64 cards', True, (1, 1, 1)), (25, 270))
    else:
        pygame.draw.rect(self.display, (0, 255, 0), self.add_button)
    self.display.blit(self.font.render(f'Add: {getCosts("add")}', True, (1, 1, 1)), (82, 245))
    
    #Reroll Cards button
    self.reroll_cards_button = pygame.Rect(80, 290, 50, 50)
    if reroll_costs["cards"] * self.times_cards_rerolled > self.score:
        pygame.draw.rect(self.display, (100, 100, 100), self.reroll_cards_button)
    else:
        pygame.draw.rect(self.display, (100, 100, 255), self.reroll_cards_button)
    self.display.blit(self.font.render('Reroll:', True, (1, 1, 1)), (84, 294))
    self.display.blit(self.font.render(f'{reroll_costs["cards"] * self.times_cards_rerolled}', True, (1, 1, 1)), (94, 310))
    
    #View Deck button
    self.view_deck_button = pygame.Rect(self.width / 2 - 40, self.height - 120, 80, 30)
    pygame.draw.rect(self.display, (255, 255, 100), self.view_deck_button)
    self.display.blit(self.font.render('View Deck', True, (1, 1, 1)), (self.width / 2 - 34, self.height - 115))
    
    #Rules display
    self.display.blit(
        self.small_font.render('Your deck can never be smaller than 4 cards or larger than 64 cards.', True, (1,1,1)),
        (self.width / 4 + 5, self.height - 90))
    
    #Next button
    self.next_button = pygame.Rect(self.width / 2 - 25, self.height - 75, 50, 50)
    pygame.draw.rect(self.display, (100, 100, 255), self.next_button)
    self.display.blit(self.font.render('Next', True, (1, 1, 1)), (self.width / 2 - 17, self.height - 60))


def handleShopClick(self, mouse_pos: list):
    mouse_x = mouse_pos[0] * self.width / self.screen_width
    mouse_y = mouse_pos[1] * self.height / self.screen_height

    #Selecting card to add
    for index, card_rect in enumerate(self.add_card_rects):
        if card_rect.collidepoint(mouse_x, mouse_y):
            self.selected_add_card = index
            return
    
    #Selecting card to remove
    for index, card_rect in enumerate(self.remove_card_rects):
        if card_rect.collidepoint(mouse_x, mouse_y):
            self.selected_remove_card = index
            return
    
    #Add button
    if self.add_button.collidepoint(mouse_x, mouse_y): #noqa
        if (self.selected_add_card is not None and
        self.score >= getCosts("add") and
        len(self.deck.cards) <= 64):  # Ensure deck size doesn't exceed 64
            card_to_add = self.cards_to_add[self.selected_add_card]
            if card_to_add not in self.added_cards:
                self.added_cards.append(card_to_add)
                self.deck.cards.append(card_to_add)
                self.selected_add_card = None
                self.score -= getCosts("add")
                card_costs["times added"] += 1
                self.audio_chip.play()
    
    #Remove button
    if self.remove_button.collidepoint(mouse_x, mouse_y): #noqa
        if (self.selected_remove_card is not None and
        self.score >= getCosts("remove") and
        len(self.deck.cards) > 4):  # Ensure deck size doesn't go below 4
            card_to_remove = self.cards_to_remove[self.selected_remove_card]
            if card_to_remove in self.deck.cards and card_to_remove not in self.removed_cards:
                self.deck.cards.remove(card_to_remove)
                self.removed_cards.append(card_to_remove)
                self.selected_remove_card = None
                self.score -= getCosts("remove")
                card_costs["times removed"] += 1
                self.audio_chip.play()
    
    #Next button
    if self.next_button.collidepoint(mouse_x, mouse_y):
        #Clear variables for next round.
        self.deck.played_cards = []
        self.removed_cards = []
        self.added_cards = []
        self.selected_add_card = None
        self.selected_remove_card = None
        
        #Prepare the deck for the next round.
        self.deck.shuffle()
        self.new_card = self.deck.draw()
        self.play_state = "play"
        self.audio_shuffle.play()
    
    #View Deck button
    if self.view_deck_button.collidepoint(mouse_x, mouse_y):
        self.deck_background = self.display.copy()
        self.previous_state = self.play_state
        self.play_state = "deck"
    
    #Reroll Cards button
    if self.reroll_cards_button.collidepoint(mouse_x, mouse_y): # noqa
        if self.score >= reroll_costs["cards"] * self.times_cards_rerolled:
            self.cards_to_remove = random.sample(self.deck.cards, 4)
            self.cards_to_add = random.sample(range(52), 4)
            self.selected_add_card = None
            self.selected_remove_card = None
            self.removed_cards = []
            self.added_cards = []
            self.score -= reroll_costs["cards"] * self.times_cards_rerolled
            self.times_cards_rerolled += 1
            self.audio_shuffle.play()

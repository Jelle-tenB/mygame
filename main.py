import json
import sys

import pygame

from deck import get_rank, get_suit
from game import PlayScreen
from shop import drawShop, handleShopClick
from session import GameSession
from startmenu import drawStartMenu, handleStartMenuClick
from utils import (
    getCardFront,
    getHalfCardFront,
    load_data_path,
    loadImage,
    resource_path,
)

MUSIC_INTRO = resource_path("media/hypnotic_poison_full.ogg")
MUSIC_LOOP = resource_path("media/hypnotic_poison_loop.ogg")
MUSIC_LOOP_EVENT = pygame.USEREVENT + 1

#TODO before public release:
#TODO: Uncomment the playing of music.
#TODO: Check if the starting deck holds 52 cards.
#TODO: Set costs back, in utils.


class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("My Game")
        self.screen = pygame.display.set_mode((1280, 960))
        self.display = pygame.Surface((640, 480))
        self.clock = pygame.time.Clock()
        self.running = True
        self.play_state = "startmenu"
        # self.old_card = False
        self.selected_add_card = None
        self.selected_remove_card = None
        self.remove_card_rects = []
        self.add_card_rects = []
        self.removed_cards = []
        self.added_cards = []

        self.font = pygame.font.SysFont('Helvetica', 15)
        self.small_font = pygame.font.SysFont('Helvetica', 10)

        # self.score = 0
        # self.streak = 0
        self.session = GameSession()
        
        self.width = self.display.get_width()
        self.height = self.display.get_height()
        self.screen_width = self.screen.get_width()
        self.screen_height = self.screen.get_height()

        self.play_screen = PlayScreen(self.width, self.height)
        
        try:
            with open(load_data_path("highscore.json"), "r", encoding="utf-8") as file:
                self.highscore = json.load(file)["highscore"]
        except FileNotFoundError:
            self.highscore = 0
        
        try:
            with open(load_data_path("savegame.json"), "r", encoding="utf-8") as file:
                self.saved = json.load(file)["saved"]
        except FileNotFoundError:
            self.saved = False

        # self.deck = Deck()
        self.deck.shuffle()
        self.new_card = self.deck.draw()
        
        self.card_front = loadImage("media/deck_classic_light_4color_1.png")
        self.background = loadImage("media/background.png")
        self.background = pygame.transform.smoothscale(self.background, (640, 480))
        
        self.audio_card_place = pygame.mixer.Sound(resource_path("media/short-card-place-1.ogg"))
        self.audio_card_place.set_volume(0.3)
        self.audio_shuffle = pygame.mixer.Sound(resource_path("media/short-card-fan-1.ogg"))
        self.audio_shuffle.set_volume(0.4)
        self.audio_chip = pygame.mixer.Sound(resource_path("media/short-chips-handle-1.ogg"))
        self.audio_chip.set_volume(0.4)

        pygame.mixer.music.set_endevent(MUSIC_LOOP_EVENT)
        pygame.mixer.music.set_volume(0.3)
        pygame.mixer.music.load(MUSIC_INTRO)
        # pygame.mixer.music.play()
        

    def drawDeck(self):
        #Display whole deck from top right to bottom right
        sorted_deck = sorted(self.deck.cards)
        
        self.display.blit(self.deck_background, (0, 0))
        
        self.display.blit(self.background, (self.width - 80, 0), area=(self.width - 80, 0, 80, self.height))
        overlay = pygame.Surface((self.width - 80, self.height), pygame.SRCALPHA)
        overlay.fill((128, 128, 128, 150))
        self.display.blit(overlay, (0, 0))
        
        for i, value in enumerate(sorted_deck[:-1]):
            if i < 32:
                self.display.blit(
                    self.card_front,
                    dest=(self.width - 80, i * 15),
                    area=getHalfCardFront(get_suit(value), get_rank(value)))
            else:
                self.display.blit(
                    self.card_front,
                    dest=(self.width - 40, (i * 15) - 32 * 15),
                    area=getHalfCardFront(get_suit(value), get_rank(value)))

        if len(sorted_deck) > 32:
            self.display.blit(
                self.card_front,
                dest=(self.width - 40, len(sorted_deck) * 15 - 32 * 15 - 15),
                area=getCardFront(get_suit(sorted_deck[-1]), get_rank(sorted_deck[-1])))
        else:
            self.display.blit(
                self.card_front,
                dest=(self.width - 80, len(sorted_deck) * 15 - 15),
                area=getCardFront(get_suit(sorted_deck[-1]), get_rank(sorted_deck[-1])))


    def handleDeckClick(self, mouse_pos: list):
        if mouse_pos[0] * self.width / self.screen_width < self.width - 80:
            if self.previous_state == "play":
                self.play_state = "play"
            elif self.previous_state == "shop":
                self.play_state = "shop"


    def run(self):
        while self.running:
            if self.play_state == "startmenu":
                drawStartMenu(self)
            elif self.play_state == "play":
                self.play_screen.draw(self)
            elif self.play_state == "shop":
                drawShop(self)
            elif self.play_state == "deck":
                self.drawDeck()

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    pygame.quit()
                    sys.exit()

                if event.type == MUSIC_LOOP_EVENT:
                    pygame.mixer.music.load(MUSIC_LOOP)
                    pygame.mixer.music.play(-1)
                
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if self.play_state == "startmenu":
                        handleStartMenuClick(self, event.pos)
                    elif self.play_state == "play":
                        self.play_screen.handle_click(self, event.pos)
                    elif self.play_state == "shop":
                        handleShopClick(self, event.pos)
                    elif self.play_state == "deck":
                        self.handleDeckClick(event.pos)
            
            #Scale the display to the screen size
            self.screen.blit(pygame.transform.scale(self.display, self.screen.get_size()), (0, 0))
            pygame.display.update()  #Update the display
            self.clock.tick(30)  #Limit to 30 frames per second

if __name__ == "__main__":
    Game().run()

import pygame

from context import GameContext
from deck_screen import DeckScreen
from game import PlayScreen
from session import GameSession
from shop import ShopScreen
from startmenu import StartMenuScreen
from utils import loadImage, resource_path

MUSIC_INTRO = resource_path("media/hypnotic_poison_full.ogg")
MUSIC_LOOP = resource_path("media/hypnotic_poison_loop.ogg")
MUSIC_LOOP_EVENT = pygame.USEREVENT + 1

#TODO before public release:
#TODO: Uncomment the playing of music.
#TODO: Set costs back in session.py.


class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("My Game")
        self.screen = pygame.display.set_mode((1280, 960))
        display = pygame.Surface((640, 480))

        session = GameSession()
        font = pygame.font.SysFont("Helvetica", 15)
        small_font = pygame.font.SysFont("Helvetica", 10)
        card_front = loadImage("media/deck_classic_light_4color_1.png")
        background = pygame.transform.smoothscale(
            loadImage("media/background.png"),
            display.get_size(),
        )
        audio_card_place = pygame.mixer.Sound(
            resource_path("media/short-card-place-1.ogg"),
        )
        audio_card_place.set_volume(0.3)
        audio_shuffle = pygame.mixer.Sound(
            resource_path("media/short-card-fan-1.ogg"),
        )
        audio_shuffle.set_volume(0.4)
        audio_chip = pygame.mixer.Sound(
            resource_path("media/short-chips-handle-1.ogg"),
        )
        audio_chip.set_volume(0.4)

        self.context = GameContext(
            session=session,
            display=display,
            background=background,
            card_front=card_front,
            font=font,
            small_font=small_font,
            audio_card_place=audio_card_place,
            audio_shuffle=audio_shuffle,
            audio_chip=audio_chip,
            screen_size=self.screen.get_size(),
        )
        self.screens = {
            "startmenu": StartMenuScreen(
                self.context.width, self.context.height,
            ),
            "play": PlayScreen(self.context.width, self.context.height),
            "shop": ShopScreen(self.context.width, self.context.height),
            "deck": DeckScreen(self.context.width, self.context.height),
        }
        self.current_screen = "startmenu"
        self.previous_screen = None
        self.clock = pygame.time.Clock()
        self.running = True

        pygame.mixer.music.set_endevent(MUSIC_LOOP_EVENT)
        pygame.mixer.music.set_volume(0.3)
        pygame.mixer.music.load(MUSIC_INTRO)
        # pygame.mixer.music.play()

    def run(self):
        while self.running:
            self.screens[self.current_screen].draw(self.context)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    continue

                if event.type == MUSIC_LOOP_EVENT:
                    pygame.mixer.music.load(MUSIC_LOOP)
                    pygame.mixer.music.play(-1)
                    continue

                next_screen = self.screens[
                    self.current_screen
                ].handle_event(event, self.context)
                self._change_screen(next_screen)

            # Scale the display to the screen size.
            self.screen.blit(
                pygame.transform.scale(
                    self.context.display,
                    self.screen.get_size(),
                ),
                (0, 0),
            )
            # Update the display.
            pygame.display.update()
            # Limit to 30 frames per second.
            self.clock.tick(30)

        pygame.quit()

    def _change_screen(self, next_screen):
        if next_screen == "deck":
            self.previous_screen = self.current_screen
            self.screens["deck"].capture_background(self.context.display)
            self.current_screen = "deck"
        elif next_screen == "back" and self.previous_screen is not None:
            self.current_screen = self.previous_screen
        elif next_screen in self.screens:
            self.current_screen = next_screen


if __name__ == "__main__":
    Game().run()

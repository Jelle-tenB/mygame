class GameContext:
    def __init__(
        self,
        session,
        display,
        background,
        card_front,
        font,
        small_font,
        audio_card_place,
        audio_shuffle,
        audio_chip,
        screen_size,
    ):
        self.session = session
        self.display = display
        self.background = background
        self.card_front = card_front
        self.font = font
        self.small_font = small_font
        self.audio_card_place = audio_card_place
        self.audio_shuffle = audio_shuffle
        self.audio_chip = audio_chip
        self.width, self.height = display.get_size()
        self.screen_width, self.screen_height = screen_size

    def game_position(self, screen_position):
        x, y = screen_position
        return (
            x * self.width / self.screen_width,
            y * self.height / self.screen_height,
        )

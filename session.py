from deck import Deck


class GameSession:
    def __init__(self):
        self.deck = Deck()
        self.score = 0
        self.streak = 0
        self.old_card = False
        
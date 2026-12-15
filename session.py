import json
import random
from typing import ClassVar

from deck import Deck, get_rank
from utils import load_data_path, user_data_path


class GameSession:
    #TODO: Set add/remove costs to 10 before release.
    CARD_COSTS: ClassVar[dict[str, int]] = {"add": 0, "remove": 0}
    REROLL_COSTS: ClassVar[dict[str, int]] = {"cards": 0, "upgrades": 50}
    MIN_DECK_SIZE = 4
    MAX_DECK_SIZE = 64

    def __init__(self):
        self.deck = Deck()
        self.deck.shuffle()
        self.score = 0
        self.streak = 0
        self.old_card = False
        self.new_card = self.deck.draw()
        self.highscore = self._load_json("highscore.json", "highscore", 0)
        self.saved = self._load_json("savegame.json", "saved", False)
        self.cards_to_remove = []
        self.cards_to_add = []
        self.removed_cards = []
        self.added_cards = []
        self.selected_remove_card = None
        self.selected_add_card = None
        self.times_cards_rerolled = 1
        self.times_upgrades_rerolled = 1
        self.times_added = 0
        self.times_removed = 0

    @staticmethod
    def _load_json(filename, key, default):
        try:
            with open(load_data_path(filename), "r", encoding="utf-8") as file:
                return json.load(file)[key]
        except FileNotFoundError:
            return default

    @property
    def cards_left(self):
        return len(self.deck.cards) - len(self.deck.played_cards)

    def cost(self, action):
        if action not in self.CARD_COSTS:
            raise ValueError("Invalid action. Must be 'add' or 'remove'.")
        count = self.times_added if action == "add" else self.times_removed
        return int(self.CARD_COSTS[action] / 2 * count)

    def place_bet(self, bet):
        if self.new_card is not None:
            self.old_card = self.new_card
        self.new_card = self.deck.draw()
        self._compare_bet(bet)
        if self.cards_left == 0 and self.highscore < self.score:
            with open(
                user_data_path("highscore.json"),
                "w",
                encoding="utf-8",
            ) as file:
                json.dump({"highscore": self.score}, file)

    def _compare_bet(self, bet):
        old_rank = get_rank(self.old_card)
        new_rank = get_rank(self.new_card)
        is_higher = bet == "higher" and new_rank > old_rank
        is_lower = bet == "lower" and new_rank < old_rank
        if is_higher or is_lower:
            if self.streak >= 10:
                self.score += 5
            elif self.streak >= 5:
                self.score += 3
            elif self.streak >= 2:
                self.score += 2
            else:
                self.score += 1
            self.streak += 1
        elif bet == "same" and new_rank == old_rank:
            if self.streak >= 10:
                self.score += 50
            elif self.streak >= 5:
                self.score += 30
            elif self.streak >= 2:
                self.score += 20
            else:
                self.score += 10
            self.streak += 1
        else:
            self.streak = 0

    def prepare_shop(self):
        self.old_card = False
        self.streak = 0
        self.highscore = max(self.highscore, self.score)
        self.cards_to_remove = random.sample(self.deck.cards, 4)
        self.cards_to_add = random.sample(range(52), 4)
        self.times_cards_rerolled = 1
        self.times_upgrades_rerolled = 1
        with open(
            user_data_path("savegame.json"),
            "w",
            encoding="utf-8",
        ) as file:
            json.dump({
                "saved": True,
                "score": self.score,
                "deck": self.deck.cards,
                "times added": self.times_added,
                "times removed": self.times_removed,
                "cards to remove": self.cards_to_remove,
                "cards to add": self.cards_to_add,
            }, file)
        self.saved = True

    def load_save(self):
        with open(
            load_data_path("savegame.json"),
            "r",
            encoding="utf-8",
        ) as file:
            save_data = json.load(file)
        self.score = save_data["score"]
        self.deck.cards = save_data["deck"]
        self.deck.position = len(self.deck.cards)
        self.deck.played_cards = list(self.deck.cards)
        self.times_added = save_data["times added"]
        self.times_removed = save_data["times removed"]
        self.cards_to_remove = save_data["cards to remove"]
        self.cards_to_add = save_data["cards to add"]
        self.times_cards_rerolled = 1
        self.times_upgrades_rerolled = 1

    def add_card(self, index):
        if self.selected_add_card is None or self.score < self.cost("add"):
            return False
        if len(self.deck.cards) >= self.MAX_DECK_SIZE:
            return False
        card = self.cards_to_add[index]
        if card in self.added_cards:
            return False
        self.added_cards.append(card)
        self.deck.cards.append(card)
        self.selected_add_card = None
        self.score -= self.cost("add")
        self.times_added += 1
        return True

    def remove_card(self, index):
        if self.selected_remove_card is None:
            return False
        if self.score < self.cost("remove"):
            return False
        if len(self.deck.cards) <= self.MIN_DECK_SIZE:
            return False
        card = self.cards_to_remove[index]
        if card not in self.deck.cards or card in self.removed_cards:
            return False
        self.deck.cards.remove(card)
        self.removed_cards.append(card)
        self.selected_remove_card = None
        self.score -= self.cost("remove")
        self.times_removed += 1
        return True

    def reroll_cards(self):
        cost = self.REROLL_COSTS["cards"] * self.times_cards_rerolled
        if self.score < cost:
            return False
        self.cards_to_remove = random.sample(self.deck.cards, 4)
        self.cards_to_add = random.sample(range(52), 4)
        self.selected_add_card = None
        self.selected_remove_card = None
        self.removed_cards = []
        self.added_cards = []
        self.score -= cost
        self.times_cards_rerolled += 1
        return True

    def begin_next_round(self):
        self.deck.played_cards = []
        self.removed_cards = []
        self.added_cards = []
        self.selected_add_card = None
        self.selected_remove_card = None
        self.deck.shuffle()
        self.new_card = self.deck.draw()

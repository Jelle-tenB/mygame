import os
import sys
from pathlib import Path

import pygame


def resource_path(relative_path: str) -> str:
    bundle_root = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return str(bundle_root / relative_path)


def user_data_path(filename: str) -> Path:
    if getattr(sys, "frozen", False):
        data_dir = Path(os.environ.get("APPDATA", str(Path.home()))) / "MyGame"
    else:
        data_dir = Path(__file__).resolve().parent / "media"
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir / filename


def load_data_path(filename: str) -> Path:
    path = user_data_path(filename)
    if path.exists():
        return path
    return Path(resource_path(str(Path("media") / filename)))


def load_image(imgName: str) -> pygame.Surface:
    img = pygame.image.load(resource_path(imgName)).convert()
    img.set_colorkey((0, 0, 0))
    return img


def get_card_front(suit: int, rank: int) -> tuple:
    """
    Suits: 0 = Diamonds, 1 = Clubs, 2 = Hearts, 3 = Spades,
    Ranks: 0 = Ace, 1 = 2, ..., 11 = Queen, 12 = King
    """
    left = 12 + rank * 64
    top = 2 + suit * 64

    return (left, top, 40, 60)


def get_halfcard_front(suit: int, rank: int) -> tuple:
    """
    Suits: 0 = Diamonds, 1 = Clubs, 2 = Hearts, 3 = Spades,
    Ranks: 0 = Ace, 1 = 2, ..., 11 = Queen, 12 = King
    """
    left = 12 + rank * 64
    top = 2 + suit * 64

    return (left, top, 40, 18)

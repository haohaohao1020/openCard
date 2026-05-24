from enum import Enum


class DifficultyLevel(Enum):
    EASY = "入门"
    MEDIUM = "进阶"
    HARD = "炼狱"


DIFFICULTY_CONFIG = {
    DifficultyLevel.EASY: {
        "grid_size": (4, 4),
        "time_limit": 120,
        "max_steps": 40,
        "penalty_base": 2,
        "interference_interval": 0,
        "shuffle_interval": 0,
        "card_colors": [
            "#FF6B6B", "#4ECDC4", "#45B7D1", "#96CEB4",
            "#FFEAA7", "#DDA0DD", "#98D8C8", "#F7DC6F"
        ]
    },
    DifficultyLevel.MEDIUM: {
        "grid_size": (6, 6),
        "time_limit": 180,
        "max_steps": 80,
        "penalty_base": 3,
        "interference_interval": 15000,
        "shuffle_interval": 25000,
        "card_colors": [
            "#FF6B6B", "#FF8787", "#4ECDC4", "#5DD4CD",
            "#45B7D1", "#5DC4DE", "#96CEB4", "#A8D9C2",
            "#FFEAA7", "#FFF0B8", "#DDA0DD", "#E5B3E5",
            "#98D8C8", "#A9E0D3", "#F7DC6F", "#F9E48B"
        ]
    },
    DifficultyLevel.HARD: {
        "grid_size": (8, 8),
        "time_limit": 240,
        "max_steps": 120,
        "penalty_base": 5,
        "interference_interval": 10000,
        "shuffle_interval": 20000,
        "card_colors": [
            "#FF6B6B", "#FF7575", "#FF8080", "#FF8A8A",
            "#4ECDC4", "#55D2CB", "#5CD8D2", "#63DDD8",
            "#45B7D1", "#53BFD5", "#61C7DA", "#6FCFDE",
            "#96CEB4", "#A1D3BC", "#ACD8C4", "#B7DDCC",
            "#FFEAA7", "#FFF0AF", "#FFF5B8", "#FFF9C0",
            "#DDA0DD", "#E2AAE2", "#E7B4E7", "#ECBEEB",
            "#98D8C8", "#A1DBCD", "#AADFD2", "#B3E2D7",
            "#F7DC6F", "#F8E17D", "#F9E58B", "#FAEA99"
        ]
    }
}


CARD_SYMBOLS = [
    "★", "●", "▲", "■", "◆", "♥", "♠", "♣",
    "☀", "☁", "☂", "☃", "♪", "♫", "✿", "❀",
    "✦", "✧", "❖", "◈", "◎", "◉", "⬢", "⬡",
    "⬤", "◐", "◑", "◒", "◓", "♕", "♖", "♗"
]


CARD_BACK_COLOR = "#2C3E50"
CARD_BORDER_COLOR = "#34495E"
CARD_SIZE = 70
CARD_SPACING = 8


DATA_FILE = "game_records.json"

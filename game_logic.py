import random
from typing import List, Tuple, Dict, Optional
from PyQt6.QtCore import QObject, pyqtSignal, QTimer
from config import DifficultyLevel, DIFFICULTY_CONFIG, CARD_SYMBOLS


class GameLogic(QObject):
    game_started = pyqtSignal()
    game_won = pyqtSignal()
    game_lost = pyqtSignal(str)
    card_matched = pyqtSignal(int, int)
    card_mismatched = pyqtSignal(int, int)
    step_count_changed = pyqtSignal(int)
    error_count_changed = pyqtSignal(int)
    time_penalty = pyqtSignal(int)
    interference_triggered = pyqtSignal()
    shuffle_triggered = pyqtSignal()

    def __init__(self, difficulty: DifficultyLevel = DifficultyLevel.EASY):
        super().__init__()
        self.difficulty = difficulty
        self.config = DIFFICULTY_CONFIG[difficulty]
        self.cards: List[Dict] = []
        self.flipped_cards: List[int] = []
        self.matched_pairs: int = 0
        self.total_pairs: int = 0
        self.step_count: int = 0
        self.error_count: int = 0
        self.consecutive_errors: int = 0
        self.is_game_active: bool = False
        self.is_processing: bool = False

        self.interference_timer = QTimer(self)
        self.interference_timer.timeout.connect(self._trigger_interference)
        
        self.shuffle_timer = QTimer(self)
        self.shuffle_timer.timeout.connect(self._trigger_shuffle)

    def initialize_game(self) -> List[Dict]:
        grid_rows, grid_cols = self.config["grid_size"]
        self.total_pairs = (grid_rows * grid_cols) // 2
        
        colors = self.config["card_colors"]
        pairs = []
        
        for i in range(self.total_pairs):
            symbol = CARD_SYMBOLS[i % len(CARD_SYMBOLS)]
            color = colors[i % len(colors)]
            pairs.extend([
                {"symbol": symbol, "color": color, "pair_id": i},
                {"symbol": symbol, "color": color, "pair_id": i}
            ])
        
        random.shuffle(pairs)
        
        self.cards = []
        for idx, pair_data in enumerate(pairs):
            self.cards.append({
                "id": idx,
                "symbol": pair_data["symbol"],
                "color": pair_data["color"],
                "pair_id": pair_data["pair_id"],
                "is_flipped": False,
                "is_matched": False
            })
        
        self.flipped_cards = []
        self.matched_pairs = 0
        self.step_count = 0
        self.error_count = 0
        self.consecutive_errors = 0
        self.is_game_active = True
        self.is_processing = False
        
        return self.cards

    def start_game(self):
        self.initialize_game()
        self.game_started.emit()
        
        if self.config["interference_interval"] > 0:
            self.interference_timer.start(self.config["interference_interval"])
        
        if self.config["shuffle_interval"] > 0:
            self.shuffle_timer.start(self.config["shuffle_interval"])

    def stop_game(self):
        self.is_game_active = False
        self.interference_timer.stop()
        self.shuffle_timer.stop()

    def flip_card(self, card_id: int) -> bool:
        if not self.is_game_active or self.is_processing:
            return False
        
        card = self._get_card_by_id(card_id)
        if not card or card["is_flipped"] or card["is_matched"]:
            return False
        
        if len(self.flipped_cards) >= 2:
            return False
        
        card["is_flipped"] = True
        self.flipped_cards.append(card_id)
        
        if len(self.flipped_cards) == 2:
            self.step_count += 1
            self.step_count_changed.emit(self.step_count)
            self._check_match()
            
            if self.step_count >= self.config["max_steps"] and self.matched_pairs < self.total_pairs:
                QTimer.singleShot(500, lambda: self.game_lost.emit("步数已用尽！"))
                self.stop_game()
        
        return True

    def _check_match(self):
        self.is_processing = True
        card1_id, card2_id = self.flipped_cards
        card1 = self._get_card_by_id(card1_id)
        card2 = self._get_card_by_id(card2_id)
        
        QTimer.singleShot(800, lambda: self._process_match_result(card1_id, card2_id, card1, card2))

    def _process_match_result(self, card1_id: int, card2_id: int, card1: Dict, card2: Dict):
        if card1["pair_id"] == card2["pair_id"]:
            card1["is_matched"] = True
            card2["is_matched"] = True
            self.matched_pairs += 1
            self.consecutive_errors = 0
            self.card_matched.emit(card1_id, card2_id)
            
            if self.matched_pairs >= self.total_pairs:
                self.game_won.emit()
                self.stop_game()
        else:
            card1["is_flipped"] = False
            card2["is_flipped"] = False
            self.error_count += 1
            self.consecutive_errors += 1
            self.error_count_changed.emit(self.error_count)
            
            penalty = self.config["penalty_base"] * self.consecutive_errors
            self.time_penalty.emit(penalty)
            
            self.card_mismatched.emit(card1_id, card2_id)
        
        self.flipped_cards = []
        self.is_processing = False

    def _trigger_interference(self):
        if self.is_game_active and self.matched_pairs < self.total_pairs:
            self.interference_triggered.emit()

    def _trigger_shuffle(self):
        if self.is_game_active and self.matched_pairs < self.total_pairs:
            unmatched_indices = [i for i, card in enumerate(self.cards) if not card["is_matched"]]
            unmatched_cards = [self.cards[i] for i in unmatched_indices]
            
            shuffled_data = [(card["symbol"], card["color"], card["pair_id"]) for card in unmatched_cards]
            random.shuffle(shuffled_data)
            
            for i, idx in enumerate(unmatched_indices):
                self.cards[idx]["symbol"] = shuffled_data[i][0]
                self.cards[idx]["color"] = shuffled_data[i][1]
                self.cards[idx]["pair_id"] = shuffled_data[i][2]
            
            self.shuffle_triggered.emit()

    def _get_card_by_id(self, card_id: int) -> Optional[Dict]:
        for card in self.cards:
            if card["id"] == card_id:
                return card
        return None

    def get_card_info(self, card_id: int) -> Optional[Dict]:
        return self._get_card_by_id(card_id)

    def get_all_cards(self) -> List[Dict]:
        return self.cards

    def get_unmatched_card_ids(self) -> List[int]:
        return [card["id"] for card in self.cards if not card["is_matched"]]

    def set_difficulty(self, difficulty: DifficultyLevel):
        self.difficulty = difficulty
        self.config = DIFFICULTY_CONFIG[difficulty]
        self.stop_game()

    def get_game_stats(self) -> Dict:
        return {
            "step_count": self.step_count,
            "error_count": self.error_count,
            "matched_pairs": self.matched_pairs,
            "total_pairs": self.total_pairs,
            "steps_remaining": self.config["max_steps"] - self.step_count
        }

import json
import os
from datetime import datetime
from typing import Dict, List, Optional
from config import DifficultyLevel, DATA_FILE


class GameRecord:
    def __init__(self, difficulty: str, time_seconds: int, steps: int, errors: int, date: str = None):
        self.difficulty = difficulty
        self.time_seconds = time_seconds
        self.steps = steps
        self.errors = errors
        self.date = date or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def to_dict(self) -> Dict:
        return {
            "difficulty": self.difficulty,
            "time_seconds": self.time_seconds,
            "steps": self.steps,
            "errors": self.errors,
            "date": self.date
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'GameRecord':
        return cls(
            difficulty=data["difficulty"],
            time_seconds=data["time_seconds"],
            steps=data["steps"],
            errors=data["errors"],
            date=data.get("date", "")
        )


class DataStorage:
    def __init__(self):
        self.data_file = DATA_FILE
        self.records: List[GameRecord] = []
        self.best_records: Dict[str, Dict] = {}
        self._load_data()

    def _load_data(self):
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.records = [GameRecord.from_dict(r) for r in data.get("records", [])]
                    self.best_records = data.get("best_records", {})
            except (json.JSONDecodeError, IOError):
                self.records = []
                self.best_records = {}
        else:
            self.records = []
            self.best_records = {}

    def _save_data(self):
        data = {
            "records": [r.to_dict() for r in self.records],
            "best_records": self.best_records
        }
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except IOError:
            pass

    def add_record(self, record: GameRecord) -> Dict[str, bool]:
        self.records.append(record)
        
        is_new_best = {
            "time": False,
            "steps": False
        }
        
        difficulty_key = record.difficulty
        if difficulty_key not in self.best_records:
            self.best_records[difficulty_key] = {
                "best_time": record.time_seconds,
                "best_steps": record.steps,
                "best_errors": record.errors
            }
            is_new_best["time"] = True
            is_new_best["steps"] = True
        else:
            current_best = self.best_records[difficulty_key]
            if record.time_seconds < current_best["best_time"]:
                current_best["best_time"] = record.time_seconds
                is_new_best["time"] = True
            if record.steps < current_best["best_steps"]:
                current_best["best_steps"] = record.steps
                is_new_best["steps"] = True
            if record.errors < current_best["best_errors"]:
                current_best["best_errors"] = record.errors
        
        self._save_data()
        return is_new_best

    def get_best_record(self, difficulty: DifficultyLevel) -> Optional[Dict]:
        return self.best_records.get(difficulty.value)

    def get_all_records(self, difficulty: Optional[DifficultyLevel] = None) -> List[GameRecord]:
        if difficulty:
            return [r for r in self.records if r.difficulty == difficulty.value]
        return self.records

    def get_recent_records(self, limit: int = 10) -> List[GameRecord]:
        return sorted(self.records, key=lambda r: r.date, reverse=True)[:limit]

    def clear_records(self):
        self.records = []
        self.best_records = {}
        self._save_data()

    @staticmethod
    def format_time(seconds: int) -> str:
        mins = seconds // 60
        secs = seconds % 60
        return f"{mins:02d}:{secs:02d}"

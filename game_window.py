from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QFrame, QMessageBox, QGraphicsDropShadowEffect
)
from PyQt6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, QPoint
from PyQt6.QtGui import QFont, QColor, QIcon
from typing import Dict

from config import DifficultyLevel, DIFFICULTY_CONFIG, CARD_SIZE, CARD_SPACING
from card_widget import CardWidget
from game_logic import GameLogic
from game_timer import GameTimer
from data_storage import DataStorage, GameRecord
from dialogs import GameResultDialog, RecordsDialog, DifficultyDialog


class StatusBar(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("""
            StatusBar {
                background-color: rgba(44, 62, 80, 0.9);
                border-radius: 10px;
            }
            QLabel {
                color: #ffffff;
                font-size: 14px;
            }
        """)
        self.setFixedHeight(60)
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 10, 20, 10)
        layout.setSpacing(30)

        self.time_label = QLabel("⏱️ 00:00")
        self.time_label.setFont(QFont("Microsoft YaHei", 12, QFont.Weight.Bold))
        
        self.steps_label = QLabel("👣 步数: 0")
        self.steps_label.setFont(QFont("Microsoft YaHei", 12, QFont.Weight.Bold))
        
        self.errors_label = QLabel("❌ 失误: 0")
        self.errors_label.setFont(QFont("Microsoft YaHei", 12, QFont.Weight.Bold))
        
        self.difficulty_label = QLabel("🎯 难度: 入门")
        self.difficulty_label.setFont(QFont("Microsoft YaHei", 12, QFont.Weight.Bold))

        layout.addWidget(self.time_label)
        layout.addWidget(self.steps_label)
        layout.addWidget(self.errors_label)
        layout.addStretch()
        layout.addWidget(self.difficulty_label)

    def update_time(self, time_str: str):
        self.time_label.setText(f"⏱️ {time_str}")

    def update_steps(self, steps: int, max_steps: int):
        self.steps_label.setText(f"👣 步数: {steps}/{max_steps}")

    def update_errors(self, errors: int):
        self.errors_label.setText(f"❌ 失误: {errors}")

    def update_difficulty(self, difficulty: str):
        self.difficulty_label.setText(f"🎯 难度: {difficulty}")

    def set_time_warning(self, warning: bool):
        if warning:
            self.time_label.setStyleSheet("color: #e74c3c;")
        else:
            self.time_label.setStyleSheet("color: #ffffff;")


class GameWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("记忆翻牌闯关游戏")
        self.setMinimumSize(800, 700)
        
        self.difficulty = DifficultyLevel.EASY
        self.game_logic = GameLogic(self.difficulty)
        self.game_timer = GameTimer()
        self.data_storage = DataStorage()
        self.cards: Dict[int, CardWidget] = {}
        
        self._init_ui()
        self._connect_signals()
        self._start_new_game()

    def _init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)

        self.setStyleSheet("""
            QMainWindow {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #0f0f23, stop:0.5 #1a1a2e, stop:1 #16213e);
            }
        """)

        title_label = QLabel("🃏 记忆翻牌闯关游戏")
        title_font = QFont("Microsoft YaHei", 24, QFont.Weight.Bold)
        title_label.setFont(title_font)
        title_label.setStyleSheet("color: #ffffff;")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title_label)

        self.status_bar = StatusBar()
        main_layout.addWidget(self.status_bar)

        self.board_container = QFrame()
        self.board_container.setStyleSheet("""
            QFrame {
                background-color: rgba(52, 73, 94, 0.5);
                border-radius: 15px;
            }
        """)
        self.board_layout = QGridLayout(self.board_container)
        self.board_layout.setSpacing(CARD_SPACING)
        self.board_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(self.board_container, 1)

        button_layout = QHBoxLayout()
        button_layout.setSpacing(15)

        btn_style = """
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 12px 24px;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:pressed {
                background-color: #1a5276;
            }
        """

        self.difficulty_btn = QPushButton("🎯 切换难度")
        self.difficulty_btn.setStyleSheet(btn_style)
        self.difficulty_btn.clicked.connect(self._show_difficulty_dialog)
        button_layout.addWidget(self.difficulty_btn)

        self.restart_btn = QPushButton("🔄 重新开始")
        self.restart_btn.setStyleSheet(btn_style)
        self.restart_btn.clicked.connect(self._start_new_game)
        button_layout.addWidget(self.restart_btn)

        self.records_btn = QPushButton("📊 游戏记录")
        self.records_btn.setStyleSheet(btn_style)
        self.records_btn.clicked.connect(self._show_records)
        button_layout.addWidget(self.records_btn)

        button_layout.addStretch()
        main_layout.addLayout(button_layout)

    def _connect_signals(self):
        self.game_logic.game_won.connect(self._on_game_won)
        self.game_logic.game_lost.connect(self._on_game_lost)
        self.game_logic.card_matched.connect(self._on_card_matched)
        self.game_logic.card_mismatched.connect(self._on_card_mismatched)
        self.game_logic.step_count_changed.connect(self._on_steps_changed)
        self.game_logic.error_count_changed.connect(self._on_errors_changed)
        self.game_logic.time_penalty.connect(self._on_time_penalty)
        self.game_logic.interference_triggered.connect(self._trigger_interference_effect)
        self.game_logic.shuffle_triggered.connect(self._on_cards_shuffled)

        self.game_timer.time_updated.connect(self.status_bar.update_time)
        self.game_timer.time_changed.connect(self._check_time_warning)
        self.game_timer.timeout.connect(self._on_timeout)

    def _start_new_game(self):
        self._clear_board()
        
        config = DIFFICULTY_CONFIG[self.difficulty]
        grid_rows, grid_cols = config["grid_size"]
        
        self.game_logic.set_difficulty(self.difficulty)
        cards_data = self.game_logic.initialize_game()
        
        self._create_board(cards_data, grid_rows, grid_cols)
        
        self.status_bar.update_difficulty(self.difficulty.value)
        self.status_bar.update_steps(0, config["max_steps"])
        self.status_bar.update_errors(0)
        self.status_bar.set_time_warning(False)
        
        QTimer.singleShot(500, lambda: self.game_logic.start_game())
        self.game_timer.start(config["time_limit"])

    def _clear_board(self):
        for card in self.cards.values():
            card.setParent(None)
            card.deleteLater()
        self.cards.clear()
        
        while self.board_layout.count():
            item = self.board_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def _create_board(self, cards_data, rows: int, cols: int):
        for idx, card_data in enumerate(cards_data):
            row = idx // cols
            col = idx % cols
            
            card = CardWidget(
                card_id=card_data["id"],
                symbol=card_data["symbol"],
                color=card_data["color"]
            )
            card.clicked.connect(self._on_card_clicked)
            
            self.board_layout.addWidget(card, row, col)
            self.cards[card_data["id"]] = card

    def _on_card_clicked(self, card_id: int):
        if self.game_logic.flip_card(card_id):
            card = self.cards.get(card_id)
            if card:
                card.flip()

    def _on_card_matched(self, card1_id: int, card2_id: int):
        card1 = self.cards.get(card1_id)
        card2 = self.cards.get(card2_id)
        
        if card1:
            card1.set_matched(True)
        if card2:
            card2.set_matched(True)

    def _on_card_mismatched(self, card1_id: int, card2_id: int):
        card1 = self.cards.get(card1_id)
        card2 = self.cards.get(card2_id)
        
        if card1:
            card1.shake()
            QTimer.singleShot(400, card1.flip)
        if card2:
            card2.shake()
            QTimer.singleShot(400, card2.flip)

    def _on_steps_changed(self, steps: int):
        max_steps = DIFFICULTY_CONFIG[self.difficulty]["max_steps"]
        self.status_bar.update_steps(steps, max_steps)

    def _on_errors_changed(self, errors: int):
        self.status_bar.update_errors(errors)

    def _on_time_penalty(self, seconds: int):
        self.game_timer.add_penalty(seconds)
        
        msg = QMessageBox(self)
        msg.setWindowTitle("时间惩罚")
        msg.setText(f"⚠️ 连续失误！扣除 {seconds} 秒时间")
        msg.setIcon(QMessageBox.Icon.Warning)
        msg.setStandardButtons(QMessageBox.StandardButton.Ok)
        QTimer.singleShot(1500, msg.accept)
        msg.exec()

    def _check_time_warning(self, remaining: int):
        time_limit = DIFFICULTY_CONFIG[self.difficulty]["time_limit"]
        warning_threshold = time_limit * 0.2
        self.status_bar.set_time_warning(remaining <= warning_threshold)

    def _trigger_interference_effect(self):
        for card in self.cards.values():
            if not card.is_matched:
                card.flash_effect()
        
        msg = QMessageBox(self)
        msg.setWindowTitle("干扰警告")
        msg.setText("⚡ 记忆干扰触发！")
        msg.setIcon(QMessageBox.Icon.Warning)
        msg.setStandardButtons(QMessageBox.StandardButton.Ok)
        QTimer.singleShot(1000, msg.accept)
        msg.exec()

    def _on_cards_shuffled(self):
        cards_data = self.game_logic.get_all_cards()
        for card_data in cards_data:
            card = self.cards.get(card_data["id"])
            if card and not card.is_matched:
                card.symbol = card_data["symbol"]
                card.color = card_data["color"]
                card.update()
        
        msg = QMessageBox(self)
        msg.setWindowTitle("卡牌重排")
        msg.setText("🔀 卡牌布局已重组！")
        msg.setIcon(QMessageBox.Icon.Warning)
        msg.setStandardButtons(QMessageBox.StandardButton.Ok)
        QTimer.singleShot(1500, msg.accept)
        msg.exec()

    def _on_game_won(self):
        self.game_timer.stop()
        self._show_result_dialog(True)

    def _on_game_lost(self, reason: str):
        self.game_timer.stop()
        self._show_result_dialog(False, reason)

    def _on_timeout(self):
        self.game_logic.stop_game()
        self._show_result_dialog(False, "时间已用尽！")

    def _show_result_dialog(self, is_win: bool, reason: str = ""):
        stats = self.game_logic.get_game_stats()
        time_value = self.game_timer.get_elapsed_or_consumed()
        
        record = GameRecord(
            difficulty=self.difficulty.value,
            time_seconds=time_value,
            steps=stats["step_count"],
            errors=stats["error_count"]
        )
        
        if is_win:
            new_best = self.data_storage.add_record(record)
        else:
            new_best = {"time": False, "steps": False}
        
        dialog_stats = {
            "time": time_value,
            "steps": stats["step_count"],
            "errors": stats["error_count"],
            "difficulty": self.difficulty.value,
            "new_best_time": new_best.get("time", False),
            "new_best_steps": new_best.get("steps", False)
        }
        
        if not is_win and reason:
            dialog_stats["reason"] = reason
        
        dialog = GameResultDialog(is_win, dialog_stats, self)
        dialog.restart_game.connect(self._start_new_game)
        dialog.change_difficulty.connect(self._show_difficulty_dialog)
        dialog.exit_game.connect(self.close)
        dialog.exec()

    def _show_difficulty_dialog(self):
        dialog = DifficultyDialog(self.difficulty, self)
        dialog.difficulty_selected.connect(self._change_difficulty)
        dialog.exec()

    def _change_difficulty(self, difficulty: DifficultyLevel):
        self.difficulty = difficulty
        self._start_new_game()

    def _show_records(self):
        dialog = RecordsDialog(self.data_storage, self)
        dialog.exec()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Space:
            self._start_new_game()
        elif event.key() == Qt.Key.Key_R:
            self._show_records()
        elif event.key() == Qt.Key.Key_D:
            self._show_difficulty_dialog()
        super().keyPressEvent(event)

    def closeEvent(self, event):
        self.game_logic.stop_game()
        self.game_timer.stop()
        event.accept()

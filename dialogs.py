from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QFrame, QWidget
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont, QColor, QBrush
from config import DifficultyLevel
from data_storage import DataStorage, GameRecord


class GameResultDialog(QDialog):
    restart_game = pyqtSignal()
    change_difficulty = pyqtSignal()
    exit_game = pyqtSignal()

    def __init__(self, is_win: bool, stats: dict, parent=None):
        super().__init__(parent)
        self.is_win = is_win
        self.stats = stats
        self.setWindowTitle("游戏结束")
        self.setModal(True)
        self.setFixedSize(400, 380)
        self.setStyleSheet("""
            QDialog {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #1a1a2e, stop:1 #16213e);
            }
            QLabel {
                color: #ffffff;
            }
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 12px 24px;
                border-radius: 6px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:pressed {
                background-color: #1a5276;
            }
        """)
        
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title_label = QLabel("🎉 恭喜通关！" if self.is_win else "💔 挑战失败")
        title_font = QFont("Microsoft YaHei", 20, QFont.Weight.Bold)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)

        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setFrameShadow(QFrame.Shadow.Sunken)
        line.setStyleSheet("background-color: #34495e;")
        layout.addWidget(line)

        stats_layout = QVBoxLayout()
        stats_layout.setSpacing(15)

        time_text = f"用时: {DataStorage.format_time(self.stats['time'])}"
        if self.stats.get('new_best_time'):
            time_text += "  ⭐ 新纪录！"
        time_label = QLabel(time_text)
        time_label.setFont(QFont("Microsoft YaHei", 14))
        stats_layout.addWidget(time_label)

        steps_text = f"步数: {self.stats['steps']}"
        if self.stats.get('new_best_steps'):
            steps_text += "  ⭐ 新纪录！"
        steps_label = QLabel(steps_text)
        steps_label.setFont(QFont("Microsoft YaHei", 14))
        stats_layout.addWidget(steps_label)

        errors_label = QLabel(f"失误次数: {self.stats['errors']}")
        errors_label.setFont(QFont("Microsoft YaHei", 14))
        stats_layout.addWidget(errors_label)

        difficulty_label = QLabel(f"难度: {self.stats['difficulty']}")
        difficulty_label.setFont(QFont("Microsoft YaHei", 14))
        stats_layout.addWidget(difficulty_label)

        layout.addLayout(stats_layout)

        layout.addStretch()

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)

        restart_btn = QPushButton("重新开始")
        restart_btn.clicked.connect(self._on_restart)
        btn_layout.addWidget(restart_btn)

        difficulty_btn = QPushButton("切换难度")
        difficulty_btn.clicked.connect(self._on_change_difficulty)
        btn_layout.addWidget(difficulty_btn)

        exit_btn = QPushButton("退出游戏")
        exit_btn.clicked.connect(self._on_exit)
        btn_layout.addWidget(exit_btn)

        layout.addLayout(btn_layout)

    def _on_restart(self):
        self.accept()
        self.restart_game.emit()

    def _on_change_difficulty(self):
        self.accept()
        self.change_difficulty.emit()

    def _on_exit(self):
        self.accept()
        self.exit_game.emit()


class RecordsDialog(QDialog):
    def __init__(self, storage: DataStorage, parent=None):
        super().__init__(parent)
        self.storage = storage
        self.setWindowTitle("游戏记录")
        self.setModal(True)
        self.setFixedSize(600, 500)
        self.setStyleSheet("""
            QDialog {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #1a1a2e, stop:1 #16213e);
            }
            QLabel {
                color: #ffffff;
            }
            QTableWidget {
                background-color: #1e2736;
                color: #ffffff;
                gridline-color: #34495e;
                selection-background-color: #3498db;
            }
            QTableWidget::item {
                padding: 8px;
            }
            QHeaderView::section {
                background-color: #2c3e50;
                color: #ffffff;
                padding: 10px;
                border: none;
                font-weight: bold;
            }
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 6px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)

        title_label = QLabel("📊 游戏记录")
        title_font = QFont("Microsoft YaHei", 18, QFont.Weight.Bold)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)

        best_records_layout = QHBoxLayout()
        best_records_layout.setSpacing(20)

        for difficulty in DifficultyLevel:
            best_frame = self._create_best_record_frame(difficulty)
            best_records_layout.addWidget(best_frame)

        layout.addLayout(best_records_layout)

        table_label = QLabel("最近记录")
        table_label.setFont(QFont("Microsoft YaHei", 14, QFont.Weight.Bold))
        layout.addWidget(table_label)

        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["难度", "用时", "步数", "失误", "日期"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        
        self._populate_table()
        layout.addWidget(self.table)

        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.accept)
        close_btn.setFixedWidth(120)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_layout.addWidget(close_btn)
        layout.addLayout(btn_layout)

    def _create_best_record_frame(self, difficulty: DifficultyLevel) -> QFrame:
        frame = QFrame()
        frame.setStyleSheet("""
            QFrame {
                background-color: rgba(52, 152, 219, 0.2);
                border-radius: 10px;
                padding: 15px;
            }
        """)
        layout = QVBoxLayout(frame)
        layout.setSpacing(8)

        title_label = QLabel(difficulty.value)
        title_font = QFont("Microsoft YaHei", 12, QFont.Weight.Bold)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)

        best = self.storage.get_best_record(difficulty)
        if best:
            time_label = QLabel(f"最佳: {DataStorage.format_time(best['best_time'])}")
            steps_label = QLabel(f"最少: {best['best_steps']}步")
            errors_label = QLabel(f"最少: {best['best_errors']}次")
        else:
            time_label = QLabel("暂无记录")
            steps_label = QLabel("暂无记录")
            errors_label = QLabel("暂无记录")

        for label in [time_label, steps_label, errors_label]:
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(label)

        return frame

    def _populate_table(self):
        records = self.storage.get_recent_records(20)
        self.table.setRowCount(len(records))

        for row, record in enumerate(records):
            self.table.setItem(row, 0, QTableWidgetItem(record.difficulty))
            self.table.setItem(row, 1, QTableWidgetItem(DataStorage.format_time(record.time_seconds)))
            self.table.setItem(row, 2, QTableWidgetItem(str(record.steps)))
            self.table.setItem(row, 3, QTableWidgetItem(str(record.errors)))
            self.table.setItem(row, 4, QTableWidgetItem(record.date))

            for col in range(5):
                item = self.table.item(row, col)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)


class DifficultyDialog(QDialog):
    difficulty_selected = pyqtSignal(DifficultyLevel)

    def __init__(self, current_difficulty: DifficultyLevel, parent=None):
        super().__init__(parent)
        self.current_difficulty = current_difficulty
        self.setWindowTitle("选择难度")
        self.setModal(True)
        self.setFixedSize(350, 400)
        self.setStyleSheet("""
            QDialog {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #1a1a2e, stop:1 #16213e);
            }
            QLabel {
                color: #ffffff;
            }
            QPushButton {
                color: white;
                border: none;
                padding: 15px;
                border-radius: 8px;
                font-size: 16px;
                font-weight: bold;
            }
        """)
        
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        title_label = QLabel("选择难度")
        title_font = QFont("Microsoft YaHei", 18, QFont.Weight.Bold)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)

        difficulties = [
            (DifficultyLevel.EASY, "🌱 入门 4×4", "#27ae60"),
            (DifficultyLevel.MEDIUM, "⚡ 进阶 6×6", "#f39c12"),
            (DifficultyLevel.HARD, "🔥 炼狱 8×8", "#e74c3c")
        ]

        for diff, text, color in difficulties:
            btn = QPushButton(text)
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {color};
                }}
                QPushButton:hover {{
                    background-color: {color};
                    opacity: 0.8;
                }}
            """)
            btn.clicked.connect(lambda checked, d=diff: self._select_difficulty(d))
            
            if diff == self.current_difficulty:
                btn.setText(text + "  ✓")
            
            layout.addWidget(btn)

        layout.addStretch()

        cancel_btn = QPushButton("取消")
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #7f8c8d;
            }
            QPushButton:hover {
                background-color: #95a5a6;
            }
        """)
        cancel_btn.clicked.connect(self.reject)
        layout.addWidget(cancel_btn)

    def _select_difficulty(self, difficulty: DifficultyLevel):
        self.accept()
        self.difficulty_selected.emit(difficulty)

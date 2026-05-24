from PyQt6.QtCore import QObject, QTimer, pyqtSignal, pyqtProperty


class GameTimer(QObject):
    time_changed = pyqtSignal(int)
    time_updated = pyqtSignal(str)
    timeout = pyqtSignal()

    def __init__(self):
        super().__init__()
        self._elapsed_time = 0
        self._remaining_time = 0
        self._time_limit = 0
        self._is_countdown = False
        self._is_running = False
        
        self.timer = QTimer(self)
        self.timer.setInterval(1000)
        self.timer.timeout.connect(self._on_tick)

    @pyqtProperty(int)
    def elapsed_time(self) -> int:
        return self._elapsed_time

    @pyqtProperty(int)
    def remaining_time(self) -> int:
        return self._remaining_time

    def start(self, time_limit: int = 0):
        self._elapsed_time = 0
        self._time_limit = time_limit
        self._is_countdown = time_limit > 0
        
        if self._is_countdown:
            self._remaining_time = time_limit
        else:
            self._remaining_time = 0
        
        self._is_running = True
        self.timer.start()
        self._update_time_display()

    def stop(self):
        self._is_running = False
        self.timer.stop()

    def pause(self):
        if self._is_running:
            self.timer.stop()

    def resume(self):
        if self._is_running:
            self.timer.start()

    def reset(self):
        self.timer.stop()
        self._elapsed_time = 0
        self._remaining_time = 0
        self._is_running = False
        self._update_time_display()

    def add_penalty(self, seconds: int):
        if self._is_countdown:
            self._remaining_time = max(0, self._remaining_time - seconds)
        else:
            self._elapsed_time += seconds
        self._update_time_display()

    def _on_tick(self):
        if self._is_countdown:
            self._remaining_time -= 1
            if self._remaining_time <= 0:
                self._remaining_time = 0
                self.stop()
                self.timeout.emit()
        else:
            self._elapsed_time += 1
        
        self._update_time_display()

    def _update_time_display(self):
        if self._is_countdown:
            time_value = self._remaining_time
            self.time_changed.emit(self._remaining_time)
        else:
            time_value = self._elapsed_time
            self.time_changed.emit(self._elapsed_time)
        
        time_str = self.format_time(time_value)
        self.time_updated.emit(time_str)

    @staticmethod
    def format_time(seconds: int) -> str:
        mins = seconds // 60
        secs = seconds % 60
        return f"{mins:02d}:{secs:02d}"

    def is_running(self) -> bool:
        return self._is_running

    def is_countdown(self) -> bool:
        return self._is_countdown

    def get_time_limit(self) -> int:
        return self._time_limit

    def get_elapsed_or_consumed(self) -> int:
        if self._is_countdown:
            return self._time_limit - self._remaining_time
        return self._elapsed_time

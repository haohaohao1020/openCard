from PyQt6.QtWidgets import QFrame
from PyQt6.QtCore import Qt, QPropertyAnimation, QEasingCurve, pyqtSignal, QRectF, pyqtProperty, QPoint
from PyQt6.QtGui import QPainter, QColor, QFont, QPen, QPainterPath
from config import CARD_SIZE, CARD_BACK_COLOR, CARD_BORDER_COLOR


class CardWidget(QFrame):
    clicked = pyqtSignal(int)
    animation_finished = pyqtSignal()

    def __init__(self, card_id: int, symbol: str, color: str, parent=None):
        super().__init__(parent)
        self.card_id = card_id
        self.symbol = symbol
        self.color = color
        self.is_flipped = False
        self.is_matched = False
        self.is_locked = False
        self.animation_playing = False

        self.setFixedSize(CARD_SIZE, CARD_SIZE)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.setFrameShadow(QFrame.Shadow.Raised)
        self.setStyleSheet(f"border-radius: 8px;")

        self._rotation = 0
        self._opacity = 1.0

        self.rotation_anim = QPropertyAnimation(self, b"rotation")
        self.rotation_anim.setDuration(300)
        self.rotation_anim.setEasingCurve(QEasingCurve.Type.InOutQuad)
        self.rotation_anim.finished.connect(self._on_flip_finished)

        self.opacity_anim = QPropertyAnimation(self, b"opacity")
        self.opacity_anim.setDuration(200)

        self.glow_opacity = 0.0
        self.glow_anim = QPropertyAnimation(self, b"glow_opacity")
        self.glow_anim.setDuration(500)

    @pyqtProperty(int)
    def rotation(self):
        return self._rotation

    @rotation.setter
    def rotation(self, value):
        self._rotation = value
        self.update()

    @pyqtProperty(float)
    def opacity(self):
        return self._opacity

    @opacity.setter
    def opacity(self, value):
        self._opacity = value
        self.update()

    @pyqtProperty(float)
    def glow_opacity(self):
        return self._glow_opacity

    @glow_opacity.setter
    def glow_opacity(self, value):
        self._glow_opacity = value
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        rect = QRectF(self.rect().adjusted(2, 2, -2, -2))
        path = QPainterPath()
        path.addRoundedRect(rect, 8.0, 8.0)

        painter.setClipPath(path)
        painter.setOpacity(self._opacity)

        if self._rotation < 90:
            self._draw_back(painter, rect)
        else:
            self._draw_front(painter, rect)

        if self._glow_opacity > 0:
            painter.setOpacity(self._glow_opacity * 0.5)
            pen = QPen(QColor("#FFD700"), 3)
            painter.setPen(pen)
            painter.drawRoundedRect(rect.adjusted(1, 1, -1, -1), 8.0, 8.0)

        painter.end()

    def _draw_back(self, painter, rect):
        painter.fillRect(rect, QColor(CARD_BACK_COLOR))
        
        painter.setPen(QPen(QColor(CARD_BORDER_COLOR), 2))
        painter.drawRoundedRect(rect.adjusted(1, 1, -1, -1), 6.0, 6.0)

        center_x = rect.center().x()
        center_y = rect.center().y()
        
        painter.setPen(QPen(QColor("#7F8C8D"), 2))
        for i in range(-2, 3):
            painter.drawLine(
                int(center_x + i * 10), int(center_y - 20),
                int(center_x + i * 10), int(center_y + 20)
            )

    def _draw_front(self, painter, rect):
        painter.fillRect(rect, QColor(self.color))
        
        painter.setPen(QPen(QColor(CARD_BORDER_COLOR), 2))
        painter.drawRoundedRect(rect.adjusted(1, 1, -1, -1), 6.0, 6.0)

        font = QFont("Segoe UI Emoji", 28, QFont.Weight.Bold)
        painter.setFont(font)
        painter.setPen(QPen(QColor("#FFFFFF"), 2))
        
        text_rect = painter.fontMetrics().boundingRect(self.symbol)
        x = rect.center().x() - text_rect.width() / 2
        y = rect.center().y() + text_rect.height() / 4
        
        painter.drawText(int(x), int(y), self.symbol)

        if self.is_matched:
            painter.setOpacity(0.3)
            painter.fillRect(rect, QColor("#00FF00"))

    def flip(self):
        if self.animation_playing or self.is_matched or self.is_locked:
            return

        self.animation_playing = True
        start_rotation = 0 if not self.is_flipped else 180
        end_rotation = 180 if not self.is_flipped else 0

        self.rotation_anim.setStartValue(start_rotation)
        self.rotation_anim.setEndValue(end_rotation)
        self.rotation_anim.start()

    def _on_flip_finished(self):
        self.is_flipped = not self.is_flipped
        self.animation_playing = False
        self.animation_finished.emit()

    def set_matched(self, matched: bool):
        self.is_matched = matched
        if matched:
            self.is_flipped = True
            self.is_locked = True
            self._rotation = 180
            self.update()
            self.glow_anim.setStartValue(0)
            self.glow_anim.setEndValue(1)
            self.glow_anim.setDuration(500)
            self.glow_anim.start()
            self.setCursor(Qt.CursorShape.ArrowCursor)

    def shake(self):
        original_pos = self.pos()
        
        shake_anim = QPropertyAnimation(self, b"pos")
        shake_anim.setDuration(300)
        shake_anim.setKeyValueAt(0, original_pos)
        shake_anim.setKeyValueAt(0.25, original_pos + QPoint(-5, 0))
        shake_anim.setKeyValueAt(0.5, original_pos + QPoint(5, 0))
        shake_anim.setKeyValueAt(0.75, original_pos + QPoint(-5, 0))
        shake_anim.setKeyValueAt(1, original_pos)
        shake_anim.start()

    def flash_effect(self):
        self.opacity_anim.setStartValue(1.0)
        self.opacity_anim.setKeyValueAt(0.5, 0.3)
        self.opacity_anim.setEndValue(1.0)
        self.opacity_anim.start()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and not self.is_locked:
            self.clicked.emit(self.card_id)
        super().mousePressEvent(event)

    def lock(self):
        self.is_locked = True
        self.setCursor(Qt.CursorShape.ArrowCursor)

    def unlock(self):
        if not self.is_matched:
            self.is_locked = False
            self.setCursor(Qt.CursorShape.PointingHandCursor)

    def reset(self):
        self.is_flipped = False
        self.is_matched = False
        self.is_locked = False
        self._rotation = 0
        self._glow_opacity = 0
        self.animation_playing = False
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.update()

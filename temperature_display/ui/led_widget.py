"""
LED Alert Widget
A pulsing LED-style circle that activates above 45 °C.
Uses pure Qt painting — no image files needed.
"""
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PyQt6.QtCore    import Qt, QTimer, QPropertyAnimation, QEasingCurve, pyqtProperty
from PyQt6.QtGui     import QPainter, QColor, QRadialGradient


class LEDWidget(QWidget):
    """Animated LED indicator — green (OK) or pulsing red (ALERT)"""

    ALERT_THRESHOLD = 45.0

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(120, 130)

        self._alert     = False
        self._intensity = 1.0      # 0.0 – 1.0, animated for pulse effect

        # Pulse animation
        self._anim = QPropertyAnimation(self, b"intensity")
        self._anim.setDuration(600)
        self._anim.setStartValue(0.3)
        self._anim.setEndValue(1.0)
        self._anim.setEasingCurve(QEasingCurve.Type.SineCurve)
        self._anim.setLoopCount(-1)   # loop forever

        # Label under LED
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setContentsMargins(0, 70, 0, 0)

        self.status_label = QLabel("NOMINAL")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("""
            QLabel {
                font-size: 11px;
                font-weight: 700;
                letter-spacing: 1.2px;
                color: #16a34a;
            }
        """)
        layout.addWidget(self.status_label)

    # --------------------------------------------------------- #
    #  Property for animation                                    #
    # --------------------------------------------------------- #
    def get_intensity(self): return self._intensity
    def set_intensity(self, v):
        self._intensity = v
        self.update()

    intensity = pyqtProperty(float, get_intensity, set_intensity)

    # --------------------------------------------------------- #
    #  Public API                                                #
    # --------------------------------------------------------- #
    def update_state(self, temp_c: float):
        alert = temp_c > self.ALERT_THRESHOLD

        if alert and not self._alert:
            # Transition to ALERT
            self._alert = True
            self._anim.start()
            self.status_label.setText("ALERT")
            self.status_label.setStyleSheet("""
                QLabel {
                    font-size: 11px;
                    font-weight: 700;
                    letter-spacing: 1.2px;
                    color: #dc2626;
                }
            """)

        elif not alert and self._alert:
            # Transition back to NOMINAL
            self._alert = False
            self._anim.stop()
            self._intensity = 1.0
            self.update()
            self.status_label.setText("NOMINAL")
            self.status_label.setStyleSheet("""
                QLabel {
                    font-size: 11px;
                    font-weight: 700;
                    letter-spacing: 1.2px;
                    color: #16a34a;
                }
            """)

    # --------------------------------------------------------- #
    #  Paint                                                     #
    # --------------------------------------------------------- #
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        cx, cy, r = 60, 38, 28    # centre x, centre y, radius

        if self._alert:
            # Red pulsing LED
            base_color  = QColor(220, 38, 38)
            glow_color  = QColor(239, 68, 68, int(180 * self._intensity))
            outer_glow  = QColor(254, 202, 202, int(80 * self._intensity))
        else:
            # Green solid LED
            base_color  = QColor(22, 163, 74)
            glow_color  = QColor(34, 197, 94, 200)
            outer_glow  = QColor(187, 247, 208, 80)

        # Outer glow
        grad_outer = QRadialGradient(cx, cy, r + 14)
        grad_outer.setColorAt(0,   outer_glow)
        grad_outer.setColorAt(1,   QColor(0, 0, 0, 0))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(grad_outer)
        painter.drawEllipse(cx - r - 14, cy - r - 14, (r + 14) * 2, (r + 14) * 2)

        # Main LED body
        grad = QRadialGradient(cx - 8, cy - 8, r)
        grad.setColorAt(0,   QColor(255, 255, 255, 200))
        grad.setColorAt(0.3, glow_color)
        grad.setColorAt(1,   base_color)
        painter.setBrush(grad)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(cx - r, cy - r, r * 2, r * 2)

        # Specular highlight
        painter.setBrush(QColor(255, 255, 255, 120))
        painter.drawEllipse(cx - 10, cy - 14, 12, 8)

        painter.end()

"""
Record Button Widget
Toggles CSV recording ON/OFF with animated state change.
"""
from PyQt6.QtWidgets import QWidget, QHBoxLayout, QPushButton, QLabel
from PyQt6.QtCore    import Qt, QTimer, pyqtSignal
from PyQt6.QtGui     import QIcon


class RecordButton(QWidget):
    """
    A styled toggle button for starting / stopping CSV recording.
    Emits:
        record_started()
        record_stopped()
    """

    record_started = pyqtSignal()
    record_stopped = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._recording = False
        self._blink_state = False

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        # Blinking red dot (visible while recording)
        self._dot = QLabel("●")
        self._dot.setStyleSheet("color: #ef4444; font-size: 16px;")
        self._dot.hide()
        layout.addWidget(self._dot)

        # Main button
        self._btn = QPushButton("  ⏺  START RECORDING")
        self._btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn.clicked.connect(self._toggle)
        self._set_idle_style()
        layout.addWidget(self._btn)

        # Row counter
        self._counter = QLabel("")
        self._counter.setStyleSheet("color: #64748b; font-size: 11px;")
        layout.addWidget(self._counter)

        # Blink timer
        self._blink_timer = QTimer()
        self._blink_timer.timeout.connect(self._blink)

    # --------------------------------------------------------- #
    def _toggle(self):
        if not self._recording:
            self._recording = True
            self._btn.setText("  ⏹  STOP RECORDING")
            self._set_recording_style()
            self._dot.show()
            self._blink_timer.start(600)
            self.record_started.emit()
        else:
            self._recording = False
            self._btn.setText("  ⏺  START RECORDING")
            self._set_idle_style()
            self._dot.hide()
            self._blink_timer.stop()
            self._counter.setText("")
            self.record_stopped.emit()

    def update_row_count(self, count: int):
        if self._recording:
            self._counter.setText(f"{count} rows saved")

    def _blink(self):
        self._blink_state = not self._blink_state
        self._dot.setStyleSheet(
            f"color: {'#ef4444' if self._blink_state else 'transparent'}; font-size: 16px;"
        )

    def _set_idle_style(self):
        self._btn.setStyleSheet("""
            QPushButton {
                background-color: #0ea5e9;
                color: white;
                border: none;
                border-radius: 6px;
                font-size: 12px;
                font-weight: 700;
                letter-spacing: 0.8px;
                padding: 10px 20px;
            }
            QPushButton:hover {
                background-color: #0284c7;
            }
            QPushButton:pressed {
                background-color: #0369a1;
            }
        """)

    def _set_recording_style(self):
        self._btn.setStyleSheet("""
            QPushButton {
                background-color: #ef4444;
                color: white;
                border: none;
                border-radius: 6px;
                font-size: 12px;
                font-weight: 700;
                letter-spacing: 0.8px;
                padding: 10px 20px;
            }
            QPushButton:hover {
                background-color: #dc2626;
            }
            QPushButton:pressed {
                background-color: #b91c1c;
            }
        """)

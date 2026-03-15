"""
Main Window
Assembles all widgets and connects the data pipeline.
"""
import logging
from datetime import datetime
from pathlib import Path

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QFrame, QSizePolicy
)
from PyQt6.QtCore    import QTimer, Qt
from PyQt6.QtGui     import QFont

from core.data_model  import TempReading
from core.stats_engine import StatsEngine
from core.csv_recorder import CSVRecorder

from ui.plot_widget   import TempPlotWidget
from ui.led_widget    import LEDWidget
from ui.stats_table   import StatsTable
from ui.record_button import RecordButton

logger = logging.getLogger(__name__)

ALERT_THRESHOLD = 45.0


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Temperature Monitor — Industrial Dashboard")
        self.setMinimumSize(1050, 700)
        self.resize(1200, 780)

        self.data_source  = None
        self.stats        = StatsEngine()
        self.recorder     = CSVRecorder()
        self.latest_temp  = 0.0

        self._build_ui()
        self._apply_stylesheet()

        # UI refresh at 10 Hz
        self.ui_timer = QTimer()
        self.ui_timer.timeout.connect(self._refresh_ui)

        logger.info("MainWindow ready")

    # ================================================================== #
    #  Public                                                              #
    # ================================================================== #
    def set_data_source(self, source):
        self.data_source = source
        source.data_received.connect(self._on_data)
        source.connection_status.connect(self._on_connection)
        if hasattr(source, 'start'):
            source.start()
        self.ui_timer.start(100)

    # ================================================================== #
    #  UI construction                                                     #
    # ================================================================== #
    def _build_ui(self):
        root = QWidget()
        root.setObjectName("Root")
        self.setCentralWidget(root)

        outer = QVBoxLayout(root)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # ── Header bar ────────────────────────────────────────────────
        outer.addWidget(self._make_header())

        # ── Body ──────────────────────────────────────────────────────
        body = QHBoxLayout()
        body.setContentsMargins(20, 20, 20, 20)
        body.setSpacing(20)
        outer.addLayout(body)

        # Left column
        left = QVBoxLayout()
        left.setSpacing(16)
        body.addLayout(left, stretch=3)

        # Big value card
        left.addWidget(self._make_value_card())

        # Plot card
        left.addWidget(self._make_plot_card(), stretch=1)

        # Record row
        left.addWidget(self._make_record_row())

        # Right column
        right = QVBoxLayout()
        right.setSpacing(16)
        body.addLayout(right, stretch=1)

        # LED
        right.addWidget(self._make_led_card(), alignment=Qt.AlignmentFlag.AlignHCenter)

        # Stats
        right.addWidget(self._make_stats_card())

        # Connection status
        right.addWidget(self._make_conn_card())

        right.addStretch()

        # ── Footer ────────────────────────────────────────────────────
        outer.addWidget(self._make_footer())

    # ------------------------------------------------------------------ #
    def _make_header(self):
        bar = QFrame()
        bar.setObjectName("HeaderBar")
        bar.setFixedHeight(56)

        hl = QHBoxLayout(bar)
        hl.setContentsMargins(24, 0, 24, 0)

        title = QLabel("⚙  TEMPERATURE MONITOR")
        title.setObjectName("HeaderTitle")
        hl.addWidget(title)
        hl.addStretch()

        self.clock_label = QLabel()
        self.clock_label.setObjectName("HeaderClock")
        hl.addWidget(self.clock_label)

        # Update clock every second
        clock_timer = QTimer(self)
        clock_timer.timeout.connect(self._tick_clock)
        clock_timer.start(1000)
        self._tick_clock()

        return bar

    def _make_value_card(self):
        card = QFrame()
        card.setObjectName("Card")
        card.setFixedHeight(140)

        hl = QHBoxLayout(card)
        hl.setContentsMargins(28, 16, 28, 16)

        # Left: label + value
        vl = QVBoxLayout()
        lbl = QLabel("CURRENT TEMPERATURE")
        lbl.setObjectName("CardCaption")
        vl.addWidget(lbl)

        self.temp_value = QLabel("--.-")
        self.temp_value.setObjectName("TempValue")
        vl.addWidget(self.temp_value)

        hl.addLayout(vl)
        hl.addStretch()

        # Right: unit badge
        unit = QLabel("°C")
        unit.setObjectName("UnitBadge")
        hl.addWidget(unit, alignment=Qt.AlignmentFlag.AlignBottom)

        return card

    def _make_plot_card(self):
        card = QFrame()
        card.setObjectName("Card")

        vl = QVBoxLayout(card)
        vl.setContentsMargins(20, 14, 20, 14)
        vl.setSpacing(8)

        cap = QLabel("LIVE TEMPERATURE SIGNAL")
        cap.setObjectName("CardCaption")
        vl.addWidget(cap)

        self.plot = TempPlotWidget()
        vl.addWidget(self.plot)

        return card

    def _make_record_row(self):
        row = QFrame()
        row.setObjectName("RecordRow")
        row.setFixedHeight(56)

        hl = QHBoxLayout(row)
        hl.setContentsMargins(20, 0, 20, 0)

        self.rec_btn = RecordButton()
        self.rec_btn.record_started.connect(self._start_recording)
        self.rec_btn.record_stopped.connect(self._stop_recording)
        hl.addWidget(self.rec_btn)

        hl.addStretch()

        self.rec_path_label = QLabel("")
        self.rec_path_label.setObjectName("PathLabel")
        self.rec_path_label.setWordWrap(False)
        hl.addWidget(self.rec_path_label)

        return row

    def _make_led_card(self):
        card = QFrame()
        card.setObjectName("Card")
        card.setFixedSize(160, 170)

        vl = QVBoxLayout(card)
        vl.setContentsMargins(12, 12, 12, 12)
        vl.setAlignment(Qt.AlignmentFlag.AlignCenter)

        cap = QLabel("ALERT STATUS")
        cap.setObjectName("CardCaption")
        cap.setAlignment(Qt.AlignmentFlag.AlignCenter)
        vl.addWidget(cap)

        self.led = LEDWidget()
        vl.addWidget(self.led, alignment=Qt.AlignmentFlag.AlignHCenter)

        return card

    def _make_stats_card(self):
        card = QFrame()
        card.setObjectName("Card")

        vl = QVBoxLayout(card)
        vl.setContentsMargins(16, 14, 16, 14)
        vl.setSpacing(8)

        cap = QLabel("STATISTICS")
        cap.setObjectName("CardCaption")
        vl.addWidget(cap)

        self.stats_table = StatsTable()
        vl.addWidget(self.stats_table)

        return card

    def _make_conn_card(self):
        card = QFrame()
        card.setObjectName("Card")
        card.setFixedHeight(54)

        hl = QHBoxLayout(card)
        hl.setContentsMargins(16, 0, 16, 0)

        dot = QFrame()
        dot.setObjectName("ConnDot")
        dot.setFixedSize(10, 10)
        hl.addWidget(dot)

        self.conn_label = QLabel("Connecting…")
        self.conn_label.setObjectName("ConnLabel")
        hl.addWidget(self.conn_label)

        hl.addStretch()

        return card

    def _make_footer(self):
        bar = QFrame()
        bar.setObjectName("Footer")
        bar.setFixedHeight(32)

        hl = QHBoxLayout(bar)
        hl.setContentsMargins(24, 0, 24, 0)

        lbl = QLabel("Temperature Dashboard  ·  Embedded Systems Project v1.0")
        lbl.setObjectName("FooterText")
        hl.addWidget(lbl)
        hl.addStretch()

        return bar

    # ================================================================== #
    #  Slots                                                               #
    # ================================================================== #
    def _on_data(self, packet: dict):
        """Receive packet from any data source"""
        try:
            # MOCK_Data_2.py sends "Temp" (capital T) — also accept lowercase "temp"
            temp = float(packet.get("Temp", packet.get("temp", 0.0)))
            self.latest_temp = temp

            reading = TempReading(temp_c=temp)
            self.stats.update(temp)

            if self.recorder.is_recording:
                self.recorder.write(temp, reading.timestamp)
                self.rec_btn.update_row_count(self.recorder.row_count)

        except Exception as e:
            logger.error(f"Data error: {e}")

    def _on_connection(self, connected: bool, msg: str):
        self.conn_label.setText(msg)
        self.conn_label.setProperty("connected", connected)
        self.conn_label.style().unpolish(self.conn_label)
        self.conn_label.style().polish(self.conn_label)

    def _refresh_ui(self):
        """Update all widgets from latest_temp (called at 10 Hz)"""
        t = self.latest_temp

        # Big value
        color = "#dc2626" if t > ALERT_THRESHOLD else "#0ea5e9"
        self.temp_value.setStyleSheet(f"""
            QLabel {{
                font-size: 72px;
                font-weight: 800;
                color: {color};
                letter-spacing: -3px;
            }}
        """)
        self.temp_value.setText(f"{t:.1f}")

        # Plot
        self.plot.add_point(t)

        # LED
        self.led.update_state(t)

        # Stats
        self.stats_table.update_stats(
            self.stats.average,
            self.stats.minimum,
            self.stats.maximum
        )

    def _start_recording(self):
        path = self.recorder.start()
        self.rec_path_label.setText(f"Saving → {Path(path).name}")
        logger.info(f"Recording started: {path}")

    def _stop_recording(self):
        path = self.recorder.stop()
        self.rec_path_label.setText(f"Saved: {Path(path).name}")
        logger.info(f"Recording stopped: {path}")

    def _tick_clock(self):
        self.clock_label.setText(
            datetime.now().strftime("%a  %d %b %Y    %H:%M:%S")
        )

    # ================================================================== #
    def closeEvent(self, event):
        if self.recorder.is_recording:
            self.recorder.stop()
        if self.data_source and hasattr(self.data_source, 'stop'):
            self.data_source.stop()
        self.ui_timer.stop()
        event.accept()

    # ================================================================== #
    #  Stylesheet                                                          #
    # ================================================================== #
    def _apply_stylesheet(self):
        self.setStyleSheet("""
/* ── Global ──────────────────────────────────────────── */
QWidget#Root {
    background-color: #f1f5f9;
}

/* ── Header ──────────────────────────────────────────── */
QFrame#HeaderBar {
    background-color: #0f172a;
    border-bottom: 3px solid #0ea5e9;
}
QLabel#HeaderTitle {
    color: #f8fafc;
    font-size: 16px;
    font-weight: 800;
    letter-spacing: 1.5px;
    font-family: 'Consolas', 'Courier New', monospace;
}
QLabel#HeaderClock {
    color: #94a3b8;
    font-size: 12px;
    font-family: 'Consolas', 'Courier New', monospace;
}

/* ── Cards ───────────────────────────────────────────── */
QFrame#Card {
    background-color: #ffffff;
    border-radius: 10px;
    border: 1px solid #e2e8f0;
}
QLabel#CardCaption {
    color: #94a3b8;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1.4px;
}

/* ── Big temperature value ───────────────────────────── */
QLabel#TempValue {
    font-size: 72px;
    font-weight: 800;
    color: #0ea5e9;
    letter-spacing: -3px;
    font-family: 'Segoe UI', Arial, sans-serif;
}
QLabel#UnitBadge {
    font-size: 28px;
    font-weight: 700;
    color: #64748b;
    padding-bottom: 12px;
}

/* ── Record row ──────────────────────────────────────── */
QFrame#RecordRow {
    background-color: #ffffff;
    border-radius: 10px;
    border: 1px solid #e2e8f0;
}
QLabel#PathLabel {
    color: #64748b;
    font-size: 11px;
    font-family: 'Consolas', 'Courier New', monospace;
}

/* ── Connection card ─────────────────────────────────── */
QFrame#ConnDot {
    background-color: #22c55e;
    border-radius: 5px;
}
QLabel#ConnLabel {
    color: #475569;
    font-size: 12px;
}

/* ── Footer ──────────────────────────────────────────── */
QFrame#Footer {
    background-color: #0f172a;
    border-top: 1px solid #1e293b;
}
QLabel#FooterText {
    color: #475569;
    font-size: 10px;
    font-family: 'Consolas', 'Courier New', monospace;
}

/* ── Scrollbar ───────────────────────────────────────── */
QScrollBar:vertical {
    background: #f1f5f9;
    width: 10px;
    border-radius: 5px;
}
QScrollBar::handle:vertical {
    background: #cbd5e1;
    border-radius: 5px;
    min-height: 20px;
}
QScrollBar::handle:vertical:hover {
    background: #94a3b8;
}

/* ── ToolTip ─────────────────────────────────────────── */
QToolTip {
    background: #1e293b;
    color: #f8fafc;
    border: 1px solid #334155;
    border-radius: 4px;
    padding: 4px 8px;
    font-size: 12px;
}
        """)

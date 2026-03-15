"""
Stats Table Widget
Compact card showing Current Average / Min / Max temperature.
"""
from PyQt6.QtWidgets import QWidget, QGridLayout, QLabel, QFrame
from PyQt6.QtCore    import Qt


def _make_cell(text, style):
    lbl = QLabel(text)
    lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
    lbl.setStyleSheet(style)
    return lbl


class StatsTable(QWidget):
    """3-column stats panel: AVG · MIN · MAX"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("StatsTable")

        grid = QGridLayout(self)
        grid.setSpacing(0)
        grid.setContentsMargins(0, 0, 0, 0)

        header_style = """
            QLabel {
                background: #0ea5e9;
                color: white;
                font-size: 10px;
                font-weight: 700;
                letter-spacing: 1.2px;
                padding: 6px 4px;
                border: 1px solid #0284c7;
            }
        """
        value_style = """
            QLabel {
                background: #f1f5f9;
                color: #1e293b;
                font-size: 20px;
                font-weight: 700;
                padding: 10px 4px;
                border: 1px solid #cbd5e1;
            }
        """
        unit_style = """
            QLabel {
                background: #e2e8f0;
                color: #64748b;
                font-size: 10px;
                padding: 3px 4px;
                border: 1px solid #cbd5e1;
            }
        """

        for col, label in enumerate(["AVG", "MIN", "MAX"]):
            grid.addWidget(_make_cell(label, header_style), 0, col)

        self.avg_val = _make_cell("--", value_style)
        self.min_val = _make_cell("--", value_style)
        self.max_val = _make_cell("--", value_style)

        grid.addWidget(self.avg_val, 1, 0)
        grid.addWidget(self.min_val, 1, 1)
        grid.addWidget(self.max_val, 1, 2)

        for col in range(3):
            grid.addWidget(_make_cell("°C", unit_style), 2, col)

        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)
        grid.setColumnStretch(2, 1)

    def update_stats(self, avg: float, mn: float, mx: float):
        self.avg_val.setText(f"{avg:.1f}")
        self.min_val.setText(f"{mn:.1f}")
        self.max_val.setText(f"{mx:.1f}")

        # Colour MAX red if above threshold
        alert_color = "#dc2626" if mx > 45 else "#1e293b"
        self.max_val.setStyleSheet(f"""
            QLabel {{
                background: #f1f5f9;
                color: {alert_color};
                font-size: 20px;
                font-weight: 700;
                padding: 10px 4px;
                border: 1px solid #cbd5e1;
            }}
        """)

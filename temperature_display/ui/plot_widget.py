"""
Temperature Plot Widget
Live scrolling graph with -20 to 100 °C range,
colour-coded alert zones, and time axis.
"""
import pyqtgraph as pg
from collections import deque
from PyQt6.QtCore import Qt


class TempPlotWidget(pg.PlotWidget):
    """Real-time temperature plot — light industrial aesthetic"""

    ALERT_THRESHOLD = 45.0

    def __init__(self, history_seconds=12, update_rate_ms=100):
        super().__init__()

        self.max_points = int((history_seconds * 1000) / update_rate_ms)
        self.time_data  = deque(maxlen=self.max_points)
        self.temp_data  = deque(maxlen=self.max_points)
        self.t_counter  = 0

        self._setup_style()

        # Main curve — colour changes based on latest value
        self.curve_normal = self.plot(
            pen=pg.mkPen(color='#0ea5e9', width=2.5)
        )
        self.curve_alert = self.plot(
            pen=pg.mkPen(color='#ef4444', width=2.5)
        )

        self._add_zones()

    # ------------------------------------------------------------------ #
    def _setup_style(self):
        self.setBackground('#f8fafc')            # very light grey-white
        self.showGrid(x=True, y=True, alpha=0.25)

        axis_pen  = '#94a3b8'
        axis_text = '#475569'

        self.setLabel('bottom', 'Time', units='s', color=axis_text)
        self.setLabel('left',   'Temperature', units='°C', color=axis_text)

        for axis in ('bottom', 'left'):
            self.getAxis(axis).setPen(axis_pen)
            self.getAxis(axis).setTextPen(axis_text)

        self.setYRange(-20, 105, padding=0)
        self.enableAutoRange(axis='y', enable=False)

    def _add_zones(self):
        # Normal zone (< 45°C) — subtle blue tint
        normal_region = pg.LinearRegionItem(
            values=[-20, self.ALERT_THRESHOLD],
            brush=pg.mkBrush(14, 165, 233, 12),
            movable=False
        )
        self.addItem(normal_region)

        # Alert zone (> 45°C) — subtle red tint
        alert_region = pg.LinearRegionItem(
            values=[self.ALERT_THRESHOLD, 105],
            brush=pg.mkBrush(239, 68, 68, 18),
            movable=False
        )
        self.addItem(alert_region)

        # Threshold line
        thresh_line = pg.InfiniteLine(
            pos=self.ALERT_THRESHOLD,
            angle=0,
            pen=pg.mkPen('#ef4444', width=1.5, style=Qt.PenStyle.DashLine),
            label='45 °C',
            labelOpts={'position': 0.04, 'color': '#ef4444'}
        )
        self.addItem(thresh_line)

    # ------------------------------------------------------------------ #
    def add_point(self, temp_c: float):
        self.t_counter += 1
        t = self.t_counter * 0.1          # 100ms ticks → seconds

        self.time_data.append(t)
        self.temp_data.append(temp_c)

        td = list(self.time_data)
        vd = list(self.temp_data)

        # Colour the curve based on latest value
        if temp_c > self.ALERT_THRESHOLD:
            self.curve_normal.setData([], [])
            self.curve_alert.setData(td, vd)
        else:
            self.curve_alert.setData([], [])
            self.curve_normal.setData(td, vd)

        # Scroll X
        if td:
            latest = td[-1]
            self.setXRange(max(0, latest - 12), latest, padding=0)

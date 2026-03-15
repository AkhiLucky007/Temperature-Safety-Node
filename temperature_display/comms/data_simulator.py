"""
Data Simulator — generates realistic temperature packets
Expected JSON format (matches MOCK_Data_2.py protocol):
    {"temp": 36.7}
"""
import math
import random
import logging
from PyQt6.QtCore import QTimer, QObject, pyqtSignal

logger = logging.getLogger(__name__)


class DataSimulator(QObject):
    data_received    = pyqtSignal(dict)
    connection_status = pyqtSignal(bool, str)

    def __init__(self, update_rate_ms=500):
        super().__init__()
        self.update_rate_ms = update_rate_ms
        self.timer = QTimer()
        self.timer.timeout.connect(self._generate)

        # Simulation state — walks through a realistic temperature cycle
        self._t = 0.0          # internal time counter
        self._base = 25.0      # baseline temp

    def start(self):
        self.timer.start(self.update_rate_ms)
        self.connection_status.emit(True, "Simulator Active")
        logger.info("Temperature simulator started")

    def stop(self):
        self.timer.stop()
        self.connection_status.emit(False, "Simulator Stopped")

    def _generate(self):
        self._t += 1

        # Slow sine wave (main cycle) + fast noise + occasional spikes
        slow  = 20 * math.sin(self._t / 20)          # ±20 °C wave
        noise = random.uniform(-1.5, 1.5)
        spike = random.choice([0]*15 + [random.uniform(30, 55)])  # rare spike

        temp = self._base + slow + noise + spike
        temp = round(max(-20.0, min(100.0, temp)), 1)

        self.data_received.emit({"Temp": temp})

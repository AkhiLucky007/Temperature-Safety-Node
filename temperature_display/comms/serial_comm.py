"""Serial communication — reads JSON lines from ESP32/Arduino"""
import json
import logging
import serial
from PyQt6.QtCore import QThread, pyqtSignal

logger = logging.getLogger(__name__)


class SerialComm(QThread):
    data_received    = pyqtSignal(dict)
    connection_status = pyqtSignal(bool, str)

    def __init__(self, port, baudrate=115200, timeout=1.0):
        super().__init__()
        self.port     = port
        self.baudrate = baudrate
        self.timeout  = timeout
        self.running  = False

    def run(self):
        self.running = True
        try:
            conn = serial.Serial(self.port, self.baudrate, timeout=self.timeout)
            self.connection_status.emit(True, f"Connected: {self.port}")
            while self.running:
                if conn.in_waiting:
                    line = conn.readline().decode('utf-8').strip()
                    if line:
                        try:
                            self.data_received.emit(json.loads(line))
                        except json.JSONDecodeError:
                            pass
        except serial.SerialException as e:
            self.connection_status.emit(False, str(e))
        finally:
            try:
                conn.close()
            except Exception:
                pass

    def stop(self):
        self.running = False
        self.wait()

"""
Temperature Dashboard - Main Entry Point
Industrial-grade real-time temperature monitoring system
"""
import sys
import logging
from pathlib import Path
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt
from ui.main_window import MainWindow
from comms.data_simulator import DataSimulator

# Setup logging
Path('logs').mkdir(exist_ok=True)
Path('recordings').mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    handlers=[
        logging.FileHandler('logs/app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def main():
    logger.info("Starting Temperature Dashboard")

    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setApplicationName("Temperature Dashboard")
    app.setOrganizationName("EmbeddedSystems")

    window = MainWindow()

    # Use simulator by default — swap for SerialComm / WiFiComm when hardware ready
    simulator = DataSimulator()
    window.set_data_source(simulator)

    window.show()
    logger.info("Window displayed")
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

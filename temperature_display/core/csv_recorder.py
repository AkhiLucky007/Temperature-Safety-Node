"""
Excel Recorder
Logs temperature readings to a timestamped Excel (.xlsx) file.
Rows where temp > 45 °C are automatically colored red.
"""

import logging
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import PatternFill

logger = logging.getLogger(__name__)

ALERT_THRESHOLD = 45.0


class CSVRecorder:
    """Writes temperature readings to Excel with red alert rows"""

    HEADER = ["Date", "Time", "Temperature_C", "Alert"]

    def __init__(self, output_dir="recordings"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

        self._wb = None
        self._ws = None
        self._path = None

        self.is_recording = False
        self.row_count = 0

        # Red fill for alert rows
        self._alert_fill = PatternFill(
            start_color="FF9999",
            end_color="FF9999",
            fill_type="solid"
        )

    # ------------------------------------------------------------------ #
    def start(self) -> str:
        """
        Open a new Excel file and begin recording.
        Returns the file path as a string.
        """
        if self.is_recording:
            return str(self._path)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self._path = self.output_dir / f"temp_log_{timestamp}.xlsx"

        self._wb = Workbook()
        self._ws = self._wb.active
        self._ws.title = "Temperature Log"

        # Write header
        self._ws.append(self.HEADER)

        self.is_recording = True
        self.row_count = 0

        logger.info(f"Recording started → {self._path}")
        return str(self._path)

    # ------------------------------------------------------------------ #
    def write(self, temp_c: float, timestamp: datetime):
        """Append one row to the Excel sheet"""
        if not self.is_recording or self._ws is None:
            return

        alert = "YES" if temp_c > ALERT_THRESHOLD else "NO"

        row_data = [
            timestamp.strftime("%Y-%m-%d"),
            timestamp.strftime("%H:%M:%S"),
            f"{temp_c:.1f}",
            alert,
        ]

        self._ws.append(row_data)
        self.row_count += 1

        # If alert → color entire row red
        if temp_c > ALERT_THRESHOLD:
            for cell in self._ws[self.row_count + 1]:  # +1 because header is row 1
                cell.fill = self._alert_fill

    # ------------------------------------------------------------------ #
    def stop(self) -> str:
        """Save and close the Excel file"""
        if not self.is_recording:
            return ""

        self._wb.save(self._path)

        self._wb = None
        self._ws = None
        self.is_recording = False

        logger.info(f"Recording stopped — {self.row_count} rows saved → {self._path}")
        return str(self._path)

    # ------------------------------------------------------------------ #
    @property
    def current_path(self) -> str:
        return str(self._path) if self._path else ""

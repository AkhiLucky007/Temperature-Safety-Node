"""Data model for a single temperature reading"""
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class TempReading:
    temp_c: float
    timestamp: datetime = field(default_factory=datetime.now)

    @property
    def is_alert(self) -> bool:
        return self.temp_c > 45.0

    @property
    def date_str(self) -> str:
        return self.timestamp.strftime("%Y-%m-%d")

    @property
    def time_str(self) -> str:
        return self.timestamp.strftime("%H:%M:%S")

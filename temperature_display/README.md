# Temperature Dashboard — Industrial Monitor

Real-time temperature monitoring with CSV recording, overheat alerting, and live statistics.

## Quick Start

```bash
pip install -r requirements.txt
python main.py
```

## Features

| Feature | Detail |
|---------|--------|
| Live graph | 12-second scrolling window, blue (normal) / red (alert) |
| Alert LED | Pulsing red LED + ALERT label when temp > 45 °C |
| Recording | Click button → saves CSV; click again → stops |
| CSV colouring | Rows with temp > 45 °C have "YES" in the Alert column |
| Stats table | Rolling average + global min / max |
| Clock | Live date/time in header |

## Data Protocol

Single-field JSON (one line per reading):
```json
{"temp": 36.7}
```

## Switching to Real Hardware

Edit `main.py`:
```python
# Replace simulator with:
from comms.serial_comm import SerialComm
serial = SerialComm(port="COM3", baudrate=115200)
window.set_data_source(serial)
```

## CSV Format

```
Date,Time,Temperature_C,Alert
2024-01-15,14:23:01,36.7,NO
2024-01-15,14:23:02,47.2,YES   ← temp > 45 °C
```

Files are saved to `recordings/temp_log_YYYYMMDD_HHMMSS.csv`

## Run Tests

```bash
python -m unittest tests/test_core.py
```

"""Unit tests — Stats Engine & CSV Recorder"""
import os, tempfile, unittest
from datetime import datetime
from core.stats_engine import StatsEngine
from core.csv_recorder import CSVRecorder


class TestStatsEngine(unittest.TestCase):

    def setUp(self):
        self.e = StatsEngine(window=5)

    def test_initial_values(self):
        self.assertEqual(self.e.average, 0.0)
        self.assertEqual(self.e.minimum, 0.0)
        self.assertEqual(self.e.maximum, 0.0)

    def test_single_update(self):
        self.e.update(30.0)
        self.assertEqual(self.e.average, 30.0)
        self.assertEqual(self.e.minimum, 30.0)
        self.assertEqual(self.e.maximum, 30.0)

    def test_multiple_updates(self):
        for v in [10.0, 20.0, 30.0]:
            self.e.update(v)
        self.assertEqual(self.e.average, 20.0)
        self.assertEqual(self.e.minimum, 10.0)
        self.assertEqual(self.e.maximum, 30.0)

    def test_negative_temps(self):
        self.e.update(-10.0)
        self.e.update(0.0)
        self.assertEqual(self.e.minimum, -10.0)


class TestCSVRecorder(unittest.TestCase):

    def setUp(self):
        self.tmpdir = tempfile.mkdtemp()
        self.rec = CSVRecorder(output_dir=self.tmpdir)

    def test_start_stop_creates_file(self):
        path = self.rec.start()
        self.assertTrue(self.rec.is_recording)
        self.rec.write(25.0, datetime.now())
        self.rec.stop()
        self.assertFalse(self.rec.is_recording)
        self.assertTrue(os.path.exists(path))

    def test_alert_flag_written(self):
        path = self.rec.start()
        self.rec.write(50.0, datetime.now())   # above threshold
        self.rec.write(30.0, datetime.now())   # below threshold
        self.rec.stop()

        with open(path, 'r') as f:
            lines = f.readlines()

        self.assertIn("YES", lines[1])   # row 1 is alert
        self.assertIn("NO",  lines[2])   # row 2 is normal

    def test_row_count(self):
        self.rec.start()
        for i in range(5):
            self.rec.write(float(i * 10), datetime.now())
        self.assertEqual(self.rec.row_count, 5)
        self.rec.stop()


if __name__ == '__main__':
    unittest.main()

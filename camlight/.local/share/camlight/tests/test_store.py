import tempfile
import unittest
from pathlib import Path

from camlight.device import EXPOSURE_AUTO, EXPOSURE_MANUAL, Control, Device
from camlight.store import AFTERNOON, NORMAL, Store

CONTROLS = {
    "auto_exposure": Control(0, 3, 3),
    "exposure": Control(1, 5000, 157),
    "backlight": Control(0, 8, 3),
    "gamma": Control(72, 500, 100),
}
CURRENT = {"auto_exposure": 3, "exposure": 157, "backlight": 3, "gamma": 100}


class StoreTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "nested" / "state.json"
        self.store = Store(self.path)
        self.store.seed("cam", CURRENT, CONTROLS)

    def test_first_run_keeps_the_current_picture(self):
        self.assertEqual(self.store.active("cam"), NORMAL)
        self.assertEqual(self.store.values("cam"), CURRENT)

    def test_afternoon_is_brighter(self):
        self.store.activate("cam", AFTERNOON)
        values = self.store.values("cam")
        self.assertEqual(values["backlight"], 8)
        self.assertEqual(values["gamma"], 200)

    def test_edits_stay_in_their_preset_and_survive_reload(self):
        self.store.activate("cam", AFTERNOON)
        self.store.values("cam")["gamma"] = 260
        self.store.save()
        again = Store(self.path)
        self.assertEqual(again.values("cam")["gamma"], 260)
        again.activate("cam", NORMAL)
        self.assertEqual(again.values("cam")["gamma"], 100)

    def test_restore_only_touches_the_active_preset(self):
        self.store.values("cam")["gamma"] = 400
        self.store.restore("cam")
        self.assertEqual(self.store.values("cam"), CURRENT)

    def test_broken_file_starts_clean(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text("{oops")
        self.assertFalse(Store(self.path).knows("cam"))


class RecordingDevice(Device):
    def __init__(self):
        self.controls = CONTROLS
        self.fd = None
        self.written = []

    def write(self, name, value):
        self.written.append((name, value))


class ApplyTest(unittest.TestCase):
    def test_auto_skips_the_exposure_time(self):
        device = RecordingDevice()
        device.apply({"exposure": 300, "auto_exposure": EXPOSURE_AUTO})
        self.assertEqual(device.written, [("auto_exposure", EXPOSURE_AUTO)])

    def test_manual_is_set_before_the_exposure_time(self):
        device = RecordingDevice()
        device.apply({"exposure": 300, "auto_exposure": EXPOSURE_MANUAL})
        self.assertEqual(device.written, [("auto_exposure", 1), ("exposure", 300)])


if __name__ == "__main__":
    unittest.main()

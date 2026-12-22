import json
import os
from pathlib import Path

NORMAL = "normal"
AFTERNOON = "tarde"
PRESETS = {NORMAL: "Normal", AFTERNOON: "Tarde"}

AFTERNOON_LIFT = {"backlight": 1.0, "gamma": 0.25}
AFTERNOON_EXPOSURE = 300


def default_path():
    base = os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config"
    return Path(base) / "camlight" / "state.json"


def afternoon_from(normal, controls):
    values = dict(normal)
    for name, fraction in AFTERNOON_LIFT.items():
        if name in controls:
            control = controls[name]
            target = round(control.default + (control.maximum - control.default) * fraction)
            values[name] = max(values.get(name, target), target)
    if "exposure" in controls:
        values["exposure"] = min(AFTERNOON_EXPOSURE, controls["exposure"].maximum)
    return values


class Store:
    def __init__(self, path=None):
        self.path = Path(path) if path else default_path()
        try:
            self.data = json.loads(self.path.read_text())
        except (OSError, ValueError):
            self.data = {}
        self.data.setdefault("cameras", {})

    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(".tmp")
        temporary.write_text(json.dumps(self.data, indent=2))
        temporary.replace(self.path)

    def knows(self, key):
        return key in self.data["cameras"]

    def seed(self, key, current, controls):
        presets = {NORMAL: dict(current), AFTERNOON: afternoon_from(current, controls)}
        self.data["cameras"][key] = {
            "active": NORMAL,
            "presets": presets,
            "originals": {name: dict(values) for name, values in presets.items()},
        }

    def active(self, key):
        return self.data["cameras"][key]["active"]

    def activate(self, key, preset):
        self.data["cameras"][key]["active"] = preset

    def values(self, key):
        camera = self.data["cameras"][key]
        return camera["presets"][camera["active"]]

    def restore(self, key):
        camera = self.data["cameras"][key]
        camera["presets"][camera["active"]] = dict(camera["originals"][camera["active"]])

    @property
    def last_camera(self):
        return self.data.get("last_camera")

    @last_camera.setter
    def last_camera(self, key):
        self.data["last_camera"] = key

import errno
import fcntl
import os
import struct
import time
from dataclasses import dataclass
from pathlib import Path

BY_ID = Path("/dev/v4l/by-id")
SUFFIX = "-video-index0"

VIDIOC_QUERYCTRL = 0xC0445624
VIDIOC_G_CTRL = 0xC008561B
VIDIOC_S_CTRL = 0xC008561C
QUERY_FORMAT = "II32siiiiI8x"
FLAG_DISABLED = 0x0001

CONTROL_IDS = {
    "auto_exposure": 0x9A0901,
    "exposure": 0x9A0902,
    "backlight": 0x98091C,
    "gamma": 0x980910,
    "brightness": 0x980900,
    "contrast": 0x980901,
}

EXPOSURE_MANUAL = 1
EXPOSURE_AUTO = 3


@dataclass(frozen=True)
class Control:
    minimum: int
    maximum: int
    default: int


@dataclass(frozen=True)
class Camera:
    key: str
    name: str
    path: str


def list_cameras():
    if not BY_ID.is_dir():
        return []
    cameras = []
    for link in sorted(BY_ID.glob(f"*{SUFFIX}")):
        node = link.resolve()
        label = Path("/sys/class/video4linux") / node.name / "name"
        try:
            name = label.read_text().split(":")[0].strip()
        except OSError:
            continue
        cameras.append(Camera(link.name.removesuffix(SUFFIX), name, str(link)))
    return cameras


class Device:
    def __init__(self, path):
        self.fd = os.open(path, os.O_RDWR | os.O_NONBLOCK | os.O_CLOEXEC)
        self.controls = {}
        for name, control_id in CONTROL_IDS.items():
            control = self._query(control_id)
            if control:
                self.controls[name] = control

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()

    def close(self):
        if self.fd is not None:
            os.close(self.fd)
            self.fd = None

    def _query(self, control_id):
        buffer = bytearray(struct.pack(QUERY_FORMAT, control_id, 0, b"", 0, 0, 0, 0, 0))
        try:
            fcntl.ioctl(self.fd, VIDIOC_QUERYCTRL, buffer)
        except OSError as error:
            if error.errno == errno.EINVAL:
                return None
            raise
        _, _, _, minimum, maximum, _, default, flags = struct.unpack(QUERY_FORMAT, buffer)
        if flags & FLAG_DISABLED or minimum == maximum:
            return None
        return Control(minimum, maximum, default)

    def read(self, name):
        buffer = bytearray(struct.pack("Ii", CONTROL_IDS[name], 0))
        fcntl.ioctl(self.fd, VIDIOC_G_CTRL, buffer)
        return struct.unpack("Ii", buffer)[1]

    def read_all(self):
        return {name: self.read(name) for name in self.controls}

    def write(self, name, value):
        control = self.controls[name]
        value = max(control.minimum, min(control.maximum, int(value)))
        fcntl.ioctl(self.fd, VIDIOC_S_CTRL, struct.pack("Ii", CONTROL_IDS[name], value))

    def apply(self, values):
        for name in CONTROL_IDS:
            if name not in values or name not in self.controls:
                continue
            if name == "exposure" and values.get("auto_exposure") != EXPOSURE_MANUAL:
                continue
            self.write(name, values[name])


def apply_with_retry(path, values, attempts=5, delay=0.5):
    for attempt in range(attempts):
        try:
            with Device(path) as device:
                device.apply(values)
            return True
        except OSError:
            if attempt + 1 < attempts:
                time.sleep(delay)
    return False

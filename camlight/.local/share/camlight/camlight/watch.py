from gi.repository import Gio, GLib

from .device import apply_with_retry, list_cameras
from .store import Store


def apply_saved():
    store = Store()
    for camera in list_cameras():
        if store.knows(camera.key):
            apply_with_retry(camera.path, store.values(camera.key))


def run():
    pending = {"source": 0}

    def settle():
        pending["source"] = 0
        apply_saved()
        return GLib.SOURCE_REMOVE

    def on_change(_monitor, file, _other, event):
        if event != Gio.FileMonitorEvent.CREATED:
            return
        if not file.get_basename().startswith("video"):
            return
        if pending["source"]:
            GLib.source_remove(pending["source"])
        pending["source"] = GLib.timeout_add(1500, settle)

    monitor = Gio.File.new_for_path("/dev").monitor_directory(Gio.FileMonitorFlags.NONE, None)
    monitor.connect("changed", on_change)
    apply_saved()
    GLib.MainLoop().run()

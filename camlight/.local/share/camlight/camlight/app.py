import math
import sys

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")

from gi.repository import Adw, Gdk, Gio, GLib, Gtk

from .device import EXPOSURE_AUTO, EXPOSURE_MANUAL, Device, list_cameras
from .store import PRESETS, Store

APP_ID = "io.github.ricardoraposo.Camlight"
EXPOSURE_FLOOR = 10
EXPOSURE_CEILING = 1000
SMOOTH_LIMIT = 333
WRITE_DELAY_MS = 40
SAVE_DELAY_MS = 400

SLIDERS = [
    ("exposure", "Exposição"),
    ("backlight", "Compensar contraluz"),
    ("gamma", "Clarear sombras"),
    ("brightness", "Brilho"),
    ("contrast", "Contraste"),
]


def format_exposure(value):
    return f"1/{round(10000 / value)} s"


class SliderRow(Gtk.Box):
    def __init__(self, name, label, control, on_change):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        self.name = name
        self.logarithmic = name == "exposure"
        self.on_change = on_change
        self.loading = False
        if self.logarithmic:
            low = math.log2(max(control.minimum, EXPOSURE_FLOOR))
            high = math.log2(min(control.maximum, EXPOSURE_CEILING))
            step = (high - low) / 60
        else:
            low, high = control.minimum, control.maximum
            step = max(1, round((high - low) / 60))

        header = Gtk.Box(spacing=12)
        title = Gtk.Label(label=label, xalign=0, hexpand=True)
        self.readout = Gtk.Label(xalign=1)
        self.readout.add_css_class("dim-label")
        self.readout.add_css_class("numeric")
        header.append(title)
        header.append(self.readout)

        self.scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, low, high, step)
        self.scale.set_draw_value(False)
        self.scale.set_hexpand(True)
        if not self.logarithmic:
            self.scale.set_round_digits(0)
        self.scale.update_property([Gtk.AccessibleProperty.LABEL], [label])
        self.scale.connect("value-changed", self._changed)
        self.append(header)
        self.append(self.scale)

    @property
    def value(self):
        raw = self.scale.get_value()
        return round(2**raw) if self.logarithmic else round(raw)

    def load(self, value):
        self.loading = True
        self.scale.set_value(math.log2(max(1, value)) if self.logarithmic else value)
        self._describe()
        self.loading = False

    def _describe(self):
        value = self.value
        self.readout.set_label(format_exposure(value) if self.logarithmic else str(value))

    def _changed(self, _scale):
        self._describe()
        if not self.loading:
            self.on_change(self.name, self.value)


class Window(Adw.ApplicationWindow):
    def __init__(self, app, store):
        super().__init__(application=app, title="Luz da câmera", resizable=False)
        self.set_default_size(380, -1)
        self.store = store
        self.camera = None
        self.device = None
        self.rows = {}
        self.dirty = {}
        self.write_source = 0
        self.save_source = 0
        self.loading = False

        self.toasts = Adw.ToastOverlay()
        toolbar = Adw.ToolbarView(content=self.toasts)
        header = Adw.HeaderBar()
        self.restore_button = Gtk.Button(
            icon_name="edit-undo-symbolic", tooltip_text="Voltar aos valores originais do modo"
        )
        self.restore_button.update_property(
            [Gtk.AccessibleProperty.LABEL], ["Voltar aos valores originais do modo"]
        )
        self.restore_button.connect("clicked", self._restore)
        header.pack_start(self.restore_button)
        toolbar.add_top_bar(header)
        self.set_content(toolbar)

        keys = Gtk.EventControllerKey()
        keys.connect("key-pressed", self._key)
        self.add_controller(keys)
        self.connect("close-request", self._closing)

        self.monitor = Gio.File.new_for_path("/dev").monitor_directory(
            Gio.FileMonitorFlags.NONE, None
        )
        self.monitor.connect("changed", self._devices_changed)
        self.rescan_source = 0
        self.rescan()

    def _key(self, _controller, keyval, _code, _state):
        if keyval == Gdk.KEY_Escape:
            self.close()
            return True
        return False

    def _devices_changed(self, _monitor, file, _other, event):
        if event not in (Gio.FileMonitorEvent.CREATED, Gio.FileMonitorEvent.DELETED):
            return
        if not file.get_basename().startswith("video"):
            return
        if self.rescan_source:
            GLib.source_remove(self.rescan_source)
        self.rescan_source = GLib.timeout_add(2000, self._rescan_later)

    def _rescan_later(self):
        self.rescan_source = 0
        self.rescan()
        return GLib.SOURCE_REMOVE

    def rescan(self):
        self._flush()
        self._release()
        self.cameras = list_cameras()
        if not self.cameras:
            self._show_empty("Nenhuma câmera encontrada", "Conecte a câmera e ela aparece aqui.")
            return
        self.select(preferred_camera(self.cameras, self.store))

    def select(self, camera):
        self._flush()
        self._release()
        try:
            self.device = Device(camera.path)
            prepare(self.store, camera, self.device)
        except OSError as error:
            self._release()
            self._show_empty("A câmera não respondeu", f"{camera.name}: {error.strerror}")
            return
        self.camera = camera
        self.store.last_camera = camera.key
        self._queue_save()
        self._build()

    def _release(self):
        if self.device:
            self.device.close()
        self.device = None
        self.camera = None

    def _show_empty(self, title, description):
        self.restore_button.set_sensitive(False)
        self.toasts.set_child(
            Adw.StatusPage(icon_name="camera-web-symbolic", title=title, description=description)
        )

    def _build(self):
        self.restore_button.set_sensitive(True)
        body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18)
        for side in ("start", "end", "bottom"):
            getattr(body, f"set_margin_{side}")(18)
        body.set_margin_top(6)

        if len(self.cameras) > 1:
            picker = Gtk.DropDown.new_from_strings([camera.name for camera in self.cameras])
            picker.set_selected(self.cameras.index(self.camera))
            picker.update_property([Gtk.AccessibleProperty.LABEL], ["Câmera"])
            picker.connect("notify::selected", self._camera_picked)
            body.append(picker)

        self.modes = Adw.ToggleGroup(homogeneous=True)
        for name, label in PRESETS.items():
            self.modes.add(Adw.Toggle(name=name, label=label))
        self.modes.connect("notify::active-name", self._mode_picked)
        body.append(self.modes)

        self.rows = {}
        if "auto_exposure" in self.device.controls:
            line = Gtk.Box(spacing=12)
            label = Gtk.Label(label="Exposição automática", xalign=0, hexpand=True)
            self.auto = Gtk.Switch(valign=Gtk.Align.CENTER)
            self.auto.update_property([Gtk.AccessibleProperty.LABEL], ["Exposição automática"])
            self.auto.connect("notify::active", self._auto_changed)
            line.append(label)
            line.append(self.auto)
            body.append(line)
        else:
            self.auto = None

        for name, label in SLIDERS:
            if name in self.device.controls:
                row = SliderRow(name, label, self.device.controls[name], self._changed)
                self.rows[name] = row
                body.append(row)
                if name == "exposure":
                    self.warning = Gtk.Label(
                        label="Acima de 1/30 s o vídeo pode perder fluidez.", xalign=0, wrap=True
                    )
                    self.warning.add_css_class("caption")
                    self.warning.add_css_class("warning")
                    body.append(self.warning)

        self.toasts.set_child(body)
        self.reload()

    def reload(self):
        self.loading = True
        values = self.store.values(self.camera.key)
        self.modes.set_active_name(self.store.active(self.camera.key))
        if self.auto:
            self.auto.set_active(values["auto_exposure"] != EXPOSURE_MANUAL)
        for name, row in self.rows.items():
            row.load(values[name])
        self.loading = False
        self._refresh_exposure()

    def _refresh_exposure(self):
        row = self.rows.get("exposure")
        if not row:
            return
        manual = not self.auto or not self.auto.get_active()
        row.set_visible(manual)
        self.warning.set_visible(manual and row.value > SMOOTH_LIMIT)

    def _camera_picked(self, picker, _param):
        self.select(self.cameras[picker.get_selected()])

    def _mode_picked(self, group, _param):
        if not self.loading:
            self.use_preset(group.get_active_name())

    def use_preset(self, preset):
        if not self.camera:
            return
        self._flush()
        self.store.activate(self.camera.key, preset)
        self._apply_all()

    def _restore(self, _button):
        self._flush()
        self.store.restore(self.camera.key)
        self._apply_all()

    def _apply_all(self):
        self.reload()
        self._queue_save()
        self._write(self.store.values(self.camera.key))

    def _auto_changed(self, switch, _param):
        if self.loading:
            return
        self._changed("auto_exposure", EXPOSURE_AUTO if switch.get_active() else EXPOSURE_MANUAL)
        if not switch.get_active() and "exposure" in self.rows:
            self._changed("exposure", self.rows["exposure"].value)

    def _changed(self, name, value):
        if self.loading:
            return
        self.store.values(self.camera.key)[name] = value
        self.dirty[name] = value
        self._refresh_exposure()
        self._queue_save()
        if not self.write_source:
            self.write_source = GLib.timeout_add(WRITE_DELAY_MS, self._write_dirty)

    def _write_dirty(self):
        self.write_source = 0
        self._send_dirty()
        return GLib.SOURCE_REMOVE

    def _send_dirty(self):
        if not self.dirty or not self.device:
            return
        changes, self.dirty = self.dirty, {}
        if "exposure" in changes:
            changes["auto_exposure"] = self.store.values(self.camera.key).get(
                "auto_exposure", EXPOSURE_MANUAL
            )
        self._write(changes)

    def _write(self, values):
        try:
            self.device.apply(values)
        except OSError as error:
            self.toasts.add_toast(Adw.Toast(title=f"A câmera recusou o ajuste: {error.strerror}"))

    def _queue_save(self):
        if not self.save_source:
            self.save_source = GLib.timeout_add(SAVE_DELAY_MS, self._save_later)

    def _save_later(self):
        self.save_source = 0
        self.store.save()
        return GLib.SOURCE_REMOVE

    def _flush(self):
        if self.write_source:
            GLib.source_remove(self.write_source)
            self.write_source = 0
        self._send_dirty()
        if self.save_source:
            GLib.source_remove(self.save_source)
            self.save_source = 0
            self.store.save()

    def _closing(self, _window):
        self._flush()
        if self.rescan_source:
            GLib.source_remove(self.rescan_source)
            self.rescan_source = 0
        self.monitor.cancel()
        self._release()
        return False


def preferred_camera(cameras, store):
    for camera in cameras:
        if camera.key == store.last_camera:
            return camera
    external = [camera for camera in cameras if "Integrated" not in camera.key]
    return (external or cameras)[0]


def prepare(store, camera, device):
    if store.knows(camera.key):
        device.apply(store.values(camera.key))
    else:
        store.seed(camera.key, device.read_all(), device.controls)


class App(Adw.Application):
    def __init__(self):
        super().__init__(
            application_id=APP_ID, flags=Gio.ApplicationFlags.HANDLES_COMMAND_LINE
        )
        self.window = None
        self.add_main_option(
            "preset", ord("p"), GLib.OptionFlags.NONE, GLib.OptionArg.STRING,
            "Aplica um modo sem abrir a janela: normal ou tarde", "MODO",
        )

    def do_command_line(self, command_line):
        options = command_line.get_options_dict()
        preset = options.lookup_value("preset", GLib.VariantType("s"))
        if preset:
            return self.apply_preset(preset.get_string(), command_line)
        self.toggle()
        return 0

    def toggle(self):
        if self.window:
            self.window.close()
            return
        self.window = Window(self, Store())
        self.window.connect("close-request", self._forget)
        self.window.present()

    def _forget(self, _window):
        self.window = None
        return False

    def apply_preset(self, preset, command_line):
        if preset not in PRESETS:
            command_line.printerr_literal(f"Modo desconhecido: {preset}. Use normal ou tarde.\n")
            return 2
        if self.window:
            self.window.use_preset(preset)
            return 0
        store = Store()
        cameras = list_cameras()
        if not cameras:
            command_line.printerr_literal("Nenhuma câmera encontrada.\n")
            return 1
        camera = preferred_camera(cameras, store)
        try:
            with Device(camera.path) as device:
                if not store.knows(camera.key):
                    store.seed(camera.key, device.read_all(), device.controls)
                store.activate(camera.key, preset)
                device.apply(store.values(camera.key))
        except OSError as error:
            command_line.printerr_literal(f"A câmera não respondeu: {error.strerror}\n")
            return 1
        store.save()
        return 0


def main():
    return App().run(sys.argv)

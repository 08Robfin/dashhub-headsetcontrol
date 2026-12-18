import asyncio
import json
import os
import shutil
import subprocess
from pathlib import Path

from dashhub.api import Plugin, action, field


# Match the CLI's driver name (device), not the USB product description.
# Source: Sapd/HeadsetControl@7821938, lib/devices/*::setSidetone.
SIDETONE_MODES = {
    "HyperX Cloud II Wireless (Kingston)": "switch",
    "HyperX Cloud 3": "switch",
    "HyperX Cloud III S Wireless": "switch",
    "HyperX Cloud Alpha S": "switch",
    "SteelSeries Arctis 7+": "three",
    "SteelSeries Arctis Nova 3": "three",
    "SteelSeries Arctis Nova 7": "three",
    "SteelSeries Arctis Nova Pro Wireless": "three",
    "SteelSeries Arctis Nova (5/5X)": "nova5",
    "Plantronics Voyager 8200 UC (BT600)": "poly",
    "Poly Voyager Focus 2 (BT700)": "poly",
    "Jabra Link 380 (paired headset)": "jabra",
    "Jabra Link 390 (paired headset)": "jabra",
    "Jabra Evolve2 65 Flex (USB)": "jabra",
    "Jabra Evolve3 75 (USB)": "jabra",
    "Sennheiser GSP 370": "gsp",
}

# These drivers truncate input * maximum / 128. Round up when inverting.
LINEAR_STEPS = {
    "SteelSeries Arctis Nova 3P Wireless": 10,
    "SteelSeries Arctis Nova Pro Omni": 10,
    "SteelSeries Arctis Pro Wireless": 9,
    "Lenovo Wireless VoIP Headset": 5,
    "HyperX Cloud Alpha 2 Wireless": 20,
    "Sony INZONE H5": 50,
    "Sony INZONE H9 II": 50,
}

LEVELS = {
    "switch": [0, 128],
    "three": [0, 40, 70, 128],
    "nova5": [0, 16, 27, 38, 49, 60, 71, 82, 93, 104, 128],
    "poly": [0, 64, 128],
    "jabra": [0, 10, 31, 52, 73, 94, 128],
    "gsp": [0] + [1 + (i * 127 + 9) // 10 for i in range(11)],
}


# HeadsetControl 4.4.0 driver settings, limited to the CLI's 0–90 minute range.
AUTO_OFF_PRESETS = {
    "Audeze Maxwell": [0, 5, 10, 15, 30, 45, 60, 90],
    "Audeze Maxwell 2": [0, 5, 10, 15, 30, 45, 60, 90],
    "Lenovo Wireless VoIP Headset": [0, 60],
    "Logitech G535": [0, 1, 2, 5, 10, 15, 30],
    "Sony INZONE H9 II": [0, 5, 15, 30, 60],
    "SteelSeries Arctis Nova 3P Wireless": [0, 1, 5, 10, 15, 30, 45, 60, 75, 90],
    "SteelSeries Arctis Nova Pro Wireless": [0, 1, 5, 10, 15, 30, 60],
    "SteelSeries Arctis Pro Wireless": list(range(0, 91, 10)),
    **{driver: list(range(0, 91, 5)) for driver, mode in SIDETONE_MODES.items() if mode == "jabra"},
}
AUTO_OFF_MAXIMUMS = {
    "HyperX Cloud II Wireless (Kingston)": 30,
    "ROCCAT Elo 7.1 Air": 60,
}


def auto_off_control(driver):
    return {"presets": AUTO_OFF_PRESETS.get(driver), "maximum": AUTO_OFF_MAXIMUMS.get(driver, 90)}


def sidetone_control(device, preference):
    driver = device.get("device")
    mode = SIDETONE_MODES.get(driver, "slider") if preference == "auto" else preference
    levels = LEVELS.get(mode)
    if preference == "auto" and driver in LINEAR_STEPS:
        maximum = LINEAR_STEPS[driver]
        levels = [(i * 128 + maximum - 1) // maximum for i in range(maximum + 1)]
    reading = device.get("sidetone") or {}
    current = reading.get("level") if isinstance(reading, dict) else None
    if type(current) is not int or not 0 <= current <= 128:
        current = None
    return {
        "mode": mode, "levels": levels, "current": current,
        "name": reading.get("name") if current is not None else None,
    }


def installed_executables():
    if os.name == "nt":
        for key in ("ProgramW6432", "ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"):
            root = os.environ.get(key)
            if not root or not Path(root).is_absolute():
                continue
            base = Path(root) / "Programs" if key == "LOCALAPPDATA" else Path(root)
            # CPack can append the version to the installation directory.
            for folder in [base / "HeadsetControl", *sorted(base.glob("headsetcontrol [0-9]*"), reverse=True)]:
                yield folder / "bin" / "headsetcontrol.exe"
                yield folder / "headsetcontrol.exe"
    else:
        yield Path("/opt/homebrew/bin/headsetcontrol")
        yield Path("/usr/local/bin/headsetcontrol")


def slider_fields(icon):
    # Keep the field names and values aligned with DashHub web/src/core/registry.ts.
    return [
        field("label", "headsetcontrol.text"),
        field("icon", "headsetcontrol.icon", kind="icon", default=icon),
        field("design", "headsetcontrol.style", kind="variant", default="fill",
              choices=[(key, "headsetcontrol." + key) for key in ("fill", "glass", "rail", "seg")]),
        field("direction", "headsetcontrol.direction", kind="select", default="auto",
              choices=[("auto", "headsetcontrol.shape"), ("v", "headsetcontrol.vertical"),
                       ("h", "headsetcontrol.horizontal")]),
        field("showValue", "headsetcontrol.show_value", kind="bool", default=True),
    ]


class HeadsetControl(Plugin):
    id = "headsetcontrol"
    name = "headsetcontrol.name"
    description = "headsetcontrol.description"
    icon = "headphones"
    interval = 30
    reads = ()
    settings = [
        field("sidetone_mode", "headsetcontrol.mode", kind="select", default="auto",
              choices=[(key, "headsetcontrol." + key) for key in ("auto", "switch", "three", "slider")]),
        field("executable", "headsetcontrol.executable", help="headsetcontrol.executable_help"),
    ]
    widgets = [
        dict(
            type="headsetcontrol.battery",
            label="headsetcontrol.battery",
            icon="battery",
            w=4,
            h=2,
            may=["headsetcontrol.read_battery"],
            fields=[field("display_name", "headsetcontrol.display_name",
                          help="headsetcontrol.display_name_help")],
        ),
        *[
            dict(type=f"headsetcontrol.{key}", label=f"headsetcontrol.{key}_widget",
                 icon=icon, w=4, h=2, fields=slider_fields(icon) if key != "lights" else [],
                 may=[f"headsetcontrol.{key}"])
            for key, icon in (("sidetone", "mic"), ("lights", "lightbulb"), ("auto_off", "timer"))
        ],
    ]

    async def start(self):
        self._lock = asyncio.Lock()
        self._status = None

    def status(self):
        return self._status

    def _executable(self):
        configured = (self.config.get("executable") or "").strip().strip('"')
        if configured:
            path = Path(os.path.expandvars(configured)).expanduser()
            if path.is_absolute() and path.is_file() and (
                os.name != "nt" or path.suffix.lower() == ".exe"
            ):
                return str(path)
            raise RuntimeError(self.t("headsetcontrol.invalid_path"))
        executable = shutil.which("headsetcontrol.exe" if os.name == "nt" else "headsetcontrol")
        if executable:
            return os.path.abspath(executable)
        for candidate in installed_executables():
            if candidate.is_file() and os.access(candidate, os.X_OK):
                return str(candidate)
        raise RuntimeError(self.t("headsetcontrol.install"))

    async def _query(self, executable, *arguments):
        try:
            result = await asyncio.to_thread(
                subprocess.run,
                [executable, *arguments, "-o", "json"],
                capture_output=True,
                stdin=subprocess.DEVNULL,
                encoding="utf-8-sig",
                errors="replace",
                timeout=10,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
            )
        except subprocess.TimeoutExpired as exc:
            raise RuntimeError(self.t("headsetcontrol.timeout")) from exc
        except OSError as exc:
            raise RuntimeError(self.t("headsetcontrol.cannot_run")) from exc
        try:
            payload = json.loads(result.stdout)
            devices = payload["devices"]
            if not isinstance(devices, list) or any(not isinstance(item, dict) for item in devices):
                raise ValueError
        except (ValueError, KeyError, TypeError) as exc:
            raise RuntimeError(self.t("headsetcontrol.invalid_output")) from exc
        if result.returncode and devices:
            raise RuntimeError(self.t("headsetcontrol.command_failed"))
        return payload

    async def poll(self):
        async with self._lock:
            try:
                result = await self._query(self._executable(), "-b")
            except RuntimeError as exc:
                self._status = str(exc)
                self.publish({"status": "setup", "message": self._status, "battery_percent": None})
                return
            devices = result["devices"]
            self._status = None
            if len(devices) != 1:
                status = "multiple" if devices else "no_headset"
                self._status = self.t(f"headsetcontrol.{status}")
                self.publish({"status": status, "battery_percent": None})
                return

            device = devices[0]
            capabilities = device.get("capabilities")
            if not isinstance(capabilities, list):
                capabilities = None
            control = sidetone_control(device, self.config.get("sidetone_mode") or "auto")
            battery = device.get("battery") or {}
            raw_status = battery.get("status")
            level = battery.get("level")
            status = "unavailable"
            if raw_status == "BATTERY_CHARGING":
                status = "charging"
            elif raw_status == "BATTERY_AVAILABLE":
                status = "available"
            elif capabilities is not None and "CAP_BATTERY_STATUS" not in capabilities:
                status = "unsupported"
            percent = (
                level
                if status in {"available", "charging"} and type(level) is int and 0 <= level <= 100
                else None
            )
            if status == "available" and percent is None:
                status = "unavailable"
            self.publish({
                "capabilities": capabilities,
                "sidetone": control,
                "auto_off": auto_off_control(device.get("device")),
                "device_id": [device.get(key) for key in ("device", "id_vendor", "id_product")],
                "device": device.get("product") or device.get("device"),
                "battery_percent": percent,
                "charging": status == "charging",
                "status": status,
            })

    async def _set(self, flag, value, capability):
        async with self._lock:
            executable = self._executable()
            # Recheck after hot-plugging and for direct automation calls.
            devices = (await self._query(executable, "--capabilities"))["devices"]
            if len(devices) != 1:
                reason = "multiple" if devices else "no_headset"
                raise RuntimeError(self.t(f"headsetcontrol.{reason}"))
            caps = devices[0].get("capabilities")
            if not isinstance(caps, list):
                raise RuntimeError(self.t("headsetcontrol.unknown"))
            if capability not in caps:
                raise RuntimeError(self.t("headsetcontrol.not_supported"))
            if capability == "CAP_INACTIVE_TIME":
                timer = auto_off_control(devices[0].get("device"))
                presets = timer["presets"]
                if presets is not None and value not in presets:
                    choices = ", ".join(str(minutes) for minutes in presets)
                    nearest = min((n for n in presets if n > 0), key=lambda n: (abs(n - value), n))
                    raise ValueError(self.t("headsetcontrol.timer_presets_error", choices=choices, nearest=nearest))
                if value > timer["maximum"]:
                    raise ValueError(self.t("headsetcontrol.range_error", max=timer["maximum"]))
            result = await self._query(executable, flag, str(value))
            devices = result["devices"]
            if not devices:
                raise RuntimeError(self.t("headsetcontrol.no_headset"))
            if len(devices) != 1:
                raise RuntimeError(self.t("headsetcontrol.multiple"))
            outcome = next(
                (item for item in result.get("actions", []) if item.get("capability") == capability),
                {},
            )
            if outcome.get("status") != "success":
                errors = devices[0].get("errors") or {}
                detail = outcome.get("error_message") or next(iter(errors.values()), None)
                raise RuntimeError(detail or self.t("headsetcontrol.command_failed"))

            # Some drivers report the rounded timeout even on a successful write.
            reported = outcome.get("value")
            if capability == "CAP_INACTIVE_TIME" and type(reported) is int and reported != value:
                raise RuntimeError(self.t("headsetcontrol.timer_changed", actual=reported, wanted=value))

    def _whole_number(self, value, maximum):
        try:
            if not isinstance(value, bool):
                number = float(value)
                if 0 <= number <= maximum and number.is_integer():
                    return int(number)
        except (TypeError, ValueError, OverflowError):
            pass
        raise ValueError(self.t("headsetcontrol.range_error", max=maximum))

    @action("read_battery", "headsetcontrol.refresh")
    async def read_battery(self):
        await self.poll()

    @action("sidetone", "headsetcontrol.sidetone", fields=[
        field("level", "headsetcontrol.level", kind="range", min=0, max=128, step=1, default=64),
    ])
    async def sidetone(self, level=64):
        await self._set("-s", self._whole_number(level, 128), "CAP_SIDETONE")

    @action("lights", "headsetcontrol.lights", fields=[
        field("enabled", "headsetcontrol.enabled", kind="bool", default=True),
    ])
    async def lights(self, enabled=True):
        if not isinstance(enabled, bool):
            raise ValueError(self.t("headsetcontrol.boolean_error"))
        await self._set("-l", int(enabled), "CAP_LIGHTS")

    @action("auto_off", "headsetcontrol.auto_off", fields=[
        field("minutes", "headsetcontrol.minutes", kind="range", min=0, max=90, step=1, default=30),
    ])
    async def auto_off(self, minutes=30):
        await self._set("-i", self._whole_number(minutes, 90), "CAP_INACTIVE_TIME")

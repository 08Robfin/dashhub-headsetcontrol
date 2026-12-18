"""Run with PYTHONPATH=/path/to/DashHub/server python -m unittest discover -s tests."""
import unittest
from unittest.mock import AsyncMock, Mock, patch

from plugin import HeadsetControl


class BatteryTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.plugin = HeadsetControl(None, None)
        self.plugin.t = lambda key: key
        self.plugin.publish = Mock()
        await self.plugin.start()

    async def test_levels(self):
        self.plugin._executable = lambda: "headsetcontrol"
        for status, level, expected in [
            ("AVAILABLE", 0, 0), ("AVAILABLE", 73, 73), ("AVAILABLE", 101, None),
            ("CHARGING", 95, 95), ("CHARGING", -1, None),
        ]:
            device = {"battery": {"status": "BATTERY_" + status, "level": level}}
            self.plugin._query = AsyncMock(return_value={"devices": [device]})
            await self.plugin.poll()
            state = self.plugin.publish.call_args.args[0]
            self.assertEqual(state["battery_percent"], expected)
            self.assertEqual(state["charging"], status == "CHARGING")

    @patch("plugin.shutil.which", return_value=None)
    @patch("plugin.installed_executables", return_value=[])
    async def test_missing_cli(self, *_):
        await self.plugin.poll()
        self.plugin.publish.assert_called_once_with({
            "status": "setup", "message": "headsetcontrol.install", "battery_percent": None,
        })

    def test_widget_permissions(self):
        widgets = {w["type"]: w["may"] for w in self.plugin.widgets}
        for name in ("battery", "lights", "sidetone", "auto_off"):
            action = "read_battery" if name == "battery" else name
            self.assertEqual(widgets["headsetcontrol." + name], ["headsetcontrol." + action])

    async def test_automatic_and_manual_modes(self):
        self.plugin._executable = lambda: "headsetcontrol"
        for model, mode in [
            ("HyperX Cloud 3", "switch"),
            ("SteelSeries Arctis Nova 7", "three"),
            ("SteelSeries Arctis Nova (5/5X)", "nova5"),
            ("Other", "slider"),
        ]:
            device = {"device": model, "capabilities": ["CAP_SIDETONE"]}
            self.plugin._query = AsyncMock(return_value={"devices": [device]})
            await self.plugin.poll()
            state = self.plugin.publish.call_args.args[0]
            self.assertEqual(state["sidetone"]["mode"], mode)
            self.assertEqual(state["capabilities"], ["CAP_SIDETONE"])
            self.assertEqual(state["status"], "unsupported")
        self.plugin.config["sidetone_mode"] = "three"
        await self.plugin.poll()
        self.assertEqual(self.plugin.publish.call_args.args[0]["sidetone"]["mode"], "three")

    async def test_unsupported_lights_never_sent(self):
        self.plugin._executable = lambda: "headsetcontrol"
        self.plugin._query = AsyncMock(return_value={"devices": [{"capabilities": []}]})
        with self.assertRaisesRegex(RuntimeError, "not_supported"):
            await self.plugin.lights(True)
        self.plugin._query.assert_awaited_once_with("headsetcontrol", "--capabilities")

    async def test_supported_commands(self):
        self.plugin._executable = lambda: "headsetcontrol"
        for action, value, cap, flag, expected in [
            (self.plugin.lights, False, "CAP_LIGHTS", "-l", "0"),
            (self.plugin.sidetone, 70, "CAP_SIDETONE", "-s", "70"),
            (self.plugin.auto_off, 30, "CAP_INACTIVE_TIME", "-i", "30"),
        ]:
            payload = {"devices": [{"capabilities": [cap]}],
                       "actions": [{"capability": cap, "status": "success"}]}
            self.plugin._query = AsyncMock(return_value=payload)
            await action(value)
            self.plugin._query.assert_awaited_with("headsetcontrol", flag, expected)

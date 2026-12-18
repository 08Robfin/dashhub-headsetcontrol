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

"""Check the four widgets against the upstream supported-devices table.

PYTHONPATH=/path/to/DashHub/server:. python tests/check_devices.py /path/to/HeadsetControl/README.md
"""
import asyncio
import sys
from pathlib import Path
from unittest.mock import AsyncMock, Mock

from plugin import HeadsetControl


async def check(path):
    rows = [[cell.strip() for cell in line.split("|")[1:-1]]
            for line in Path(path).read_text().splitlines() if line.startswith("|")]
    header = rows[0]
    plugin = HeadsetControl(None, None)
    plugin._executable = lambda: "headsetcontrol"
    plugin.publish = Mock()
    await plugin.start()
    count = 0
    for row in rows[2:]:
        if len(row) != len(header) or row[0] == "HeadsetControl Test device":
            continue
        caps = [cap for name, cap in [
            ("battery", "CAP_BATTERY_STATUS"), ("sidetone", "CAP_SIDETONE"),
            ("lights", "CAP_LIGHTS"), ("inactive time", "CAP_INACTIVE_TIME"),
        ] if row[header.index(name)] in ("x", "r")]
        device = {"device": row[0], "capabilities": caps}
        if "CAP_BATTERY_STATUS" in caps:
            device["battery"] = {"status": "BATTERY_AVAILABLE", "level": 72}
        plugin._query = AsyncMock(return_value={"devices": [device]})
        await plugin.poll()
        state = plugin.publish.call_args.args[0]
        assert state["device"] == row[0] and state["capabilities"] == caps
        assert state["battery_percent"] == (72 if "battery" in device else None)
        levels = state["sidetone"]["levels"]
        if levels:
            assert sorted(set(levels)) == levels and levels[0] == 0 and levels[-1] == 128
        count += 1
    assert count > 0
    print(f"Checked {count} hardware entries using simulated CLI output")


if __name__ == "__main__":
    asyncio.run(check(sys.argv[1]))

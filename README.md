# HeadsetControl for DashHub

See your headset’s battery percentage and charging state on your DashHub screen. Drag any of four widgets from the HeadsetControl library onto your dashboard. Sidetone is how much of your own microphone you hear in the headset.

## Requirements

- DashHub 0.4.2 or later.
- [HeadsetControl 4.4 or later](https://github.com/Sapd/HeadsetControl/releases) on the computer running DashHub.
- One [supported headset](https://github.com/Sapd/HeadsetControl#supported-devices) connected to that computer. Available controls vary by model and operating system.

## Widgets

| Widget | What you can do |
| --- | --- |
| Headset battery | See the reported percentage, charging state and low battery indicator. Tap a reading to refresh or tap an error for help and Retry. |
| Sidetone | Use On/Off, numbered levels or a slider, depending on the headset. |
| Headset lights | Switch the lights on or off. |
| Auto-off | Slide to 0 (Off) or 1–90 minutes and tap Set. |

Sliders preview a requested value. Tap **Set** to send it. Numbered and On/Off buttons send immediately. These controls do not display the current hardware setting. Unsupported widgets show a message and disable their controls.

**Sidetone detection** uses the driver name from HeadsetControl and [driver mappings](https://github.com/Sapd/HeadsetControl/tree/7821938/lib/devices). HyperX Cloud 3, III S Wireless, II Wireless (Kingston) and Alpha S use On/Off. SteelSeries Arctis 7+, Nova 3, Nova 7 and Nova Pro Wireless use Off and levels 1–3. Nova (5/5X) uses a 0–10 slider. Other supported models use the CLI’s 0–128 scale, which can map several values to the same hardware step. Override this under **Extensions → HeadsetControl → Sidetone control** if needed. The override applies to the connected headset until you restore Automatic. Automations still use the CLI scale.

## Windows setup

If you see **Check HeadsetControl**, install [HeadsetControl](https://github.com/Sapd/HeadsetControl/releases) on the PC running DashHub. The extension does not include the program. Restart DashHub after installing. If automatic detection fails, find `headsetcontrol.exe` in File Explorer, right-click it, choose **Copy as path**, and paste that into **Extensions → HeadsetControl → HeadsetControl executable**. Save and retry on the dashboard.

To check a portable copy, open PowerShell in its folder and run `.\headsetcontrol.exe -b -o json`. If no level is reported, turn on the headset and check its USB receiver and model support. Some devices only report charging while plugged in.

## Install locally

1. Install [HeadsetControl 4.4 or later](https://github.com/Sapd/HeadsetControl/releases) on the computer running DashHub. On Windows, either the installer or the portable `headsetcontrol.exe` works. Use the [supported headset table](https://github.com/Sapd/HeadsetControl#supported-devices) to check the exact model and supported features.
2. Download `dashhub-headsetcontrol.zip` from the [latest release](https://github.com/08Robfin/dashhub-headsetcontrol/releases/latest). Extract it and put the `headsetcontrol` folder inside `%APPDATA%\com.dashhub.desktop\extensions` on Windows. On Linux use `~/.local/share/com.dashhub.desktop/extensions`. On macOS use `~/Library/Application Support/com.dashhub.desktop/extensions`.
3. Restart the DashHub server and enable **HeadsetControl** in **Editor → Extensions**. The package targets DashHub 0.4.2.
4. If automatic detection fails, enter its full executable path in the extension settings. For a portable Windows build, use the path to `headsetcontrol.exe`.
5. Add the **Headset battery** widget from the library. It updates roughly every 30 seconds while a screen is connected. Tap it to refresh.

## Add controls

Assign any of these actions to a DashHub button or automation.

| Action | Setting |
| --- | --- |
| Set headset sidetone | 0–128, where 0 turns sidetone off |
| Set headset lights | On or off |
| Set headset auto-off timer | 0–90 minutes, where 0 disables the timer |
| Refresh headset battery | Updates the battery tile |

The first version targets one supported headset at a time. Unplug other supported headset dongles if DashHub shows **Connect one supported headset at a time**. Individual controls depend on your headset. Some models report charging without giving a percentage. To check what HeadsetControl itself sees, run `headsetcontrol -b -o json` with the headset powered on and connected to the DashHub host.

## Privacy and data

The extension calls HeadsetControl on the DashHub computer. HeadsetControl reads the headset over its USB connection or wireless dongle. DashHub shares the headset name, battery percentage and charging status with connected screens. Use DashHub’s screen permissions to manage who can view the dashboard and run actions.

Your executable path is saved in DashHub’s extension settings. Button and automation settings are saved in your DashHub configuration. The extension makes no internet requests and uses no accounts, analytics or API keys.

## Credits

HeadsetControl is maintained by [Sapd and contributors](https://github.com/Sapd/HeadsetControl) and is available under [GPL-3.0](https://github.com/Sapd/HeadsetControl#license). This independent DashHub extension uses the separately installed HeadsetControl command-line program.

The DashHub extension is available under the [MIT License](LICENSE).

<p align="center"><img src="headsetcontrol-logo.svg" alt="HeadsetControl logo" width="96" height="96"></p>
<h1 align="center">HeadsetControl for DashHub</h1>
<p align="center">See your headset’s battery percentage and charging state on your DashHub screen. Drag any of four widgets from the HeadsetControl library onto your dashboard. Sidetone is how much of your own microphone you hear in the headset.</p>
<p align="center"><a href="https://github.com/08Robfin/dashhub-headsetcontrol/releases/latest/download/dashhub-headsetcontrol.zip">Download the extension ZIP</a> · <a href="#windows-setup">Windows setup</a> · <a href="#install-locally">Install locally</a></p>

## Screenshots

The screenshots show extension v0.2.1 running in DashHub 0.4.2 with HeadsetControl 4.4.0’s built-in test device. All four widgets come from the extension library.

![Dashboard showing battery, sidetone, headset lights and auto-off](docs/images/store-dashboard.png)

![DashHub editor showing the four widgets and sidetone style options](docs/images/store-editor.png)

## Requirements

- DashHub 0.4.2 or later.
- [HeadsetControl 4.4 or later](https://github.com/Sapd/HeadsetControl/releases) on the computer running DashHub.
- One [supported headset](https://github.com/Sapd/HeadsetControl#supported-devices) connected to that computer. Available controls vary by model and operating system.

## Widgets

| Widget | What you can do |
| --- | --- |
| Headset battery | See the reported percentage, charging state and low battery indicator. Tap a reading to refresh or tap an error for help and Retry. Set **Display name** on the widget to use a shorter label. Use **Appearance → Text size** to adjust the name and reading. |
| Sidetone | Use On/Off, numbered levels or a slider, depending on the headset. |
| Headset lights | Switch the lights on or off. |
| Auto-off | Choose a supported preset or drag within the driver’s timer range. Off disables automatic shutoff. |

Drag a slider and release to send one command. Buttons send immediately. **Current** is a headset reading. For sidetone, **Requested** is the last value you chose on this screen. For auto-off, **Command sent** means HeadsetControl reported a successful write. If the driver reports a different timeout, DashHub shows both values. The timer widget briefly shows **Command sent** after a successful write because the CLI does not read the current timer back. For sidetone and auto-off sliders, select the widget in the editor and open **Appearance** to choose Fill, Glass, Thin rail or Segments, change the icon and direction, or hide the value.

## Compatibility

Each widget checks the capabilities HeadsetControl reports, including on models unknown to this extension. Unsupported controls show a message. Headsets without battery reporting can still use their supported controls. Support varies by model, connection and operating system.

Sidetone uses [driver mappings](https://github.com/Sapd/HeadsetControl/tree/4.4.0/lib/devices) for known models. Examples include On/Off on HyperX Cloud 3, Off and levels 1–3 on SteelSeries Arctis Nova 7, and Low/Medium/High on Poly Voyager Focus 2 (BT700). Other drivers use stepped sliders or the standard 0–128 command range. Several slider positions may correspond to the same hardware step. Use **Extensions → HeadsetControl → Sidetone control** to override automatic selection. Automations use the command range directly.

Auto-off uses the same approach for drivers with verified presets or narrower limits. The Logitech G535, Arctis Nova Pro Wireless, Sony INZONE H9 II and other mapped models offer a list of supported choices. Drivers without a verified mapping use the CLI’s 0–90 minute range. For example, the Nova 7 driver passes the minutes directly to the headset and echoes the input. It exposes no list of firmware presets. HeadsetControl 4.4.0 rejects commands above 90 minutes, so longer hardware presets are unavailable through this extension.

The compatibility test uses simulated responses based on the [4.4.0 device table](https://github.com/Sapd/HeadsetControl/blob/4.4.0/README.md#supported-devices). It checks all 60 hardware entries. Physical devices have not been tested.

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
| Set headset auto-off timer | 0–90 minutes, subject to the connected model’s known presets and limits. Buttons and automations reject unsupported values before sending a command. A value of 0 disables auto-off. |
| Refresh headset battery | Updates the battery tile |

This extension targets one supported headset at a time. Unplug other supported headset dongles if DashHub shows **Connect one supported headset at a time**. Individual controls depend on your headset. Some models report charging without giving a percentage. To check what HeadsetControl itself sees, run `headsetcontrol -b -o json` with the headset powered on and connected to the DashHub host.

## Privacy and data

The extension calls HeadsetControl on the DashHub computer. HeadsetControl reads the headset over its USB connection or wireless dongle. DashHub shares the headset name, supported features, reported sidetone, battery percentage and charging status with connected screens. Use DashHub’s screen permissions to manage who can view the dashboard and run actions.

Your executable path is saved in DashHub’s extension settings. Button and automation settings are saved in your DashHub configuration. The extension makes no internet requests and uses no accounts, analytics or API keys.

## Credits

HeadsetControl is maintained by [Sapd and contributors](https://github.com/Sapd/HeadsetControl) and is available under [GPL-3.0](https://github.com/Sapd/HeadsetControl#license). This independent DashHub extension uses the separately installed HeadsetControl command-line program.

The DashHub extension is available under the [MIT License](LICENSE).

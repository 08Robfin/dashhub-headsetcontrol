# HeadsetControl for DashHub

See your headset’s battery percentage and charging state on your DashHub screen. Add DashHub buttons or automations for sidetone, lights and the auto-off timer. Sidetone is how much of your own microphone you hear in the headset.

## Requirements

- DashHub 0.4.2 or later.
- [HeadsetControl 4.4 or later](https://github.com/Sapd/HeadsetControl/releases) on the computer running DashHub.
- One [supported headset](https://github.com/Sapd/HeadsetControl#supported-devices) connected to that computer. Available controls vary by model and operating system.

## Battery tile previews

Dark and light examples use sample headset data.

| Dark | Light |
| --- | --- |
| ![Headset battery tile showing 78 percent](docs/images/battery-dark.png) | ![Headset battery tile showing 64 percent and charging](docs/images/battery-light.png) |

## Install locally

1. Install [HeadsetControl 4.4 or later](https://github.com/Sapd/HeadsetControl/releases) on the computer running DashHub. On Windows, either the installer or the portable `headsetcontrol.exe` works. Use the [supported headset table](https://github.com/Sapd/HeadsetControl#supported-devices) to check the exact model and supported features.
2. Download `dashhub-headsetcontrol.zip` from the [latest release](https://github.com/08Robfin/dashhub-headsetcontrol/releases/latest). Extract it and put the `headsetcontrol` folder inside `%APPDATA%\com.dashhub.desktop\extensions` on Windows. On Linux use `~/.local/share/com.dashhub.desktop/extensions`. On macOS use `~/Library/Application Support/com.dashhub.desktop/extensions`.
3. Restart the DashHub server and enable **HeadsetControl** in **Editor → Extensions**. The package targets DashHub 0.4.2.
4. If DashHub cannot find the CLI on PATH, enter its full executable path in the extension settings. For a portable Windows build, use the path to `headsetcontrol.exe`.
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

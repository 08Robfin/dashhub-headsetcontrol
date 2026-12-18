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
| Sidetone | Choose Off, 64 or 128. |
| Headset lights | Switch the lights on or off. |
| Auto-off | Disable the timer or choose 15 or 30 minutes. |

The control buttons send commands. They do not show the current hardware setting. For custom levels and times, use the actions below.

## Windows setup

If you see **Check HeadsetControl**, install [HeadsetControl](https://github.com/Sapd/HeadsetControl/releases) on the PC running DashHub. The extension does not include the program. Restart DashHub after installing. If automatic detection fails, find `headsetcontrol.exe` in File Explorer, right-click it, choose **Copy as path**, and paste that into **Extensions → HeadsetControl → HeadsetControl executable**. Save and retry on the dashboard.

To check a portable copy, open PowerShell in its folder and run `.\headsetcontrol.exe -b -o json`. If no level is reported, turn on the headset and check its USB receiver and model support. Some devices only report charging while plugged in.

## Earlier battery widget screenshots

These captures show the extension running in DashHub 0.4.2 with HeadsetControl’s built-in test headset. The battery tile and control buttons are rendered by DashHub. The buttons are examples you can add in the editor.

### Nest Hub dimensions (1024 × 600)

| Dark mode | Light mode |
| --- | --- |
| ![DashHub headset controls in dark mode at 1024 by 600](docs/images/battery-dark.png) | ![DashHub headset controls in light mode at 1024 by 600](docs/images/battery-light.png) |

### Phone portrait (390 × 844)

| Dark mode | Light mode |
| --- | --- |
| ![DashHub headset controls in dark mode on a portrait phone viewport](docs/images/phone-dark.png) | ![DashHub headset controls in light mode on a portrait phone viewport](docs/images/phone-light.png) |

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

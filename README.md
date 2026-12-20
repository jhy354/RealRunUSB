<p align="center">
  <img src="https://raw.githubusercontent.com/jhy354/READMEIMAGE/4e87c5ca7d7e6bdbc1731302823b97932e6acd10/RealRunUSB/icon.png" width="96" height="96" alt="RealRunUSB track and location pin">
</p>

<h1 align="center">RealRunUSB</h1>

<!-- badges:start -->
<p align="center">
  <a href="https://github.com/jhy354/RealRunUSB/releases/latest"><img alt="Latest release" src="https://img.shields.io/github/v/release/jhy354/RealRunUSB?style=flat-square"></a>
  <a href="https://github.com/jhy354/RealRunUSB/releases"><img alt="Release downloads" src="https://img.shields.io/github/downloads/jhy354/RealRunUSB/total?style=flat-square"></a>
  <a href="https://github.com/jhy354/RealRunUSB/stargazers"><img alt="GitHub stars" src="https://img.shields.io/github/stars/jhy354/RealRunUSB?style=flat-square"></a>
  <a href="https://github.com/jhy354/RealRunUSB/commits/master/"><img alt="Last commit" src="https://img.shields.io/github/last-commit/jhy354/RealRunUSB?style=flat-square"></a>
  <br>
  <a href="LICENSE"><img alt="License: GPL-3.0-or-later" src="https://img.shields.io/badge/license-GPL--3.0--or--later-287745?style=flat-square"></a>
  <a href="https://github.com/jhy354/RealRunUSB/releases/latest"><img alt="Windows x64" src="https://img.shields.io/badge/Windows-x64-0078D4?style=flat-square"></a>
  <a href="requirements.txt"><img alt="Python 3.11" src="https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square"></a>
  <a href="#compatibility"><img alt="iOS 17.4 to 26.x, 27 experimental" src="https://img.shields.io/badge/iOS-17.4%E2%80%9326.x%20%7C%2027%20experimental-59636e?style=flat-square"></a>
</p>
<!-- badges:end -->

**English** · [简体中文](README.zh-CN.md)

**[Download for Windows x64 · v2.0.3](https://github.com/jhy354/RealRunUSB/releases/download/v2.0.3/RealRunUSB-Windows-x64-v2.0.3.zip)** · [All releases](https://github.com/jhy354/RealRunUSB/releases) · [Route index (Chinese)](docs/ROUTES.md)

RealRunUSB is a Windows desktop app for testing location-based features on an authorized iPhone or iPad over USB. Draw a route or choose a local preset, then simulate movement along the route. The app does not generate steps, cadence or accelerometer readings.

RealRunUSB is a modified version of [iOSRealRun/iOSRealRun-cli-17](https://github.com/iOSRealRun/iOSRealRun-cli-17).

![Find a PKU route, run three laps, hold at the finish and request a location reset](https://raw.githubusercontent.com/jhy354/READMEIMAGE/0002d667d00cbf8405f5f5174a921950f2086459/RealRunUSB/demo-en.gif)

*Recorded in the app with simulated device status and accelerated lap progress.*

[Quick start](#quick-start) · [Compare tools](#comparison) · [Compatibility](#compatibility) · [Routes](#routes) · [Run and restore](#running) · [Development](#development) · [License](#license)

## Quick start

1. **Extract the entire ZIP** to a writable folder. Keep `RealRun.exe`, `app`, `runtime` and `sources` together. Double-click `RealRun.exe`. The portable package includes Python.
2. **Read the startup notice** and choose **I understand, continue**. You can preview routes without connecting a device.
3. **Connect one device** with a USB data cable. Unlock it and trust the computer when prompted. Open **Device checks**.
4. **Prepare the device**. In **Device checks**, select **Enable Developer Mode**. The device may restart immediately and disconnect Personal Hotspot. If only the switch is revealed, open **Settings → Privacy & Security → Developer Mode** on the phone. Enable it, restart, unlock and confirm. Check again and select **Mount image** on the same page if needed.
5. **Choose a route and lap count**. In **Routes**, enter `PKU Yanyuan 1` in the upper-right search box and press Enter, or click at least two distinct points on the map. Review the route and target laps, then select **Start**.
6. **Restore your location**. The simulation stays at the finish after the last lap. Select **Restore real location** below the progress bar and check Maps on the phone before unplugging. To finish early, select **Stop and restore** at the top.

<details>
<summary>View a still screenshot of the route editor</summary>

![Peking University, Yanyuan Campus, Track 1 in the route editor](https://raw.githubusercontent.com/jhy354/READMEIMAGE/f5c93242e938dbbe658d57f4dcadf9ff965e5f0b/RealRunUSB/v2.0.2/en/editor.png)

</details>

<a id="comparison"></a>

## Compare iOS location tools

For repeatable tests on a closed route, RealRunUSB lets you choose a lap count and inspect the final position before restoring GPS. The project links below point to the guides used for this comparison.

| Feature | RealRunUSB | [iFakeLocation](https://github.com/master131/iFakeLocation#how-to-use) | [LocationSimulator](https://github.com/Schlaubischlump/LocationSimulator#features) |
| --- | --- | --- | --- |
| Desktop OS | Windows x64 | Windows, macOS, Ubuntu | macOS |
| Map input | Search and click multiple points to draw a loop, or calibrate a screenshot | Search or double-click to place a pin | Search or long-click to set a location |
| Movement | Follow a route at a configurable speed with optional pace variation per lap | The guide focuses on a fixed location | Use arrow keys or navigate to a destination at walking, cycling, driving or custom speeds |
| Laps and finish | Set a target or loop indefinitely. Hold at the finish until you request a reset. | Lap counting is undocumented | Lap counting is undocumented |
| Developer images | Mirror fallback, SHA-256 verification and mount progress | Automatic retrieval or manual version folders | Automatic download attempt or files copied or linked from Xcode |

This comparison covers documented workflows. We have not benchmarked performance or compatibility on identical hardware.

## Choose a language

At each launch, RealRunUSB checks the current user's Windows display language. Chinese locales open in Simplified Chinese. Other locales open in English. Use the selector in the startup notice or at the bottom of the sidebar to switch instantly. Your choice lasts for the current session. Draft routes and unsaved settings stay intact.

Map labels, custom filenames and some system messages retain their original language.

## Responsible use

Use only devices and apps you have permission to test. Follow local laws, school policies and service terms. Do not falsify workout or attendance records. Simulated positions can affect navigation, location sharing and other apps. Avoid relying on the test device for navigation. Inclusion in the route library does not imply permission to enter a site.

![Startup notice with a language selector and options to exit or continue](https://raw.githubusercontent.com/jhy354/READMEIMAGE/f5c93242e938dbbe658d57f4dcadf9ff965e5f0b/RealRunUSB/v2.0.2/en/startup.png)

<a id="compatibility"></a>

## Requirements and compatibility

| Component | Requirements and testing |
| --- | --- |
| PC | Windows x64 with [WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/) and [Apple Devices](https://apps.microsoft.com/detail/9np83lwlpz9k) or working Apple USB drivers |
| iOS 17.4 through 26.x | Uses personalized developer images. Earlier testing covered a physical device running iOS 18.7. Other versions have not all been tested. |
| iOS 27.x | Experimental Cryptex support. Signing, mounting and restoration still need verification on physical hardware. |
| Other versions | The version check excludes releases before 17.4 and major versions above 27. |
| Network | Local route search, coordinate entry and screenshot calibration work offline. Online maps, place searches, image downloads and signing may require internet access. |

### Device checks

![Example device checks using simulated results with no device connected](https://raw.githubusercontent.com/jhy354/READMEIMAGE/f5c93242e938dbbe658d57f4dcadf9ff965e5f0b/RealRunUSB/v2.0.2/en/checks.png)

Green means passed. Red indicates a problem. Gray means the check is pending, unavailable or optional. The dot at the bottom of the sidebar reports device readiness. Hover over it in the collapsed sidebar to see the status.

| Check | What to do |
| --- | --- |
| Administrator | The default USB tunnel works without elevation. A gray indicator here is expected. |
| USB service and device count | Verify that Apple Devices recognizes the phone. Connect only one device and try another cable or port if necessary. |
| Pairing and trust | Unlock the device, trust the computer and click **Check again**. |
| OS version | Compare the detected version with the compatibility table. |
| Developer Mode | Open **Settings → Privacy & Security → Developer Mode** on the device. Restart and confirm when prompted. See [Apple's instructions](https://developer.apple.com/documentation/xcode/enabling-developer-mode-on-a-device). |
| Developer image | Reuse an existing mount or click **Mount image**. Keep the device connected and unlocked. |

### Developer images

A developer image enables the debugging services used for location testing. RealRunUSB connects through a [pymobiledevice3](https://github.com/doronz88/pymobiledevice3) userspace tunnel and sends coordinates to the location simulation service.

The app selects [pinned image files](https://github.com/doronz88/DeveloperDiskImage/tree/a9ae4c1c47105d195d860badf04c0e2a835b99d8/PersonalizedImages) by OS version. It checks file sizes and SHA-256 digests before reusing cached files. Each image type has a separate cache.

Downloads start with jsDelivr. On a network or integrity failure, the app tries GitHub Raw and jsDelivr Fastly, then prioritizes the working source. The panel below the buttons shows the source and progress. These are third-party mirrors and availability varies by network.

**A download reaching 100% does not mean the image is mounted.** Wait for verification, signing when required, transfer and mounting. Confirm success in **Device checks**. Cancellation cannot undo completed device operations. If a Cryptex image is installed but unmounted, restart and unlock the device, then check again.

The bundled `apple-root.pem` verifies the HTTPS connection to Apple's signing service. The app does not add it to the Windows certificate store.

<a id="routes"></a>

## Find and manage routes

![Searching for PKU in dark mode with campus names, track numbers and source labels](https://raw.githubusercontent.com/jhy354/READMEIMAGE/f5c93242e938dbbe658d57f4dcadf9ff965e5f0b/RealRunUSB/v2.0.2/en/search.png)

Search local files and English preset names in either language. Separate terms with spaces to require all of them. Local route queries stay on your computer. The separate **Find place** button searches the map.

| Search or control | Result |
| --- | --- |
| `PKU` or `Peking University` | All included Peking University tracks |
| `PKU Yanyuan 2` | Track 2 on the Yanyuan campus |
| `北大 燕园 1` | The same bilingual search using Chinese terms for Track 1 |
| ↑ / ↓, Enter, Esc | Move through matches, load a route or cancel |
| Folder and refresh icons | Open the route directory and rescan its files |

### Coverage and accuracy

The library includes **148 routes at 104 campuses or institutes across 39 universities**. Coverage is incomplete. The [route index](docs/ROUTES.md) lists the source for each route and locations awaiting better data.

| Label | Routes | Meaning |
| --- | ---: | --- |
| Track outline | 67 | Based on a mapped running track or its inner boundary |
| Estimated | 79 | Fitted to the dimensions and orientation of a mapped sports field. The path can differ from the actual lanes. |
| Original | 2 | Existing routes preserved in BD-09 coordinates |

English display names map to the original files. For example, **Peking University · Yanyuan · Track 1** uses `北京大学-燕园校区-操场1.txt`. Track numbers distinguish presets and may differ from official names. Distances are estimates. Review each path before use.

### Edit and save

- **Map**. Search for a place or enter longitude followed by latitude, such as `116.3067,39.9937`. Click to add points, drag to pan and scroll to zoom. **Fit route** shows the full loop. The dashed line returns to the start.
- **Route only**. If the primary map fails, automatic mode tries a backup. Choose **Route only** to work with coordinates and local files without requesting tiles. Switching layers preserves the route.
- **Calibrate image**. Choose a north-up image. Enter two known BD-09 coordinates near opposite corners, then click the corresponding landmarks in order. Click again to add points. The image and map editors keep separate drafts.
- **Save route**. The default folder is `app/routes/` in the portable package and `routes/` in a source checkout. Copy external route files into this folder and refresh the list. Save drafts before closing.

<details>
<summary>Coordinate format</summary>

Use UTF-8 text with comma-separated JSON objects and no surrounding array.

```text
{"lng":116.3067625,"lat":39.9937302,"crs":"WGS84"},
{"lng":116.3067744,"lat":39.9936759,"crs":"WGS84"}
```

The map editor uses WGS-84. Files without a `crs` field default to BD-09 and are converted on load. Save customized presets under new names so the source labels in `catalog.json` stay accurate.

</details>

<a id="running"></a>

## Lap progress and the finish

![Simulated three-lap finish waiting for a location reset](https://raw.githubusercontent.com/jhy354/READMEIMAGE/f5c93242e938dbbe658d57f4dcadf9ff965e5f0b/RealRunUSB/v2.0.2/en/finish.png)

- **Target laps**. Enter a whole number from 0 to 9999 above **Start**. The default is one lap. Enter 0 to loop until stopped. This control applies directly to the run without saving settings.
- **During a run**. Timing starts with the first successful location update. The panel shows elapsed time and the speed selected for this lap. The bar tracks the whole run, or the current lap in unlimited mode.
- **At the finish**. The loop returns to the starting point. Progress stays at 100% and the timer freezes. Keep the app open and USB connected until you select **Restore real location**. The screenshot shows a simulated three-lap finish.
- **Verify in Maps**. The reset command does not confirm an actual GPS fix. If the position still looks simulated, connect only the original device and select **Restore real location** again without starting another run. After an interruption, use the recovery prompt if shown.

## Settings

![Settings with RSD fields disabled until Manual tunnel is selected](https://raw.githubusercontent.com/jhy354/READMEIMAGE/f5c93242e938dbbe658d57f4dcadf9ff965e5f0b/RealRunUSB/v2.0.2/en/settings.png)

| Setting | Default | Meaning |
| --- | ---: | --- |
| Target speed | 3.3 m/s | Positive baseline speed |
| Update interval | 0.2 s | Target time between updates. Device response times can affect delivery. |
| Pace variation | 15 s/km | Per-lap adjustment. Set to zero to disable. Must be less than the baseline time per kilometer. |
| Route deviation | 0.000025 degrees | Coordinate offset. Set to zero to disable. |
| Deviation segments | 5 | An integer between 1 and 1,000 |
| Tunnel timeout | 30 s | Time allowed to establish the connection |
| Manual tunnel | Off | Enable only for an existing RSD tunnel. Enter its address and a port from 1 to 65535. |

Click **Save settings** to apply changes or **Discard changes** to restore saved values. The interface follows the Windows light or dark theme. Use the upper-left button to collapse the sidebar. Use **Stop and restore** during a run or **Restore real location** after the final lap.

## Logs, privacy and recovery

- **Errors**. Choose **View log** in the error dialog to see the latest activity. The app retains up to 800 entries for the current session. Redact device information and local paths before sharing logs.
- **Unexpected disconnect**. Reconnect and unlock the original device. If the recovery prompt appears, click **Restore location** and verify the result in Maps. Keep the recovery marker until restoration succeeds.
- **Local data**. Settings are stored in `%LOCALAPPDATA%\RealRun\settings.json`. The neighboring `pending-clear` marker helps identify the original device. Back up custom routes before updating.
- **Network requests**. Map providers receive tile requests for the current view. [Photon](https://github.com/komoot/photon) receives place queries. Developer image downloads and signing use the image host and Apple services.

<a id="development"></a>

## Run from source

Use Windows x64, Python 3.11 and WebView2. From the repository root in PowerShell, run the following commands.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

To run the tests, install Chrome, close the app and run the following commands.

```powershell
.\.venv\Scripts\python.exe -m pip install playwright
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Device tests use mocks. To check parsing with local Cryptex assets, set `REALRUN_DDI_TEST_DIR` to a verified image directory. These tests cannot confirm behavior on a physical device.

### Build a Windows package

The C# launcher embeds [RealRunUSB.ico](RealRunUSB.ico) and starts `runtime/pythonw.exe -E -s main.py` in `app/`. Keep the launcher, application files and Python runtime together. GitHub source archives omit the runtime.

Install the .NET Framework 4.x C# compiler on Windows x64. Place the original [Beta 2 ZIP](https://github.com/jhy354/RealRunUSB/releases/download/v2.0.0-beta.2/RealRunUSB-Windows-x64-beta.2.zip) one directory above the checkout and run this command from the repository root.

```powershell
py -3.11 build_windows.py ..\RealRunUSB-Windows-x64-beta.2.zip ..\dist
```

The script checks the archive digest, reuses only its runtime, compiles the launcher and includes both guides and their screenshots. It fetches the documentation icon from [READMEIMAGE](https://github.com/jhy354/READMEIMAGE) unless you pass `--images` with a folder containing `icon.png`. It prints the resulting ZIP path and SHA-256 digest.

The builder also downloads [11 pinned dependency source archives](docs/source-archives.json) from PyPI, verifies each SHA-256 digest and stores them under `sources/`. For an offline build, supply the archives with `--sources` and the icon with `--images`.

## Issues and contributions

Search [existing issues](https://github.com/jhy354/RealRunUSB/issues) first. Include the release, Windows and iOS versions, reproduction steps, expected behavior and a short log excerpt. Remove device identifiers, personal paths and private locations. For route corrections, link to a verifiable map source. For code changes, describe what you tested and distinguish simulated results from physical device tests.

## License

RealRunUSB project code is available under the [GNU General Public License, version 3 or any later version](LICENSE) (`GPL-3.0-or-later`), without warranty. See the [matching project source](https://github.com/jhy354/RealRunUSB/tree/v2.0.3) or the portable package’s `app/` and `sources/` directories. Third-party components and data retain their own terms. See [third-party notices](THIRD_PARTY_NOTICES.md) and the [runtime inventory](docs/runtime-packages.md).

## Map credits

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). The derived route database is available under the [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). See [route sources](docs/ROUTES.md), [route files](routes/) and the [tile usage policy](https://operations.osmfoundation.org/policies/tiles/). Backup tiles are provided by [terrestris](https://www.terrestris.de/en/openstreetmap-wms/). See the [Leaflet license](leaflet/LICENSE).

## Star History

[![GitHub stars for RealRunUSB over time](https://api.star-history.com/svg?repos=jhy354/RealRunUSB&type=Date)](https://www.star-history.com/#jhy354/RealRunUSB&Date)

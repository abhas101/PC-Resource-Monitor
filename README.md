# PC Resource Monitor

PC Resource Monitor 1.0.0 is a lightweight native Windows desktop application for local, real-time PC resource monitoring. It uses a dark dashboard, a background collector thread, rolling graphs, an optional local history database, and the Windows notification area. It does not transmit data or expose a network service.

[Download the latest Windows installer](https://github.com/abhas101/PC-Resource-Monitor/releases/latest/download/PCResourceMonitor-Setup.exe)

## Features

- CPU utilization, per-core readings, core counts, frequency, processor description, and temperature when a sensor is exposed.
- RAM and page-file use, disk capacity and I/O throughput, and network interface rates and totals.
- NVIDIA GPU utilization, temperature, VRAM, power, and clock data through NVML when a supported driver and GPU are available. Missing telemetry is reported as unavailable.
- Dedicated CPU, Memory, GPU, Disk, Network, Processes, System, and Settings views.
- Searchable, sortable process list with a confirmation before termination.
- Tray restore, pause/resume, exit, minimize-to-tray, and optional Windows startup.
- SQLite history retained locally with configurable retention; no telemetry.
- One worker thread, one-second default polling, and bounded graph buffers.

## Architecture

`app/core` contains psutil/NVML collectors and the monitor worker. `app/ui` contains the PySide6 main window, pages, cards, charts, and tray integration. `app/services` contains the optional history store and per-user startup registration. `app/utils` contains display formatting.

## Requirements

- Windows 10/11 x64 for the supported desktop target.
- Python 3.12 or newer (developed with Python 3.13).
- NVIDIA driver and NVML support for NVIDIA-only GPU metrics. Other GPU vendors are reported as unavailable.
- Inno Setup 6 to compile the optional installer.

## Development setup

From the repository root in PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If the Python launcher is unavailable, use `python -m venv .venv` with Python 3.12+.

## Run

```powershell
python run.py
```

Normal monitoring does not require administrator privileges. Close hides the window to the tray by default; choose **Exit** from the tray menu to fully terminate the app. The startup toggle registers the current executable (or development command) under the current user's Windows Run key.

## Testing

```powershell
python -m pytest tests -v
```

Hardware collection tests use the local machine for basic smoke coverage and mocks for worker and unavailable GPU behavior.

## Packaging

Build the standalone application folder on Windows x64:

```powershell
python -m PyInstaller --clean --noconfirm build.spec
```

Output: `dist\PCResourceMonitor\PCResourceMonitor.exe` plus its bundled runtime files. The bundle includes Python and package dependencies; Windows system libraries and a supported NVIDIA driver remain operating-system/driver dependencies. The build embeds product version metadata and uses a generated application/tray icon. The folder build avoids one-file startup extraction and starts faster.

Compile the installer with Inno Setup 6 (`ISCC.exe` on PATH):

```powershell
ISCC.exe installer\PCResourceMonitor.iss
```

Output: `installer\PCResourceMonitor-Setup.exe`. The installer is per-machine-path but per-user privilege level (`PrivilegesRequired=lowest`).

## Known limitations

- NVIDIA NVML is the only GPU provider in this release. AMD/Intel GPU telemetry and Windows-specific temperature sensors are not universally available through standard unprivileged APIs.
- CPU temperature is shown only when the platform exposes it through psutil.
- Network chart values are scaled for display against a 100 Mbps reference, so use the numeric rates for actual throughput.
- Process CPU percentages follow psutil's per-process sampling behavior and may show 0 on a process's first sample. Protected processes can deny details or termination.
- The installer and executable must be built on Windows; Inno Setup is an external build tool.

## Troubleshooting

- **GPU unavailable:** install/update the NVIDIA Windows driver. `pynvml` is optional at runtime; GPU cards without it show a clear unavailable reason.
- **No tray icon:** confirm notification-area icons are enabled in Windows settings.
- **Missing process details:** Windows may restrict access to protected processes; run normally and avoid elevated permissions unless specifically needed.
- **Packaging import errors:** reinstall requirements and rerun the PyInstaller command from the project root.

## Developer

Developer: **abhas101**.

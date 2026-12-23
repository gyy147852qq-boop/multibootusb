# MultiBootUSB

> **Community-maintained fork.** The original MultiBootUSB was created by Sundar and
> co-authored by Ian Bruce. The upstream repository (`mbusb/multibootusb`) has had no
> maintainer since 2019. This fork keeps the project buildable and usable on current
> Python, Windows and Linux releases.
>
> **The original website `multibootusb.org` has expired and is no longer controlled by
> this project.** Do not download installers from it. Build and run from source using the
> instructions below.

MultiBootUSB is a cross-platform (Windows and Linux) utility to create multi-boot live
Linux USB disks. It can install several distributions on one USB disk without erasing
existing data, uninstall them later, write ISO images directly to a disk, and boot ISOs
or USB disks with QEMU without rebooting.

## Requirements

- Python **3.9+** (tested on 3.9, 3.12 and 3.13)
- **Windows 10/11**:
  - Python dependencies are installed automatically by `pip`: `PyQt5`, `wmi`, `pywin32`
  - Administrator rights are required to write to a USB disk; the app asks for UAC elevation
- **Linux**:
  - Python dependency: `PyQt5` (installed by `pip`)
  - System packages: `python3-dbus`, `7zip`, `parted`, `mtools`, `util-linux`
    (optional: `python3-pyudev`)
  - Root rights are required to write to a USB disk: run with `sudo`

## Install and run from source

```bash
git clone https://github.com/gyy147852qq-boop/multibootusb.git
cd multibootusb

python -m venv .venv
# Windows (PowerShell):  .venv\Scripts\Activate.ps1
# Linux:                 source .venv/bin/activate

python -m pip install -e .
```

Start the GUI:

```bash
python multibootusb            # Windows will prompt for UAC; on Linux use: sudo python multibootusb
```

`-h/--help` and `-v/--version` work without elevated rights:

```bash
python multibootusb -h
python multibootusb -v
```

### Command line examples

```text
# Install ISO(s) to a USB partition
python multibootusb -c -i /path/to/linux.iso -t /dev/sdb1        # Linux
python multibootusb -c -i C:\isos\linux.iso -t G:               # Windows

# Install several ISOs unattended
python multibootusb -c -y -i distro-a.iso,distro-b.iso -t G:

# Uninstall a distribution from a USB disk
python multibootusb -c -u -t G:

# Write an ISO image directly (destroys data on the target disk)
python multibootusb -c -r -i image.iso -t G:

# Install syslinux to the target USB disk
python multibootusb -c -s -t G:
```

Run `python multibootusb -h` for the full option list.

## Build a standalone Windows executable

Releases ship as a self-contained Windows bundle built with PyInstaller (onedir layout plus
`data/` payload, zipped). Build it yourself from a checkout on Windows:

```powershell
python -m pip install -e .
python -m pip install pyinstaller
python packaging/build_windows.py
```

What the script does:

- builds `packaging/multibootusb.spec` into `dist\multibootusb\` (runnable folder, entry point
  `dist\multibootusb\multibootusb.exe`, `data\` bundled inside `_internal\data`)
- smoke-tests the fresh executable with `-v` and checks the reported version
- writes `dist/multibootusb-<version>-windows-x64.zip` and a matching `.sha256` checksum file

Notes:

- The executable embeds a `requireAdministrator` manifest (`uac_admin`), matching how the app
  writes to USB disks. Unzip the archive first, then launch `multibootusb.exe`.
- `console=True` is kept so that CLI options (`-c`, `-h`, `-v`) still work from a terminal; a
  GUI launch shows one console window behind the main window.
- If you invoke PyInstaller yourself (`pyinstaller packaging/multibootusb.spec`), make sure
  no unrelated `PYTHONPATH` is set, otherwise PyQt5 plugin discovery can pick the wrong prefix.
- GitHub Actions builds the same bundle on every push (job `build-windows`) and uploads it as
  the `multibootusb-windows-x64` workflow artifact.

## Tests


```bash
python -m unittest discover -s tests -v
```

The GitHub Actions CI runs this suite on Windows and Linux across Python 3.9, 3.12 and
3.13, plus an import smoke test of the core modules.

## Project status and contributing

- Upstream is inactive: last upstream release was v9.2.0 (2018-04-04), last upstream
  commit was 2019-12-03. Issues and pull requests on `mbusb/multibootusb` are answered
  by nobody.
- Maintained changes in this fork so far:
  - packaging/dependency fixes (`setup.py`, `pyproject.toml`) so `pip install -e .` works
    on a clean modern Python environment
  - clearer startup errors and no UAC prompt for `-h`/`-v`
  - absorbed upstream PR #571 (crash after selecting the second drop-down, #554/#565)
  - absorbed upstream PR #539 (Ubuntu live-server GRUB menu) and #542 (Finnix GRUB menu)
  - removed Python 3.13 `SyntaxWarning`s; added GitHub Actions CI
  - README rewritten; dead `multibootusb.org` links removed
  - reproducible Windows packaging via PyInstaller (`packaging/multibootusb.spec`, `packaging/build_windows.py`)
- Please open issues and pull requests on the fork:
  <https://github.com/gyy147852qq-boop/multibootusb/issues>

## Licence and credits

MultiBootUSB is distributed under the GNU General Public License v2 or later (see
`LICENSE.txt`). Original author: Sundar; co-author: Ian Bruce; with contributions from
many others listed in the upstream history.
# MultiBootUSB

[![CI](https://github.com/gyy147852qq-boop/multibootusb/actions/workflows/ci.yml/badge.svg?branch=maintenance/bootstrap)](https://github.com/gyy147852qq-boop/multibootusb/actions/workflows/ci.yml)
[![Latest release](https://img.shields.io/github/v/release/gyy147852qq-boop/multibootusb)](https://github.com/gyy147852qq-boop/multibootusb/releases/latest)
[![License: GPL-2.0-or-later](https://img.shields.io/badge/license-GPL--2.0--or--later-blue)](LICENSE.txt)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%20%7C%203.12%20%7C%203.13-3776AB)](https://www.python.org/)

**English** | [简体中文](README.zh-CN.md)

> **Community-maintained revival.** The original MultiBootUSB was created by Sundar and
> co-authored by Ian Bruce. The upstream repository (`mbusb/multibootusb`) has been
> unmaintained since 2019 (last release v9.2.0, April 2018). This fork keeps the project
> buildable and usable on current Python, Windows and Linux releases.
>
> **The original website `multibootusb.org` has expired and is no longer controlled by
> this project.** Do not download installers from it. Get builds from this repository's
> [Releases](https://github.com/gyy147852qq-boop/multibootusb/releases) or run from source
> using the instructions below.

## Download

| Platform | What you get | Where |
|---|---|---|
| **Windows 10/11 x64** | Portable bundle, no Python install needed (`multibootusb-<version>-windows-x64.zip` + `.sha256`) | [Latest release](https://github.com/gyy147852qq-boop/multibootusb/releases/latest) |
| **Linux** | Run from source (Python 3.9+; see below) | this README |
| **Any OS** | Latest source code | `git clone` (below) |

Unzip the Windows bundle and run `multibootusb\multibootusb.exe` (it asks for UAC elevation,
which is required to write to a USB disk).

## Why this fork?

- **Runs on modern Python** - Python 3.9 / 3.12 / 3.13; `pip install -e .` works again; missing
  dependencies give an actionable error instead of upstream's `NameError: admin`
  (#253, #468); `-h` / `-v` no longer trigger a UAC prompt.
- **Modern distro ISOs are recognised** - Ubuntu 22.04/24.04 (no `boot=casper` since 19.10),
  Debian 10-13 live, Arch 2023+ (`vmlinuz-linux` layout), plus upstream PRs #571, #539, #542.
- **Tested** - GitHub Actions CI on Windows + Linux x Python 3.9/3.12/3.13; 100+ unit tests
  (upstream had no CI, and its two test files could not be discovered).
- **Prebuilt Windows bundle** - CI builds the same PyInstaller package on every push.
- **Docs that match the code** - CLI reference, troubleshooting table, and a triage of all
  191 open upstream issues in [`docs/issue-triage.md`](docs/issue-triage.md).

MultiBootUSB is a cross-platform (Windows and Linux) utility to create multi-boot live
Linux USB disks. It can install several distributions on one USB disk without erasing
existing data, uninstall them later, write ISO images directly to a disk, and boot ISOs
or USB disks with QEMU without rebooting.

## Requirements

- Python **3.9+** (tested on 3.9, 3.12 and 3.13)
- **Windows 10/11**:
  - Python dependencies are installed automatically by `pip`: `PyQt5`, `wmi`, `pywin32`
  - Administrator rights are required to write to a USB disk; the app asks for UAC elevation
  - QEMU for the *Boot ISO* / *Boot USB* test-boot actions is bundled with the Windows
    bundle; no separate install is needed
- **Linux**:
  - Python dependency: `PyQt5` (installed by `pip`)
  - System packages: `python3-dbus`, `7zip`, `parted`, `mtools`, `util-linux`
    (optional: `python3-pyudev`)
  - Root rights are required to write to a USB disk: run with `sudo`
  - Optional: **QEMU** is only needed for the GUI's *Boot ISO* / *Boot USB* test-boot
    actions (booting an image in a virtual machine without rebooting). Ubuntu/Debian:
    `sudo apt install qemu-system-x86`; Fedora: `sudo dnf install qemu-system-x86`.
    Without QEMU these actions show `Please install qemu to use this feature.`;
    installing ISOs, creating the USB disk and booting on real hardware do not use QEMU.

## Supported distributions

MultiBootUSB recognises an ISO from its contents rather than a fixed list. Detection
rules live in `scripts/distro.py`: strict content checks, an ISO file-list fallback
(`casper/vmlinuz` -> Ubuntu family, `arch/boot/x86_64/vmlinuz-linux` -> Arch,
`sources` + `boot.wim` -> Windows, ...) and keyword rules over the extracted boot
configuration files. GRUB menu templates for booting ISOs directly from
`/multibootusb/iso` live in `data/multibootusb/grub/menus/<distro>.d/*.cfg`.

Rules and menu templates cover 100+ distributions and rescue tools, including:

- **Ubuntu and derivatives**: Ubuntu, Kubuntu, Xubuntu, Lubuntu, Linux Mint, elementary OS,
  Zorin OS, KDE neon, Trisquel
- **Debian and derivatives**: Debian live, Kali, Devuan, MX Linux, antiX, Parrot, Tails, Deepin
- **Arch family**: Arch Linux, Manjaro, BlackArch, ArchBang, KaOS, Parabola
- **RPM family**: Fedora, CentOS, RHEL, Oracle Linux, openSUSE, PCLinuxOS
- **Other Linux**: Gentoo, Slackware, Slax, Porteus, Tiny Core, Void, Alpine (detected from `alpine-release`)
- **Rescue, diagnostic and security tools**: Clonezilla, GParted Live, PartedMagic,
  SystemRescueCd, Memtest86+, UBCD, Hiren's BootCD, Super Grub Disk, DBAN, Ophcrack
- **Other systems**: FreeBSD, OpenBSD, NetBSD, pfSense, FreeDOS, Android-x86, ReactOS

Being listed does not mean every ISO release has been verified on real hardware - see
"Project status and contributing" below. Any other `.iso` / `.img` is still attempted in
generic `memdisk` mode (`memdisk_iso` / `memdisk_img`), which loads the whole image into
RAM; if that fails, open a distro request issue with the ISO name and its `grub.cfg` /
`loopback.cfg`. To add or update a distribution yourself, see
[`docs/adding-distros.md`](docs/adding-distros.md).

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

## Command-line usage

All options are parsed by the `multibootusb` entry script (`getopt`); short and long
forms are interchangeable. Without `-c/--command` the GUI is launched. `-h/--help` and
`-v/--version` are handled before the elevation check, so they work without UAC/root.

| Short | Long | Argument | Purpose |
|---|---|---|---|
| `-h` | `--help` | none | Print the usage message and exit (exit status 2, the same as a getopt error) |
| `-v` | `--version` | none | Print `multibootusb version: <version>` and exit 0 |
| `-c` | `--command` | none | Run in command-line mode instead of starting the GUI. Required for all options below |
| `-i` | `--iso` | path(s) | ISO file(s) to install; separate several with `,` and no spaces (`a.iso,b.iso`). Must be used together with `-t` |
| `-t` | `--target` | device | Target USB partition: `/dev/sdb1` on Linux, drive letter `G:` on Windows (`g:` is upper-cased automatically) |
| `-y` | `--yes` | none | Answer yes to the confirmation prompt(s): unattended install of one or more ISOs. Not accepted with `-r` |
| `-u` | `--uninstall` | none | List the distributions installed on the target USB disk and uninstall the one you select by number (interactive; requires `-t`) |
| `-r` | `--raw` | none | Write the ISO image directly to the USB disk (`dd`-style; destroys all data on the disk). Requires `-i` and `-t`; on Linux `-t` must be the whole disk (`/dev/sdb`), not a partition |
| `-s` | `--syslinux` | none | Install/repair syslinux on the target partition (default `multibootusb` directory). Requires `-t`; on Linux `-t` must be a partition (`/dev/sdb1`) |
| `-d` | `--debug` | none | Enable verbose debug messages |
| `-p` | `--persistence-size` | MiB | Size of the persistence file in MiB (integer; `-p 512` = 512 MiB, default 0 = off). Used when installing a distribution that supports persistence (ubuntu, debian, fedora, centos) |

Notes:

- `-i` and `-t` must be supplied together. An incomplete `-c` invocation prints an
  explanatory message plus the usage text and exits with status 2; unknown options print
  the usage text and exit 2 as well.
- Every write operation modifies the target USB disk in place. Back up its contents first
  and never point `-t` at your system disk.
- Windows: every mode except `-h`/`-v` re-launches the process elevated through UAC if
  it is not already running as administrator (see
  [Troubleshooting](#troubleshooting)). Linux: run with `sudo`.
- `-c -u` always asks for the index of the distribution to remove and `-c -r` always asks
  for confirmation (`-y` is rejected on purpose for raw writes).

### Examples

```text
# Install ISO(s) to a USB partition
python multibootusb -c -i /path/to/linux.iso -t /dev/sdb1        # Linux
python multibootusb -c -i C:\isos\linux.iso -t G:               # Windows

# Install several ISOs unattended
python multibootusb -c -y -i distro-a.iso,distro-b.iso -t G:

# Install one ISO with a 512 MiB persistence file (ubuntu/debian/fedora/centos)
python multibootusb -c -i ubuntu.iso -t G: -p 512

# Install with debug output
python multibootusb -c -d -i C:\isos\linux.iso -t G:

# Uninstall a distribution from a USB disk (interactive)
python multibootusb -c -u -t G:

# Write an ISO image directly (destroys data on the target disk)
python multibootusb -c -r -i image.iso -t G:                     # Windows
sudo python3 multibootusb -c -r -i image.iso -t /dev/sdb         # Linux: whole disk, not a partition

# Install syslinux to the target USB partition
python multibootusb -c -s -t G:
sudo python3 multibootusb -c -s -t /dev/sdb1
```

Run `python multibootusb -h` for the built-in usage text.

## Troubleshooting

Check `multibootusb.log` first: on Windows it is written to the current working directory
as `multibootusb.log` (rotating, 1 MB x 5), on Linux it is `/var/log/multibootusb.log`
(needs root). Add `-d/--debug` for very verbose console output.

| Symptom / message | Cause | Fix |
|---|---|---|
| `No QEMU...` dialog or `Please install qemu to use this feature.` when clicking *Boot ISO* / *Boot USB* | QEMU is an optional dependency for these test-boot actions and is not installed (Linux) or `qemu_use_builtin` was disabled | Install it (`sudo apt install qemu-system-x86` on Ubuntu/Debian, `sudo dnf install qemu-system-x86` on Fedora) or use the Windows bundle, which ships QEMU. Installing ISOs and creating the USB disk work without it |
| `MultiBootUSB failed to load its Python dependencies: No module named 'PyQt5'` (or `wmi`, `win32api`, ...) | Python dependencies are missing: you are probably outside the virtualenv, or never ran `pip install -e .` | Activate the virtualenv and run `python -m pip install -e .` (installs `PyQt5`, plus `wmi` and `pywin32` on Windows). Check with `python multibootusb -v` |
| Linux: extraction fails / the log shows `Executing ==> 7z ...` failing or no `7z` found | `7z` (7-Zip) is not installed; it is used to extract `grub.cfg` and `loopback.cfg` from the ISO. Windows bundles `data/tools/7zip/7z.exe`; Linux calls the `7z` command | Install 7-Zip from your distribution (`7zip` on Debian/Ubuntu) |
| Linux: `ModuleNotFoundError: No module named 'dbus'`, or `Partition is not mounted: /dev/sdb1` although the stick is plugged in | `python3-dbus` / `udisks2` is missing or the udisks2 service is not running, so the partition cannot be mounted automatically | Install `python3-dbus` and `udisks2` with your package manager, make sure the udisks2 service is running, or mount the partition manually. `python3-pyudev` is optional |
| Linux: partition/disk-type errors, `parted` / `partprobe` failures, or `Disk '/dev/sdb' is uninitialized and not usable.` | `parted` (and `partprobe` from util-linux) is missing, or the stick has no partition table | Install `parted`, `util-linux` and `mtools`; re-partition the stick as GPT (UEFI) or MSDOS (legacy BIOS) |
| Linux: `You need to have root privileges to run this application. Please try again using 'sudo'. Exiting.` | CLI mode (`-c`) was started without root | Run with `sudo python3 multibootusb -c ...`, or use the `multibootusb-pkexec` wrapper |
| Windows: `You need to have admin privileges to run this application. Please open command window with admin rights. Exiting.`; or the process exits right after the UAC prompt | Writing to a physical disk needs elevation. The entry script re-launches itself elevated via UAC (in a new console window) and the original process waits and exits with code 0; declining the prompt aborts | Accept the UAC prompt, or open PowerShell / cmd with "Run as administrator" first. `-h` and `-v` never prompt |
| `Sorry <file>.iso is not supported at the moment.` (GUI: "Sorry. `<file>.iso` is not supported at the moment.") | The distribution could not be identified from the `grub.cfg` / `loopback.cfg` inside the ISO | Modern Ubuntu 22.04/24.04, Debian 10-13 live and Arch ISOs are recognised in this fork; see [`docs/issue-triage.md`](docs/issue-triage.md) for the detection issues already fixed here. If your ISO still fails, open a distro request issue (the template asks for the `grub.cfg`/`loopback.cfg` lines and the log) |
| `<target> is not a valid device partition...` | `-t` is not in the form the tool expects | Linux: partition `/dev/sdb1` (whole disk `/dev/sdb` only with `-r`); Windows: drive letter `G:` (not `G:\` or a folder path) |
| `Selected USB disk is not a partition. Please enter the partition eg. '/dev/sdb1'` (with `-s`) | syslinux is installed on a partition, not on the raw disk | Pass the partition: `python3 multibootusb -c -s -t /dev/sdb1` |
| `Selected USB is a disk partition. Please select the whole disk eg. '/dev/sdb'` (with `-r`) | Raw ISO write targets the whole disk | Pass `/dev/sdb`, not `/dev/sdb1` |
| `Auto install is not recommended in direct writing method. Please choose without '-y' option.` | `-r` was combined with `-y` | Raw writes always ask for confirmation: drop `-y` |
| `<target> does not have enough space...` | The extracted ISO plus persistence does not fit on the stick | Use a larger stick, or free space / uninstall a distribution first |
| Changes made while booted in a live session disappear after a reboot, or "does persistence survive between sessions?" | The ISO was installed without persistence (the GUI slider and `-p` / `--persistence-size` default to 0 = off), so the live session runs entirely from RAM | Reinstall the ISO with a persistence size above 0: MultiBootUSB creates `casper-rw` (Ubuntu), `persistence` (Debian) or `LiveOS/overlay-<label>-<uuid>` (Fedora/CentOS) inside `multibootusb/<iso>/` on the stick and adds the matching `persistent`/`persistence`/`overlay=` boot parameters to the menu. The file stays on the stick, so files and settings saved in a live session survive reboots, for that ISO only |
| `'<file>.iso' is already installed. Skipping installation.` | The same ISO is already present in `<usb>/multibootusb/` | Remove it first with `-c -u -t <target>` (or delete the directory on the stick), then install again |
| `You have created live usb using old version of multibootusb. Please remove EFI and multibootusb directory and reinstall distros again.` | The stick was prepared by an old MultiBootUSB release with outdated EFI/GRUB files | Delete the `EFI` and `multibootusb` directories on the stick and reinstall the ISOs with this version |
| `No distro installed on <target>` (with `-u`) | MultiBootUSB has not installed anything on that partition | Check that `-t` points at the right partition |
| `Options '-i' and '-t' must be supplied together.` / `No option provided.` / `You must provide '-t' option to point to your USB disk for uninstalling a distro.` | Incomplete CLI invocation (`-c` needs a valid combination, see the table above) | Add the missing option; run `python multibootusb -h` for the built-in examples |
| USB stick missing from the GUI list, or the partition is busy | On Linux another process (file manager, auto-mounter) holds the partition; on Windows the stick may be mounted under another drive letter or not yet initialised | Close file managers / unmount the partition first (on Linux e.g. `udisksctl unmount -b /dev/sdb1`), re-plug the stick and refresh |
| No GUI on a headless machine or over SSH | PyQt5 needs a display | Use CLI mode (`-c ...`). For smoke tests only, `QT_QPA_PLATFORM=offscreen` lets the GUI start without a display (the test suite uses this); do not expect a usable window in that mode |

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

The GitHub Actions CI runs this suite (100+ tests) on Windows and Linux across Python 3.9,
3.12 and 3.13, plus an import smoke test of the core modules.

## Project status and contributing

Upstream `mbusb/multibootusb` is inactive: the last upstream release was v9.2.0
(2018-04-04) and the last upstream commit was 2019-12-03. Issues and pull requests on
upstream are answered by nobody. This fork is the actively maintained line; the full list
of changes is in [`CHANGELOG`](CHANGELOG) and the release notes under
[Releases](https://github.com/gyy147852qq-boop/multibootusb/releases).

- **Issues / PRs for this fork**: <https://github.com/gyy147852qq-boop/multibootusb/issues>
  (please do not file new issues against upstream)
- **Contributing guide**: [`CONTRIBUTING.md`](CONTRIBUTING.md)
- **Developer notes**: [adding or updating a distribution](docs/adding-distros.md),
  [translations](docs/translations.md), [bundled binaries in `data/`](docs/binary-assets.md)
- **Looking for something to do?** [`docs/issue-triage.md`](docs/issue-triage.md)
  classifies every open upstream issue; its doable-work bucket (95 items) is a ready-made
  task queue.

## Licence and credits

MultiBootUSB is distributed under the GNU General Public License v2 or later (see
`LICENSE.txt`). Original author: Sundar; co-author: Ian Bruce; with contributions from
many others listed in the upstream history.
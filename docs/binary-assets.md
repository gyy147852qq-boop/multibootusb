# Bundled binaries and assets in `data/`

MultiBootUSB ships prebuilt tools and boot files so the Windows bundle (and source
checkouts) work without extra downloads. Most of them were inherited unchanged from the
upstream `mbusb/multibootusb` repository (use `git log -- data/<path>` to see the upstream
commits that added them, mostly 2016-2018). This fork does not include the build scripts
that produced them, so their exact build provenance is not recorded here - treat them as
vendored upstream binaries. Each tool keeps its own upstream licence; see the upstream
project (Syslinux, GRUB 2, QEMU, 7-Zip, Cygwin/e2fsprogs, ...) for details.

| Path under `data/` | Used for | Called from |
|---|---|---|
| `tools/7zip/` (`7z.exe`, `7z.dll`) | Listing and extracting files from ISO images on Windows | `scripts/_7zip.py` |
| `tools/dd/` (`dd.exe`, `diskio.dll`) | Raw ISO write to a physical disk on Windows | `scripts/osdriver.py`, `scripts/syslinux.py` |
| `tools/cygwin/` (`cygwin1.dll`, `cyggcc_s-1.dll`, `e2fsck.exe`, `resize2fs.exe`) | Checking and resizing the persistence filesystem on Windows | `scripts/persistence.py` |
| `tools/mkfs/mke2fs.exe` | Creating the ext filesystem for a persistence file on Windows | `scripts/persistence.py` |
| `tools/qemu/` (`qemu-system-x86_64.exe`, `bios.bin`, `vgabios*.bin`, `pxe-*.bin`, `keymaps/`, SDL/fmod/libusb DLLs) | Bundled QEMU for the "Boot ISO / Boot USB with QEMU" test actions on Windows (`qemu_use_builtin`) | `scripts/qemu.py`, `scripts/config.py` |
| `tools/syslinux/` (`syslinux_linux.zip`, `syslinux_linux_64.zip`, `syslinux_windows.zip`, `syslinux_modules.zip`) | Syslinux bootloader binaries copied to the USB disk | `scripts/gen.py`, `scripts/install.py` |
| `tools/gdisk/gdisk.exe` | GPT partition table helper on Windows | partitioning helpers |
| `tools/mbr.bin`, `tools/gptmbr.bin` | Boot-sector code written when preparing the USB disk | partitioning helpers |
| `tools/persistence.gz` | Pre-formatted ext3 image used as the template for persistence files | `scripts/persistence.py` |
| `EFI/BOOT/bootx64.efi`, `tools/EFI/BOOT/bootx64-*.efi` | EFI boot loaders copied to the USB disk's `EFI/BOOT` | `scripts/gen.py` |
| `multibootusb/grub/` (`i386-pc/`, `x86_64-efi/`, `core.img`, `lnxboot.img`, `grub.cfg`, `load_iso.cfg`, `win.cfg`, `unicode.pf2`, `menus.zip`) | GRUB 2 modules, fonts and configuration copied to the USB disk | `scripts/gen.py` |
| `multibootusb/*.c32`, `memdisk`, `grub.exe`, `menu.lst`, `syslinux.cfg`, `extlinux.cfg`, `plpbt/` | Syslinux modules (menu, chain, mboot...), memdisk, GRUB4DOS and Plop boot manager | `scripts/gen.py`, `scripts/syslinux.py` |
| `multibootusb.ico`, `tools/multibootusb.png`, `multibootusb/bg.png` | Icons and GUI background | packaging, GUI |

## Notes on updating a binary

- Only replace these files from the official upstream project release and record what
  was replaced (version, URL/checksum) in the pull request.
- Do not download replacements from `multibootusb.org` or other unofficial mirrors.
- Boot files and tools are copied verbatim to the USB disk; unrelated files under
  `data/` are part of the shipped bundle and may be picked up by packaging, so avoid
  adding temporary downloads there.

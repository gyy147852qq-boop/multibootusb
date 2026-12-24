# Adding or updating a distribution

This page explains where MultiBootUSB recognises an ISO and where its boot menus live,
so a new distribution (or a new release of an existing one) can be added with a small,
testable change.

## How an ISO is recognised

Detection lives in `scripts/distro.py`, in `distro(iso_cfg_ext_dir, iso_link)`. It tries,
in order:

1. **Strict content checks** - `perform_strict_detections()` looks at specific extracted
   configuration files, e.g. `boot/syslinux/menu/vesamenu.cfg` containing
   `menu label Wifislax64 Live` -> `wifislax`.
2. **ISO file-list checks** - `detect_iso_from_file_list()` matches payload files that
   are unique to a distribution, e.g. `casper/vmlinuz` -> `ubuntu`,
   `arch/boot/x86_64/vmlinuz-linux` -> `arch`, `sources` + `boot.wim` -> `Windows`.
3. **Keyword rules** - the `test_vector` table in `distro()` scans the text of extracted
   `.cfg`, `.txt` and `.lst` files. Each entry is a distro name plus one or more
   predicates (`contains(...)`, `file_exists(...)`, `isolinux_bin_exists(...)`,
   `not_(...)`); all predicates must match. Rules that are too broad to run first (for
   example `Super Grub Disk`, which also appears inside other ISOs, see #401) go into
   `fallback_vector` instead.

If nothing matches, `.iso` files fall back to `memdisk_iso` and `.img` files to
`memdisk_img`: they are still installed and booted through `memdisk`, which loads the
whole image into RAM (see `scripts/menus.py`). `scripts/install.py`, `scripts/grub.py`
and `scripts/update_cfg_file.py` then branch on the returned distro name.

## Adding a detection rule

1. Extract the ISO's boot configuration files (for example with 7-Zip:
   `7z x -o<dir> <image>.iso "*.cfg" "*.txt" "*.lst"`) and find lines that are unique
   to that distribution and version.
2. Add the rule to `test_vector` (or `detect_iso_from_file_list()` when a payload file
   name is more reliable than text). Prefer narrow keywords so other ISOs are not
   misdetected.
3. If the distribution needs special install handling, follow the existing
   `config.distro == '<name>'` branches in `scripts/install.py` / `scripts/grub.py`.
4. Add a unit test in `tests/test_distro.py` using the extracted config text or ISO
   file list you observed.

## Menu templates (scan and boot ISOs from the GRUB menu)

GRUB snippets for the "Scan and boot ISOs under `/multibootusb/iso`" submenu live in
`data/multibootusb/grub/menus/<name>.d/*.cfg` and are sourced by
`data/multibootusb/grub/load_iso.cfg`. Each file loops over ISO file names and defines a
submenu, as in `data/multibootusb/grub/menus/debian.d/live-generic64.cfg`:

```grub
for isofile in $isopath/debian-live-12*-amd64-*.iso; do
  if [ -e "$isofile" ]; then
    regexp --set=isoname "$isopath/(.*)" "$isofile"
    submenu "$isoname ->" "$isofile" {
      iso_path="$2"
      loopback loop "$iso_path"
      menuentry "Live (amd64)" {
        bootoptions="findiso=$iso_path boot=live components quiet splash"
        linux (loop)/live/vmlinuz $bootoptions
        initrd (loop)/live/initrd.img
      }
    }
  fi
done
```

(Shortened excerpt - real templates also list a failsafe entry; copy the existing file
and adjust its ISO glob and kernel/initrd paths.)

At install time `scripts/gen.py` extracts `data/multibootusb/grub/menus.zip` to the USB
disk, so after editing files under `menus/` rebuild the archive from the same directory
(`build_pkg` does this automatically). `tests/test_menus.py` checks that `menus.zip` and
the directory contents match.

## Verify locally

```bash
python -m unittest discover -s tests -v
```

Relevant tests: `tests/test_distro.py` (detection rules) and `tests/test_menus.py` (menu
layout and ISO file-name matching). Real USB writes and boots are not part of CI - state
in the pull request what you could and could not test on hardware.

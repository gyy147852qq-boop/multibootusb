# Contributing / 参与贡献

Thanks for helping improve MultiBootUSB. This is a community-maintained fork of the
original `mbusb/multibootusb` project (upstream has been inactive since 2019).
Everything here is GPL-2.0-or-later: by submitting an issue, patch or pull request you
agree that your contribution is released under the same licence (see `LICENSE.txt`),
and you keep the credit of the original authors (Sundar, Ian Bruce and all upstream
contributors).

> 本仓库是 `mbusb/multibootusb` 的社区维护 fork。所有贡献均按 GPL-2.0-or-later 发布，
> 请保留原作者（Sundar、Ian Bruce 及上游贡献者）署名。提 issue 与 PR 请发到本 fork，
> 上游已无人回应。

## Scope / 维护范围

We keep the project **buildable and usable on current Python, Windows and Linux
releases**, and fix bugs that can be reproduced and verified locally. See the
"Project status and contributing" section of [README.md](README.md) for the current list
of maintained changes.

In scope / 受理：

- packaging and dependency fixes (`pip install -e .`, PyInstaller Windows bundle)
- startup/CLI errors and clear error messages
- distro detection and GRUB/syslinux menu updates for current ISO releases
- unit tests and documentation

Out of scope / 不受理（只记录不承诺）：

- platform ports (macOS, ARM, FreeBSD/pfSense, AIX, ...), Snap/Flatpak/PPA packaging
- Secure Boot signing, multi-version Windows installer layouts
- destructive disk operations that cannot be verified without a real USB stick or
  physical test machine

## Reporting an issue / 如何提 Issue

Open issues at <https://github.com/gyy147852qq-boop/multibootusb/issues> and pick the
right template:

- **Bug report** (`.github/ISSUE_TEMPLATE/bug_report.yml`) - required fields:
  1. MultiBootUSB version (`python multibootusb -v`, or the release zip name)
  2. Operating system and version (e.g. Windows 11 23H2, Ubuntu 24.04)
  3. ISO distribution and version (e.g. Ubuntu 24.04.1 desktop amd64)
  4. Whether the USB disk is partitioned as GPT and whether the machine booted via UEFI
     or legacy BIOS
  5. Step-by-step reproduction
  6. Log: `multibootusb.log` from the working directory (or the console output)
  - Optional but very helpful: a screenshot of the error dialog.

  > 提 bug 请务必附上：版本、系统、ISO 发行版与版本、U 盘是否 GPT / 是否 UEFI 启动、
  > 重现步骤、`multibootusb.log` 日志；有报错截图更好。缺日志或缺 ISO 版本的 issue 会被
  > 标记为 `needs-info`。

- **Distribution / ISO request** (`.github/ISSUE_TEMPLATE/distro_request.yml`) - when a
  distro is not detected, boots to a wrong menu, or you want it supported. Include the
  distribution and version, the exact ISO file name, and the relevant `grub.cfg` /
  `loopback.cfg` fragment from inside the ISO.

Before opening an issue, please read the troubleshooting notes in
[README.md](README.md) and check whether an existing issue already covers it.

## Submitting a pull request / 如何提 PR

1. **Base your branch on `maintenance/bootstrap`** and target that branch in the PR.
   `master` is the untouched upstream history; do not open PRs against it.
2. Keep the change small and focused, and follow the existing code style.
3. **Run the tests before pushing**:
   ```bash
   python -m unittest discover -s tests -v
   ```
   CI runs the same suite on Windows and Linux (Python 3.9, 3.12, 3.13) plus an import
   smoke test. All jobs must be green.
4. **Do not introduce new third-party dependencies** unless there is no alternative; if
   you really must, explain why in the PR and update `setup.py` / `pyproject.toml`
   accordingly.
5. **Never touch destructive disk-writing paths casually.** Changes to code that formats,
   partitions or writes to a USB disk (`scripts/usb.py`, `scripts/syslinux.py`,
   `scripts/imager.py`, `scripts/iso.py`, raw `dd`/diskpart paths, ...) must be clearly
   called out in the PR description and covered by mocks/unit tests. Do not run real
   write operations on a system disk.
6. Update `README.md` / `docs/` whenever behaviour or supported ISOs change.
7. Keep script line endings **LF**. `.gitattributes` enforces `eol=lf` for `*.py`,
   `*.sh` and the launcher scripts; do not convert files back to CRLF (see #506).
8. More detailed notes:
   - adding or updating a distribution (detection rules + GRUB menu templates):
     [`docs/adding-distros.md`](docs/adding-distros.md)
   - translations: [`docs/translations.md`](docs/translations.md) (the UI is currently
     English only; a translation needs catalogs and loader code)
   - prebuilt binaries and boot files under `data/`: [`docs/binary-assets.md`](docs/binary-assets.md)

> PR 必须基于 `maintenance/bootstrap` 分支；提交前跑
> `python -m unittest discover -s tests -v`；不引入新依赖；改动写盘/分区/格式化相关路径
> 必须在 PR 里明确标注并带 mock 单测；不要对系统盘做真实写盘。

## Translations / 翻译

The user interface is English only at the moment. For adding a language (Qt Linguist
`.ts` -> `.qm` workflow) see [`docs/translations.md`](docs/translations.md).

## Licence and credits / 许可与署名

- Project licence: **GPL-2.0-or-later** (`LICENSE.txt`).
- Keep the copyright headers of original authors intact; new files may add your own
  copyright line above the GPL notice.
- By contributing you confirm the code is your own work or is compatible with
  GPL-2.0-or-later.

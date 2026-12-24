# MultiBootUSB（社区维护版）

[English](README.md) | **简体中文**

> **活跃维护的社区分支。** 原项目 MultiBootUSB 由 Sundar 创建、Ian Bruce 共同开发；上游仓库
> `mbusb/multibootusb` 自 2019 年起无人维护（最后一次发版是 2018 年 4 月的 v9.2.0）。
> 本分支让它在新版 Python / Windows / Linux 上重新可用。
>
> **⚠️ 原官网 `multibootusb.org` 域名已过期，现在不归本项目所有，请勿从其下载安装包**
> （已被重定向到无关站点）。请只从本仓库的
> [Releases](https://github.com/gyy147852qq-boop/multibootusb/releases) 下载，或按下面的说明从源码运行。

## 下载

| 平台 | 产物 | 位置 |
|---|---|---|
| Windows 10/11 x64 | 免装 Python 的便携包（`multibootusb-<版本>-windows-x64.zip` + `.sha256`，约 53 MB） | [最新 Release](https://github.com/gyy147852qq-boop/multibootusb/releases/latest) |
| Linux | 源码运行（Python 3.9+，见下） | 本页 |
| 任意系统 | 最新源码 | `git clone https://github.com/gyy147852qq-boop/multibootusb.git`（默认分支 `maintenance/bootstrap`） |

Windows 便携包解压后运行 `multibootusb\multibootusb.exe`（会弹 UAC，写 U 盘需要管理员权限）。

## 这个 fork 修了什么

- **在现代 Python 上能跑**：Python 3.9 / 3.12 / 3.13；`pip install -e .` 恢复可用；缺依赖时给出可执行的报错，而不是 `NameError: admin`（#253、#468）；`-h` / `-v` 不再触发 UAC。
- **新版发行版 ISO 能识别**：Ubuntu 22.04/24.04（19.10 起不再写 `boot=casper`）、Debian 10–13 live、Arch（2023+ 的 `vmlinuz-linux` 布局），并吸收上游 PR #571、#539、#542；修复 slitaz / PartedMagic 关键字误判（#420、#401）。
- **有 CI 和测试**：GitHub Actions 在 Windows + Linux × Python 3.9/3.12/3.13 上跑 100+ 个单元测试（上游没有 CI）；每次推送自动构建 Windows 便携包。
- **文档与代码一致**：README 有 11 个命令行选项对照表和 18 条排障对照表；[`docs/issue-triage.md`](docs/issue-triage.md) 把上游 191 个未关 issue 全部归类。

## 从源码运行

```bash
git clone https://github.com/gyy147852qq-boop/multibootusb.git
cd multibootusb
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1     Linux: source .venv/bin/activate
python -m pip install -e .
python multibootusb            # Windows 会自动请求管理员权限；Linux 用 sudo python multibootusb
python multibootusb -h         # 帮助，不需要管理员权限
```

Linux 还需要系统包：`python3-dbus`、`7zip`、`parted`、`mtools`、`util-linux`（以及 `udisks2` 服务）。

**可选依赖 QEMU**：仅 GUI 里的「Boot ISO / Boot USB」测试引导功能需要 QEMU（在虚拟机里启动镜像，不用重启真机）。Ubuntu/Debian 安装 `sudo apt install qemu-system-x86`，Fedora 安装 `sudo dnf install qemu-system-x86`；不装 QEMU 只影响这两个测试引导按钮（会提示 `Please install qemu to use this feature.`），安装 ISO、制作 U 盘和真机启动都不受影响。Windows 便携包已内置 QEMU。

**支持的发行版**：识别规则在 `scripts/distro.py`，菜单模板在 `data/multibootusb/grub/menus/<发行版>.d/*.cfg`，覆盖 100+ 发行版与救援工具（Ubuntu/Kubuntu/Lubuntu 等衍生版、Debian/Kali/Devuan/MX/Parrot、Arch/Manjaro、Fedora/CentOS/RHEL、openSUSE、Gentoo、Slackware、Alpine、Clonezilla、GParted Live、PartedMagic、SystemRescueCd、Memtest86+、FreeBSD 等，完整说明见 [README.md](README.md#supported-distributions)）。未识别的 ISO 仍会尝试通用 `memdisk` 方式引导（需足够内存）；如需适配新版 ISO，见 [`docs/adding-distros.md`](docs/adding-distros.md)。

## 常用命令行

```text
python multibootusb -c -i /path/to/linux.iso -t /dev/sdb1   # 安装 ISO 到 U 盘分区（Linux）
python multibootusb -c -y -i a.iso,b.iso -t G:              # Windows 无人值守安装多个 ISO
python multibootusb -c -u -t G:                             # 卸载 U 盘里的某个发行版
python multibootusb -c -r -i image.iso -t G:                # 直接写入整盘（会清空数据，需确认）
```

完整参数、示例和排障表见 [README.md](README.md) 的 *Command-line usage* 与 *Troubleshooting*。

## 维护边界（先说清楚）

- **尚未在真实 U 盘上做写盘和引导验证**（需要真实硬件）：遇到问题请按模板提 issue 并附上日志 `multibootusb.log`。
- 这是一个社区分支，与上游原作者无隶属关系；GPL-2.0-or-later 许可证保留原作者署名。

## 参与 / 反馈

- 提 issue / PR 请到本 fork：<https://github.com/gyy147852qq-boop/multibootusb/issues>
- 贡献指南：[`CONTRIBUTING.md`](CONTRIBUTING.md)
- 开发者说明：添加/更新发行版 [`docs/adding-distros.md`](docs/adding-distros.md)、翻译流程 [`docs/translations.md`](docs/translations.md)（当前界面仅英文）、`data/` 内置二进制说明 [`docs/binary-assets.md`](docs/binary-assets.md)
- 想动手：`docs/issue-triage.md` 的“待办/可做”一栏就是现成的任务池。

## 许可证与致谢

GNU General Public License v2 or later（见 `LICENSE.txt`）。原作者：Sundar；共同作者：Ian Bruce；以及上游历史中的其他贡献者。

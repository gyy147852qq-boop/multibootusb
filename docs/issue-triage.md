# MultiBootUSB 上游未关 issue 分类 triage

> 生成日期：2026-12-24　数据源：`mbusb/multibootusb` 全部未关闭 issue（`gh issue list --state open --limit 300`）
> 共 **191** 条，原始 JSON 快照保存在仓库外 `D:\Dev\oss-screen\multibootusb-audit\issues-open.json`（不提交进 git）。
>
> 仅做本地导出，未在 GitHub 上评论、打标签或关闭任何 issue。表格只含公开的 issue 编号、标题、年份与基于标题/正文摘要的人工判断，不含作者名等个人隐私。

## 口径说明

### 处置建议（5 档）

| 处置建议 | 含义 | 条数 | 占比 |
|---|---|---:|---:|
| 本 fork 已修 | 根因已在 fork `maintenance/bootstrap` 分支修复并有提交/测试可查，上游 issue 仍未关闭。 | 10 | 5.2% |
| 本 fork 已缓解 | fork 已通过打包、文档、错误提示、继承上游修复或部分功能更新降低影响，但未完全复现/覆盖原 issue。 | 20 | 10.5% |
| 待办可做 | 可在本地 Windows 环境下通过代码、测试或文档推进，无需真实 U 盘或 Linux 真机。 | 94 | 49.2% |
| 需 Linux 真机或真实 U 盘 | 涉及写盘、真实引导、Linux 设备/文件系统行为或硬件兼容，必须在真机/真实 U 盘验证，按约定只记录不执行。 | 37 | 19.4% |
| 上游特性/超范围 | 属于上游未实现的新功能、平台移植（macOS/ARM 等）、治理/基础设施，或依赖第三方签名/仓库，fork 不做。 | 30 | 15.7% |

### 主题分类（8 类）

| 分类 | 条数 | 本 fork 已修 | 本 fork 已缓解 | 待办可做 | 需 Linux 真机或真实 U 盘 | 上游特性/超范围 |
|---|---:|---:|---:|---:|---:|---:|
| 发行版/ISO 兼容 | 51 | 5 | 1 | 40 | 2 | 3 |
| 启动/UEFI/GRUB | 27 | 0 | 0 | 9 | 14 | 4 |
| 崩溃/报错 | 26 | 5 | 3 | 18 | 0 | 0 |
| U 盘/设备与磁盘 | 22 | 0 | 0 | 4 | 18 | 0 |
| 安装/依赖/打包 | 16 | 0 | 6 | 5 | 0 | 5 |
| Windows | 19 | 0 | 3 | 6 | 3 | 7 |
| 功能请求/平台扩展 | 14 | 0 | 0 | 6 | 0 | 8 |
| 网站/文档/治理 | 16 | 0 | 7 | 6 | 0 | 3 |
| **合计** | **191** | **10** | **20** | **94** | **37** | **30** |

### 快照概况

- 未关 issue 总数：**191**；按创建年份：2017 年 28 条、2018 年 66 条、2019 年 43 条、2020 年 33 条、2021 年 8 条、2022 年 5 条、2023 年 5 条、2024 年 2 条、2025 年 1 条。
- 带标签的 issue 仅 **3** 条（`enhancement` 1、`help-wanted` 2），其余 **188** 条无标签，上游 issue 管理实际处于停滞状态。
- 处置分布：`本 fork 已修` 10 条、`本 fork 已缓解` 20 条可直接对应 fork 提交；`待办可做` 94 条是后续 T6/T7 与识别规则迭代的候选池；`需 Linux 真机或真实 U 盘` 37 条只登记不执行；`上游特性/超范围` 30 条建议保持原状或由维护者统一说明。

## 本 fork 已合并修复对照

以下编号均经 `gh` 核实状态（`gh issue list` / `gh api repos/mbusb/multibootusb/issues/<n>`）：被引用的 #539/#542/#571 实际是 **PR**（`pull_request` 字段存在、状态 open、未合并），因此不在 191 条 open issue 列表内；其余为仍处于 open 的 issue。

| 编号 | 上游类型/状态 | fork 提交 | 对应修复 |
|---|---|---|---|
| #253 | issue（仍 open） | `2ae9068` | 入口脚本吞掉 ImportError → 下游 `Config/admin` 未定义；现改为打印缺失依赖并退出，`setup.py` 声明 PyQt5/wmi/pywin32 依赖。 |
| #468 | issue（仍 open） | `2ae9068` | 与 #253 同源：`'config' is not defined`；同一提交修复。 |
| #554 | issue（仍 open） | `2ae9068` | 持久化滑块 `setMaximum()` 传入浮点数；吸收 PR #571 后强制 `int()`。 |
| #565 | issue（仍 open） | `2ae9068` | 选第二个下拉框后崩溃，根因同 #554（PR #571）。 |
| PR #571 | PR（仍 open） | `2ae9068` | 上游 `Update mbusb_gui.py`；已本地吸收为 `int(config.persistence_max_size / 1024 / 1024)`。不是 issue，不计入 191 条统计。 |
| #478 | issue（仍 open） | `3e883c0` | Ubuntu 19.10+ 不再写 `boot=casper`；`distro.py` 新增 `casper/vmlinuz` 识别，`update_cfg_file.py` 兼容 `/casper/` 路径。 |
| #511 | issue（仍 open） | `3e883c0` | Ubuntu 20.04 focal 无法识别，根因同 #478，同一提交修复。 |
| #508 / #515 | issue（仍 open） | `3e883c0` | Kubuntu 20.04 / Ubuntu、Kubuntu 20.04 不识别，与 #478/#511 同源（casper 识别）。 |
| #485 | issue（仍 open） | `3e883c0` | Arch 引导找不到文件：新增 `arch/boot/x86_64/vmlinuz-linux` 与 `archisosearchuuid` 识别，菜单兼容 `vmlinuz-linux`/`initramfs-linux.img`。 |
| PR #539 | PR（仍 open） | `dec76b6` | Ubuntu live-server GRUB 菜单；已吸收为 `ubuntu.d/live-server-generic.cfg`。不是 issue，不计入 191 条统计。 |
| PR #542 | PR（仍 open） | `dec76b6` | Finnix GRUB 菜单；已吸收为 `finnix.d/live-generic.cfg`。不是 issue，不计入 191 条统计。 |
| #439 | issue（仍 open） | `继承上游 91f494c` | UEFI 引导 Windows 安装器不工作：上游提交已合入 master，fork 继承，待真机确认（记为已缓解）。 |
| #459 | issue（仍 open） | `继承上游 0b504f2` | Windows ISO 被误判为 `memdisk_iso`：上游提交在 fork 历史中（记为已缓解）。 |
| #550 | issue（仍 open） | `继承上游 0b71b41 + 2ae9068` | 入口脚本 `is ''` 字面量比较已由上游修正；`usb.py`/`syslinux.py` 的 SyntaxWarning 在 2ae9068 清除。 |

已合并修复对应的 fork 提交：`2ae9068`（打包/依赖/入口诊断/PR #571）、`dec76b6`（吸收 PR #539/#542、README 重写）、`3e883c0`（现代 Ubuntu/Debian/Arch 识别与 GRUB 菜单）、`bf5f195`（入口/CLI/识别单测）。

## 分类清单

每条格式：issue 号、标题、创建年份、处置建议、一句话理由。同一 issue 只归入一个主题。

### 发行版/ISO 兼容（51 条）

| # | 标题 | 年份 | 建议 | 理由 |
|---:|---|---:|---|---|
| 99 | No persistence (debian and fedora) | 2017 | 需 Linux 真机或真实 U 盘 | Debian/Fedora 持久化未生效，需真机验证 casper-rw/live-rw 参数 |
| 113 | Bootable ISO is not detected as bootable | 2017 | 待办可做 | DSLinux 小镜像被判定不可引导，需补检测规则 |
| 172 | Distro kodachi support | 2017 | 待办可做 | Kodachi 发行版未收录识别规则 |
| 178 | Avira Rescue System doesnt work | 2017 | 待办可做 | Avira Rescue System 无对应引导配置 |
| 179 | Freenas and HDClone 6 not supported | 2017 | 待办可做 | FreeNAS/HDClone 6 未收录识别规则 |
| 192 | Can't write Fedora 26 netinst | 2017 | 待办可做 | Fedora 26 netinst 写入失败，需检查镜像检测与复制逻辑 |
| 197 | Support for ESXi - Preferably 6.5 | 2017 | 上游特性/超范围 | VMware ESXi 安装镜像非标准 live ISO，引导链不支持 |
| 200 | bitdefender v3 | 2017 | 待办可做 | Bitdefender Rescue 未收录识别规则 |
| 222 | Support for pfSense / FreeBSD | 2017 | 上游特性/超范围 | pfSense/FreeBSD 引导链与 Linux 差异大，属上游未实现特性 |
| 231 | OPNSense does not boot | 2017 | 待办可做 | OPNsense 基于 FreeBSD，无对应菜单 |
| 241 | Mageia 6 support | 2017 | 待办可做 | 上游已有 Mageia 修复提交，需回归验证后可建议关闭 |
| 258 | unable to update kali Linux with persistence | 2018 | 待办可做 | Kali 持久化更新流程未适配 |
| 262 | work around to debian installs, please post fix | 2018 | 待办可做 | Debian 安装器引导需补充/修正菜单 |
| 267 | lmde - "Linux Mint Debian Edition" doesnt work | 2018 | 待办可做 | LMDE 未被正确识别或引导 |
| 272 | Can't boot ezgolinux | 2018 | 待办可做 | Ezgolinux 引导配置缺失 |
| 292 | MorpheusArch Linux is not supported at the moment | 2018 | 待办可做 | MorpheusArch 未收录识别规则 |
| 308 | WIFISLAX support | 2018 | 待办可做 | Wifislax 已有改写基础，需补全识别规则并验证 |
| 375 | Parted magic boot errors | 2018 | 待办可做 | Parted Magic 引导报错，需核对其内核/initrd 参数 |
| 389 | Puppy Linux not supported | 2018 | 待办可做 | Puppy Linux 引导方式特殊，需新增支持 |
| 392 | Can't install Ubuntu 18.04 | 2018 | 待办可做 | Ubuntu 18.04 安装失败，需复现早期 casper 路径问题 |
| 393 | Can't install Ubuntu 14.04.5 simultaneously with Ubuntu 16.04.4 | 2018 | 待办可做 | 同盘安装两个 Ubuntu 存在目录/引导冲突 |
| 395 | Can't install Slackware 14.2 | 2018 | 待办可做 | Slackware 14.2 未正确安装或引导 |
| 396 | SystemRescueCD 5.2.2 not booting from BIOS/UEFI | 2018 | 待办可做 | SystemRescueCD 5.2.2 的 BIOS/UEFI 引导配置过旧 |
| 401 | PartedMagic distro detection Fails due to SuperGrubDisk detection rule | 2018 | 待办可做 | PartedMagic 被 SuperGrubDisk 规则误判，需调整检测优先级 |
| 408 | Artix Linux Support | 2018 | 待办可做 | Artix Linux 未收录识别规则 |
| 412 | GRML Forensic 2017.09-1 - FAILURE | 2018 | 待办可做 | GRML Forensic 引导失败，需补菜单 |
| 413 | ReactOS -- 'Invalid or corrupt kernel image' | 2018 | 待办可做 | ReactOS 内核镜像格式不兼容 |
| 420 | Many distros and non-Linux OS detected as 'slitaz' | 2018 | 待办可做 | 多个发行版被误判为 slitaz，需收紧检测关键字 |
| 421 | opensuse leap 15 iso  boot error | 2018 | 待办可做 | openSUSE Leap 15 引导失败，需核对菜单 |
| 428 | Infinte loop(?) when installing Knoppix V8.2 DVD (English) | 2018 | 待办可做 | Knoppix DVD 安装循环，需检查复制与检测逻辑 |
| 435 | Ubuntu 18.10 not supported + error | 2018 | 待办可做 | Ubuntu 18.10 未被识别并报错 |
| 436 | Create of file casper-rw fails | 2019 | 待办可做 | casper-rw 文件创建失败，需检查空间与权限逻辑 |
| 448 | Cannot boot SystemRescueCD 6.0.3 | 2019 | 待办可做 | SystemRescueCD 6.0.3 引导配置缺失 |
| 452 | Add support for Bodhi Linux 5.x legacy (18.04) | 2019 | 待办可做 | Bodhi Linux 5.x legacy 未收录 |
| 453 | Add FreeNas to supported ISO's | 2019 | 上游特性/超范围 | FreeNAS 为安装镜像，无 live 引导配置可复用 |
| 474 | Debian 10.1 and SystemRescue6.0.3 don't boot | 2019 | 待办可做 | Debian 10.1/SystemRescue 6.0.3 引导失败；T3 已补 Debian live 菜单，待验证 |
| 478 | multibootusb broken for Ubuntu 19.10 | 2019 | 本 fork 已修 | Ubuntu 19.10+ 不再写 boot=casper 导致误判；3e883c0 已按 casper/vmlinuz 识别 |
| 485 | Multibootusb can't find files when booting arch linux | 2019 | 本 fork 已修 | archiso 2023+ 改用 archisosearchuuid 与 vmlinuz-linux；3e883c0 已更新识别与菜单 |
| 498 | hang on knoppix_V8.6.1-2019-10-14-EN.iso install | 2020 | 待办可做 | Knoppix 8.6.1 安装卡死，需复现 |
| 500 | persistence issues w/ Kali Linux | 2020 | 需 Linux 真机或真实 U 盘 | 已核对 Kali 2019.4：识别为 debian，持久化文件为 /multibootusb/<iso>/persistence（非 casper-rw，ext3 含 persistence.conf），tweak 后 persistence-path 与 live-boot 期望路径一致，本地无确定性缺陷，需真机复验 |
| 503 | Wrong distro detection | 2020 | 待办可做 | 发行版识别错误，需据反馈的 ISO 补检测规则 |
| 508 | Kubuntu 20.04 will not install | 2020 | 本 fork 已修 | Kubuntu 20.04 不识别与 #478/#511 同源；3e883c0 已修 casper 识别 |
| 511 | doesn't recognise focal fossa 20 iso | 2020 | 本 fork 已修 | Ubuntu 20.04 focal 不识别根因同 #478；3e883c0 已修 |
| 513 | Clonezilla crashes when booting in RAM mode | 2020 | 待办可做 | Clonezilla RAM 模式引导崩溃，需核对内核参数 |
| 515 | Ubuntu and Kubuntu 20.04 are not supported | 2020 | 本 fork 已修 | Ubuntu/Kubuntu 20.04 不识别与 #478/#511 同源；3e883c0 已修 |
| 524 | cannot boot memtest86-iso.iso | 2020 | 待办可做 | memtest86 ISO 未收录引导配置 |
| 527 | Support for 2020 series distros | 2020 | 本 fork 已缓解 | T3 已补 Ubuntu 22.04/24.04、Debian 10–13 live、Arch 菜单与识别，其余 2020+ 发行版待续 |
| 531 | MXLinux 19 not working with 9.2.0 | 2020 | 待办可做 | MXLinux 19 未被识别或引导 |
| 535 | Current hardware and ~20 LiveCDs - tried out within mbusb, on 10th and 7th gen Intel | 2020 | 待办可做 | 20 个 LiveCD 兼容性记录，可作为回归测试样本 |
| 551 | exist Persistence between sessions - boot to an iso | 2021 | 待办可做 | 持久化重启后失效，需检查 casper-rw/live-rw 参数 |
| 559 | Tails does not boot with boot option `union=aufs` | 2022 | 待办可做 | Tails 使用 union=aufs，需更新其引导参数 |

### 启动/UEFI/GRUB（27 条）

| # | 标题 | 年份 | 建议 | 理由 |
|---:|---|---:|---|---|
| 187 | Secure boot violation, invalid signature detected | 2017 | 上游特性/超范围 | Secure Boot 需微软签名的 shim/GRUB，上游无签名链 |
| 248 | EFI boot using grub does not work for debian-live-9.3.0-cinnamon | 2017 | 待办可做 | Debian live 9.3 EFI 下 GRUB 引导配置需修正 |
| 257 | Booting to Kali Linux fails right at end | 2018 | 待办可做 | Kali 引导末尾失败，需核对菜单/内核路径 |
| 266 | Issues installing grub in debian 8.1 installer | 2018 | 待办可做 | Debian 8.1 安装器 GRUB 引导配置问题 |
| 324 | Drive will not boot | 2018 | 需 Linux 真机或真实 U 盘 | U 盘写完后无法引导，需真机按 BIOS/UEFI 复现 |
| 329 | multibootusb 9.2 - Manjaro - Start kernel first. | 2018 | 待办可做 | Manjaro 报 Start kernel first，需修正内核路径/菜单 |
| 341 | Two linux distro boot problems | 2018 | 需 Linux 真机或真实 U 盘 | 两个发行版引导冲突，需真机逐项复现 |
| 346 | USB stops booting after some time and cross-OS updating | 2018 | 需 Linux 真机或真实 U 盘 | U 盘一段时间后失联/跨系统更新损坏，需真机复现 |
| 350 | Debian 9 Iso hangs forever at INFO Probing 'constitution.txt'! | 2018 | 待办可做 | Debian 9 live 卡在 initrd probing，需核对内核参数 |
| 360 | Windows and Linux ISOs - Linux ISOs will not boot | 2018 | 需 Linux 真机或真实 U 盘 | Windows+Linux 共存时 Linux 不引导，需真机复现引导链 |
| 399 | Installation from ISO's do not boot | 2018 | 需 Linux 真机或真实 U 盘 | ISO 安装后无法引导，需真机确认 |
| 404 | Can't Start windows or manjaro from usb | 2018 | 需 Linux 真机或真实 U 盘 | Windows/Manjaro 无法从 U 盘启动，需真机复现 |
| 405 | I can boot from my usb！ | 2018 | 需 Linux 真机或真实 U 盘 | Arch Linux 双系统引导求助，信息不足且需真机 |
| 422 | Can't boot ISO image that contains spaces in their filenames | 2018 | 待办可做 | ISO 文件名含空格时引导失败，需修正配置中的路径/引号处理 |
| 446 | Does not boot | 2019 | 需 Linux 真机或真实 U 盘 | 安装后无法引导，信息不足需真机复现 |
| 449 | error-messages when shutting down ISO from multiboot-usb-stick | 2019 | 待办可做 | 关闭 ISO 会话时出现报错，需核对卸载与菜单清理 |
| 450 | Boot from Hard Disk solved | 2019 | 上游特性/超范围 | 已标记 solved（Boot from Hard Disk），无待办代码工作 |
| 451 | Can't boot GRUB2 from second partiton | 2019 | 需 Linux 真机或真实 U 盘 | 无法从第二分区引导 GRUB2，需真机验证分区方案 |
| 467 | Error: Invalid File Name, You Need to Load the Kernel First | 2019 | 待办可做 | 引导报 Invalid File Name / You Need to Load the Kernel First，需修文件名/引号处理 |
| 496 | I CAN'T BOOT MY PC! | 2019 | 需 Linux 真机或真实 U 盘 | 无法引导且可能损坏启动项，需真机谨慎复现 |
| 501 | UEFI without FAT32 partition | 2020 | 上游特性/超范围 | UEFI 规范要求 FAT 分区，非代码缺陷，适合在文档说明 |
| 507 | Support for 32bit bios with 64bit CPU? | 2020 | 上游特性/超范围 | 32 位 BIOS 兼容属固件/引导器选择问题，非 fork 主线 |
| 520 | cannot boot from USB | 2020 | 需 Linux 真机或真实 U 盘 | 无法从 U 盘启动，需真机复现 |
| 528 | Booting MultibootUSB stuck on δRÉNFTS at boot | 2020 | 需 Linux 真机或真实 U 盘 | 启动卡在乱码 NTFS 字样，需真机复现 |
| 530 | Ok with Legacy Bios / KO with UEFI | 2020 | 需 Linux 真机或真实 U 盘 | Legacy BIOS 可用但 UEFI 不可用，需真机验证 |
| 555 | unknown filesystem with grub2 | 2022 | 待办可做 | GRUB2 报 unknown filesystem，需核对分区/文件系统处理 |
| 556 | black screen | 2022 | 需 Linux 真机或真实 U 盘 | 启动黑屏，需真机复现 |

### 崩溃/报错（26 条）

| # | 标题 | 年份 | 建议 | 理由 |
|---:|---|---:|---|---|
| 188 | Error: Unable to create io-slave | 2017 | 待办可做 | KDE io-slave 报错，需补充环境细节复现 |
| 253 | Unable to start: Config is not defined | 2018 | 本 fork 已修 | 入口脚本吞 ImportError 导致后续 Config/admin 未定义；2ae9068 已改清晰报错并补依赖声明 |
| 260 | Trouble with startup (on Wayland) | 2018 | 待办可做 | Wayland 下启动异常，可补 QT_QPA_PLATFORM 说明或兼容处理 |
| 368 | Error writing to disk - not displayed | 2018 | 待办可做 | 写盘错误未在界面显示，需补错误上报 |
| 400 | The progress bar is not filling up | 2018 | 待办可做 | 进度条不更新，属 GUI 进度回调问题 |
| 409 | cli unin_distro() is not defined | 2018 | 待办可做 | CLI 函数名与文档不一致（unin_distro vs uninstall_distro），需补别名或修文档 |
| 423 | fatal error version 9.2.0 on different windows versions | 2018 | 待办可做 | 9.2.0 在多版本 Windows 上报 fatal error，需日志复现 |
| 432 | Centos 7 1810 - ISO not copied fully - mutibootusb says "Installed Successfully" | 2018 | 待办可做 | CentOS 7 镜像未复制完整却提示成功，需补完整性校验 |
| 438 | Nonstandard use of size units (G as 1024 prefix) | 2019 | 待办可做 | 界面把 GiB 标成 G，属单位显示问题 |
| 455 | multiboot does not work at commandline | 2019 | 待办可做 | 命令行模式不可用，需逐项复现 CLI 路径 |
| 461 | can't open my usb stick after UnicodeDecodeError | 2019 | 待办可做 | UnicodeDecodeError 后 U 盘无法打开，需处理非 UTF-8 输出 |
| 462 | Multiboot usb closes after the installation of iso to usb | 2019 | 待办可做 | 安装 ISO 后程序退出，需复现崩溃栈 |
| 468 | Cannot launch. ('config' is not defined) | 2019 | 本 fork 已修 | 与 #253 同源：入口吞 ImportError 报 'config' is not defined；2ae9068 已修 |
| 472 | MultiBootUSB 9.2.0 stuck at 100% "Please wait..." | 2019 | 待办可做 | 9.2.0 卡在 100% Please wait，需检查线程/收尾逻辑 |
| 480 | the master seems have problem cannot find menus.zip | 2019 | 本 fork 已缓解 | 仓库已含重建后的完整 menus.zip（135 个 cfg），打包内嵌 data/；原缺文件问题已缓解 |
| 484 | Can't edit syslinux.cfg: editor can not be called | 2019 | 待办可做 | 外部编辑器调用 xdg-open/sudo 失败，需允许配置编辑器 |
| 494 | Cannot run application due to undefined name. | 2019 | 本 fork 已缓解 | 9.2.0 旧 .deb 的 undefined name；fork 不再依赖旧 deb，改为源码安装与 PyInstaller 打包 |
| 502 | interface buttons have no icon in Ubuntu-gnome 14.04.5 | 2020 | 待办可做 | Ubuntu 14.04 图标缺失，属 GUI 资源路径问题（环境较旧） |
| 510 | XDG_RUNTIME_DIR not set in the environment | 2020 | 待办可做 | 未设置 XDG_RUNTIME_DIR 的环境下 Qt 告警/异常，可补默认值 |
| 517 | TypeError: 'NoneType' object is not subscriptable while installing | 2020 | 待办可做 | 安装时报 NoneType not subscriptable，需定位空对象路径 |
| 545 | Cannot add ISO | 2021 | 待办可做 | 无法添加 ISO，信息不足需复现 |
| 548 | git version crashes on selecting an iso file, 9.2.0-5 never launches GUI | 2021 | 本 fork 已修 | 选 ISO 崩溃与 #554/#565 滑块崩溃同源，GUI 不启动与入口依赖问题同源；2ae9068 已修 |
| 550 | on Fedora.... | 2021 | 本 fork 已缓解 | 入口脚本 is 字面量比较已由上游 0b71b41 修正（fork 继承），其余 SyntaxWarning 在 2ae9068 清除 |
| 554 | In some cases it gives a float | 2021 | 本 fork 已修 | 持久化滑块 setMaximum 传入浮点数触发崩溃；2ae9068 吸收 PR #571 修复 |
| 564 | [1]    32273 IOT instruction (core dumped)  python3 /usr/bin/multibootusb | 2023 | 待办可做 | Python3 启动即 core dump，需 Linux 环境复现 |
| 565 | Crash after second drop-down-list | 2023 | 本 fork 已修 | 第二次下拉框后崩溃：滑块上限浮点；2ae9068 吸收 PR #571 转 int 修复 |

### U 盘/设备与磁盘（22 条）

| # | 标题 | 年份 | 建议 | 理由 |
|---:|---|---:|---|---|
| 154 | [Linux] Corrupted FAT32 partition after syslinux install | 2017 | 需 Linux 真机或真实 U 盘 | 安装 syslinux 后 FAT32 分区损坏，需真实 U 盘复现且风险高 |
| 171 | Multibootusb should unmount any partitions it mounted when finished/closed | 2017 | 待办可做 | 退出时未卸载自己挂载的分区，可在代码层补清理 |
| 245 | mmove segfault 8.9.0 during install distro | 2017 | 需 Linux 真机或真实 U 盘 | mtools mmove 段错误，属外部工具与真实写盘行为 |
| 264 | does not install syslinux | 2018 | 需 Linux 真机或真实 U 盘 | syslinux 安装失败，需真实 U 盘/分区复现 |
| 265 | Unable to detect USB disk | 2018 | 需 Linux 真机或真实 U 盘 | 无法识别 U 盘，需真机核对 udisks2/pyudev |
| 323 | multibootusb deleted 90 GB of my data | 2018 | 需 Linux 真机或真实 U 盘 | 报告删除 90GB 数据，高危写盘缺陷，需真实 U 盘谨慎复现 |
| 336 | TypeError installing syslinux... usb_disk[:-1] | 2018 | 待办可做 | 安装 syslinux 报 usb_disk[:-1] TypeError，需检查设备名处理 |
| 361 | multibootusb hangs forever on installing syslinux | 2018 | 需 Linux 真机或真实 U 盘 | 安装 syslinux 卡死，需真实 U 盘复现 |
| 370 | Filesystem UUIDs trim zeroes at start | 2018 | 待办可做 | 文件系统 UUID 去前导零处理有误，属代码逻辑可修 |
| 380 | mbusb@Linux can hang due to sector size mismatch. | 2018 | 需 Linux 真机或真实 U 盘 | Linux 下扇区大小不匹配导致挂起，需真机磁盘验证 |
| 387 | Detects partition but does not recognize it/permit install of distro | 2018 | 需 Linux 真机或真实 U 盘 | 识别到分区但不允许安装，需真机核对分区/文件系统 |
| 391 | gets stuck on installing Syslinux | 2018 | 需 Linux 真机或真实 U 盘 | 卡在安装 syslinux，需真实 U 盘复现 |
| 398 | no checking after drive enable..... and a few boots later and just .......... | 2018 | 需 Linux 真机或真实 U 盘 | 描述模糊的引导/写盘异常，需真机复现并补日志 |
| 427 | Linux problem, No USB device found | 2018 | 需 Linux 真机或真实 U 盘 | Linux 找不到 USB 设备，需真机核对 udisks2/pyudev |
| 430 | mbusb sets `pmbr_boot` gpt flag which breaks boots on Dell XPS 13 | 2018 | 需 Linux 真机或真实 U 盘 | 设置 GPT pmbr_boot 标志导致部分机型无法启动，需真机验证 |
| 442 | No such interface 'org.freedesktop.UDisks2.Filesystem' | 2019 | 待办可做 | 缺少 org.freedesktop.UDisks2.Filesystem 接口，需兼容未挂载/不同 udisks2 版本 |
| 457 | formatting to NTFS does not boot | 2019 | 需 Linux 真机或真实 U 盘 | 格式化为 NTFS 后无法引导，需真实 U 盘验证 |
| 458 | USB drive not detected in BIOS | 2019 | 需 Linux 真机或真实 U 盘 | BIOS 不识别 U 盘，需真机/硬件验证 |
| 465 | Can Not Read Boot Sector | 2019 | 需 Linux 真机或真实 U 盘 | 无法读取引导扇区，需真实 U 盘复现 |
| 479 | multibootusb broken on ubuntu 18.04 | 2019 | 需 Linux 真机或真实 U 盘 | Ubuntu 18.04 上卡在安装 syslinux，需 Linux 真机复现 |
| 521 | Boot USB not working after upgrading from Linux Mint 19.3 to 20 xfce. | 2020 | 需 Linux 真机或真实 U 盘 | 升级 Linux Mint 20 后 U 盘不引导，需真机复现 |
| 529 | Debian-like : problem to write on USBKey | 2020 | 需 Linux 真机或真实 U 盘 | Debian 系写入 U 盘失败，需真实 U 盘复现 |

### 安装/依赖/打包（16 条）

| # | 标题 | 年份 | 建议 | 理由 |
|---:|---|---:|---|---|
| 191 | Package as snap | 2017 | 上游特性/超范围 | Snap 打包需 Snap Store 账号与维护基础设施 |
| 317 | Provide Debian/Ubuntu/PPA/Snap Repository | 2018 | 上游特性/超范围 | PPA/官方仓库需第三方托管账号与长期维护 |
| 437 | Feature Request - Appimage | 2019 | 上游特性/超范围 | AppImage 打包属上游打包基础设施工作 |
| 440 | Cannot use multibootusb in Solus Budgie 3.9999 | 2019 | 待办可做 | Solus 下无法使用，需核对系统依赖（dbus/udisks2） |
| 473 | Missing data files in packaged 9.2.0 Debian release | 2019 | 本 fork 已缓解 | 9.2.0 deb 缺 data 文件；fork 用 setuptools 包数据 + PyInstaller 内嵌 data/ |
| 475 | flatpak image for multibootusb | 2019 | 上游特性/超范围 | Flatpak 打包需 Flathub 基础设施 |
| 486 | Could not find resource 'data/tools/gdisk/gdisk.exe'. | 2019 | 本 fork 已缓解 | 缺 gdisk.exe 资源；fork 打包内嵌 data/，源码安装含包数据 |
| 490 | Hash-Werte der heruntergeladenen Dateien | 2019 | 本 fork 已缓解 | 发布文件哈希；打包脚本已自动生成 .sha256，随 release 一并发布即可 |
| 491 | dbus error file not found, failed to connect to socket | 2019 | 本 fork 已缓解 | dbus 连接失败；README 已列出 python3-dbus 等 Linux 系统依赖 |
| 506 | CRLF makes setup.py not executable on Linux | 2020 | 待办可做 | setup.py 在仓库中仍是 CRLF，需加 .gitattributes 规范换行 |
| 518 | I can't install the .deb | 2020 | 本 fork 已缓解 | 无法安装旧 .deb；README 已改为 pip 源码安装与 PyInstaller 包 |
| 525 | Could not find resource 'data/tools/gptmbr.bin'. | 2020 | 本 fork 已缓解 | 缺 gptmbr.bin 资源；同 #486，打包内嵌 data/ 已缓解 |
| 534 | Can't start the multibootusb aplication in GUI on Kali WSL2 | 2020 | 上游特性/超范围 | Kali WSL2 无图形/USB 直通支持，非 fork 可解 |
| 553 | please install qemu for boot 'multibootusb'  in ubuntu ,why? | 2021 | 待办可做 | README 可补 qemu 依赖说明（测试引导用） |
| 558 | does not work on Devuan Chimaera | 2022 | 待办可做 | Devuan Chimaera 不可用，需核对依赖与 udisks 行为 |
| 568 | not working on debian 11 | 2024 | 待办可做 | Debian 11 不工作，需区分宿主依赖与镜像支持后复现 |

### Windows（19 条）

| # | 标题 | 年份 | 建议 | 理由 |
|---:|---|---:|---|---|
| 177 | MiniXP distributions do not boot. | 2017 | 上游特性/超范围 | MiniXP 为专用古老引导镜像，缺少可测样本，超范围 |
| 203 | Feature request Windows Portable version | 2017 | 本 fork 已缓解 | PyInstaller onedir zip 已提供免安装便携包（仍需 UAC，非单文件） |
| 235 | Windows PE? | 2017 | 上游特性/超范围 | Windows PE 支持属上游未实现特性 |
| 261 | installing Multi Windows Ver ISO's | 2018 | 上游特性/超范围 | 多版本 Windows 安装镜像引导目录冲突，属上游架构限制 |
| 353 | In some MSDN version of Windows ISO , there is no bootmgfw.efi | 2018 | 待办可做 | 部分 MSDN Windows ISO 无 bootmgfw.efi，需补检测与明确报错 |
| 372 | \\.\PhysicalDriveX paths are unreliable with directly flashed ISO to USB | 2018 | 待办可做 | \\.\PhysicalDriveX 路径在直写 ISO 后不可靠，需改进设备路径处理 |
| 386 | windows10 recovery boot : works on qemu, not on standard bios/UEFI | 2018 | 需 Linux 真机或真实 U 盘 | Win10 恢复模式仅 QEMU 可启，需真机 BIOS/UEFI 验证 |
| 394 | Create multibootusb windows 10/7 and linux debian | 2018 | 需 Linux 真机或真实 U 盘 | Windows 10/7 与 Debian 混装引导失败，需真机复现 |
| 411 | EasyRE for Windows 10 | 2018 | 上游特性/超范围 | EasyRE 为第三方专有恢复盘，无标准 ISO 支持 |
| 415 | Install multiples windows versions | 2018 | 上游特性/超范围 | 多 Windows 版本安装属上游架构限制（同 #261/#476） |
| 425 | Cannot UEFI boot Windows 10 1809 | 2018 | 待办可做 | UEFI 下 Win10 1809 无法引导，核对 bootmgfw/GRUB 链 |
| 429 | Cannot BIOS boot Windows 10 1803/1809 on git | 2018 | 待办可做 | BIOS 下 Win10 1803/1809 无法引导，与 #439 修复相关需回归 |
| 439 | Boot to Windows installer not working | 2019 | 本 fork 已缓解 | 上游 91f494c 已修 UEFI 引导 Windows 安装器，fork 继承；待真机确认 |
| 459 | Wrong detection of Windows ISO, detect as memdisk_iso instead | 2019 | 本 fork 已缓解 | 上游 0b504f2 已修 Windows ISO 被误判为 memdisk_iso，fork 继承 |
| 469 | Windows 10 fails exit status 2 | 2019 | 待办可做 | Windows 10 报 exit status 2，需日志复现 |
| 476 | Various version of Windows 10 will overwrite each other | 2019 | 上游特性/超范围 | 多个 Win10 版本相互覆盖，属引导文件同名冲突的架构限制 |
| 522 | Error when writing Windows iso | 2020 | 需 Linux 真机或真实 U 盘 | 写 Windows ISO 报错，需真机复现 |
| 532 | multiple window iso dose not work anymore | 2020 | 上游特性/超范围 | 多 Windows ISO 失效，同 #261/#476 架构限制 |
| 533 | qemu-system-x86_64.exe won't execute missing quotes for test boot ISO | 2020 | 待办可做 | Windows 下 qemu 测试引导缺少引号导致无法执行，可直接修 |

### 功能请求/平台扩展（14 条）

| # | 标题 | 年份 | 建议 | 理由 |
|---:|---|---:|---|---|
| 97 | Is there any way to get this to work on MacOs? [Question] | 2017 | 上游特性/超范围 | 上游仅支持 Windows/Linux，无 macOS 后端 |
| 117 | Feature Request - Set the syslinux boot menu background image inside the GUI. | 2017 | 上游特性/超范围 | GUI 内设置 syslinux 背景图属新功能 |
| 181 | Feature Request: AIX 7.x, HP-UX 11i support | 2017 | 上游特性/超范围 | AIX/HP-UX 平台支持严重超范围 |
| 183 | Version for Mac OS | 2017 | 上游特性/超范围 | macOS 版本属平台移植需求 |
| 216 | Support for ARM-based devices (Raspberry Pi, Smartphones) | 2017 | 上游特性/超范围 | ARM 设备需完全不同的引导器，超范围 |
| 354 | feature request: USB disk free space | 2018 | 待办可做 | GUI 显示 U 盘剩余空间，可在现有设备信息上补字段 |
| 355 | feature request: automatically select partition | 2018 | 待办可做 | 自动选择目标分区，可提升默认体验 |
| 356 | feature request: USB disk unmount button | 2018 | 待办可做 | GUI 增加卸载 U 盘按钮 |
| 357 | feature request: add/remove multiple ISO files at once | 2018 | 待办可做 | 支持一次添加/移除多个 ISO |
| 433 | Only iso creation | 2018 | 上游特性/超范围 | 仅生成 ISO 的输出模式属新功能 |
| 470 | Size USB stick eg used/left Mb | 2019 | 待办可做 | 显示 U 盘已用/剩余容量（与 #354 同主题） |
| 471 | Add checksum | 2019 | 待办可做 | 增加下载/镜像校验和展示 |
| 504 | multidistro to separate partitions | 2020 | 上游特性/超范围 | 多分区分别安装发行版属架构性功能 |
| 566 | support bin file | 2023 | 上游特性/超范围 | 支持 raw .bin 镜像属新功能 |

### 网站/文档/治理（16 条）

| # | 标题 | 年份 | 建议 | 理由 |
|---:|---|---:|---|---|
| 182 | Translations | 2017 | 上游特性/超范围 | 翻译需社区贡献者，fork 不单独承接 |
| 225 | How to add lithuanian translation to multibootusb | 2017 | 待办可做 | 可补翻译贡献指南（并入 T6/T7 文档） |
| 477 | List of supported distros? | 2019 | 待办可做 | README 补受支持发行版清单（对应 T7） |
| 481 | where and how those binary files are generated? | 2019 | 待办可做 | 文档说明二进制资源生成方式 |
| 495 | French translation | 2019 | 上游特性/超范围 | 法语翻译需社区贡献 |
| 509 | HowTo Add ISOs info | 2020 | 待办可做 | 补充“如何添加 ISO 信息/自定义发行版”文档 |
| 519 | Migration to organization | 2020 | 上游特性/超范围 | 迁移到组织属上游治理事务 |
| 523 | Typo | 2020 | 待办可做 | 修正文档拼写错误 |
| 536 | domain is down | 2020 | 本 fork 已缓解 | README 已声明 multibootusb.org 域名过期并移除旧链接 |
| 546 | multibootusb.org domain gone | 2021 | 本 fork 已缓解 | README 已声明域名失效，不再引导用户访问 |
| 552 | this project seems dead already is there any successor？ | 2021 | 本 fork 已缓解 | README 已写明社区 fork 维护状态与提交去向 |
| 557 | website is down and all links in the readme don't work | 2022 | 本 fork 已缓解 | README 已重写并移除全部失效链接 |
| 563 | multibootusb.org down | 2023 | 本 fork 已缓解 | README 已声明 multibootusb.org 域名失效 |
| 567 | English Spelling Error - Reveiew Selection. | 2023 | 待办可做 | 修正界面/文档英文拼写（Review Selection） |
| 569 | WebLinks in readme fail ! Is it still the original SW? | 2024 | 本 fork 已缓解 | README 已重写，失效链接与项目归属说明已更新 |
| 570 | Your Website redirects me to some online casino | 2025 | 本 fork 已缓解 | README 已警告原域名过期且被抢注，勿从原站下载 |

## 后续建议

1. **可立即转化为 fork 文档/代码待办（T6/T7）**：#477（README 支持发行版清单）、#481（二进制资源生成说明）、#509（如何添加 ISO 信息）、#225（翻译贡献指南）、#523/#567（拼写）、#471/#490（校验和说明）、#506（`.gitattributes` 换行）、#553（qemu 依赖说明）、#533（Windows qemu 引号）。
2. **发行版识别迭代候选**：#420（误判 slitaz）、#401（PartedMagic 误判）、#503、#113、#172/#179/#200/#408 等未收录发行版；可按用户反馈的 ISO 逐个补规则并加单测。
3. **需真机/U 盘验证（只登记不执行）**：写盘、syslinux 安装、UEFI/BIOS 引导类共 36 条，需用户提供可擦除 U 盘与测试机后再逐项安排。
4. **上游特性/超范围**：共 30 条（macOS/ARM/FreeBSD 等平台移植、Snap/Flatpak/PPA 打包、Secure Boot、多 Windows 镜像等），fork 维持 README 中的维护边界，不承诺实现。
5. **建议的 GitHub 操作（本轮不执行）**：优先给 `本 fork 已修` 的 open issue 回复修复说明并请报告者验证，验证后可关闭；给 `上游特性/超范围` 逐条说明维护边界；给其余条目补主题标签（需用户确认后再在 GitHub 上操作）。

---

*本文件由本地脚本根据 `issues-open.json` 快照生成，未修改任何 GitHub 上的 issue 状态。*

# MultiBootUSB 上游未关 issue 分类 triage

> 生成日期：2026-12-24　最近更新：2026-12-26（#380/#370/#372 归入本 fork 已修、#531 归入已缓解、#449 归入上游特性/超范围，新增回归测试；随后 #436 持久化文件创建命令参数列表化，归入本 fork 已修，同步计数；随后 #498/#248/#455 待办池已修项复核归入本 fork 已修并补 #498 主题回调回归测试，同步计数；随后 7z 读取 ISO 失败诊断（`list_iso()` 不再丢弃 stderr，失败时输出可操作提示并新增 tests/test_7zip_errors.py），#392/#469/#308/#395 归入本 fork 已缓解，同步计数；随后 #502/#545 核实为 MultiSystem 项目误投归入上游特性/超范围、#513 归入需 Linux 真机或真实 U 盘、#551 补 README 持久化 FAQ 后归入本 fork 已缓解，同步计数；随后 #188 KDE io-slave 报错（sudo 下 XDG_RUNTIME_DIR 仍指桌面用户的 /run/user/1000）在 ensure_xdg_runtime_dir() 改用私有目录后归入本 fork 已缓解，同步计数；随后 #356 GUI 新增 Unmount USB 按钮（`usb.unmount_and_eject()`，Linux udisks 卸载+断电 / Windows Shell 弹出）归入本 fork 已缓解，同步计数）　数据源：`mbusb/multibootusb` 全部未关闭 issue（`gh issue list --state open --limit 300`）
> 共 **191** 条，原始 JSON 快照保存在仓库外 `D:\Dev\oss-screen\multibootusb-audit\issues-open.json`（不提交进 git）。
>
> 仅做本地导出，未在 GitHub 上评论、打标签或关闭任何 issue。表格只含公开的 issue 编号、标题、年份与基于标题/正文摘要的人工判断，不含作者名等个人隐私。

## 口径说明

### 处置建议（5 档）

| 处置建议 | 含义 | 条数 | 占比 |
|---|---|---:|---:|
| 本 fork 已修 | 根因已在 fork `maintenance/bootstrap` 分支修复并有提交/测试可查（含继承上游修复），上游 issue 仍未关闭。 | 68 | 35.6% |
| 本 fork 已缓解 | fork 已通过打包、文档、错误提示、继承上游修复或部分功能更新降低影响，但未完全复现/覆盖原 issue。 | 30 | 15.7% |
| 待办可做 | 可在本地 Windows 环境下通过代码、测试或文档推进，无需真实 U 盘或 Linux 真机。 | 24 | 12.6% |
| 需 Linux 真机或真实 U 盘 | 涉及写盘、真实引导、Linux 设备/文件系统行为或硬件兼容，必须在真机/真实 U 盘验证，按约定只记录不执行。 | 37 | 19.4% |
| 上游特性/超范围 | 属于上游未实现的新功能、平台移植（macOS/ARM 等）、治理/基础设施，或依赖第三方签名/仓库，fork 不做。 | 32 | 16.8% |

### 主题分类（8 类）

| 分类 | 条数 | 本 fork 已修 | 本 fork 已缓解 | 待办可做 | 需 Linux 真机或真实 U 盘 | 上游特性/超范围 |
|---|---:|---:|---:|---:|---:|---:|
| 发行版/ISO 兼容 | 51 | 24 | 6 | 15 | 3 | 3 |
| 启动/UEFI/GRUB | 27 | 6 | 0 | 2 | 14 | 5 |
| 崩溃/报错 | 26 | 16 | 6 | 2 | 0 | 2 |
| U 盘/设备与磁盘 | 22 | 5 | 0 | 0 | 17 | 0 |
| 安装/依赖/打包 | 16 | 5 | 5 | 1 | 0 | 5 |
| Windows | 19 | 3 | 5 | 2 | 3 | 6 |
| 功能请求/平台扩展 | 14 | 3 | 1 | 2 | 0 | 8 |
| 网站/文档/治理 | 16 | 6 | 7 | 0 | 0 | 3 |
| **合计** | **191** | **68** | **30** | **24** | **37** | **32** |

### 快照概况

- 未关 issue 总数：**191**；按创建年份：2017 年 28 条、2018 年 66 条、2019 年 43 条、2020 年 33 条、2021 年 8 条、2022 年 5 条、2023 年 5 条、2024 年 2 条、2025 年 1 条。
- 带标签的 issue 仅 **3** 条（`enhancement` 1、`help-wanted` 2），其余 **188** 条无标签，上游 issue 管理实际处于停滞状态。
- 处置分布：`本 fork 已修` 68 条、`本 fork 已缓解` 30 条可直接对应 fork 提交（含继承上游修复、错误提示缓解与 README 文档说明）；`待办可做` 24 条是后续识别规则迭代的候选池；`需 Linux 真机或真实 U 盘` 37 条只登记不执行；`上游特性/超范围` 32 条建议保持原状或由维护者统一说明。

## 本 fork 已合并修复对照

以下编号均经 `gh` 核实状态（`gh issue list` / `gh api repos/mbusb/multibootusb/issues/<n>`）：被引用的 #539/#542/#571 实际是 **PR**（`pull_request` 字段存在、状态 open、未合并），因此不在 191 条 open issue 列表内；其余为仍处于 open 的 issue。
2026-12-26 按 fork 提交与维护台账重新核对：`本 fork 已修` 68 条均可在下表找到提交与回归测试，`本 fork 已缓解` 30 条（含继承上游修复、打包/文档缓解、7z 读取失败诊断提示与 GUI Unmount USB 按钮等新功能）单列在表末。

| 编号 | 上游类型/状态 | fork 提交 | 对应修复 |
|---|---|---|---|
| #113 | issue（仍 open） | `b8fd6e0` | El Torito 无 MBR 签名的可引导镜像被误判不可引导；isodump3.checkISOBootable() 校验 El Torito Boot Record 并扫描可引导项；tests/test_iso_bootable.py。 |
| #171 | issue（仍 open） | `82c8474` | 退出时统一卸载 config.remounted_partitions（GUI closeEvent、CLI finally、atexit），单个失败不阻断；tests/test_unmount_on_exit.py。 |
| #225 | issue（仍 open） | `bdcd018` | 新增 docs/translations.md 说明翻译贡献流程；tests/test_docs_hygiene.py。 |
| #241 | issue（仍 open） | `继承上游 67b3f6f + 回归测试` | Mageia live（mgalive）识别为 mageialive，GRUB 候选取第二项，引导参数改写为 UUID + mgalive.basedir=/multibootusb/<iso>（上游注明 Mageia 6.1 可走 GRUB2 文本菜单，syslinux 引导仍坏）；tests/test_mageia.py。 |
| #248 | issue（仍 open） | `继承上游 170b8dc + 回归测试` | Debian live 9.3 EFI 引导：loopback.cfg 的 `source /grub/grub.cfg` 被补上 `/boot/` 前缀改写为 `/multibootusb/<iso>/boot/grub/grub.cfg`；tests/test_update_cfg_file.py::FixAbspathEdgeCaseTests。 |
| #253 | issue（仍 open） | `2ae9068` | 入口脚本吞掉 ImportError 导致 Config/admin 未定义；现改为打印缺失依赖并退出，setup.py 声明 PyQt5/wmi/pywin32 依赖。 |
| #329 | issue（仍 open） | `27a91bf` | iso2grub2() 按 ISO 架构排序 syslinux 配置/菜单块，优先 x86_64，避免 Manjaro 17 选中缺失的 i686 内核；tests/test_grub_arch_selection.py。 |
| #336 | issue（仍 open） | `b9a8648` | 安装 syslinux 报 usb_disk[:-1] TypeError：gptmbr.bin 随 data_files 合并安装，get_mbr_bin_path() 缺资源返回 False，syslinux_default() 记错误并返回 False 不再拼接 None；tests/test_syslinux.py::MissingMbrResourceTests、tests/test_setup_data_files.py。 |
| #350 | issue（仍 open） | `继承上游 + 回归测试` | iso2grub2() 仅探测 .cfg/.CFG 且以 errors='ignore' 读取（上游 grub.py 修正继承），非 UTF-8 文本不再触发 UnicodeDecodeError；tests/test_grub_probe_encoding.py。 |
| #353 | issue（仍 open） | `f026041` | Windows ISO 缺 EFI/Microsoft/Boot/bootmgfw.efi 时从 EFI/BOOT/bootx64.efi 复制（目录大小写不敏感）；tests/test_windows_bootmgfw.py。 |
| #354 | issue（仍 open） | `继承上游 7fd063e + 回归测试` | USB 详情页 update_target_info() 显示 Free :: <free> / Total :: <total>（bytes2human IEC 单位）；tests/test_gui_target_info.py。 |
| #368 | issue（仍 open） | `b734d0c` | dd 非零退出/空 stderr 也返回非空错误，imager/GUI 不再误报写盘成功；tests/test_dd_write_failure.py。 |
| #370 | issue（仍 open） | `继承上游 674a06b（PR #371）+ 回归测试` | Windows 卷 UUID 改为直接读取引导扇区：FAT32 4 字节序列号按 `%02X%02X-%02X%02X` 输出（保留前导零，如 0123-4567），NTFS 8 字节序列号完整输出 16 位十六进制（不截断高 32 位）；tests/test_windows_volume_uuid.py。 |
| #372 | issue（仍 open） | `继承上游 5b496c3 + 30128a7 + 3753f20 + 回归测试` | Windows 写盘/启动统一走 `\\.\PhysicalDriveN`（physical_disk()、dd_iso_image() 的 openHandle，补齐 Windows.add_dd_args），设备列表同时显示原始物理磁盘并在 dd 期间锁定物理盘，直写 ISO 后仍可从列表选择该磁盘；tests/test_windows_physical_drive.py。 |
| #380 | issue（仍 open） | `继承上游 77599ff + 回归测试` | Linux.gpt_device() 改为 Popen(stdin=/dev/null)+communicate 调用 parted，不再继承终端 stdin，扇区大小不匹配告警时不会等待用户输入而挂起；tests/test_osdriver_gpt_device.py。 |
| #375 | issue（仍 open） | `8a3775d` | Parted Magic 菜单的 linux16/initrd16 条目前加 grub_platform == pc 判断，UEFI 不再报缺命令；tests/test_partedmagic_menu.py。 |
| #389 | issue（仍 open） | `c039cc5` | Puppy 7.5 UEFI grub.cfg 的 "No KMS" 条目（linux /vmlinuz nomodeset）没有 pmedia=，旧逻辑仅整文件替换 pmedia=cd，该条目缺 pmedia/psubdir，initrd 找不到 puppy_*.sfs；rewrite_puppy_cfg() 逐行处理 linux/append 内核行（替换 pmedia=cd*、为无 pmedia 的 GRUB 内核行补齐或插到 rootfstype 前）；tests/test_puppy_cfg.py。 |
| #396 | issue（仍 open） | `0d895c4` | SystemRescueCD 5.x 条目追加 subdir=/multibootusb/<iso>；tests/test_systemrescuecd_menu.py。 |
| #400 | issue（仍 open） | `9edc073` | dd 注入 LC_ALL=C/LANG=C 并解析英文进度行，成功结束报告 100%；tests/test_osdriver_dd_progress.py。 |
| #401 | issue（仍 open） | `a7c74a9` | Super Grub Disk 规则移入 fallback_vector 末位，不再误判 PartedMagic；tests/test_distro.py::KeywordMisdetectionTests。 |
| #408 | issue（仍 open） | `0ccb616` | GRUB 重写保留 $2/${var} 变量展开并识别 Artix，UEFI Artix 条目正常；tests/test_artix_uefi_menu.py。 |
| #409 | issue（仍 open） | `继承上游 789fdf6 + 回归测试` | cli_uninstall_distro() 调用已定义的 do_uninstall_distro()，不再调用不存在的 unin_distro()；tests/test_mbusb_cli.py::CliUninstallTests。 |
| #412 | issue（仍 open） | `5efa1bf` | GRML 严格检测改为 vesamenu.cfg 同时含 menu title 与 grml，Forensic 变体不再被误判 slitaz；tests/test_distro.py::StrictDetectionTests。 |
| #413 | issue（仍 open） | `479c215` | setup.py 安装 data/multibootusb 顶层全部文件（补充 mboot.c32/plpbt）；tests/test_setup_data_files.py。 |
| #420 | issue（仍 open） | `a7c74a9` | slitaz 规则去掉过宽 PING 关键字（与 #401 同一提交）；tests/test_distro.py::KeywordMisdetectionTests。 |
| #421 | issue（仍 open） | `c658143` | 识别 openSUSE Leap 15 kiwi-live 为 opensuse-live，按 CDLABEL + rd.live.dir 改写引导参数；tests/test_distro.py、tests/test_update_cfg_file.py。 |
| #422 | issue（仍 open） | `cd8cdd3` | GRUB 菜单标题/路径含空格时加单引号并转义单引号，含空格 ISO 正常引导；tests/test_grub_spaces.py。 |
| #423 | issue（仍 open） | `d57f213` | 启动清理临时目录对只读/占用条目容错（3.12 onexc / 旧版 onerror），不再 fatal error；tests/test_host_dir_cleanup.py。 |
| #432 | issue（仍 open） | `a0ac8f6` | ISO 复制校验返回码与文件大小，失败向上传播，不再提示成功；tests/test_install.py。 |
| #436 | issue（仍 open） | `8536857` | `create_persistence_using_mkfs()` 改用参数列表调用 dd/mkfs（不再 shell=True 拼接字符串），修复挂载点/工具路径/卷标含空格时 casper-rw/overlay 创建失败；Windows mke2fs 改为 stdin 喂 `y\n`；tests/test_persistence_mkfs.py。 |
| #435 | issue（仍 open） | `3e883c0 + 8c895dd` | Ubuntu 18.10 的 casper/vmlinuz 命中 ubuntu 文件清单规则不再落 memdisk_iso；syslinux_distro_dir() 在 syslinux_version 为 None 时返回 False 不再 int(None)；tests/test_distro.py::ModernDistroDetection、tests/test_syslinux_modules.py::test_unknown_version_returns_false_without_replacing。 |
| #438 | issue（仍 open） | `c4e85c2` | 大小显示改用 IEC 二进制前缀 KiB/MiB/GiB；tests/test_units.py。 |
| #442 | issue（仍 open） | `064cac2` | 无文件系统分区抛 PartitionNotFormatted（提示先格式化 FAT32），GUI/CLI 走既有错误提示；tests/test_udisks_filesystem.py。 |
| #448 | issue（仍 open） | `0027449` | SystemRescueCD 6.x archiso 菜单分支（sysresccd/boot/x86_64/vmlinuz + img_dev/img_loop/archisobasedir）；tests/test_systemrescuecd_menu.py。 |
| #455 | issue（仍 open） | `2ae9068 + 入口脚本` | 命令行模式 `NameError: name 'config' is not defined`：入口脚本在 `scripts.*` 导入失败时打印缺失依赖并以退出码 1 结束（不再吞掉 ImportError 使 config 未定义），config 导入位于选项解析之前；tests/test_entry.py。 |
| #461 | issue（仍 open） | `c4bbbda` | 非 UTF-8 设备字符串与配置文件读写使用 errors=replace/encoding，不再 UnicodeDecodeError；tests/test_encoding.py。 |
| #467 | issue（仍 open） | `eaad027` | loopback.cfg 相对内核/initrd 路径按发行版祖先目录解析，多 initrd 逐个处理；tests/test_grub_kernel_paths.py。 |
| #468 | issue（仍 open） | `2ae9068` | 与 #253 同源：`'config' is not defined`；同一提交修复。 |
| #470 | issue（仍 open） | `继承上游 7fd063e + 回归测试` | 同 #354：USB 详情页显示 Free/Total 容量；tests/test_gui_target_info.py。 |
| #471 | issue（仍 open） | `2a662bc + 回归测试` | Windows 打包生成 dist/<zip>.sha256 并随 CI artifact 与 Release 发布（v9.3.0/v9.3.1 资产均含 .sha256）；tests/test_build_windows.py::ZipChecksumTests。 |
| #474 | issue（仍 open） | `8c895dd` | 安装引导扇区后同步 bundled 同版本 .c32 模块，并保护 syslinux_version is None；tests/test_syslinux_modules.py。 |
| #477 | issue（仍 open） | `bdcd018` | README 中英补受支持发行版清单；tests/test_docs_hygiene.py。 |
| #478 | issue（仍 open） | `3e883c0` | Ubuntu 19.10+ 不再写 boot=casper；distro.py 按 casper/vmlinuz 识别，update_cfg_file 兼容 /casper/ 路径。 |
| #481 | issue（仍 open） | `bdcd018` | 新增 docs/binary-assets.md 说明二进制资源生成方式；tests/test_docs_hygiene.py。 |
| #484 | issue（仍 open） | `efd5538` | 新增 scripts/editor.py（MULTIBOOTUSB_EDITOR/VISUAL/EDITOR 覆盖，root 下改用终端编辑器，Popen 参数列表）；tests/test_editor.py。 |
| #485 | issue（仍 open） | `3e883c0` | Arch 引导找不到文件：新增 arch/boot/x86_64/vmlinuz-linux 与 archisosearchuuid 识别，菜单兼容新文件名。 |
| #498 | issue（仍 open） | `继承上游 2660396 + 7e6aa85 + 回归测试` | Knoppix 8.6.1 安装中的 thema 回调 `fix_desktop_image_in_thema_callback()` 读取非 UTF-8 `.txt`（如 LICENSE.txt）时捕获 UnicodeDecodeError 并记录 "Unexpected encoding in ..." 后跳过，非 UTF-8 文件不改写；合法 UTF-8 的 theme `desktop-image` 仍改写为 `/multibootusb/<iso>/...`；tests/test_thema_callback_encoding.py。 |
| #490 | issue（仍 open） | `2a662bc + 回归测试` | 同 #471：发布资产附 .sha256 校验和；tests/test_build_windows.py::ZipChecksumTests。 |
| #503 | issue（仍 open） | `b26587b` | 关键字检测改为规则优先跨文件匹配，Clonezilla/GParted 不再被 redhat 误判（正文所述 U 盘识别问题未处理）；tests/test_distro.py::KeywordScanOrderTests。 |
| #506 | issue（仍 open） | `bdcd018` | 新增 .gitattributes 强制脚本 LF 并归一化 setup.py 等 CRLF；tests/test_docs_hygiene.py。 |
| #508 | issue（仍 open） | `3e883c0` | Kubuntu 20.04 不识别，与 #478/#511 同源（casper 识别）。 |
| #509 | issue（仍 open） | `bdcd018` | 新增 docs/adding-distros.md 说明如何添加发行版/ISO 识别；tests/test_docs_hygiene.py。 |
| #510 | issue（仍 open） | `9edfd5e` | Linux 未设 XDG_RUNTIME_DIR 时创建每 uid 私有 0700 目录并导出；tests/test_xdg_runtime_dir.py。 |
| #511 | issue（仍 open） | `3e883c0` | Ubuntu 20.04 focal 不识别，根因同 #478，同一提交修复。 |
| #515 | issue（仍 open） | `3e883c0` | Ubuntu/Kubuntu 20.04 不识别，与 #478/#511 同源。 |
| #517 | issue（仍 open） | `d8eba6c` | 设备详情读不到时回退 udisks2，syslinux/GUI/CLI 空值防护并中止安装；tests/test_syslinux.py。 |
| #523 | issue（仍 open） | `bdcd018` | 修正界面/生成代码 responsile → responsible 拼写；tests/test_docs_hygiene.py。 |
| #524 | issue（仍 open） | `472374e` | 识别官方 MemTest86 ISO 并用 UEFI loopback + chainload MEMTEST.IMG/BOOTX64.EFI，BIOS 给提示；tests/test_memtest86.py。 |
| #533 | issue（仍 open） | `继承上游 fc56319 + 回归测试` | QEMU 以参数列表 cmd=[qemu]+options+qemu_more_params 交 subprocess.check_output()（无 shell 字符串拼接），含空格路径由 list2cmdline 正确加引号；tests/test_qemu_invocation.py。 |
| #548 | issue（仍 open） | `1fb767f` | GUI 选择 USB 失败后选 ISO 崩溃：max_disk_persistence 对空/不完整 usb_details 返回 0，GUI 清空脏设备信息。 |
| #553 | issue（仍 open） | `bdcd018` | README 中英补 QEMU 可选依赖说明；tests/test_docs_hygiene.py。 |
| #554 | issue（仍 open） | `2ae9068` | 持久化滑块 setMaximum() 传入浮点数；吸收 PR #571 后强制 int()。 |
| #555 | issue（仍 open） | `23109b8` | 重建 BIOS core.img 内嵌 ext2 模块，ext4 U 盘 GRUB2 不再 unknown filesystem；tests/test_grub_core.py。 |
| #558 | issue（仍 open） | `2ae9068 + 入口脚本` | 依赖导入失败打印安装提示而非 NameError: name 'config' is not defined；is '' 字面量比较已移除；tests/test_entry.py。 |
| #559 | issue（仍 open） | `6e4e5f2` | Tails 64 位菜单删除已废弃 union=aufs 并同步 menus.zip；tests/test_tails_menu.py。 |
| #565 | issue（仍 open） | `2ae9068` | 选第二个下拉框后崩溃，根因同 #554（PR #571）。 |
| #567 | issue（仍 open） | `bdcd018` | 修正 Review Selection 等界面英文拼写（.ui 与生成 Python）；tests/test_docs_hygiene.py。 |
| #568 | issue（仍 open） | `2ae9068 + 入口脚本` | 同 #558：入口依赖报错清晰化且无 SyntaxWarning；tests/test_entry.py。 |
| #439 | issue（仍 open） | `继承上游 91f494c` | UEFI 引导 Windows 安装器不工作：上游提交已合入 master，fork 继承，待真机确认（记为已缓解）。 |
| #459 | issue（仍 open） | `继承上游 0b504f2` | Windows ISO 被误判为 `memdisk_iso`：上游提交在 fork 历史中（记为已缓解）。 |
| #550 | issue（仍 open） | `继承上游 0b71b41 + 2ae9068` | 入口脚本 `is ''` 字面量比较已由上游修正；`usb.py`/`syslinux.py` 的 SyntaxWarning 在 2ae9068 清除（记为已缓解）。 |
| #260 | issue（仍 open） | `9edfd5e` | XDG_RUNTIME_DIR 缺失时创建私有目录缓解 Qt 告警；root 无 X display 等宿主环境问题未覆盖（记为已缓解）。 |
| #476 | issue（仍 open） | `35421d0` / `902f746` | Windows 根目录冲突检测拦截第二次安装、防止覆盖；多 Windows 共存仍不支持（记为已缓解）。 |
| #531 | issue（仍 open） | `继承上游 9d25759 + 6a6d138 + 回归测试` | MX-19.2 ISO 模板 isolinux.cfg 的 `/antiX/vmlinuz` 命中 antix 识别，AntixConfigTweaker 对 antiX/MX>=17 注入 `buuid=`/`bdir=`，version 文件缺失时从 isolinux.cfg 或文件名解析版本号（MX-19.2 已加回归测试）；报告中的 MX-19.2 硬锁死未真机复现，记为已缓解（tests/test_mx_antix.py）。 |
| #392 | issue（仍 open） | `4874d63` | Ubuntu 18.04 安装报 `Command '7z l "..." 2> /dev/null' returned non-zero exit status 2`：7z 读不了 ISO 多为镜像损坏/不完整或 p7zip 过旧；`list_iso()` 不再丢弃 stderr，失败时给出含 ISO 名、退出码、7z 诊断行及校验 checksum/升级 p7zip 提示的可操作消息，记为已缓解（tests/test_7zip_errors.py）。 |
| #469 | issue（仍 open） | `4874d63` | Windows 10 安装报 exit status 2：同 #392，`list_iso()` 捕获 7z stderr 并给出可操作诊断，记为已缓解（tests/test_7zip_errors.py）。 |
| #308 | issue（仍 open） | `4874d63` | Wifislax 安装报 7z exit status 2：同 #392，`list_iso()` 捕获 7z stderr 并给出可操作诊断，记为已缓解（tests/test_7zip_errors.py）。 |
| #395 | issue（仍 open） | `4874d63` | Slackware 14.2 安装报 7z exit status 2：同 #392，`list_iso()` 捕获 7z stderr 并给出可操作诊断，记为已缓解（tests/test_7zip_errors.py）。 |
| #188 | issue（仍 open） | `6768dda` | KDE 报 `Unable to create io-slave. Cannot talk to klauncher: Not connected to D-Bus server`（sudo 下 /run/user/1000 属桌面用户）：`ensure_xdg_runtime_dir()` 新增 `_xdg_runtime_dir_usable()`，已有 XDG_RUNTIME_DIR 非目录/属其他用户/不可写时改用私有 `runtime-<uid>` 目录；KDE 桌面需真机复验（记为已缓解，tests/test_xdg_runtime_dir.py）。 |
| #356 | issue（仍 open） | `a316bb3` | 图形界面新增 Unmount USB 按钮：`usb.unmount_and_eject()` 在 Linux 先经 udisks 卸载已挂载分区再请求 Drive.Eject 断电（断电为尽力而为），Windows 调 Shell 的“弹出/Eject”动词（`win32_eject_volume()`，按本地化动词名匹配）；成功后清空设备选择而不重扫（避免把分区再次挂载），运行中任务会阻止卸载；真实 U 盘弹出需实机复验（记为已缓解，tests/test_gui_unmount.py）。 |
| PR #571 | PR（仍 open） | `2ae9068` | 上游 `Update mbusb_gui.py`；已本地吸收为 `int(config.persistence_max_size / 1024 / 1024)`。不是 issue，不计入 191 条统计。 |
| PR #539 | PR（仍 open） | `dec76b6` | Ubuntu live-server GRUB 菜单；已吸收为 `ubuntu.d/live-server-generic.cfg`。不是 issue，不计入 191 条统计。 |
| PR #542 | PR（仍 open） | `dec76b6` | Finnix GRUB 菜单；已吸收为 `finnix.d/live-generic.cfg`。不是 issue，不计入 191 条统计。 |

已合并修复涉及的主要 fork 提交：`2ae9068`（打包/依赖/入口诊断/PR #571）、`dec76b6`（吸收 PR #539/#542、README 重写）、`3e883c0`（现代 Ubuntu/Debian/Arch 识别与 GRUB 菜单）、`bf5f195`（入口/CLI/识别单测）、`a7c74a9`（#420/#401）、`c4bbbda`（#461）、`9edfd5e`（#510/#260）、`a0ac8f6`（#432）、`d8eba6c`（#517）、`c4e85c2`（#438）、`b8fd6e0`（#113）、`efd5538`（#484）、`9edc073`（#400）、`bdcd018`（#506/#523/#553/#567/#477/#481/#509/#225）、`eaad027`（#467）、`cd8cdd3`（#422）、`6e4e5f2`（#559）、`479c215`（#413）、`b26587b`（#503）、`d57f213`（#423）、`8c895dd`（#474/#435）、`064cac2`（#442）、`b9a8648`（#525/#486）、`0027449`（#448）、`82c8474`（#171）、`f026041`（#353）、`8a3775d`（#375）、`472374e`（#524）、`1fb767f`（#548）、`b734d0c`（#368）、`5efa1bf`（#412）、`c658143`（#421）、`0d895c4`（#396）、`23109b8`（#555）、`27a91bf`（#329）、`0ccb616`（#408）、`35421d0`/`902f746`（#476）、`c039cc5`（#389）、`674a06b`（#370）、`5b496c3`/`30128a7`/`3753f20`（#372）、`77599ff`（#380）、`8536857`（#436）、`4874d63`（#392/#469/#308/#395 已缓解）、`6768dda`（#188 已缓解）；继承上游 `170b8dc`（#248）、`2660396`/`7e6aa85`（#498）。

## 分类清单

每条格式：issue 号、标题、创建年份、处置建议、一句话理由。同一 issue 只归入一个主题。

### 发行版/ISO 兼容（51 条）

| # | 标题 | 年份 | 建议 | 理由 |
|---:|---|---:|---|---|
| 99 | No persistence (debian and fedora) | 2017 | 需 Linux 真机或真实 U 盘 | Debian/Fedora 持久化未生效，需真机验证 casper-rw/live-rw 参数 |
| 113 | Bootable ISO is not detected as bootable | 2017 | 本 fork 已修 | `b8fd6e0`：El Torito 无 MBR 签名的可引导镜像被误判不可引导；isodump3.checkISOBootable() 校验 El Torito Boot Record 并扫描可引导项；tests/test_iso_bootable.py。 |
| 172 | Distro kodachi support | 2017 | 待办可做 | Kodachi 发行版未收录识别规则 |
| 178 | Avira Rescue System doesnt work | 2017 | 待办可做 | Avira Rescue System 无对应引导配置 |
| 179 | Freenas and HDClone 6 not supported | 2017 | 待办可做 | FreeNAS/HDClone 6 未收录识别规则 |
| 192 | Can't write Fedora 26 netinst | 2017 | 待办可做 | Fedora 26 netinst 写入失败，需检查镜像检测与复制逻辑 |
| 197 | Support for ESXi - Preferably 6.5 | 2017 | 上游特性/超范围 | VMware ESXi 安装镜像非标准 live ISO，引导链不支持 |
| 200 | bitdefender v3 | 2017 | 待办可做 | Bitdefender Rescue 未收录识别规则 |
| 222 | Support for pfSense / FreeBSD | 2017 | 上游特性/超范围 | pfSense/FreeBSD 引导链与 Linux 差异大，属上游未实现特性 |
| 231 | OPNSense does not boot | 2017 | 待办可做 | OPNsense 基于 FreeBSD，无对应菜单 |
| 241 | Mageia 6 support | 2017 | 本 fork 已修 | `继承上游 67b3f6f + 回归测试`：mgalive 识别为 mageialive，GRUB 候选取第二项，引导参数改写为 `UUID=<usb> mgalive.basedir=/multibootusb/<iso>`（上游注明 Mageia 6.1 可走 GRUB2，syslinux 仍坏）；tests/test_mageia.py。 |
| 258 | unable to update kali Linux with persistence | 2018 | 待办可做 | Kali 持久化更新流程未适配 |
| 262 | work around to debian installs, please post fix | 2018 | 待办可做 | Debian 安装器引导需补充/修正菜单 |
| 267 | lmde - "Linux Mint Debian Edition" doesnt work | 2018 | 待办可做 | LMDE 未被正确识别或引导 |
| 272 | Can't boot ezgolinux | 2018 | 待办可做 | Ezgolinux 引导配置缺失 |
| 292 | MorpheusArch Linux is not supported at the moment | 2018 | 待办可做 | MorpheusArch 未收录识别规则 |
| 308 | WIFISLAX support | 2018 | 本 fork 已缓解 | 7z 读不了 ISO 多为镜像损坏/不完整或 p7zip 过旧；本 fork 在 7z 退出码非零时不再抛原始 `returned non-zero exit status 2`，改为捕获 stderr 并提示校验 ISO/升级 p7zip，新增 tests/test_7zip_errors.py |
| 375 | Parted magic boot errors | 2018 | 本 fork 已修 | `8a3775d`：Parted Magic 菜单的 linux16/initrd16 条目前加 grub_platform == pc 判断，UEFI 不再报缺命令；tests/test_partedmagic_menu.py。 |
| 389 | Puppy Linux not supported | 2018 | 本 fork 已修 | `c039cc5`：Puppy 7.5 UEFI grub.cfg 的 "No KMS" 条目无 pmedia=，旧逻辑仅整文件替换 pmedia=cd 致该条目缺 pmedia/psubdir、找不到 puppy_*.sfs；rewrite_puppy_cfg() 逐行改写 linux/append 内核行补 pmedia=usbflash psubok=TRUE psubdir=/multibootusb/<iso>/；tests/test_puppy_cfg.py。 |
| 392 | Can't install Ubuntu 18.04 | 2018 | 本 fork 已缓解 | 7z 读不了 ISO 多为镜像损坏/不完整或 p7zip 过旧；本 fork 在 7z 退出码非零时不再抛原始 `returned non-zero exit status 2`，改为捕获 stderr 并提示校验 ISO/升级 p7zip，新增 tests/test_7zip_errors.py |
| 393 | Can't install Ubuntu 14.04.5 simultaneously with Ubuntu 16.04.4 | 2018 | 待办可做 | 同盘安装两个 Ubuntu 存在目录/引导冲突 |
| 395 | Can't install Slackware 14.2 | 2018 | 本 fork 已缓解 | 7z 读不了 ISO 多为镜像损坏/不完整或 p7zip 过旧；本 fork 在 7z 退出码非零时不再抛原始 `returned non-zero exit status 2`，改为捕获 stderr 并提示校验 ISO/升级 p7zip，新增 tests/test_7zip_errors.py |
| 396 | SystemRescueCD 5.2.2 not booting from BIOS/UEFI | 2018 | 本 fork 已修 | `0d895c4`：SystemRescueCD 5.x 条目追加 subdir=/multibootusb/<iso>；tests/test_systemrescuecd_menu.py。 |
| 401 | PartedMagic distro detection Fails due to SuperGrubDisk detection rule | 2018 | 本 fork 已修 | `a7c74a9`：Super Grub Disk 规则移入 fallback_vector 末位，不再误判 PartedMagic；tests/test_distro.py::KeywordMisdetectionTests。 |
| 408 | Artix Linux Support | 2018 | 本 fork 已修 | `0ccb616`：GRUB 重写保留 $2/${var} 变量展开并识别 Artix，UEFI Artix 条目正常；tests/test_artix_uefi_menu.py。 |
| 412 | GRML Forensic 2017.09-1 - FAILURE | 2018 | 本 fork 已修 | `5efa1bf`：GRML 严格检测改为 vesamenu.cfg 同时含 menu title 与 grml，Forensic 变体不再被误判 slitaz；tests/test_distro.py::StrictDetectionTests。 |
| 413 | ReactOS -- 'Invalid or corrupt kernel image' | 2018 | 本 fork 已修 | `479c215`：setup.py 安装 data/multibootusb 顶层全部文件（补充 mboot.c32/plpbt）；tests/test_setup_data_files.py。 |
| 420 | Many distros and non-Linux OS detected as 'slitaz' | 2018 | 本 fork 已修 | `a7c74a9`：slitaz 规则去掉过宽 PING 关键字（与 #401 同一提交）；tests/test_distro.py::KeywordMisdetectionTests。 |
| 421 | opensuse leap 15 iso  boot error | 2018 | 本 fork 已修 | `c658143`：识别 openSUSE Leap 15 kiwi-live 为 opensuse-live，按 CDLABEL + rd.live.dir 改写引导参数；tests/test_distro.py、tests/test_update_cfg_file.py。 |
| 428 | Infinte loop(?) when installing Knoppix V8.2 DVD (English) | 2018 | 待办可做 | Knoppix DVD 安装循环，需检查复制与检测逻辑 |
| 435 | Ubuntu 18.10 not supported + error | 2018 | 本 fork 已修 | `3e883c0 + 8c895dd`：Ubuntu 18.10 的 casper/vmlinuz 命中 ubuntu 文件清单规则不再落 memdisk_iso；syslinux_distro_dir() 在 syslinux_version 为 None 时返回 False 不再 int(None)；tests/test_distro.py::ModernDistroDetection、tests/test_syslinux_modules.py::test_unknown_version_returns_false_without_replacing。 |
| 436 | Create of file casper-rw fails | 2019 | 本 fork 已修 | `8536857`：create_persistence_using_mkfs() 改用参数列表调用 dd/mkfs（不再 shell=True 拼接字符串），修复 U 盘挂载点（如 `/media/<user>/USB 64 G`）、Windows 工具目录（`C:\Program Files (x86)\...`）或卷标含空格时 casper-rw/overlay 创建失败；Windows mke2fs 改为 stdin 喂 `y\n`，非零返回码记录失败日志；tests/test_persistence_mkfs.py。 |
| 448 | Cannot boot SystemRescueCD 6.0.3 | 2019 | 本 fork 已修 | `0027449`：SystemRescueCD 6.x archiso 菜单分支（sysresccd/boot/x86_64/vmlinuz + img_dev/img_loop/archisobasedir）；tests/test_systemrescuecd_menu.py。 |
| 452 | Add support for Bodhi Linux 5.x legacy (18.04) | 2019 | 待办可做 | Bodhi Linux 5.x legacy 未收录 |
| 453 | Add FreeNas to supported ISO's | 2019 | 上游特性/超范围 | FreeNAS 为安装镜像，无 live 引导配置可复用 |
| 474 | Debian 10.1 and SystemRescue6.0.3 don't boot | 2019 | 本 fork 已修 | `8c895dd`：安装引导扇区后同步 bundled 同版本 .c32 模块，并保护 syslinux_version is None；tests/test_syslinux_modules.py。 |
| 478 | multibootusb broken for Ubuntu 19.10 | 2019 | 本 fork 已修 | `3e883c0`：Ubuntu 19.10+ 不再写 boot=casper；distro.py 按 casper/vmlinuz 识别，update_cfg_file 兼容 /casper/ 路径。 |
| 485 | Multibootusb can't find files when booting arch linux | 2019 | 本 fork 已修 | `3e883c0`：Arch 引导找不到文件：新增 arch/boot/x86_64/vmlinuz-linux 与 archisosearchuuid 识别，菜单兼容新文件名。 |
| 498 | hang on knoppix_V8.6.1-2019-10-14-EN.iso install | 2020 | 本 fork 已修 | `继承上游 2660396 + 7e6aa85 + 回归测试`：thema 回调读非 UTF-8 `.txt` 捕获 UnicodeDecodeError 并记 "Unexpected encoding in ..." 跳过，不再中断 Knoppix 安装；tests/test_thema_callback_encoding.py。 |
| 500 | persistence issues w/ Kali Linux | 2020 | 需 Linux 真机或真实 U 盘 | 已核对 Kali 2019.4：识别为 debian，持久化文件为 /multibootusb/<iso>/persistence（非 casper-rw，ext3 含 persistence.conf），tweak 后 persistence-path 与 live-boot 期望路径一致，本地无确定性缺陷，需真机复验 |
| 503 | Wrong distro detection | 2020 | 本 fork 已修 | `b26587b`：关键字检测改为规则优先跨文件匹配，Clonezilla/GParted 不再被 redhat 误判（正文所述 U 盘识别问题未处理）；tests/test_distro.py::KeywordScanOrderTests。 |
| 508 | Kubuntu 20.04 will not install | 2020 | 本 fork 已修 | `3e883c0`：Kubuntu 20.04 不识别，与 #478/#511 同源（casper 识别）。 |
| 511 | doesn't recognise focal fossa 20 iso | 2020 | 本 fork 已修 | `3e883c0`：Ubuntu 20.04 focal 不识别，根因同 #478，同一提交修复。 |
| 513 | Clonezilla crashes when booting in RAM mode | 2020 | 需 Linux 真机或真实 U 盘 | Clonezilla 2.6.5-21 RAM 模式启动内核 panic（`run-init: /sbin/init: no such file or directory`），本地无该镜像与真机可复现，引导目录/内核参数需真机确认 |
| 515 | Ubuntu and Kubuntu 20.04 are not supported | 2020 | 本 fork 已修 | `3e883c0`：Ubuntu/Kubuntu 20.04 不识别，与 #478/#511 同源。 |
| 524 | cannot boot memtest86-iso.iso | 2020 | 本 fork 已修 | `472374e`：识别官方 MemTest86 ISO 并用 UEFI loopback + chainload MEMTEST.IMG/BOOTX64.EFI，BIOS 给提示；tests/test_memtest86.py。 |
| 527 | Support for 2020 series distros | 2020 | 本 fork 已缓解 | T3 已补 Ubuntu 22.04/24.04、Debian 10–13 live、Arch 菜单与识别，其余 2020+ 发行版待续 |
| 531 | MXLinux 19 not working with 9.2.0 | 2020 | 本 fork 已缓解 | `继承上游 9d25759 + 6a6d138 + 回归测试`：MX-19.2 模板 isolinux.cfg 的 `/antiX/vmlinuz` 命中 antix 识别，AntixConfigTweaker 对 antiX/MX>=17 注入 `buuid=`/`bdir=`（version 缺失时从 isolinux.cfg/文件名解析版本）；报告中的 MX-19.2 硬锁死未真机复现，不能确认完全解决；tests/test_mx_antix.py。 |
| 535 | Current hardware and ~20 LiveCDs - tried out within mbusb, on 10th and 7th gen Intel | 2020 | 待办可做 | 20 个 LiveCD 兼容性记录，可作为回归测试样本 |
| 551 | exist Persistence between sessions - boot to an iso | 2021 | 本 fork 已缓解 | 正文为使用咨询（重启后数据是否保留）；README 故障排查表新增持久化条目：安装时选持久化会生成 casper-rw（Ubuntu）/ persistence（Debian）/ LiveOS/overlay-<label>-<uuid>（Fedora/CentOS）并写入对应引导参数，文件存于 U 盘，重启后保留；评论中 Hiren's BootCD 导致全部 ISO 无法引导未复现 |
| 559 | Tails does not boot with boot option `union=aufs` | 2022 | 本 fork 已修 | `6e4e5f2`：Tails 64 位菜单删除已废弃 union=aufs 并同步 menus.zip；tests/test_tails_menu.py。 |

### 启动/UEFI/GRUB（27 条）

| # | 标题 | 年份 | 建议 | 理由 |
|---:|---|---:|---|---|
| 187 | Secure boot violation, invalid signature detected | 2017 | 上游特性/超范围 | Secure Boot 需微软签名的 shim/GRUB，上游无签名链 |
| 248 | EFI boot using grub does not work for debian-live-9.3.0-cinnamon | 2017 | 本 fork 已修 | `继承上游 170b8dc + 回归测试`：`source /grub/grub.cfg` 补 `/boot/` 前缀改写为 `/multibootusb/<iso>/boot/grub/grub.cfg`；tests/test_update_cfg_file.py。 |
| 257 | Booting to Kali Linux fails right at end | 2018 | 待办可做 | Kali 引导末尾失败，需核对菜单/内核路径 |
| 266 | Issues installing grub in debian 8.1 installer | 2018 | 待办可做 | Debian 8.1 安装器 GRUB 引导配置问题 |
| 324 | Drive will not boot | 2018 | 需 Linux 真机或真实 U 盘 | U 盘写完后无法引导，需真机按 BIOS/UEFI 复现 |
| 329 | multibootusb 9.2 - Manjaro - Start kernel first. | 2018 | 本 fork 已修 | `27a91bf`：iso2grub2() 按 ISO 架构排序 syslinux 配置/菜单块，优先 x86_64，避免 Manjaro 17 选中缺失的 i686 内核；tests/test_grub_arch_selection.py。 |
| 341 | Two linux distro boot problems | 2018 | 需 Linux 真机或真实 U 盘 | 两个发行版引导冲突，需真机逐项复现 |
| 346 | USB stops booting after some time and cross-OS updating | 2018 | 需 Linux 真机或真实 U 盘 | U 盘一段时间后失联/跨系统更新损坏，需真机复现 |
| 350 | Debian 9 Iso hangs forever at INFO Probing 'constitution.txt'! | 2018 | 本 fork 已修 | `继承上游 + 回归测试`：iso2grub2() 仅探测 .cfg/.CFG 且以 errors='ignore' 读取（上游 grub.py 修正继承），非 UTF-8 文本不再触发 UnicodeDecodeError；tests/test_grub_probe_encoding.py。 |
| 360 | Windows and Linux ISOs - Linux ISOs will not boot | 2018 | 需 Linux 真机或真实 U 盘 | Windows+Linux 共存时 Linux 不引导，需真机复现引导链 |
| 399 | Installation from ISO's do not boot | 2018 | 需 Linux 真机或真实 U 盘 | ISO 安装后无法引导，需真机确认 |
| 404 | Can't Start windows or manjaro from usb | 2018 | 需 Linux 真机或真实 U 盘 | Windows/Manjaro 无法从 U 盘启动，需真机复现 |
| 405 | I can boot from my usb！ | 2018 | 需 Linux 真机或真实 U 盘 | Arch Linux 双系统引导求助，信息不足且需真机 |
| 422 | Can't boot ISO image that contains spaces in their filenames | 2018 | 本 fork 已修 | `cd8cdd3`：GRUB 菜单标题/路径含空格时加单引号并转义单引号，含空格 ISO 正常引导；tests/test_grub_spaces.py。 |
| 446 | Does not boot | 2019 | 需 Linux 真机或真实 U 盘 | 安装后无法引导，信息不足需真机复现 |
| 449 | error-messages when shutting down ISO from multiboot-usb-stick | 2019 | 上游特性/超范围 | 引导进入的 live 系统自身关机时提示 failed unmounting cdrom.mount/isodevice/rofs（报告者也确认关机成功并询问能否忽略），属 live 系统关机行为，非 multibootusb 代码缺陷 |
| 450 | Boot from Hard Disk solved | 2019 | 上游特性/超范围 | 已标记 solved（Boot from Hard Disk），无待办代码工作 |
| 451 | Can't boot GRUB2 from second partiton | 2019 | 需 Linux 真机或真实 U 盘 | 无法从第二分区引导 GRUB2，需真机验证分区方案 |
| 467 | Error: Invalid File Name, You Need to Load the Kernel First | 2019 | 本 fork 已修 | `eaad027`：loopback.cfg 相对内核/initrd 路径按发行版祖先目录解析，多 initrd 逐个处理；tests/test_grub_kernel_paths.py。 |
| 496 | I CAN'T BOOT MY PC! | 2019 | 需 Linux 真机或真实 U 盘 | 无法引导且可能损坏启动项，需真机谨慎复现 |
| 501 | UEFI without FAT32 partition | 2020 | 上游特性/超范围 | UEFI 规范要求 FAT 分区，非代码缺陷，适合在文档说明 |
| 507 | Support for 32bit bios with 64bit CPU? | 2020 | 上游特性/超范围 | 32 位 BIOS 兼容属固件/引导器选择问题，非 fork 主线 |
| 520 | cannot boot from USB | 2020 | 需 Linux 真机或真实 U 盘 | 无法从 U 盘启动，需真机复现 |
| 528 | Booting MultibootUSB stuck on δRÉNFTS at boot | 2020 | 需 Linux 真机或真实 U 盘 | 启动卡在乱码 NTFS 字样，需真机复现 |
| 530 | Ok with Legacy Bios / KO with UEFI | 2020 | 需 Linux 真机或真实 U 盘 | Legacy BIOS 可用但 UEFI 不可用，需真机验证 |
| 555 | unknown filesystem with grub2 | 2022 | 本 fork 已修 | `23109b8`：重建 BIOS core.img 内嵌 ext2 模块，ext4 U 盘 GRUB2 不再 unknown filesystem；tests/test_grub_core.py。 |
| 556 | black screen | 2022 | 需 Linux 真机或真实 U 盘 | 启动黑屏，需真机复现 |

### 崩溃/报错（26 条）

| # | 标题 | 年份 | 建议 | 理由 |
|---:|---|---:|---|---|
| 188 | Error: Unable to create io-slave | 2017 | 本 fork 已缓解 | `9edfd5e` 处理未设 XDG_RUNTIME_DIR；`6768dda` 起 XDG_RUNTIME_DIR 已存在但属其他用户（sudo 下遗留的 /run/user/1000，Qt 报 QStandardPaths: wrong ownership on runtime directory）或不可写时改用每 uid 私有目录；KDE klauncher/D-Bus 文件对话框需 Linux KDE 桌面复验；tests/test_xdg_runtime_dir.py。 |
| 253 | Unable to start: Config is not defined | 2018 | 本 fork 已修 | `2ae9068`：入口脚本吞掉 ImportError 导致 Config/admin 未定义；现改为打印缺失依赖并退出，setup.py 声明 PyQt5/wmi/pywin32 依赖。 |
| 260 | Trouble with startup (on Wayland) | 2018 | 本 fork 已缓解 | 9edfd5e 仅在 Linux 未设 XDG_RUNTIME_DIR 时创建私有目录、消除 Qt 告警；root 无 X display / .Xauthority 与 /tmp 日志权限属宿主环境，未完全覆盖。 |
| 368 | Error writing to disk - not displayed | 2018 | 本 fork 已修 | `b734d0c`：dd 非零退出/空 stderr 也返回非空错误，imager/GUI 不再误报写盘成功；tests/test_dd_write_failure.py。 |
| 400 | The progress bar is not filling up | 2018 | 本 fork 已修 | `9edc073`：dd 注入 LC_ALL=C/LANG=C 并解析英文进度行，成功结束报告 100%；tests/test_osdriver_dd_progress.py。 |
| 409 | cli unin_distro() is not defined | 2018 | 本 fork 已修 | `继承上游 789fdf6 + 回归测试`：cli_uninstall_distro() 调用已定义的 do_uninstall_distro()，不再调用不存在的 unin_distro()；tests/test_mbusb_cli.py::CliUninstallTests。 |
| 423 | fatal error version 9.2.0 on different windows versions | 2018 | 本 fork 已修 | `d57f213`：启动清理临时目录对只读/占用条目容错（3.12 onexc / 旧版 onerror），不再 fatal error；tests/test_host_dir_cleanup.py。 |
| 432 | Centos 7 1810 - ISO not copied fully - mutibootusb says "Installed Successfully" | 2018 | 本 fork 已修 | `a0ac8f6`：ISO 复制校验返回码与文件大小，失败向上传播，不再提示成功；tests/test_install.py。 |
| 438 | Nonstandard use of size units (G as 1024 prefix) | 2019 | 本 fork 已修 | `c4e85c2`：大小显示改用 IEC 二进制前缀 KiB/MiB/GiB；tests/test_units.py。 |
| 455 | multiboot does not work at commandline | 2019 | 本 fork 已修 | `2ae9068 + 入口脚本`：命令行模式在 `scripts.*` 导入失败时打印缺失依赖并退出（不再吞 ImportError 致 `NameError: name 'config' is not defined`）；tests/test_entry.py。 |
| 461 | can't open my usb stick after UnicodeDecodeError | 2019 | 本 fork 已修 | `c4bbbda`：非 UTF-8 设备字符串与配置文件读写使用 errors=replace/encoding，不再 UnicodeDecodeError；tests/test_encoding.py。 |
| 462 | Multiboot usb closes after the installation of iso to usb | 2019 | 待办可做 | 安装 ISO 后程序退出，需复现崩溃栈 |
| 468 | Cannot launch. ('config' is not defined) | 2019 | 本 fork 已修 | `2ae9068`：与 #253 同源：`'config' is not defined`；同一提交修复。 |
| 472 | MultiBootUSB 9.2.0 stuck at 100% "Please wait..." | 2019 | 本 fork 已缓解 | 上游维护者标注与 #336 重复；#336 的缺包/None 拼接 TypeError 已由 b9a8648 修复，卡 100% 现象无独立复现堆栈，记为已缓解 |
| 480 | the master seems have problem cannot find menus.zip | 2019 | 本 fork 已缓解 | 仓库已含重建后的完整 menus.zip（135 个 cfg），打包内嵌 data/；原缺文件问题已缓解 |
| 484 | Can't edit syslinux.cfg: editor can not be called | 2019 | 本 fork 已修 | `efd5538`：新增 scripts/editor.py（MULTIBOOTUSB_EDITOR/VISUAL/EDITOR 覆盖，root 下改用终端编辑器，Popen 参数列表）；tests/test_editor.py。 |
| 494 | Cannot run application due to undefined name. | 2019 | 本 fork 已缓解 | 9.2.0 旧 .deb 的 undefined name；fork 不再依赖旧 deb，改为源码安装与 PyInstaller 打包 |
| 502 | interface buttons have no icon in Ubuntu-gnome 14.04.5 | 2020 | 上游特性/超范围 | 误投：正文为 MultiSystem（multisystem-vte）按钮缺图标，以及 `python3-multibootusb 9.2.0-1` 与旧 `multibootusb 7.5.0-1` 的 dpkg 文件覆盖冲突，非本程序代码路径 |
| 510 | XDG_RUNTIME_DIR not set in the environment | 2020 | 本 fork 已修 | `9edfd5e`：Linux 未设 XDG_RUNTIME_DIR 时创建每 uid 私有 0700 目录并导出；tests/test_xdg_runtime_dir.py。 |
| 517 | TypeError: 'NoneType' object is not subscriptable while installing | 2020 | 本 fork 已修 | `d8eba6c`：设备详情读不到时回退 udisks2，syslinux/GUI/CLI 空值防护并中止安装；tests/test_syslinux.py。 |
| 545 | Cannot add ISO | 2021 | 上游特性/超范围 | 误投：正文为 MultiSystem 的 `/tmp/multisystem/multisystem-vte` 报 `eval_gettext: command not found` 与 `58G: value too great for base`，非本程序代码路径 |
| 548 | git version crashes on selecting an iso file, 9.2.0-5 never launches GUI | 2021 | 本 fork 已修 | `1fb767f`：GUI 选择 USB 失败后选 ISO 崩溃：max_disk_persistence 对空/不完整 usb_details 返回 0，GUI 清空脏设备信息。 |
| 550 | on Fedora.... | 2021 | 本 fork 已缓解 | 入口脚本 is 字面量比较已由上游 0b71b41 修正（fork 继承），其余 SyntaxWarning 在 2ae9068 清除 |
| 554 | In some cases it gives a float | 2021 | 本 fork 已修 | `2ae9068`：持久化滑块 setMaximum() 传入浮点数；吸收 PR #571 后强制 int()。 |
| 564 | [1]    32273 IOT instruction (core dumped)  python3 /usr/bin/multibootusb | 2023 | 待办可做 | Python3 启动即 core dump，需 Linux 环境复现 |
| 565 | Crash after second drop-down-list | 2023 | 本 fork 已修 | `2ae9068`：选第二个下拉框后崩溃，根因同 #554（PR #571）。 |

### U 盘/设备与磁盘（22 条）

| # | 标题 | 年份 | 建议 | 理由 |
|---:|---|---:|---|---|
| 154 | [Linux] Corrupted FAT32 partition after syslinux install | 2017 | 需 Linux 真机或真实 U 盘 | 安装 syslinux 后 FAT32 分区损坏，需真实 U 盘复现且风险高 |
| 171 | Multibootusb should unmount any partitions it mounted when finished/closed | 2017 | 本 fork 已修 | `82c8474`：退出时统一卸载 config.remounted_partitions（GUI closeEvent、CLI finally、atexit），单个失败不阻断；tests/test_unmount_on_exit.py。 |
| 245 | mmove segfault 8.9.0 during install distro | 2017 | 需 Linux 真机或真实 U 盘 | mtools mmove 段错误，属外部工具与真实写盘行为 |
| 264 | does not install syslinux | 2018 | 需 Linux 真机或真实 U 盘 | syslinux 安装失败，需真实 U 盘/分区复现 |
| 265 | Unable to detect USB disk | 2018 | 需 Linux 真机或真实 U 盘 | 无法识别 U 盘，需真机核对 udisks2/pyudev |
| 323 | multibootusb deleted 90 GB of my data | 2018 | 需 Linux 真机或真实 U 盘 | 报告删除 90GB 数据，高危写盘缺陷，需真实 U 盘谨慎复现 |
| 336 | TypeError installing syslinux... usb_disk[:-1] | 2018 | 本 fork 已修 | `b9a8648`：gptmbr.bin 随 data_files 合并安装，get_mbr_bin_path() 缺资源返回 False，syslinux_default() 返回 False 不再因 None 抛 TypeError；tests/test_syslinux.py::MissingMbrResourceTests、tests/test_setup_data_files.py。 |
| 361 | multibootusb hangs forever on installing syslinux | 2018 | 需 Linux 真机或真实 U 盘 | 安装 syslinux 卡死，需真实 U 盘复现 |
| 370 | Filesystem UUIDs trim zeroes at start | 2018 | 本 fork 已修 | `继承上游 674a06b（PR #371）+ 回归测试`：Windows 卷 UUID 从引导扇区直读，FAT32 输出 `%02X%02X-%02X%02X`（保留前导零，0123-4567），NTFS 8 字节完整输出 16 位十六进制（不截断高 32 位）；tests/test_windows_volume_uuid.py。 |
| 380 | mbusb@Linux can hang due to sector size mismatch. | 2018 | 本 fork 已修 | `继承上游 77599ff + 回归测试`：Linux.gpt_device() 以 Popen(stdin=/dev/null)+communicate 调 parted，不再继承终端 stdin，扇区大小不匹配告警时不会等待用户输入挂起；tests/test_osdriver_gpt_device.py。 |
| 387 | Detects partition but does not recognize it/permit install of distro | 2018 | 需 Linux 真机或真实 U 盘 | 识别到分区但不允许安装，需真机核对分区/文件系统 |
| 391 | gets stuck on installing Syslinux | 2018 | 需 Linux 真机或真实 U 盘 | 卡在安装 syslinux，需真实 U 盘复现 |
| 398 | no checking after drive enable..... and a few boots later and just .......... | 2018 | 需 Linux 真机或真实 U 盘 | 描述模糊的引导/写盘异常，需真机复现并补日志 |
| 427 | Linux problem, No USB device found | 2018 | 需 Linux 真机或真实 U 盘 | Linux 找不到 USB 设备，需真机核对 udisks2/pyudev |
| 430 | mbusb sets `pmbr_boot` gpt flag which breaks boots on Dell XPS 13 | 2018 | 需 Linux 真机或真实 U 盘 | 设置 GPT pmbr_boot 标志导致部分机型无法启动，需真机验证 |
| 442 | No such interface 'org.freedesktop.UDisks2.Filesystem' | 2019 | 本 fork 已修 | `064cac2`：无文件系统分区抛 PartitionNotFormatted（提示先格式化 FAT32），GUI/CLI 走既有错误提示；tests/test_udisks_filesystem.py。 |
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
| 490 | Hash-Werte der heruntergeladenen Dateien | 2019 | 本 fork 已修 | `2a662bc + 回归测试`：同 #471，Release 资产附 .sha256 校验和（v9.3.0/v9.3.1 实测有 .sha256）；tests/test_build_windows.py::ZipChecksumTests。 |
| 491 | dbus error file not found, failed to connect to socket | 2019 | 本 fork 已缓解 | dbus 连接失败；README 已列出 python3-dbus 等 Linux 系统依赖 |
| 506 | CRLF makes setup.py not executable on Linux | 2020 | 本 fork 已修 | `bdcd018`：新增 .gitattributes 强制脚本 LF 并归一化 setup.py 等 CRLF；tests/test_docs_hygiene.py。 |
| 518 | I can't install the .deb | 2020 | 本 fork 已缓解 | 无法安装旧 .deb；README 已改为 pip 源码安装与 PyInstaller 包 |
| 525 | Could not find resource 'data/tools/gptmbr.bin'. | 2020 | 本 fork 已缓解 | 缺 gptmbr.bin 资源；同 #486，打包内嵌 data/ 已缓解 |
| 534 | Can't start the multibootusb aplication in GUI on Kali WSL2 | 2020 | 上游特性/超范围 | Kali WSL2 无图形/USB 直通支持，非 fork 可解 |
| 553 | please install qemu for boot 'multibootusb'  in ubuntu ,why? | 2021 | 本 fork 已修 | `bdcd018`：README 中英补 QEMU 可选依赖说明；tests/test_docs_hygiene.py。 |
| 558 | does not work on Devuan Chimaera | 2022 | 本 fork 已修 | `2ae9068 + 入口脚本`：依赖导入失败打印安装提示而非 NameError: name 'config' is not defined；is '' 字面量比较已移除；tests/test_entry.py。 |
| 568 | not working on debian 11 | 2024 | 本 fork 已修 | `2ae9068 + 入口脚本`：同 #558：入口依赖报错清晰化且无 SyntaxWarning；tests/test_entry.py。 |

### Windows（19 条）

| # | 标题 | 年份 | 建议 | 理由 |
|---:|---|---:|---|---|
| 177 | MiniXP distributions do not boot. | 2017 | 上游特性/超范围 | MiniXP 为专用古老引导镜像，缺少可测样本，超范围 |
| 203 | Feature request Windows Portable version | 2017 | 本 fork 已缓解 | PyInstaller onedir zip 已提供免安装便携包（仍需 UAC，非单文件） |
| 235 | Windows PE? | 2017 | 上游特性/超范围 | Windows PE 支持属上游未实现特性 |
| 261 | installing Multi Windows Ver ISO's | 2018 | 上游特性/超范围 | 多版本 Windows 安装镜像引导目录冲突，属上游架构限制 |
| 353 | In some MSDN version of Windows ISO , there is no bootmgfw.efi | 2018 | 本 fork 已修 | `f026041`：Windows ISO 缺 EFI/Microsoft/Boot/bootmgfw.efi 时从 EFI/BOOT/bootx64.efi 复制（目录大小写不敏感）；tests/test_windows_bootmgfw.py。 |
| 372 | \\.\PhysicalDriveX paths are unreliable with directly flashed ISO to USB | 2018 | 本 fork 已修 | `继承上游 5b496c3 + 30128a7 + 3753f20 + 回归测试`：Windows 写盘/启动统一走 `\\.\PhysicalDriveN`（physical_disk/dd_iso_image openHandle 并补齐 add_dd_args），设备列表同时显示原始物理磁盘并在 dd 期间锁定物理盘；tests/test_windows_physical_drive.py。 |
| 386 | windows10 recovery boot : works on qemu, not on standard bios/UEFI | 2018 | 需 Linux 真机或真实 U 盘 | Win10 恢复模式仅 QEMU 可启，需真机 BIOS/UEFI 验证 |
| 394 | Create multibootusb windows 10/7 and linux debian | 2018 | 需 Linux 真机或真实 U 盘 | Windows 10/7 与 Debian 混装引导失败，需真机复现 |
| 411 | EasyRE for Windows 10 | 2018 | 上游特性/超范围 | EasyRE 为第三方专有恢复盘，无标准 ISO 支持 |
| 415 | Install multiples windows versions | 2018 | 上游特性/超范围 | 多 Windows 版本安装属上游架构限制（同 #261/#476） |
| 425 | Cannot UEFI boot Windows 10 1809 | 2018 | 待办可做 | UEFI 下 Win10 1809 无法引导，核对 bootmgfw/GRUB 链 |
| 429 | Cannot BIOS boot Windows 10 1803/1809 on git | 2018 | 待办可做 | BIOS 下 Win10 1803/1809 无法引导，与 #439 修复相关需回归 |
| 439 | Boot to Windows installer not working | 2019 | 本 fork 已缓解 | 上游 91f494c 已修 UEFI 引导 Windows 安装器，fork 继承；待真机确认 |
| 459 | Wrong detection of Windows ISO, detect as memdisk_iso instead | 2019 | 本 fork 已缓解 | 上游 0b504f2 已修 Windows ISO 被误判为 memdisk_iso，fork 继承 |
| 469 | Windows 10 fails exit status 2 | 2019 | 本 fork 已缓解 | 7z 读不了 ISO 多为镜像损坏/不完整或 p7zip 过旧；本 fork 在 7z 退出码非零时不再抛原始 `returned non-zero exit status 2`，改为捕获 stderr 并提示校验 ISO/升级 p7zip，新增 tests/test_7zip_errors.py |
| 476 | Various version of Windows 10 will overwrite each other | 2019 | 本 fork 已缓解 | 35421d0 / 902f746：新增 Windows 根目录冲突检测并在 GUI/CLI/install_distro() 拦截第二次安装，避免覆盖 /bootmgr /boot /sources /EFI；仍不支持多 Windows 共存（与 #415/#261 同属架构限制）。 |
| 522 | Error when writing Windows iso | 2020 | 需 Linux 真机或真实 U 盘 | 写 Windows ISO 报错，需真机复现 |
| 532 | multiple window iso dose not work anymore | 2020 | 上游特性/超范围 | 多 Windows ISO 失效，同 #261/#476 架构限制 |
| 533 | qemu-system-x86_64.exe won't execute missing quotes for test boot ISO | 2020 | 本 fork 已修 | `继承上游 fc56319 + 回归测试`：QEMU 以参数列表传 subprocess.check_output()（无 shell 拼接），含空格路径由 list2cmdline 正确加引号；tests/test_qemu_invocation.py。 |

### 功能请求/平台扩展（14 条）

| # | 标题 | 年份 | 建议 | 理由 |
|---:|---|---:|---|---|
| 97 | Is there any way to get this to work on MacOs? [Question] | 2017 | 上游特性/超范围 | 上游仅支持 Windows/Linux，无 macOS 后端 |
| 117 | Feature Request - Set the syslinux boot menu background image inside the GUI. | 2017 | 上游特性/超范围 | GUI 内设置 syslinux 背景图属新功能 |
| 181 | Feature Request: AIX 7.x, HP-UX 11i support | 2017 | 上游特性/超范围 | AIX/HP-UX 平台支持严重超范围 |
| 183 | Version for Mac OS | 2017 | 上游特性/超范围 | macOS 版本属平台移植需求 |
| 216 | Support for ARM-based devices (Raspberry Pi, Smartphones) | 2017 | 上游特性/超范围 | ARM 设备需完全不同的引导器，超范围 |
| 354 | feature request: USB disk free space | 2018 | 本 fork 已修 | `继承上游 7fd063e + 回归测试`：USB 详情页 update_target_info() 显示 Free :: <free> / Total :: <total>（IEC 单位）；tests/test_gui_target_info.py。 |
| 355 | feature request: automatically select partition | 2018 | 待办可做 | 自动选择目标分区，可提升默认体验 |
| 356 | feature request: USB disk unmount button | 2018 | 本 fork 已缓解 | GUI 新增 Unmount USB 按钮（`usb.unmount_and_eject()`，Linux udisks 卸载+断电 / Windows Shell 弹出，`a316bb3`；真实 U 盘弹出需实机复验） |
| 357 | feature request: add/remove multiple ISO files at once | 2018 | 待办可做 | 支持一次添加/移除多个 ISO |
| 433 | Only iso creation | 2018 | 上游特性/超范围 | 仅生成 ISO 的输出模式属新功能 |
| 470 | Size USB stick eg used/left Mb | 2019 | 本 fork 已修 | 同 #354：`继承上游 7fd063e + 回归测试`，USB 详情页显示 Free/Total 容量；tests/test_gui_target_info.py。 |
| 471 | Add checksum | 2019 | 本 fork 已修 | `2a662bc + 回归测试`：打包生成 dist/<zip>.sha256 并随 CI/Release 发布（v9.3.0/v9.3.1 资产含 .sha256）；tests/test_build_windows.py::ZipChecksumTests。 |
| 504 | multidistro to separate partitions | 2020 | 上游特性/超范围 | 多分区分别安装发行版属架构性功能 |
| 566 | support bin file | 2023 | 上游特性/超范围 | 支持 raw .bin 镜像属新功能 |

### 网站/文档/治理（16 条）

| # | 标题 | 年份 | 建议 | 理由 |
|---:|---|---:|---|---|
| 182 | Translations | 2017 | 上游特性/超范围 | 翻译需社区贡献者，fork 不单独承接 |
| 225 | How to add lithuanian translation to multibootusb | 2017 | 本 fork 已修 | `bdcd018`：新增 docs/translations.md 说明翻译贡献流程；tests/test_docs_hygiene.py。 |
| 477 | List of supported distros? | 2019 | 本 fork 已修 | `bdcd018`：README 中英补受支持发行版清单；tests/test_docs_hygiene.py。 |
| 481 | where and how those binary files are generated? | 2019 | 本 fork 已修 | `bdcd018`：新增 docs/binary-assets.md 说明二进制资源生成方式；tests/test_docs_hygiene.py。 |
| 495 | French translation | 2019 | 上游特性/超范围 | 法语翻译需社区贡献 |
| 509 | HowTo Add ISOs info | 2020 | 本 fork 已修 | `bdcd018`：新增 docs/adding-distros.md 说明如何添加发行版/ISO 识别；tests/test_docs_hygiene.py。 |
| 519 | Migration to organization | 2020 | 上游特性/超范围 | 迁移到组织属上游治理事务 |
| 523 | Typo | 2020 | 本 fork 已修 | `bdcd018`：修正界面/生成代码 responsile → responsible 拼写；tests/test_docs_hygiene.py。 |
| 536 | domain is down | 2020 | 本 fork 已缓解 | README 已声明 multibootusb.org 域名过期并移除旧链接 |
| 546 | multibootusb.org domain gone | 2021 | 本 fork 已缓解 | README 已声明域名失效，不再引导用户访问 |
| 552 | this project seems dead already is there any successor？ | 2021 | 本 fork 已缓解 | README 已写明社区 fork 维护状态与提交去向 |
| 557 | website is down and all links in the readme don't work | 2022 | 本 fork 已缓解 | README 已重写并移除全部失效链接 |
| 563 | multibootusb.org down | 2023 | 本 fork 已缓解 | README 已声明 multibootusb.org 域名失效 |
| 567 | English Spelling Error - Reveiew Selection. | 2023 | 本 fork 已修 | `bdcd018`：修正 Review Selection 等界面英文拼写（.ui 与生成 Python）；tests/test_docs_hygiene.py。 |
| 569 | WebLinks in readme fail ! Is it still the original SW? | 2024 | 本 fork 已缓解 | README 已重写，失效链接与项目归属说明已更新 |
| 570 | Your Website redirects me to some online casino | 2025 | 本 fork 已缓解 | README 已警告原域名过期且被抢注，勿从原站下载 |

## 后续建议

1. **待办池复核留项**：#192（Fedora 26 netinst 写入失败，缺样本）保留待办；#188（KDE io-slave 报错）已由 `6768dda` 在 XDG_RUNTIME_DIR 属其他用户或不可写时改用私有目录，归入 `本 fork 已缓解`（需 Linux KDE 桌面复验）；#502/#545 已核实为 MultiSystem 项目误投，归入 `上游特性/超范围`；#513（Clonezilla RAM 模式内核 panic）、#500（Kali 持久化）本地无确定性根因，归入 `需 Linux 真机或真实 U 盘`；#551 补 README 持久化 FAQ 后归入 `本 fork 已缓解`；#356 的 GUI Unmount USB 按钮已由 `a316bb3` 实现（`usb.unmount_and_eject()`，Linux udisks 卸载+断电 / Windows Shell 弹出），归入 `本 fork 已缓解`（真实 U 盘弹出需实机复验），详见台账。
2. **发行版识别迭代候选**：#172/#178/#179/#200/#231/#267/#272/#292/#393/#428/#452/#535 等，可按用户反馈的 ISO 逐个补规则并加单测；#192 的实际报错（写入失败）尚缺可复现样本，保留待办；#308/#392/#395/#469 的 `7z l` exit status 2 已由失败诊断提示缓解（捕获 stderr，提示校验 ISO/升级 p7zip，tests/test_7zip_errors.py），镜像本身损坏/不完整或 p7zip 过旧需报告者自行校验。
3. **需真机/U 盘验证（只登记不执行）**：写盘、syslinux 安装、UEFI/BIOS 引导类共 37 条（含 #513 Clonezilla RAM 模式内核 panic），需用户提供可擦除 U 盘与测试机后再逐项安排。
4. **上游特性/超范围**：共 32 条（macOS/ARM/FreeBSD 等平台移植、Snap/Flatpak/PPA 打包、Secure Boot、多 Windows 镜像等，以及误投到本仓库的 MultiSystem 项目 issue #502/#545），fork 维持 README 中的维护边界，不承诺实现。
5. **建议的 GitHub 操作（本轮不执行）**：优先给 `本 fork 已修` 的 open issue 回复修复说明并请报告者验证，验证后可关闭；给 `上游特性/超范围` 逐条说明维护边界；给其余条目补主题标签（需用户确认后再在 GitHub 上操作）。

---

*本文件最初由本地脚本根据 `issues-open.json` 快照生成；2026-12-26 按 fork 提交与维护台账多次人工核对归位并同步计数，未修改任何 GitHub 上的 issue 状态。*

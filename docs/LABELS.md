# 建议标签体系（GitHub Labels）

> 本文档只定义标签规范，**不会自动在 GitHub 上创建标签**。目前 fork 仓库尚未创建下列标签，
> 需要维护者确认后手动在仓库 Issues → Labels 中新建（或执行 `gh label create`）。
> 标签口径与 [`docs/issue-triage.md`](issue-triage.md) 的 **8 个主题分类**与 **5 档处置建议**一一对应，
> 方便对 191 条上游未关 issue 批量打标。

## 设计原则

1. **每个 issue 至少 1 个「类型」标签 + 1 个「主题」标签**；处置标签按 triage 结论附加。
2. 类型/主题标签互斥性尽量强，便于筛选；处置标签只表示「本 fork 当前状态」，不代替关闭 issue。
3. 标签名用小写英文 + 连字符或 `作用域:值` 形式，避免中文标签（GitHub 搜索与命令行更稳）。
4. 标签总数控制在 ~30 个以内，避免标签墙。若需更细的发行版，用 `distro:<名>` 的写法按需新增。

## 1. 类型标签（Type）

| 标签 | 说明 | 颜色建议 | 对应 triage 分类 |
|---|---|---|---|
| `bug` | 崩溃、报错、功能不符合预期 | `d73a4a` 红 | 崩溃/报错 |
| `distro-request` | 请求支持某发行版或反馈识别/引导失败（对应 issue 模板） | `5319e7` 紫 | 发行版/ISO 兼容 |
| `enhancement` | 新功能请求（fork 受理或评估） | `a2eeef` 浅蓝 | 功能请求/平台扩展 |
| `documentation` | README、docs、翻译、拼写等文档问题 | `0075ca` 蓝 | 网站/文档/治理 |
| `packaging` | 安装、依赖、打包（pip / PyInstaller / deb 等） | `bfd4f2` | 安装/依赖/打包 |
| `question` | 使用问题、信息不足的求助 | `d876e3` | （多为信息不足类） |

## 2. 处置标签（Disposition，来自 triage 5 档）

| 标签 | 说明 | 颜色建议 | 对应 triage 处置建议 |
|---|---|---|---|
| `fixed-in-fork` | 根因已在 fork `maintenance/bootstrap` 修复，有提交/测试可查；可回复报告者验证 | `0e8a16` 绿 | 本 fork 已修 |
| `mitigated-in-fork` | fork 已通过打包/文档/错误提示/继承上游修复缓解，未完全复现 | `c5def5` | 本 fork 已缓解 |
| `needs-hardware` | 需 Linux 真机或真实 U 盘才能复现/验证，只登记不盲改 | `fbca04` 黄 | 需 Linux 真机或真实 U 盘 |
| `upstream-wontfix` | 上游未实现特性、平台移植、打包基础设施或超维护边界，fork 不承诺实现 | `ffffff` 灰白 | 上游特性/超范围 |
| `needs-info` | 缺少版本/日志/ISO 名称等必要信息，等待报告者补充 | `e99695` | 所有分类均可用 |

> 说明：「待办可做」这一档不单独设标签——它是不带处置标签（或仅有类型+主题）的默认状态，
> 也是后续工作的候选池。

## 3. 主题标签（Topic，对应 triage 8 类）

| 标签 | 说明 | 对应 triage 分类 |
|---|---|---|
| `distro:ubuntu` `distro:debian` `distro:arch` `distro:fedora` `distro:mint` `distro:kali` | 特定发行版识别/引导问题；按需新增 `distro:<名称>` | 发行版/ISO 兼容 |
| `uefi` | UEFI / EFI 引导相关 | 启动/UEFI/GRUB |
| `grub` | GRUB / loopback.cfg / 菜单生成 | 启动/UEFI/GRUB |
| `syslinux` | syslinux 安装与配置 | 启动/UEFI/GRUB、U 盘/设备与磁盘 |
| `usb-detection` | U 盘/分区识别、设备挂载、udisks2/pyudev | U 盘/设备与磁盘 |
| `disk-write` | 写盘、格式化、分区（**高危路径**，需真实 U 盘） | U 盘/设备与磁盘 |
| `windows` | Windows 平台专属问题（UAC、盘符、PhysicalDrive、Windows ISO） | Windows |
| `linux` | Linux 平台专属问题（依赖、sudo、udisks、wx/Qt 显示） | 安装/依赖/打包、崩溃/报错 |
| `gui` | PyQt5 界面、滑块、进度条等 | 崩溃/报错 |
| `cli` | 命令行参数与无界面模式 | 崩溃/报错 |
| `persistence` | casper-rw / live-rw 等持久化 | 发行版/ISO 兼容 |
| `secure-boot` | Secure Boot / 签名校验（一般不修） | 启动/UEFI/GRUB |
| `platform:macos` `platform:arm` `platform:bsd` | 平台移植类请求（一般不修） | 功能请求/平台扩展 |
| `governance` | 仓库治理、网站/域名、翻译协作 | 网站/文档/治理 |

## 4. 辅助状态标签

| 标签 | 说明 | 颜色建议 |
|---|---|---|
| `help-wanted` | 欢迎社区贡献者认领（上游已有 2 条带此标签） | `008672` |
| `good-first-issue` | 适合新手的文档/小修 | `7057ff` |
| `duplicate` | 与其他 issue 重复 | `cfd3d7` |
| `wontfix` | 确认不修（区别于 `upstream-wontfix`：fork 自身决定不做） | `ffffff` |
| `stale` | 长期无回复，等待关闭 | `ededed` |

## 5. 与 issue 模板 / PR 的对应

- `bug_report.yml` 默认带 `bug`；若缺少日志/版本，维护者补 `needs-info`。
- `distro_request.yml` 默认带 `distro-request`；再按发行版补 `distro:<名>`，并视情况补 `uefi` / `grub` / `persistence`。
- `.github/pull_request_template.md` 中「是否涉及写盘路径」勾选「是」的 PR，评审时重点看 `disk-write` 相关安全性。
- triage 表中标注「本 fork 已修」的 10 条，建议回复报告者后加 `fixed-in-fork`；如果用户验证通过再关闭（关闭动作需人工执行）。

## 6. 维护者手动创建命令（仅示例，本轮不执行）

```bash
# 示例：批量创建（在 fork 仓库有写权限时手动执行）
gh label create bug --repo gyy147852qq-boop/multibootusb --color d73a4a --description "Crash, error or wrong behaviour"
gh label create distro-request --repo gyy147852qq-boop/multibootusb --color 5319e7 --description "Distro support or detection request"
gh label create fixed-in-fork --repo gyy147852qq-boop/multibootusb --color 0e8a16 --description "Fixed in fork maintenance/bootstrap"
# ... 其余标签同理，颜色见上表
```

> 也可以直接在 GitHub 网页 Issues → Labels 里逐个新建；标签 `description` 建议直接使用上表「说明」列。

## Summary / 改动说明

<!-- What does this PR change and why? Link related issues (e.g. #123). / 本 PR 改了什么、为什么，关联 issue 编号。 -->

## How it was verified / 验证方式

<!-- Commands run and their result. / 运行的命令与结果。 -->
- [ ] `python -m unittest discover -s tests -v` passes locally / 本地单测通过
- Commands / other checks:

## Tested platforms / 测试平台

- [ ] Windows (version: ______)
- [ ] Linux (distro: ______)
- [ ] Not tested on hardware - unit tests / mocks only / 未真机验证，仅单测或 mock

## Disk-writing paths / 是否涉及写盘路径

<!-- Does this change code that formats, partitions or writes to a USB disk? -->
- [ ] No / 否
- [ ] Yes / 是 - affected files and why it is safe / 涉及的文件与安全性说明:

## Checklist / 提交前确认

- [ ] Base branch is `maintenance/bootstrap` / 基于 `maintenance/bootstrap` 分支
- [ ] No new third-party dependencies / 未引入新第三方依赖
- [ ] README/docs updated if behaviour or supported ISOs changed / 行为或支持范围变化已更新文档
- [ ] GPL-2.0-or-later headers and original author credits preserved / 保留 GPL-2.0 许可头与原作者署名

# 更新日志

本文件记录 UploadToGithub 的重要变更，格式参考 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)。

## [未发布] - 2026-12-31

### 改进

- 提交前显示本地上游记录及领先、落后数量。远端地址隐藏查询参数和片段，保留 IPv6 地址的方括号。

### 新增

- 支持离线多仓预览、JSON 报告和日期、分支消息模板。写入前核对部分暂存与已跟踪的排除项，并拦截冲突、子目录和游离分支。

## [未发布] - 2026-08-30

### 新增
- 新增 `CHANGELOG.md` 与 `ROADMAP.md`。
- README 增加文档索引。

### 说明
- 本次为文档整理，脚本行为与测试未改动。

## 历史概要

- 2026-08-05 `security: isolate git command arguments` — Git 参数数组化传递，不经 Shell，避免注入。
- 2026-07-28 `docs: standardize README structure` — 标准化 README 结构。
- 2026-03-06 v2.0.0 更新总结（UPDATE_SUMMARY.md）。

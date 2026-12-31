# UploadToGithub

> 交互式 Python 提交推送助手：检查当前 Git 仓库，展示将要提交的内容，再按你的选择暂存、提交并推送。

[![CI](https://github.com/LceAn/UploadToGithub/actions/workflows/test.yml/badge.svg)](https://github.com/LceAn/UploadToGithub/actions/workflows/test.yml)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-3776ab.svg)](#环境要求)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

[English](README.md) · 简体中文

UploadToGithub 面向习惯在本地仓库提交并推送的用户，在内容离开本机之前提供一个清晰可核对的环节。脚本先做四项前置检查（Git 是否安装、Git 身份是否配置、当前目录是否在仓库内、是否配置了 `origin` 远端），再打印仓库信息表，然后询问暂存模式和提交信息，最后依次执行普通的 `git add`、`git commit` 和 `git push`。所有 Git 调用都以参数数组传递，不经过 Shell；脚本不提供强制推送、重写历史或改写远端配置的路径。全程交互运行，提示与表格文字为中文。

状态表根据本地跟踪分支计算领先和落后的提交数。要查看最新差异，请先执行 `git fetch`。展示的远端地址会隐藏凭据、查询参数和片段。

## 推送前预览

```sh
python upload_to_github.py --dry-run --repo ./app --repo ./docs --json
python upload_to_github.py --dry-run --all
python upload_to_github.py --message-template "chore({branch}): sync {date}"
```

预览只读本地 Git 状态，跳过更新检查，逐仓列出已暂存、拟暂存、跳过的删除、待追加的忽略规则和冲突。路径错误或冲突时仍输出其他仓库的结果，退出码为 1。`--all` 包含待删除文件。`commit` 为路径预估，Git 属性、嵌套忽略规则和后续编辑都可能影响最终差异。

在仓库根目录运行交互式推送。对部分暂存、已跟踪且命中排除规则的文件，请先核对再输入 `yes`。可用回车接受模板生成的默认提交信息。批量操作仅供预览。

## 功能特性

- 前置检查：`git` 可用、已设置 `user.name` 和 `user.email`、当前目录位于 Git 工作区、已配置 `origin` 远端。任何一项失败都会在写入 Git 之前终止。
- 仓库信息表（PrettyTable）：Git 版本、当前分支、远程地址、暂存区文件、工作区变更、未跟踪文件（最多显示 5 个）和 Git 用户。
- 两种暂存模式：仅变更文件（`git add --ignore-removal .`）或全部文件含删除（`git add -A`）。
- 自动更新 `.gitignore`：暂存前把内置排除列表中尚未写入的条目追加进去。
- 通过 colorama 输出彩色终端信息（横幅、分隔线、成功/错误标记）。
- Git 命令以参数数组运行、不经过 Shell，单条命令超时 30 秒；提交信息作为单独的 `-m` 参数传入。
- 展示远程地址时移除 HTTPS URL 中内嵌的用户名和凭据。
- 暂存区为空时直接停止，不创建空提交。
- 启动时检查 GitHub 上本项目的最新发布版本，仅发现新版本时给出警告。

## 环境要求

- Python 3.9 或更高版本（CI 使用 3.11）。
- 已安装 Git 并配置 `user.name` 和 `user.email`，目标仓库已配置 `origin` 远端。
- 安装 `requirements.txt` 中的依赖：`prettytable>=3.10,<4`、`colorama>=0.4.6,<1`、`requests>=2.32,<3`。

## 快速开始

```bash
git clone https://github.com/LceAn/UploadToGithub.git
cd UploadToGithub
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python upload_to_github.py
```

请在准备提交的 Git 工作区内运行脚本。如果把 `upload_to_github.py` 复制到其他仓库使用，首次运行会把脚本文件名、`.env`、`*.log` 以及常见的 Python 缓存规则追加到该仓库的 `.gitignore`。

## 使用

脚本不接受命令行参数。启动后的流程如下：

1. 打印横幅，并向 GitHub 查询 UploadToGithub 是否有新版本。
2. 执行四项前置检查，任意一项失败即以退出码 `1` 结束。
3. 打印仓库信息汇总表。
4. 询问上传类型：输入 `1` 仅上传变更文件（默认，直接回车即选中），输入 `2` 上传全部文件（包括已删除的文件）。
5. 询问提交信息：输入 `q` 直接退出，不做任何 Git 改动；提交信息为空则以退出码 `1` 结束。
6. 更新 `.gitignore`、暂存文件、列出暂存内容、提交、推送，并报告本次提交包含的文件数。

### 暂存模式

| 选项 | 提示 | Git 命令 | 删除的文件 |
| --- | --- | --- | --- |
| `1` | 仅上传变更文件（推荐） | `git add --ignore-removal .` | 不暂存 |
| `2` | 上传全部文件（包括删除的文件） | `git add -A` | 暂存 |

### 退出码

| 退出码 | 含义 |
| --- | --- |
| `0` | 推送成功，或通过 `q` / Ctrl+C 退出 |
| `1` | 前置检查失败、提交信息为空、没有可提交的暂存内容、某一步 Git 操作失败或发生未预期的错误 |

### 内置配置

配置集中在 `upload_to_github.py` 顶部的 `Config` 类中。

| 配置项 | 值 |
| --- | --- |
| `EXCLUDE_FILES` | `upload_to_github.py`、`.DS_Store`、`*.pyc`、`__pycache__`、`.env`、`*.log` |
| `LOCAL_VERSION` | `v2.0.0` |
| `REPO_API_URL` | GitHub Releases 接口地址，用于启动时检查 UploadToGithub 最新版本 |

`.gitignore` 只会补充 `EXCLUDE_FILES` 中尚未出现的条目，原有内容保持不动。

### 安全边界

- `.gitignore` 只能挡住尚未被跟踪的文件；已经被 Git 跟踪的敏感文件不会因此消失。
- 确认前请检查状态表并执行 `git diff --cached`，确保 Cookie、Token、私钥、数据库和本地配置文件没有进入暂存区。
- 状态表中展示的 HTTPS 远程地址会去掉内嵌的用户名和凭据，但脚本不会修改实际的 Git 远端配置。
- 推送沿用当前分支已配置的上游，不会强制推送、重写历史、删除远端分支或添加新的远端。
- 启动时的版本检查是脚本唯一的网络请求，访问失败只打印警告。

## 项目结构

```text
UploadToGithub/
├── upload_to_github.py          # 交互入口与 Git 操作
├── requirements.txt             # prettytable、colorama、requests
├── tests/
│   └── test_upload_to_github.py # 离线单元测试
├── .github/workflows/test.yml   # CI：编译检查与单元测试
├── UPDATE_SUMMARY.md            # v2.0.0 更新记录
├── CHANGELOG.md
├── ROADMAP.md
├── LICENSE
└── README.md / README.zh-CN.md
```

## 开发

```bash
pip install -r requirements.txt
python -m compileall -q upload_to_github.py tests
python -m unittest discover -s tests -v
```

GitHub Actions 会在每次 push 和 PR 时于 Python 3.11 上执行同样两条命令。测试用 mock 替换 `subprocess.run`，不发起网络请求、不执行真实提交或推送，覆盖参数隔离（不经过 Shell）、提交信息传递、两种暂存模式、版本比较和远程地址凭据脱敏。

## 文档

- [CHANGELOG.md](CHANGELOG.md) — 更新日志
- [ROADMAP.md](ROADMAP.md) — 未来更新计划
- [UPDATE_SUMMARY.md](UPDATE_SUMMARY.md) — v2.0.0 更新总结

## 许可证

MIT — 见 [LICENSE](LICENSE)。

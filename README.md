# UploadToGithub

> An interactive Python assistant that checks the current Git repository, shows what will be committed, then stages, commits and pushes your changes.

[![CI](https://github.com/LceAn/UploadToGithub/actions/workflows/test.yml/badge.svg)](https://github.com/LceAn/UploadToGithub/actions/workflows/test.yml)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-3776ab.svg)](#requirements)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

English · [简体中文](README.zh-CN.md)

UploadToGithub is a command-line helper for people who commit and push from a local working copy and want a visible checkpoint before anything leaves their machine. It runs four pre-flight checks (Git installed, Git identity configured, inside a repository, `origin` remote present), prints a status table of the repository, asks which staging mode to use and for a commit message, then runs plain `git add`, `git commit` and `git push`. Every Git call passes an argument list and never goes through a shell, and the tool has no force-push, history-rewrite or remote-modification path. The interface is interactive and its prompts and table labels are in Chinese.

The status table reads ahead and behind counts from the local upstream reference. Run `git fetch` first for current counts. Displayed URLs omit credentials, queries and fragments.

## Preview before pushing

```sh
python upload_to_github.py --dry-run --repo ./app --repo ./docs --json
python upload_to_github.py --dry-run --all
python upload_to_github.py --message-template "chore({branch}): sync {date}"
```

Preview uses local Git status only, skips the update check and never stages files. It lists already staged changes, additions, skipped deletions, new ignore rules and conflicts per repository. A failed path or conflict produces exit code 1 while other results remain available. `--all` includes pending deletions. `commit` is a path estimate. Git attributes, nested ignore rules and subsequent edits can affect the final diff.

For an interactive push, run from the repository root. Review partially staged files and tracked files matching an exclusion before typing `yes`. An empty message accepts the optional template. No batch push is performed.

## Features

- Pre-flight checks: `git` available, `user.name` and `user.email` set, current directory inside a Git work tree, `origin` remote configured. Any failure stops the script before a single Git write.
- Repository summary table (PrettyTable): Git version, current branch, remote URL, staged files, unstaged changes, untracked files (first five shown) and Git user.
- Two staging modes: changed files only (`git add --ignore-removal .`) or all files including deletions (`git add -A`).
- Automatic `.gitignore` update: appends missing entries from a built-in exclusion list before staging.
- Colored console output via colorama (banner, dividers, success and error markers).
- Git commands run from argument lists without a shell, with a 30-second timeout per command; the commit message is passed as a single `-m` argument.
- HTTPS remote URLs are shown with embedded credentials removed.
- Stops without creating a commit when nothing is staged.
- Startup update check against the project's latest GitHub release; a newer tag only produces a warning.

## Requirements

- Python 3.9 or newer (CI runs 3.11).
- Git installed and configured with `user.name` and `user.email`, and an `origin` remote in the target repository.
- Python packages from `requirements.txt`: `prettytable>=3.10,<4`, `colorama>=0.4.6,<1`, `requests>=2.32,<3`.

## Quick Start

```bash
git clone https://github.com/LceAn/UploadToGithub.git
cd UploadToGithub
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python upload_to_github.py
```

Run the script from inside the Git working tree you want to publish. If you copy `upload_to_github.py` into another repository, the first run appends the script name, `.env`, `*.log` and common Python cache patterns to that repository's `.gitignore`.

## Usage

The script takes no command-line arguments. After starting it:

1. It prints a banner and checks GitHub for a newer release of UploadToGithub.
2. It runs the four pre-flight checks and exits with code `1` if any of them fails.
3. It prints the repository summary table.
4. It asks for the upload type: `1` for changed files only (default, also chosen by pressing Enter) or `2` for all files including deletions.
5. It asks for a commit message. Entering `q` exits without making any Git changes; an empty message exits with code `1`.
6. It updates `.gitignore`, stages the files, lists the staged files, commits, pushes, and reports how many files were in the commit.

### Staging modes

| Choice | Prompt | Git command | Deleted files |
| --- | --- | --- | --- |
| `1` | Changed files only (recommended) | `git add --ignore-removal .` | Not staged |
| `2` | All files, including deletions | `git add -A` | Staged |

### Exit codes

| Code | When |
| --- | --- |
| `0` | Push succeeded, or you quit with `q` / Ctrl+C |
| `1` | A pre-flight check failed, the commit message was empty, nothing was staged, a Git step failed, or an unexpected error occurred |

### Built-in configuration

Settings live in the `Config` class at the top of `upload_to_github.py`.

| Setting | Value |
| --- | --- |
| `EXCLUDE_FILES` | `upload_to_github.py`, `.DS_Store`, `*.pyc`, `__pycache__`, `.env`, `*.log` |
| `LOCAL_VERSION` | `v2.0.0` |
| `REPO_API_URL` | GitHub Releases API endpoint for the latest UploadToGithub release, used by the startup update check |

`.gitignore` is amended only with entries from `EXCLUDE_FILES` that are not already present; existing lines are left untouched.

### Safety boundaries

- `.gitignore` only prevents untracked files from being added. Sensitive files that Git already tracks stay tracked and are not hidden by this tool.
- Review the status table and run `git diff --cached` before confirming, and make sure cookies, tokens, private keys, databases and local configuration files are not staged.
- The displayed remote URL has embedded HTTPS usernames and credentials stripped, but the actual Git remote configuration is never changed.
- Pushing uses the upstream already configured for the current branch. The script does not force-push, rewrite history, delete remote branches or add remotes.
- The startup update check is the only network request the script makes; failure to reach GitHub only prints a warning.

## Project Structure

```text
UploadToGithub/
├── upload_to_github.py          # interactive entry point and Git operations
├── requirements.txt             # prettytable, colorama, requests
├── tests/
│   └── test_upload_to_github.py # offline unit tests
├── .github/workflows/test.yml   # CI: compile check and unit tests
├── UPDATE_SUMMARY.md            # v2.0.0 update notes
├── CHANGELOG.md
├── ROADMAP.md
├── LICENSE
└── README.md / README.zh-CN.md
```

## Development

```bash
pip install -r requirements.txt
python -m compileall -q upload_to_github.py tests
python -m unittest discover -s tests -v
```

GitHub Actions runs the same two commands on Python 3.11 for every push and pull request. The tests mock `subprocess.run` and make no network calls, commits or pushes; they cover argument-list isolation (no shell), commit message handling, the two staging modes, version comparison and remote URL credential redaction.

## Documentation

- [CHANGELOG.md](CHANGELOG.md) — notable changes (in Chinese)
- [ROADMAP.md](ROADMAP.md) — planned work (in Chinese)
- [UPDATE_SUMMARY.md](UPDATE_SUMMARY.md) — what changed in v2.0.0 (in Chinese)

## License

MIT — see [LICENSE](LICENSE).

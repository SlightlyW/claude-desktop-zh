# claude-desktop-zh

A macOS zh-CN patch project for Claude Desktop.

- 中文说明请看：[README.zh-CN.md](./README.zh-CN.md)

> This repository does **not** redistribute Claude binaries. It only provides patch scripts, translation resources, and documentation for patching your own local Claude Desktop installation.

## 中文简介

这是一个给 Claude Desktop macOS 版做简体中文汉化的补丁仓库。

- 不提供 Claude 官方安装包
- 不分发修改后的 `.app`
- 只提供补丁脚本、资源文件、回滚脚本和说明文档

当前验证版本：**Claude Desktop 1.5354.0**

> Version note / 版本提示：Different Claude Desktop versions may not work with this patch. Future versions are not guaranteed to be compatible. / 不同 Claude Desktop 版本不一定能使用这个补丁，后续版本不保证兼容。
>
> Current coverage snapshot / 当前覆盖率统计：Desktop **97.51%** (`352/361`), Frontend **90.25%** (`11937/13227`), Statsig **100%** (`46/46`).

## What this repo includes

- One-command install script
- Rollback script
- zh-CN resource JSON files
- Locale whitelist patching
- Sidebar hardcoded string patching
- `.zst` compressed asset regeneration

## Quick start

### 1. Clone this repository

```bash
git clone <your-repo-url>
cd claude-desktop-zh
```

### 2. Run the installer

```bash
bash scripts/install.sh
```

If your Claude app is not in `/Applications/Claude.app`, pass the app path:

```bash
bash scripts/install.sh "/path/to/Claude.app"
```

### 3. Manual patch command

```bash
python3 scripts/patch_claude_mac_zh_cn.py --app "/Applications/Claude.app"
```

### 4. Verify patch state

```bash
python3 scripts/patch_claude_mac_zh_cn.py --app "/Applications/Claude.app" --verify
```

## Rollback

The patch script prints a backup directory and rollback command after a successful patch.

Example:

```bash
python3 scripts/rollback_claude_mac_zh_cn.py --app "/Applications/Claude.app" --backup-dir "./backups/Claude.app-backup-YYYYMMDD-HHMMSS"
```

## Requirements

- macOS
- Claude Desktop already installed
- Python 3
- `zstd` available in `PATH`

## Risks and limitations

### English

- Patching files inside `Claude.app` may invalidate the app bundle signature.
- Future Claude Desktop updates may change asset names or internal string layouts.
- Updating Claude may overwrite the patch.
- This repository is version-sensitive and currently validated for Claude Desktop `1.5354.0`.

### 中文

- 直接修改 `Claude.app` 内部文件可能导致应用签名失效。
- Claude 后续版本可能修改资源文件名或内部字符串结构。
- 升级 Claude 后可能会覆盖补丁。
- 这个仓库对版本敏感，目前只验证过 `1.5354.0`。

## Repository layout

```text
scripts/    install, patch, build, rollback
resources/  merged zh-CN resources and source translation files
examples/   example config snippets
docs/       verification and development notes
```

## For maintainers

Rebuild merged zh-CN resources:

```bash
python3 scripts/build_zh_resources.py --app "/Applications/Claude.app"
```

More details:
- `docs/verification.md`
- `docs/development.md`

## Suggested GitHub topics

- claude-desktop
- macos
- localization
- zh-cn
- patch

# Development

## Purpose

This repository packages a reproducible zh-CN patch workflow for Claude Desktop on macOS without redistributing the official app bundle.

## Main scripts

- `scripts/patch_claude_mac_zh_cn.py`
  - end-user patch entrypoint
  - stages files, creates backups, patches whitelist/sidebar bundles, and recompresses `.zst`
- `scripts/rollback_claude_mac_zh_cn.py`
  - restores files from a generated backup directory
- `scripts/build_zh_resources.py`
  - maintainer tool for regenerating merged zh-CN JSON resources from the current app plus Windows translation resources

## Resource flow

### End-user resources

These are consumed directly by the patch script:
- `resources/merged_desktop_zh-CN.json`
- `resources/merged_frontend_zh-CN.json`
- `resources/merged_statsig_zh-CN.json`

### Maintainer inputs

These are used when regenerating merged resources:
- `resources/windows_desktop_zh-CN.json`
- `resources/windows_frontend_zh-CN.json`
- `resources/windows_statsig_zh-CN.json`

Optional override datasets:
- `resources/desktop_zh_cn_overrides.json`
- `resources/frontend_zh_cn_overrides.json`

## Rebuilding resources

```bash
python3 scripts/build_zh_resources.py --app "/Applications/Claude.app"
```

This reads:
- current macOS `en-US.json`
- current macOS `zh-CN.json`
- Windows zh-CN resource JSON files

Then it writes updated merged outputs into `resources/`.

## Updating for a new Claude version

If a new Claude Desktop build changes asset names or internal structure:

1. Re-run `scripts/patch_claude_mac_zh_cn.py --dry-run`
2. If sidebar detection fails, inspect `Contents/Resources/ion-dist/assets/v1/*.js`
3. Update the sidebar replacement markers if necessary
4. Re-run dry-run and verify the detected bundle path
5. Test patching on a copied or disposable app bundle first

## Publishing guidance

Do not commit:
- modified `.app` bundles
- local backup directories
- staging output
- machine-specific metadata like `.DS_Store`

This repository should publish scripts and resources only.

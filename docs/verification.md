# Verification

## Script checks

Run these commands first:

```bash
python3 scripts/patch_claude_mac_zh_cn.py --help
python3 scripts/rollback_claude_mac_zh_cn.py --help
python3 scripts/build_zh_resources.py --help
```

## Dry-run check

```bash
python3 scripts/patch_claude_mac_zh_cn.py --app "/Applications/Claude.app" --dry-run
```

Expected outcomes:
- zh-CN resource files are staged
- locale whitelist bundle is patched with `zh-CN`
- sidebar bundle is discovered automatically
- patched `.js` files are recompressed into `.zst`

## Verify an installed patch

```bash
python3 scripts/patch_claude_mac_zh_cn.py --app "/Applications/Claude.app" --verify
```

Check for:
- `Contents/Resources/zh-CN.json`
- `Contents/Resources/ion-dist/i18n/zh-CN.json`
- `Contents/Resources/ion-dist/i18n/statsig/zh-CN.json`
- locale whitelist contains `zh-CN`
- sidebar strings contain Chinese labels
- corresponding `.zst` files exist

## UI checks

After patching, launch Claude Desktop and inspect:
- new chat / sidebar labels
- projects / scheduled / customize sections
- general UI localization coverage

## Rollback checks

After creating a backup with the patch script:

```bash
python3 scripts/rollback_claude_mac_zh_cn.py --app "/Applications/Claude.app" --backup-dir "./backups/Claude.app-backup-YYYYMMDD-HHMMSS"
```

Confirm that:
- all targeted files are restored
- the app returns to the pre-patch file state

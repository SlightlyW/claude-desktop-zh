#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from datetime import datetime
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
RESOURCES_DIR = ROOT / "resources"
DEFAULT_APP = Path("/Applications/Claude.app")
DEFAULT_BACKUP_ROOT = ROOT / "backups"
DEFAULT_STAGING_ROOT = ROOT / "mac-zh-cn-staging"

DESKTOP_EN = Path("Contents/Resources/en-US.json")
FRONTEND_EN = Path("Contents/Resources/ion-dist/i18n/en-US.json")
STATSIG_EN = Path("Contents/Resources/ion-dist/i18n/statsig/en-US.json")
DESKTOP_ZH = Path("Contents/Resources/zh-CN.json")
FRONTEND_ZH = Path("Contents/Resources/ion-dist/i18n/zh-CN.json")
STATSIG_ZH = Path("Contents/Resources/ion-dist/i18n/statsig/zh-CN.json")
ASSETS_DIR = Path("Contents/Resources/ion-dist/assets/v1")
WHITELIST_BUNDLE_NAME = "index-BNbM_KX7.js"
WHITELIST_BUNDLE = ASSETS_DIR / WHITELIST_BUNDLE_NAME

RESOURCE_SOURCES = {
    DESKTOP_ZH: RESOURCES_DIR / "merged_desktop_zh-CN.json",
    FRONTEND_ZH: RESOURCES_DIR / "merged_frontend_zh-CN.json",
    STATSIG_ZH: RESOURCES_DIR / "merged_statsig_zh-CN.json",
}

LOCALE_ARRAY_RE = re.compile(
    r'HP=\["en-US"(?:,"[a-zA-Z]{2,3}(?:-[a-zA-Z0-9]{2,4})*")+\]'
)

SIDEBAR_REPLACEMENTS = {
    'chat:"New chat",cowork:"New task",code:"New session",operon:"New session"':
        'chat:"新建聊天",cowork:"新建任务",code:"新建会话",operon:"新建会话"',
    'label:"Projects"': 'label:"项目"',
    'label:"Scheduled"': 'label:"定时任务"',
    'label:"Customize"': 'label:"自定义"',
    'children:"Pinned"': 'children:"已固定"',
    'const Fl="Recents"': 'const Fl="最近"',
    'children:["View all",lr.jsx(Le,{name:"CaretRight",size:"xsmall"})]':
        'children:["查看全部",lr.jsx(Le,{name:"CaretRight",size:"xsmall"})]',
    'Bl="Untitled"': 'Bl="未命名"',
    '"Drag to pin"': '"拖动以固定"',
    '"Let go"': '"松手即可"',
    '"Drop here"': '"拖到这里"',
}
SIDEBAR_MARKER_SETS = [
    [
        'chat:"New chat",cowork:"New task",code:"New session",operon:"New session"',
        'label:"Projects"',
        'label:"Scheduled"',
    ],
    [
        'chat:"新建聊天",cowork:"新建任务",code:"新建会话",operon:"新建会话"',
        'label:"项目"',
        'label:"定时任务"',
    ],
]
MANIFEST_NAME = "manifest.json"


def ensure_exists(path: Path, kind: str = "File") -> None:
    if not path.exists():
        raise FileNotFoundError(f"{kind} not found: {path}")


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def dump_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def recompress_zst(src: Path) -> Path:
    zstd = shutil.which("zstd")
    if not zstd:
        raise RuntimeError("zstd is required but was not found in PATH")
    dst = src.with_suffix(src.suffix + ".zst")
    subprocess.run([zstd, "-q", "-f", str(src), "-o", str(dst)], check=True)
    return dst


def patch_whitelist_text(text: str) -> tuple[str, bool]:
    if '"zh-CN"' in text:
        return text, False
    match = LOCALE_ARRAY_RE.search(text)
    if not match:
        raise RuntimeError("Locale whitelist pattern not found")
    original = match.group(0)
    patched = original[:-1] + ',"zh-CN"]'
    return text.replace(original, patched, 1), True


def find_sidebar_bundle(assets_dir: Path) -> Path:
    candidates = []
    for path in assets_dir.glob("*.js"):
        text = path.read_text(encoding="utf-8", errors="ignore")
        if any(all(marker in text for marker in marker_set) for marker_set in SIDEBAR_MARKER_SETS):
            candidates.append(path)
    if not candidates:
        raise RuntimeError("Could not find sidebar bundle; the current Claude version may be unsupported")
    return sorted(candidates)[0]


def patch_sidebar_text(text: str) -> tuple[str, list[str]]:
    missing = [old for old, new in SIDEBAR_REPLACEMENTS.items() if old not in text and new not in text]
    if missing:
        raise RuntimeError("Sidebar bundle does not match expected patterns: " + ", ".join(missing[:3]))
    replaced = []
    for old, new in SIDEBAR_REPLACEMENTS.items():
        if old in text:
            text = text.replace(old, new)
            replaced.append(old)
    return text, replaced


def stage_patch(app_path: Path, output_dir: Path) -> dict:
    ensure_exists(app_path, "App bundle")
    required = [app_path / DESKTOP_EN, app_path / FRONTEND_EN, app_path / STATSIG_EN, app_path / WHITELIST_BUNDLE]
    for path in required:
        ensure_exists(path)
    for resource in RESOURCE_SOURCES.values():
        ensure_exists(resource)

    if output_dir.exists():
        shutil.rmtree(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    copied_resources = []
    for rel_dst, src in RESOURCE_SOURCES.items():
        dst = output_dir / rel_dst
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        copied_resources.append(str(rel_dst))

    whitelist_src = app_path / WHITELIST_BUNDLE
    whitelist_dst = output_dir / WHITELIST_BUNDLE
    whitelist_dst.parent.mkdir(parents=True, exist_ok=True)
    whitelist_text = whitelist_src.read_text(encoding="utf-8")
    whitelist_patched, whitelist_changed = patch_whitelist_text(whitelist_text)
    whitelist_dst.write_text(whitelist_patched, encoding="utf-8")
    recompress_zst(whitelist_dst)

    sidebar_src = find_sidebar_bundle(app_path / ASSETS_DIR)
    sidebar_rel = sidebar_src.relative_to(app_path)
    sidebar_dst = output_dir / sidebar_rel
    sidebar_dst.parent.mkdir(parents=True, exist_ok=True)
    sidebar_text = sidebar_src.read_text(encoding="utf-8")
    patched_sidebar, _ = patch_sidebar_text(sidebar_text)
    sidebar_dst.write_text(patched_sidebar, encoding="utf-8")
    recompress_zst(sidebar_dst)

    return {
        "app_path": str(app_path),
        "output_dir": str(output_dir),
        "copied_resources": copied_resources,
        "whitelist_bundle": str(WHITELIST_BUNDLE),
        "whitelist_changed": whitelist_changed,
        "sidebar_bundle": str(sidebar_rel),
        "recompressed": [
            str((WHITELIST_BUNDLE).with_suffix(".js.zst")),
            str((sidebar_rel).with_suffix(".js.zst")),
        ],
    }


def create_backup(app_path: Path, files: list[Path], backup_root: Path) -> Path:
    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup_dir = backup_root / f"Claude.app-backup-{timestamp}"
    backup_dir.mkdir(parents=True, exist_ok=True)
    for rel in files:
        src = app_path / rel
        dst = backup_dir / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
    manifest = {
        "app_path": str(app_path),
        "created_at": timestamp,
        "files": [str(path) for path in files],
    }
    dump_json(backup_dir / MANIFEST_NAME, manifest)
    return backup_dir


def apply_staged(app_path: Path, staged_dir: Path) -> list[str]:
    copied = []
    for file in staged_dir.rglob("*"):
        if not file.is_file():
            continue
        rel = file.relative_to(staged_dir)
        dst = app_path / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(file, dst)
        copied.append(str(rel))
    return copied


def verify_patch(app_path: Path, staged_summary: dict | None = None) -> dict:
    whitelist_text = (app_path / WHITELIST_BUNDLE).read_text(encoding="utf-8")
    sidebar_bundle = Path(staged_summary["sidebar_bundle"]) if staged_summary else find_sidebar_bundle(app_path / ASSETS_DIR).relative_to(app_path)
    sidebar_text = (app_path / sidebar_bundle).read_text(encoding="utf-8")
    return {
        "app_path": str(app_path),
        "zh_cn_files": {str(rel): (app_path / rel).exists() for rel in RESOURCE_SOURCES},
        "whitelist_has_zh_cn": '"zh-CN"' in whitelist_text,
        "sidebar_bundle": str(sidebar_bundle),
        "sidebar_checks": {new: (new in sidebar_text) for new in SIDEBAR_REPLACEMENTS.values()},
        "compressed_files": {
            str(WHITELIST_BUNDLE.with_suffix(".js.zst")): (app_path / WHITELIST_BUNDLE.with_suffix(".js.zst")).exists(),
            str(sidebar_bundle.with_suffix(".js.zst")): (app_path / sidebar_bundle.with_suffix(".js.zst")).exists(),
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Patch Claude Desktop macOS with zh-CN resources")
    parser.add_argument("--app", type=Path, default=DEFAULT_APP, help="Path to Claude.app")
    parser.add_argument("--staging-dir", type=Path, default=DEFAULT_STAGING_ROOT, help="Directory for staged patched files")
    parser.add_argument("--backup-dir", type=Path, default=DEFAULT_BACKUP_ROOT, help="Root directory for backups")
    parser.add_argument("--dry-run", action="store_true", help="Stage patch files and print summary without modifying the app")
    parser.add_argument("--verify", action="store_true", help="Verify whether the target app appears patched")
    args = parser.parse_args()

    if args.verify:
        print(json.dumps(verify_patch(args.app), ensure_ascii=False, indent=2))
        return 0

    summary = stage_patch(args.app, args.staging_dir)
    if args.dry_run:
        summary["mode"] = "dry-run"
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0

    files_to_backup = [Path(rel) for rel in summary["copied_resources"]]
    files_to_backup += [Path(summary["whitelist_bundle"]), Path(summary["whitelist_bundle"]).with_suffix(".js.zst")]
    sidebar_bundle = Path(summary["sidebar_bundle"])
    files_to_backup += [sidebar_bundle, sidebar_bundle.with_suffix(".js.zst")]
    backup_dir = create_backup(args.app, files_to_backup, args.backup_dir)
    applied_files = apply_staged(args.app, args.staging_dir)
    verify = verify_patch(args.app, summary)
    summary.update({
        "mode": "patched",
        "backup_dir": str(backup_dir),
        "applied_files": applied_files,
        "verification": verify,
        "rollback_command": f'python3 scripts/rollback_claude_mac_zh_cn.py --app "{args.app}" --backup-dir "{backup_dir}"',
    })
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

MANIFEST_NAME = "manifest.json"


def load_manifest(backup_dir: Path) -> dict:
    manifest_path = backup_dir / MANIFEST_NAME
    if not manifest_path.exists():
        raise FileNotFoundError(f"Backup manifest not found: {manifest_path}")
    return json.loads(manifest_path.read_text(encoding="utf-8"))


def restore_files(app_path: Path, backup_dir: Path, files: list[str]) -> list[str]:
    restored = []
    for rel in files:
        src = backup_dir / rel
        if not src.exists():
            raise FileNotFoundError(f"Backup file missing: {src}")
        dst = app_path / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        restored.append(rel)
    return restored


def main() -> int:
    parser = argparse.ArgumentParser(description="Rollback Claude Desktop macOS zh-CN patch from a backup directory")
    parser.add_argument("--app", type=Path, required=True, help="Path to Claude.app")
    parser.add_argument("--backup-dir", type=Path, required=True, help="Specific backup directory containing manifest.json")
    args = parser.parse_args()

    if not args.app.exists():
        raise FileNotFoundError(f"App bundle not found: {args.app}")

    manifest = load_manifest(args.backup_dir)
    restored = restore_files(args.app, args.backup_dir, manifest["files"])
    print(json.dumps({
        "app_path": str(args.app),
        "backup_dir": str(args.backup_dir),
        "restored_files": restored,
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

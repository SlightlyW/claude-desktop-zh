#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESOURCES_DIR = ROOT / "resources"
DEFAULT_APP = Path("/Applications/Claude.app")


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def dump_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def non_english_overrides(mac_en: dict, current_zh: dict) -> dict:
    return {key: zh_value for key, zh_value in current_zh.items() if key in mac_en and zh_value != mac_en[key]}


def build_translation_map(mac_en: dict, windows_zh: dict) -> dict:
    by_english = {}
    for key, english in mac_en.items():
        if key in windows_zh:
            by_english.setdefault(english, windows_zh[key])
    return by_english


def merge(mac_en: dict, windows_zh: dict, current_zh: dict) -> tuple[dict, dict]:
    merged = dict(mac_en)
    by_english = build_translation_map(mac_en, windows_zh)
    direct_hits = 0
    english_reused = 0

    for key in mac_en:
        if key in windows_zh:
            merged[key] = windows_zh[key]
            direct_hits += 1
        else:
            english = mac_en[key]
            if english in by_english:
                merged[key] = by_english[english]
                english_reused += 1

    overrides = non_english_overrides(mac_en, current_zh)
    merged.update(overrides)
    still_english = sum(1 for key, value in merged.items() if value == mac_en[key])
    return merged, {
        "mac_keys": len(mac_en),
        "windows_keys": len(windows_zh),
        "direct_hits": direct_hits,
        "english_reused": english_reused,
        "manual_overrides": len(overrides),
        "translated_total": len(mac_en) - still_english,
        "still_english": still_english,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Build merged zh-CN resource JSON files for Claude Desktop")
    parser.add_argument("--app", type=Path, default=DEFAULT_APP, help="Path to Claude.app used as the macOS source")
    parser.add_argument("--resources-dir", type=Path, default=RESOURCES_DIR, help="Directory holding source and output resource JSON files")
    args = parser.parse_args()

    jobs = [
        {
            "name": "desktop",
            "mac_en": args.app / "Contents/Resources/en-US.json",
            "current_zh": args.app / "Contents/Resources/zh-CN.json",
            "windows_zh": args.resources_dir / "windows_desktop_zh-CN.json",
            "output": args.resources_dir / "merged_desktop_zh-CN.json",
        },
        {
            "name": "frontend",
            "mac_en": args.app / "Contents/Resources/ion-dist/i18n/en-US.json",
            "current_zh": args.app / "Contents/Resources/ion-dist/i18n/zh-CN.json",
            "windows_zh": args.resources_dir / "windows_frontend_zh-CN.json",
            "output": args.resources_dir / "merged_frontend_zh-CN.json",
        },
        {
            "name": "statsig",
            "mac_en": args.app / "Contents/Resources/ion-dist/i18n/statsig/en-US.json",
            "current_zh": args.app / "Contents/Resources/ion-dist/i18n/statsig/zh-CN.json",
            "windows_zh": args.resources_dir / "windows_statsig_zh-CN.json",
            "output": args.resources_dir / "merged_statsig_zh-CN.json",
        },
    ]

    report = {}
    for job in jobs:
        mac_en = load_json(job["mac_en"])
        current_zh = load_json(job["current_zh"])
        windows_zh = load_json(job["windows_zh"])
        merged, stats = merge(mac_en, windows_zh, current_zh)
        dump_json(job["output"], merged)
        report[job["name"]] = stats

    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

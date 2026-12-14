#!/usr/bin/env python3
"""Validate that the Japanese language pack covers the English source pack."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PLACEHOLDER = re.compile(r"\{[A-Za-z_][A-Za-z0-9_]*\}")


def load(name: str) -> dict[str, str]:
    path = ROOT / "i18n" / name
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not all(isinstance(v, str) for v in data.values()):
        raise ValueError(f"{path} must contain a JSON object of string values")
    return data


def main() -> int:
    english = load("en-US.json")
    japanese = load("ja-JP.json")
    source_keys = {key for key in english if not key.startswith("_.")}
    missing = sorted(source_keys - japanese.keys())
    errors: list[str] = []

    if missing:
        errors.append(f"ja-JP is missing {len(missing)} keys: {', '.join(missing[:20])}")

    for key in sorted(source_keys & japanese.keys()):
        source = english[key]
        translated = japanese[key]
        source_placeholders = set(PLACEHOLDER.findall(source))
        translated_placeholders = set(PLACEHOLDER.findall(translated))
        # The sets must be equal: a placeholder missing from Japanese drops a value,
        # and one that exists only in Japanese is shown raw (e.g. "{name} を追加")
        # because the caller never passes it.
        missing_placeholders = sorted(source_placeholders - translated_placeholders)
        extra_placeholders = sorted(translated_placeholders - source_placeholders)
        if missing_placeholders:
            errors.append(f"{key}: placeholder missing in ja-JP: {', '.join(missing_placeholders)}")
        if extra_placeholders:
            errors.append(f"{key}: placeholder only in ja-JP: {', '.join(extra_placeholders)}")
        if source.count(" | ") != translated.count(" | "):
            errors.append(f"{key}: plural-form separators do not match")

    if errors:
        print("Japanese translation validation failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    print(f"Japanese translation is complete: {len(source_keys)} source keys covered.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

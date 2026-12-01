"""Record that the Chinese translation of each given page is up to date with its English source.

Usage: python mark_translated.py docs/sdk/BLE/RT58x_BLE_SDK_User_Guide.md ...   (or --all)
"""
import argparse
import json
from pathlib import Path

from hooks.stale_translation import LOCK, source_hash

DOCS = Path(__file__).parent / "docs"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("pages", nargs="*")
    ap.add_argument("--all", action="store_true", help="every sdk page that has a .zh-TW.md")
    args = ap.parse_args()

    lock = json.loads(LOCK.read_text(encoding="utf-8")) if LOCK.exists() else {}
    if args.all:
        pages = [p.with_name(p.name.replace(".zh-TW.md", ".md")) for p in (DOCS / "sdk").rglob("*.zh-TW.md")]
    else:
        pages = [Path(p).resolve() for p in args.pages]
    for en in pages:
        if not en.exists():
            print(f"skip, no English page: {en}")
            continue
        key = en.resolve().relative_to(DOCS.resolve()).as_posix()
        lock[key] = source_hash(en)
        print(f"marked {key}")
    LOCK.write_text(json.dumps(dict(sorted(lock.items())), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

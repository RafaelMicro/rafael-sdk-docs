"""Warn on a Chinese page when its English source changed after it was translated (see translations.lock.json)."""
import hashlib
import json
from pathlib import Path

LOCK = Path(__file__).resolve().parent.parent / "translations.lock.json"
_lock = None
NOTES = {
    ".zh-TW.md": ('!!! warning "英文原文已更新"\n'
                  "    這份中文翻譯可能已過時，最新內容請切換到 English 版本。\n\n"),
    ".zh-CN.md": ('!!! warning "英文原文已更新"\n'
                  "    这份中文翻译可能已过时，最新内容请切换到 English 版本。\n\n"),
}


def source_hash(path: Path) -> str:
    return hashlib.sha1(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def on_page_markdown(markdown, page, config, files):
    global _lock
    src = page.file.src_uri
    suffix = next((s for s in NOTES if src.endswith(s)), None)
    if not (src.startswith("sdk/") and suffix):
        return markdown
    if _lock is None:
        _lock = json.loads(LOCK.read_text(encoding="utf-8")) if LOCK.exists() else {}
    en = src[: -len(suffix)] + ".md"
    en_path = Path(config["docs_dir"]) / en
    if en_path.exists() and _lock.get(en) != source_hash(en_path):
        return NOTES[suffix] + markdown
    return markdown

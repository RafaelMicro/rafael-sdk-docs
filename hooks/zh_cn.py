"""Generate the Simplified Chinese site from the Traditional Chinese pages: xxx.zh-TW.md -> xxx.zh-CN.md (gitignored)."""
import sys
from pathlib import Path

from mkdocs.plugins import event_priority
from opencc import OpenCC

sys.path.insert(0, str(Path(__file__).parent))
from zh_terms import fix_tw  # noqa: E402

_cc = OpenCC("tw2sp")
# tw2sp picks the wrong mainland term for these
FIXES = {
    "刻录": "烧录",
    "脚位": "引脚",
    "鲍率": "波特率",
    "时脉": "时钟",
    "凭证": "证书",
    "逾时": "超时",
    "封包": "数据包",
    "回呼": "回调",
    "建置": "构建",
    "品质": "质量",
    "命令提示字符": "命令提示符",
    "扩充": "扩展",
}


def to_cn(text: str) -> str:
    text = _cc.convert(text)
    for wrong, right in FIXES.items():
        text = text.replace(wrong, right)
    return text


def _write_pages(docs: Path) -> None:
    wanted = set()
    for tw in docs.rglob("*.zh-TW.md"):
        cn = tw.with_name(tw.name[: -len(".zh-TW.md")] + ".zh-CN.md")
        wanted.add(cn)
        text = to_cn(fix_tw(tw.read_text(encoding="utf-8")))
        if not cn.exists() or cn.read_text(encoding="utf-8") != text:
            cn.write_text(text, encoding="utf-8", newline="")
    for cn in docs.rglob("*.zh-CN.md"):
        if cn not in wanted:
            cn.unlink()


def _fill_language(config) -> None:
    langs = {lang.locale: lang for lang in config.plugins["i18n"].config.languages}
    tw, cn = langs["zh-TW"], langs["zh-CN"]
    if cn.nav_translations is None and tw.nav_translations:
        cn.nav_translations = {k: to_cn(v) for k, v in tw.nav_translations.items()}
    if cn.site_description is None and tw.site_description:
        cn.site_description = to_cn(tw.site_description)


@event_priority(50)
def on_config(config):
    _write_pages(Path(config["docs_dir"]))
    _fill_language(config)
    return config

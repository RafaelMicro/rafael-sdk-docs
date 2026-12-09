"""Keep zh-TW terminology consistent: fix_tw() maps variant terms to the house term in prose (code spans untouched)."""
import re

# Order matters: longer phrases first. None = leave as is (protects the phrase from the shorter rules below).
TERMS = [
    ("命令提示字元", None),
    ("傳輸通道", None),
    ("原廠重設（factory reset）", "factory reset"),
    ("指令集", "command set"),
    ("命令集", "command set"),
    ("子命令", "subcommand"),
    ("命令列", "command line"),
    ("重置向量", "reset vector"),
    ("指令", "command"),
    ("命令", "command"),
    ("重設", "reset"),
    ("重置", "reset"),
    ("擴充套件", "extension"),
    ("擴充功能", "extension"),
    ("頻道", "channel"),
    ("通道", "channel"),
    ("安全開機模式", "Secure Boot"),
    ("磁區", "sector"),
    ("偵錯", "除錯"),
    ("空中更新", "無線更新"),
    ("評估板", "開發板"),
]

_MAP = dict(TERMS)
_RULE = re.compile(
    r"(?ms)(?P<code>^(?P<fence>```|~~~).*?^(?P=fence)[^\n]*$|`[^`\n]*`)|"
    + "|".join(re.escape(w) for w, _ in TERMS)
)
_CJK = re.compile("[㐀-鿿]")
_WORD = re.compile("[A-Za-z0-9]")
# table cell, heading or list item start, optionally inside **bold**
_BLOCK_START = re.compile(r"(\|\s*|^#+\s+(\d+(\.\d+)*\s+)?|^\s*[-*]\s+|^\s*\d+\.\s+)(\*\*)?$")
_LINE_START = re.compile(r"^(\*\*)?$")


def _sub(m: re.Match) -> str:
    if m.group("code"):
        return m.group()
    s, i, j = m.string, m.start(), m.end()
    new = _MAP[m.group()]
    if new is None or _CJK.match(new):
        return new or m.group()
    line_start = s.rfind("\n", 0, i) + 1
    prefix = s[line_start:i]
    para_start = line_start == 0 or s[max(0, line_start - 4) : line_start].replace("\r", "").endswith("\n\n")
    if _BLOCK_START.search(prefix) or (para_start and _LINE_START.match(prefix)):
        new = new[0].upper() + new[1:]
    before, after = s[i - 1 : i] if i else "", s[j : j + 1]
    if before and (_CJK.match(before) or _WORD.match(before)):
        new = " " + new
    if after and (_CJK.match(after) or _WORD.match(after)):
        new = new + " "
    return new


def fix_tw(text: str) -> str:
    return _RULE.sub(_sub, text)


def on_page_markdown(markdown, page, config, files):
    if page.file.src_uri.endswith(".zh-TW.md"):
        return fix_tw(markdown)
    return markdown

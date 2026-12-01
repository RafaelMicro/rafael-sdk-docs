"""Show the SDK release (from .sdk-version, written by the sync workflow) in the header and on pages using {{ sdk_version }}."""
import re
from pathlib import Path

VERSION_FILE = Path(__file__).resolve().parent.parent / ".sdk-version"
TOPIC = re.compile(r'(<div class="md-header__topic">\s*<span class="md-ellipsis">\s*)(.*?)(\s*</span>)', re.S)


def _version() -> str:
    return VERSION_FILE.read_text(encoding="utf-8").strip() if VERSION_FILE.exists() else ""


def on_page_markdown(markdown, page, config, files):
    return markdown.replace("{{ sdk_version }}", _version() or "latest")


def on_post_page(output, page, config):
    ver = _version()
    if not ver:
        return output
    badge = f'<span class="sdk-version" title="Rafael IoT SDK {ver}">{ver}</span>'
    return TOPIC.sub(lambda m: m.group(1) + m.group(2) + badge + m.group(3), output, count=1)

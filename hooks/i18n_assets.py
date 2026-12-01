"""Point relative <img src> on translated pages at the default-language copy, which is the only one built."""
import posixpath
import re
from pathlib import Path

LANG = "zh-TW/"
IMG = re.compile(r'(<img\b[^>]*?\bsrc=")([^"]+)(")')


def on_post_page(output, page, config):
    if not page.url.startswith(LANG):
        return output
    here = posixpath.dirname(page.url)
    docs = Path(config["docs_dir"])

    def fix(m):
        src = m.group(2)
        if re.match(r"^([a-z]+:|/|#)", src):
            return m.group(0)
        target = posixpath.normpath(posixpath.join(here, src))
        if not target.startswith(LANG):
            return m.group(0)
        en = target[len(LANG):]
        if not (docs / en).is_file():
            return m.group(0)
        return m.group(1) + posixpath.relpath(en, here) + m.group(3)

    return IMG.sub(fix, output)

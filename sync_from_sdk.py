"""Copy customer-facing docs from an SDK checkout into docs/sdk/ and point source-code links at GitHub."""
import argparse
import posixpath
import re
import shutil
from pathlib import Path, PurePosixPath

EXCLUDE_DIRS = {"SDK_Reference_Guide", "internal", "SDK_Release", "MP", ".git"}
EXCLUDE_FILES = {
    "SDK_Development/SDK_Coding_Rule.md",
    "peripheral/RT584_peripheral_coverage_matrix.md",
    "QA/QA_SDK_Test_From_v2.2.0.xlsx",
}
REPO_ROOT_DIRS = {"components", "examples", "tools", "config", "cmake", "toolchain", "docs"}
LINK_RE = re.compile(r"(\]\()([^)\s]+)(\))")


def to_repo_path(md_rel: PurePosixPath, target: str) -> str | None:
    """Return the repo path a link points to when it leaves docs/, else None."""
    if re.match(r"^[a-z]+:|^#|^/", target):
        return None
    path, _, frag = target.partition("#")
    parts = []
    for p in (PurePosixPath("docs") / md_rel.parent / path).parts:
        if p == "..":
            if parts:
                parts.pop()
        elif p != ".":
            parts.append(p)
    resolved = PurePosixPath(*parts)
    first = PurePosixPath(path).parts[0] if path else ""
    if first in REPO_ROOT_DIRS:
        resolved = PurePosixPath(path)
    elif resolved.parts[:1] == ("docs",):
        return None
    return resolved.as_posix() + (f"#{frag}" if frag else "")


def rewrite_links(text: str, md_rel: PurePosixPath, base_url: str) -> str:
    def sub(m: re.Match) -> str:
        if m.group(2).startswith("/docs/"):
            rel = posixpath.relpath(m.group(2)[len("/docs/"):], md_rel.parent.as_posix() or ".")
            return f"{m.group(1)}{rel}{m.group(3)}"
        repo_path = to_repo_path(md_rel, m.group(2))
        return m.group(0) if repo_path is None else f"{m.group(1)}{base_url}/{repo_path}{m.group(3)}"
    return LINK_RE.sub(sub, text)


def out_name(rel: Path) -> Path:
    """foo_zh-TW.md becomes foo.zh-TW.md so the i18n plugin treats it as the Chinese version of foo.md."""
    if rel.name.endswith("_zh-TW.md"):
        return rel.with_name(rel.name[: -len("_zh-TW.md")] + ".zh-TW.md")
    return rel


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sdk", default=r"D:\workdir\Rafael-IoT-SDK")
    ap.add_argument("--repo-url", default="https://github.com/RafaelMicro/Rafael-IoT-SDK/blob/main")
    args = ap.parse_args()

    src = Path(args.sdk) / "docs"
    dst = Path(__file__).parent / "docs" / "sdk"
    from_sdk = {out_name(f.relative_to(src)).as_posix() for f in src.rglob("*") if f.is_file()}
    if dst.exists():
        for f in dst.rglob("*"):
            rel = f.relative_to(dst).as_posix()
            # translations kept here are ours unless the SDK itself ships that file
            if f.is_file() and not (f.name.endswith(".zh-TW.md") and rel not in from_sdk):
                f.unlink()

    copied = 0
    for f in src.rglob("*"):
        rel = f.relative_to(src)
        if not f.is_file() or rel.parts[0] in EXCLUDE_DIRS or rel.as_posix() in EXCLUDE_FILES:
            continue
        out = dst / out_name(rel)
        out.parent.mkdir(parents=True, exist_ok=True)
        if f.suffix == ".md":
            text = f.read_text(encoding="utf-8")
            out.write_text(rewrite_links(text, PurePosixPath(rel.as_posix()), args.repo_url), encoding="utf-8")
        else:
            shutil.copy2(f, out)
        copied += 1
    print(f"copied {copied} files from {src} to {dst}")


if __name__ == "__main__":
    main()

# Rafael IoT SDK documentation site

Customer-facing docs site built with MkDocs Material, in English (`/`), Traditional Chinese (`/zh-TW/`) and Simplified Chinese (`/zh-CN/`).

## How it updates

`.github/workflows/sync-docs.yml` runs every day at 00:00 (Taiwan):

1. Reads the hash of the SDK's `docs/` folder.
2. Same as `.sdk-docs-sha` → stops, nothing published.
3. Different → runs `sync_from_sdk.py`, commits `docs/sdk/`, rebuilds and publishes to GitHub Pages.

A push to `main` (for example a new translation) always rebuilds. Use **Actions → Run workflow** to force a run.

Settings (repo **Settings → Secrets and variables → Actions**):

| Name | Kind | Default | Use |
|---|---|---|---|
| `SDK_REPO` | variable | `RafaelMicro/Rafael-IoT-SDK` | SDK repo to read docs from |
| `SDK_BRANCH` | variable | `main` | branch |
| `SDK_TOKEN` | secret | — | needed only when `SDK_REPO` is private |

Enable Pages once: **Settings → Pages → Deploy from branch → `gh-pages` / root**.

## Layout

| Path | Owner | Notes |
|---|---|---|
| `docs/sdk/` | bot | copied from the SDK, do not edit here — edit in the SDK repo |
| `docs/index.md`, `docs/hardware/` | this repo | site-only pages |
| `*.zh-TW.md` | this repo | Chinese version of the page with the same name |
| `mkdocs.yml` | this repo | nav, nav Chinese titles (`nav_translations`) |

- A page with no `.zh-TW.md` shows the English text on the Chinese site.
- Simplified Chinese is generated at build time from the `.zh-TW.md` pages with OpenCC (`hooks/zh_cn.py`, Taiwan → mainland terms); the `.zh-CN.md` files are gitignored, never edit them. Wrong terms go in `FIXES` there.
- Chinese translations of SDK pages live next to them in `docs/sdk/` as `xxx.zh-TW.md`. The bot keeps them when it re-syncs.
- When the English page changes after translation, the Chinese page shows a "英文原文已更新" warning. After updating the translation, run `python mark_translated.py docs/sdk/<path>.md` and commit `translations.lock.json`.
- SDK files named `xxx_zh-TW.md` become the Chinese version of `xxx.md` automatically.
- A nav entry whose file is missing is hidden (`hooks/drop_missing_nav.py`).
- Links to source code outside `docs/` are rewritten to GitHub URLs.

## Local preview

```
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python sync_from_sdk.py --sdk D:\workdir\Rafael-IoT-SDK
.venv\Scripts\python -m mkdocs serve
```

Open http://127.0.0.1:8000 (Chinese: http://127.0.0.1:8000/zh-TW/, http://127.0.0.1:8000/zh-CN/).

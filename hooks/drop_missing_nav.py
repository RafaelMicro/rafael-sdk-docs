"""Drop nav entries whose page is not in docs/, so a page missing from the synced SDK does not break the site."""
import logging
from pathlib import Path

log = logging.getLogger("mkdocs.hooks.drop_missing_nav")


def _filter(items, docs_dir: Path):
    kept = []
    for item in items:
        if isinstance(item, dict):
            (title, value), = item.items()
            if isinstance(value, list):
                sub = _filter(value, docs_dir)
                if sub:
                    kept.append({title: sub})
            elif value.startswith("http") or (docs_dir / value).exists():
                kept.append(item)
            else:
                log.info("nav: %s not found, hidden", value)
        elif isinstance(item, str) and (item.startswith("http") or (docs_dir / item).exists()):
            kept.append(item)
    return kept


def on_config(config):
    if config.get("nav"):
        config["nav"] = _filter(config["nav"], Path(config["docs_dir"]))
    return config

"""Paths and settings shared by every step."""
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]
RAW, INTERIM, PROCESSED = (ROOT / "data" / d for d in ("raw", "interim", "processed"))
SITE = ROOT / "site"
CFG = yaml.safe_load((ROOT / "config.yaml").read_text(encoding="utf8"))
GPKG = PROCESSED / "layers.gpkg"
for folder in (INTERIM, PROCESSED, SITE / "data"):
    folder.mkdir(parents=True, exist_ok=True)

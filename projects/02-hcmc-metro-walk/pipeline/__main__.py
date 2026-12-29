"""python -m pipeline               rebuild from data/raw (offline)
python -m pipeline collect       download fresh OpenStreetMap data into data/raw, needs internet
python -m pipeline process web   run only the named steps"""
import importlib
import sys
from . import export_web, ingest, poster, process

STEPS = {"ingest": ingest, "process": process, "web": export_web, "poster": poster}

if __name__ == "__main__":
    wanted = sys.argv[1:] or list(STEPS)
    unknown = set(wanted) - set(STEPS) - {"collect"}
    if unknown:
        sys.exit(f"Unknown step: {', '.join(unknown)}. Choose from collect, {', '.join(STEPS)}.")
    for name in wanted:
        step = STEPS.get(name) or importlib.import_module(".collect", __package__)
        print(f"{name:<8} {step.run()}", flush=True)

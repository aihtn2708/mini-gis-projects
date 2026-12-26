"""python -m pipeline               run every step
python -m pipeline process web   run only the named steps"""
import sys
from . import export_web, ingest, process

STEPS = {"ingest": ingest, "process": process, "web": export_web}

if __name__ == "__main__":
    wanted = sys.argv[1:] or list(STEPS)
    unknown = set(wanted) - set(STEPS)
    if unknown:
        sys.exit(f"Unknown step: {', '.join(unknown)}. Choose from {', '.join(STEPS)}.")
    for name in wanted:
        print(f"{name:<8} {STEPS[name].run()}", flush=True)

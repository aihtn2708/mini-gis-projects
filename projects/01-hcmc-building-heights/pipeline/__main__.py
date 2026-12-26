"""python -m pipeline            run every step
python -m pipeline analyze web   run only the named steps"""
import sys
from time import perf_counter
from . import analyze, export_web, ingest, poster, process, validate

STEPS = {"ingest": ingest, "process": process, "analyze": analyze, "validate": validate, "web": export_web,
         "poster": poster}

if __name__ == "__main__":
    wanted = sys.argv[1:] or list(STEPS)
    unknown = set(wanted) - set(STEPS)
    if unknown:
        sys.exit(f"Unknown step: {', '.join(unknown)}. Choose from {', '.join(STEPS)}.")
    for name in wanted:
        t = perf_counter()
        print(f"{name:<9} {STEPS[name].run()}  [{perf_counter() - t:.1f}s]", flush=True)

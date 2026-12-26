# __TITLE__

**Answer:** write the finding in one or two sentences.

This folder is a working example with three made-up points. Replace the data and the steps with your own.

## Run it

```bash
pip install -r requirements.txt
python -m pipeline
python -m pytest
```

To see the web map, run `python scripts/build_site.py --serve` from the repo root.

## Method

1. `ingest`: where the data comes from and how it is read.
2. `process`: cleaning and calculations.
3. `web`: what is exported to the map.

Diagram and details: [docs/pipeline.md](docs/pipeline.md).

## Limits

What the data can't tell you.

## Credits

Dataset name, licence, link.

# Thenkoodu Kaapi – Data Visualization Developer Assessment

**GitHub Pages (publish after pushing):** https://leoo8580.github.io/jrba-dataviz-URK23CS1304/

A Python portfolio project using the official 2025 assessment data. It builds five business charts, redesigns three misleading agency charts, creates a static Plotly dashboard for GitHub Pages, tells a monthly category-mix story, and tests six fixes in `viz_utils.py`.

## Setup

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Run every command from the repository root:

| Command | Output |
|---|---|
| `python charts.py` | `out/q1.png` … `out/q5.png` |
| `python bad_charts.py` | `out/bad1.png` … `out/bad3.png` (starter file; do not edit) |
| `python redesign.py` | `out/fixed1.png` … `out/fixed3.png` |
| `python dashboard.py` | `docs/index.html` – interactive, serverless Plotly dashboard |
| `python story.py` | `out/story.png` |
| `python -m pytest -v` | Automated test suite |

## Publish with GitHub Pages

Push the repository to GitHub, then choose **Settings → Pages → Deploy from a branch → main → /docs**. The dashboard link above becomes live after GitHub Pages deploys. Check the public repository, latest green Actions run and dashboard in a private browser window.

## Data

The three official CSVs are stored unchanged in `data/`: `daily_sales.csv`, `bills.csv`, and `weather.csv`.

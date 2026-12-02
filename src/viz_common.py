"""
Shared, package-agnostic helpers used by every round (excluded from per-round
line/character counts). Keeps the data, genre order and Viridis colours identical
across all 10 visualisations.
"""

from pathlib import Path

import logging

import matplotlib as mpl
import pandas as pd

logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)  # silence font fallback noise
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

# Genre order is fixed for the whole competition: ranked by median theatrical ROI
# (best -> worst). Colour follows the genre, never its rank in a given chart.
GENRE_ORDER = ["Horror", "Adventure", "Romantic Comedy", "Action",
               "Comedy", "Thriller/Suspense", "Drama"]
_cmap = mpl.colormaps["viridis"]
# Stop at 0.90 so the lightest swatch keeps enough contrast on a white page.
GENRE_COLORS = {g: mpl.colors.to_hex(_cmap(i / (len(GENRE_ORDER) - 1) * 0.90))
                for i, g in enumerate(GENRE_ORDER)}

INK = "#1f1f24"        # primary text
MUTED = "#6b6b76"      # secondary text, axis labels
GRID = "#e4e4ea"       # recessive grid
PAPER = "#ffffff"
FONT = "Segoe UI, Arial, DejaVu Sans, sans-serif"
FONT_LIST = [f.strip() for f in FONT.split(",")]

SOURCE_NOTE = ("Source: Vega movies dataset (n=1,968 films, 1995-2009, budget >= $1M). "
               "Theatrical profit = 50% US + 40% intl. gross - 1.5x budget (incl. marketing).")


def load_movies() -> pd.DataFrame:
    df = pd.read_csv(DATA / "movies_clean.csv", parse_dates=["release_date"])
    df["genre"] = pd.Categorical(df["genre"], GENRE_ORDER, ordered=True)
    return df


def load_summary() -> pd.DataFrame:
    s = pd.read_csv(DATA / "genre_summary.csv", index_col="genre")
    return s.loc[GENRE_ORDER]


def out_path(script_file: str, ext: str = "png") -> Path:
    """Image lives next to the script with the same stem."""
    p = Path(script_file).resolve()
    return p.with_suffix(f".{ext}")

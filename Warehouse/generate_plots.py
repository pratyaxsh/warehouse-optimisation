"""Plot the lowest cost found for each value of one layout parameter.

Reads cost_data.csv (made by main.py) and saves PNGs to Warehouse/plots/.
Use --show to also open the plots in a window.
"""
import argparse
from pathlib import Path

import matplotlib
import pandas as pd

HERE = Path(__file__).resolve().parent


def generate_plot(df, col, color, title, out_dir, show):
    curr = df.groupby(by=col)["cost"].min()
    fig = plt.figure(figsize=(12, 9))
    plt.plot(curr.index.values, curr.values, color=color, marker='x')
    plt.title(title)
    plt.xlabel(col)
    plt.ylabel("lowest cost")
    fig.savefig(out_dir / f"cost_vs_{col}.png", dpi=100, bbox_inches="tight")
    if show:
        plt.show()
    plt.close(fig)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--csv", default=HERE / "cost_data.csv", type=Path)
    ap.add_argument("--out-dir", default=HERE / "plots", type=Path)
    ap.add_argument("--show", action="store_true")
    args = ap.parse_args()
    if not args.show:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    args.out_dir.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(args.csv)
    generate_plot(df, "lane_depth", 'r', "Lowest cost for each lane depth", args.out_dir, args.show)
    generate_plot(df, "rack_level", 'g', "Lowest cost for each number of rack levels", args.out_dir, args.show)
    generate_plot(df, "aspect_ratio", 'b', "Lowest cost for each aspect ratio", args.out_dir, args.show)
    print(f"Saved plots to {args.out_dir}")

"""Find the cheapest warehouse layout by grid search.

Run from any folder:
    python Warehouse/main.py
    python Warehouse/main.py --js-out path/to/input.js   # also write the front-end file
"""
import argparse
from pathlib import Path

from src.inventory import Inventory
from src.warehouse import Warehouse
from src.warehouse_optimizer import Optimizer

HERE = Path(__file__).resolve().parent


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--product-config", default=HERE / "configs" / "product_config.yaml", type=Path)
    p.add_argument("--warehouse-config", default=HERE / "configs" / "warehouse_config.yaml", type=Path)
    p.add_argument("--orders", default=400, type=int, help="number of orders in the period (default 400)")
    p.add_argument("--max-lane-depth", default=5, type=int)
    p.add_argument("--max-rack-level", default=20, type=int)
    p.add_argument("--min-aspect-ratio", default=0.1, type=float)
    p.add_argument("--max-aspect-ratio", default=2.0, type=float)
    p.add_argument("--out", default=HERE / "cost_data.csv", type=Path, help="CSV with the cost of every layout tried")
    p.add_argument("--js-out", default=None, type=Path,
                   help="optional: write the best layout as JS constants for a front-end viewer")
    return p.parse_args()


def main() -> None:
    args = parse_args()
    inventory = Inventory(config_file_path=args.product_config, number_of_order=args.orders)
    warehouse = Warehouse(config_file_path=args.warehouse_config, inventory=inventory)
    optimizer = Optimizer(
        warehouse=warehouse,
        max_lane_depth=args.max_lane_depth,
        max_rack_level=args.max_rack_level,
        min_aspect_ratio=args.min_aspect_ratio,
        max_aspect_ratio=args.max_aspect_ratio,
        out_csv=args.out,
        js_out=args.js_out,
    )
    optimizer.optimize()


if __name__ == "__main__":
    main()

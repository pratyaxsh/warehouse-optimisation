from .warehouse import Warehouse
from pathlib import Path
from typing import Optional
from tqdm import tqdm
import numpy as np
import pandas as pd
import itertools


class Optimizer:
    """Optimizer to get the optimum values for the given warehouse.

    It is an exhaustive grid search: it tries every
    (lane depth, rack level, aspect ratio) combination and keeps the cheapest.
    """

    def __init__(
        self,
        warehouse: Warehouse,
        max_lane_depth: int = 5,
        max_rack_level: int = 20,
        min_aspect_ratio: float = 0.1,
        max_aspect_ratio: float = 2.0,
        out_csv: Optional[Path] = None,
        js_out: Optional[Path] = None,
        ) -> None:
        """Constructor for optimizing the warehouse

        Args:
            warehouse (Warehouse): The warehouse to perform optimisation on
            max_lane_depth (int, optional): max number of pallets in one lane. Defaults to 5.
            max_rack_level (int, optional): max number of levels in a rack. Defaults to 20.
            min_aspect_ratio (float, optional): minimum aspect ratio. Defaults to 0.1.
            max_aspect_ratio (float, optional): maximum aspect ratio (not included). Defaults to 2.0.
            out_csv (Path, optional): where to save the cost of every layout. None = do not save.
            js_out (Path, optional): where to write JS constants for a front-end viewer. None = do not write.
        """
        self.warehouse: Warehouse = warehouse
        self.max_lane_depth: int = max_lane_depth
        self.max_rack_level: int = max_rack_level
        self.min_aspect_ratio: float = min_aspect_ratio
        self.max_aspect_ratio: float = max_aspect_ratio
        self.out_csv = out_csv
        self.js_out = js_out

        self.min_cost = 1e18
        self.lane_depth = -1
        self.rack_level = -1
        self.aspect_ratio = -1

    def optimize(self) -> pd.DataFrame:
        """Function to optimize the warehouse layout. Returns the cost of every layout tried."""
        possible_lane_depth = list(range(1, self.max_lane_depth + 1))
        possible_rack_level = list(range(1, self.max_rack_level + 1))
        possible_aspect_ratio = [round(a, 2) for a in np.arange(self.min_aspect_ratio, self.max_aspect_ratio, 0.1)]
        grid = list(itertools.product(possible_lane_depth, possible_rack_level, possible_aspect_ratio))
        data = []

        for lane_depth, rack_level, aspect_ratio in tqdm(grid):
            self.warehouse.initialise_hyperparameter(lane_depth, rack_level, aspect_ratio)
            curr_cost = self.warehouse.compute_total_cost()
            if curr_cost < self.min_cost:
                self.min_cost = curr_cost
                self.lane_depth = lane_depth
                self.rack_level = rack_level
                self.aspect_ratio = aspect_ratio
            data.append([lane_depth, rack_level, aspect_ratio, curr_cost])
        df = pd.DataFrame(data, columns=['lane_depth', 'rack_level', 'aspect_ratio', 'cost'])
        print(f"Minimum cost {self.min_cost:.2f} | Parameters :- lane depth : {self.lane_depth} "
              f"rack level : {self.rack_level} aspect ratio : {round(self.aspect_ratio, 2)}")
        if self.out_csv is not None:
            df.to_csv(self.out_csv, index=False)

        # get the most optimal warehouse
        self.warehouse.initialise_hyperparameter(self.lane_depth, self.rack_level, self.aspect_ratio)
        if self.js_out is not None:
            parameters = self.warehouse.get_warehouse_params()
            parameters["export const COST = "] = self.min_cost
            self.change_js_file(parameters)
        self.warehouse.print_all_params()
        return df

    def change_js_file(self, data: dict) -> None:
        """Write the layout as JS constants, for the separate front-end viewer."""
        string_data = "\n".join([f"{k}{v}" for k, v in data.items()])
        with open(self.js_out, "w") as f:
            f.write(string_data)

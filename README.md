# Warehouse layout optimisation

A small cost model for a pallet warehouse, plus a search for the cheapest layout.

You give it:
- an **order book** (which products are ordered, how many, as cases or units, and their volume), and
- **warehouse constants** (pallet depth, aisle width, picker speed, labour cost, rent).

It returns the layout with the lowest total cost:
- **lane depth** – how many pallets deep each rack is,
- **rack levels** – how many levels high each rack is,
- **aspect ratio** – the shape of the building (depth ÷ length).

> TODO (author): one line of context – course / team / year, and a link to the
> separate front-end viewer (`warehouse-layout`) if it is public.

## How it works

```
data/order_book.csv
        │  generate_product_config_from_data.py   (group by product and CASE/UNIT)
        ▼
configs/product_config.yaml ──► Inventory ──┐
configs/warehouse_config.yaml ─────────────►│ Warehouse  (cost model, 4 cost terms)
                                            ▼
                                  Optimizer  (grid search over 1,900 layouts)
                                            │
                    ┌───────────────────────┼─────────────────────────┐
                    ▼                       ▼                         ▼
             cost_data.csv         best layout (printed)     optional input.js
                    │                                         (for a front-end viewer)
                    ▼
        generate_plots.py  →  plots/*.png
```

| File | What it does |
|---|---|
| `Warehouse/src/product.py` | One product: order lines, quantity per line and volume, for cases and for units. |
| `Warehouse/src/inventory.py` | All products. Total volume, total order lines, total items, picks per order. |
| `Warehouse/src/warehouse.py` | The cost model (below). |
| `Warehouse/src/warehouse_optimizer.py` | Tries every layout on the grid, keeps the cheapest, saves all costs. |
| `Warehouse/main.py` | Command-line entry point. |

### The cost model

For one layout (lane depth `L`, rack levels `N`, aspect ratio `a`):

1. **Rack length needed.** Each rack row is two lanes wide (`2·L·d`, `d` = pallet depth).
   The total rack length `R` must hold the whole inventory volume `V`:
   `R = ceil( V / (2·L·d · N · (1 − clearance)) )`
2. **Floor area.** Each rack row also needs one aisle of width `w`:
   `A = (2·L·d + w) · R`
3. **Building shape.** `x = sqrt(A / a)` (length), `y = sqrt(A · a)` (depth),
   number of racks `n = floor(R / y)`.

Then four costs are added:

| Cost | Formula in the code | Grows when… |
|---|---|---|
| Area | `rent · A` | racks are short and shallow |
| Horizontal travel | `(2x·(k−1)/(k+1) + y·n·(1 − ((n−1)/n)^k) + y/2) / v_h · orders · labour` – a travel-distance estimate from Hall (1993); `k` = picks per order | the building is big or badly shaped |
| Vertical travel | `N · level_height / v_v · labour · order_lines` | racks are tall |
| Extraction | `L · d · extraction_const · labour · items` | lanes are deep |

The trade-off: taller and deeper racks need less floor (cheaper rent and shorter walks),
but every pick then takes longer to climb and to reach into the lane.

### The search

A plain grid search (brute force):
lane depth 1–5 × rack levels 1–20 × aspect ratio 0.1–1.9 (step 0.1) = **1,900 layouts**.
The cost is a closed-form formula, so the whole search takes well under a second.

## How to run

```bash
pip install -r requirements.txt

# (optional) rebuild the product config from the order book
python Warehouse/generate_product_config_from_data.py

# search all layouts; prints the best one and writes Warehouse/cost_data.csv
python Warehouse/main.py

# plots of the lowest cost per parameter, saved to Warehouse/plots/
python Warehouse/generate_plots.py

# other options: number of orders, grid limits, front-end output
python Warehouse/main.py --help
python Warehouse/main.py --orders 400 --max-rack-level 30 --js-out ../warehouse-layout/public/input.js
```

## Results on the included data

How these numbers were made: `python Warehouse/main.py` with the configs in this repo
(400 orders, 1,600 order lines, 9,800 items, 3 products). The model has no units for money,
so costs are in the same unit as `rent_per_unit_area` and `cost_of_labor_per_hr`.
The order book looks synthetic (my reading – each average is an exact whole number).

Best layout found:

| Parameter | Value |
|---|---|
| Lane depth | 2 pallets |
| Rack levels | 14 |
| Aspect ratio | 0.3 |
| Building | 314.6 × 94.4 (length × depth), 20 racks |
| **Total cost** | **1,276,701** |

Cost breakdown of the best layout:

| Area | Horizontal travel | Vertical travel | Extraction |
|---|---|---|---|
| 89,055 | 619,806 | 403,200 | 164,640 |

Over the 1,900 layouts the cost goes from 1,276,701 (best) to 6,256,067 (worst);
the median is 1,484,574. So the best layout is about 14% cheaper than the median layout.

![lowest cost for each number of rack levels](docs/cost_vs_rack_level.png)

Cost falls fast up to about 10 levels and then flattens; the lowest point is at 14 levels.

![lowest cost for each aspect ratio](docs/cost_vs_aspect_ratio.png)

> TODO (author): if this was compared with a real warehouse or a baseline layout, add that number here.

## Limitations

These are honest notes from reading the code. They are not fixed, because fixing them changes the results.

- **Brute force only.** Fine for 3 parameters and 1,900 points. It would not scale to slotting
  (which product goes where) or to many more parameters.
- **Rack-level height is not used in the capacity formula** (step 1). Capacity grows with the
  number of levels, but not with how tall a level is. My reading: product volumes are treated
  as if one level is one unit high.
- **Vertical travel uses the full rack height for every order line** (worst case, one way),
  not the average height.
- **`n = floor(R / y)`** can give slightly less rack length than needed.
- No cross aisles, no ABC slotting (fast movers near the door), no picker capacity or batching,
  no build cost for racks.
- No tests.

## Reference

R. W. Hall (1993), "Distance approximations for routing manual pickers in a warehouse",
*IIE Transactions* 25(4).

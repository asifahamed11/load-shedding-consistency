# Monthly and seasonal load shedding checks

Given incomplete monthly records, an evening count and an overnight count can each have several possible values. This example asks whether the same monthly counts can support both a proposed number of reversals and a proposed seasonal difference.

It accompanies a study of load shedding reporting in Bangladesh. The example uses a small artificial calendar so the calculation can be checked by hand.

## Run the example

Use Python 3.10 or later. No additional packages are needed.

```sh
python consistency.py examples/synthetic_bounds.csv
```

The output lists the attainable pairs.

```csv
F,G
0,1
1,2
```

The individual ranges allow four combinations. Only the two shown above can be obtained from one calendar. Run the checks with `python -m unittest discover -s tests -v`.

## How the calculation works

For a given month, a **reversal** occurs between two years when the evening count moves in one direction and the overnight count moves in the opposite direction. A tie in either count contributes zero. **F** counts these reversals across months and year pairs.

**G** measures the difference between two changes over the selected season. It subtracts the change in the total overnight count from the change in the total evening count, using the first and last supplied years. Its unit is days.

The script chooses one pair of counts per year and month, calculates that month's contributions, then combines the attainable results across months. With `--successive`, F includes only successive supplied years. G still uses the two endpoints.

[Prepare your own input table](docs/input-format.md) · [Data availability and scope](docs/data-availability.md)

## Scope

The calculation treats each evening and overnight count within its supplied bounds as admissible. It is designed for separate indicators and small sets of monthly bounds. Cases that share an underlying hourly observation can require additional logical restrictions.

Reuse terms for the repository code are pending. Code and documentation were prepared with AI assistance.

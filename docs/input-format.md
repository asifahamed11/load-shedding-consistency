# Input format

Supply one row for each year and month, with the same months in all years. Use integer counts of qualifying days or nights for one fixed threshold.

| Column | Meaning |
|---|---|
| `year` | Operating year, or an ordered year identifier for an artificial example |
| `month` | Calendar month from 1 to 12 |
| `days` | Number of eligible calendar dates, from 1 to 31 |
| `evening_min`, `evening_max` | Inclusive lower and upper counts for the evening indicator |
| `overnight_min`, `overnight_max` | Inclusive lower and upper counts for the overnight indicator |

To form a bound, count dates known to qualify for the lower end. Add dates still unresolved for the upper end. Establish date assignment and any exclusions before forming the bounds. Each interval must satisfy `0 ≤ lower ≤ upper ≤ days`. A fully known count has the same value at both ends.

The example includes one uncertain evening count in month 1 of year 3. Taking its lower or upper value gives the two joint outcomes in the README. Month 2 contributes zero in both cases. With `--successive`, only adjacent comparisons among the supplied years are counted. If some calendar years are absent, the option still compares successive entries in the supplied year list.

The CLI prints CSV to standard output and a count summary to standard error. To save the pairs, run:

```sh
python consistency.py examples/synthetic_bounds.csv > feasible_pairs.csv
```

The enumeration cost grows with the number of years and the width of the bounds. Narrow bounds and a few years work well for a hand-checkable example.

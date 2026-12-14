# viz_utils.py – six verified defects

| # | Function | What goes wrong | Cause in the code | Fix | How I found it |
|---|---|---|---|---|---|
| 1 | `hex_to_rgb` | `#E69F00` fails to parse | The leading `#` was treated as a hexadecimal digit | Strip an optional `#` before expanding/parsing | Added tests for both `#E69F00` and `#fff` |
| 2 | `format_inr` | Uses international groups (1,234,567) | Python's comma format groups every three digits | Group the final three digits, then preceding pairs | Compared output with ₹12,34,567 and ₹12,45,82,860 |
| 3 | `nice_ceiling` | Exact nice values such as 250 jump to 500 | The comparison used `<` rather than `<=` | Keep a step when the scaled value equals it | Tested 87, 250 and 1,234,567 against expected ceilings |
| 4 | `pct_share` | Shares can exceed 100% in total | Divided each value by `max(values)` | Divide by `sum(values)`; retain zero-total ValueError | `[1, 1, 2]` should return `[25.0, 25.0, 50.0]` |
| 5 | `moving_average` | Window omits the current observation | Slice ended at `i`, excluding index `i` | Use `values[i-window+1:i+1]` | Checked the 3-point trailing result for `[1,2,3,4,5]` |
| 6 | `scale_colour` | Midpoint and non-zero ranges are wrong | Divided by `vmax`, not by `vmax-vmin` | Normalize by the full interval `(vmax-vmin)` | Tested midpoint 50 in 0–100 and 150 in 100–200 |

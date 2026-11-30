# Data

Raw data is **not** included in this repository (re-downloadable; EPEX data is licensed).
Download the files below into `data/raw/` with exactly these names.

| File | Source | Settings | Format notes |
|---|---|---|---|
| `entsoe_da_price_2026.csv` | ENTSO-E Transparency Platform → Day-ahead prices | BZN DE-LU, 2026, 15 min | Local time (CET/CEST); two sequences — **Sequence 1 = SDAC** (checked against SMARD) |
| `smard_actual_generation_2026-08_2026-11.csv` | SMARD → Actual generation | Germany, quarter-hour | `;` separator, `,` thousands, `-` = missing; MWh per 15 min (×4 → MW); local time |
| `smard_forecast_da_2026-08_2026-11.csv` | SMARD → Forecasted generation Day-Ahead | same | same |
| `smard_forecast_id_2026-08_2026-11.csv` | SMARD → Generation forecast Intraday | same | same; 43 empty quarter-hours on 18 Sep |
| `smard_forecast_load_2026-08_2026-11.csv` | SMARD → Forecasted consumption | same | same |
| `netztransparenz_rebap_2026-08_2026-11.csv` | netztransparenz.de → Imbalance price → reBAP | quarter-hour | **UTC**; `,` decimal; `N.A.` = missing |
| `netztransparenz_id_aep_YYYY-MM-DD.csv` | netztransparenz.de → Imbalance price → IP Index (ID AEP) | one file per day | **UTC** (file starts 22:00/23:00 of the previous day); `.` decimal |
| `epex_id_YYYY-MM-DD.csv` | EPEX SPOT → Market results → Continuous intraday DE | one file per day | Local time, no date in file (taken from the file name); only `Quarter-hour` rows are used. **Licensed — never commit.** |

All loaders are in `src/load_data.py` and return values indexed by delivery start in **UTC**.

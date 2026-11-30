# Day-Ahead → Intraday Price Spreads & Wind/Solar Forecast Deviations (DE-LU)

**Question:** The Day-Ahead (DA) auction clears at 12:00 the day before delivery, based on the weather
forecast available at that time. Afterwards the wind and solar forecasts keep changing.
**Does the intraday price react to these forecast changes, in which direction, and *when* before
delivery does the market price them in?** And can a simple rule trade the gap?

Bidding zone DE-LU, 15-minute products, autumn 2026.

---

## Key findings

1. **Forecast errors move intraday prices in the expected direction (real data, 18 days).**
   More wind/solar than forecast → intraday below DA; less → intraday above DA.
   Spearman correlation between the renewable forecast error and (final intraday − DA): **−0.47**.
2. **Traders react to information they have before delivery.** The intraday *forecast revision*
   (known before delivery) correlates almost as strongly (Spearman **−0.41**) as the final error.
3. **The reaction is asymmetric.** Surpluses cause steady, predictable price drops
   (median −37 €/MWh for errors > +5% of load). Shortfalls usually cost little but sometimes
   a lot (median +16 €/MWh, mean +59 €/MWh). This is the convex merit order: missing power is
   replaced by increasingly expensive plants.
4. **The market corrects late.** On the real EPEX days, only **37%** of the final price move was
   priced at ID3 (3 h – 30 min before delivery) and **46%** at ID1 (last hour). More than half
   of the correction happened in the final minutes before gate closure.
5. **A tight system reacts more strongly.** When the DA price is ≥ 250 €/MWh, the same forecast
   error moves the intraday price about **3× more** (−15 vs −5 €/MWh per 1% of load).
   *Hypothesis only — based on few observations.*
6. **The T-3h trading rule earns little between ID3 and ID1, much more if held to the last
   minutes** — consistent with finding 4. Mostly synthetic data, see limitations.

---

## Market background

For one delivery quarter-hour on day D, the price is formed in stages:

| Stage | When | What it shows |
|---|---|---|
| **Day-Ahead auction** (SDAC) | D-1, 12:00 | Price based on the D-1 morning weather forecast |
| IDA1 / IDA2 / IDA3 | D-1 15:00 / D-1 22:00 / D 10:00 | Intraday auctions *(not used here — no data)* |
| **ID3** | trades from T-3h to T-30min | Continuous intraday, volume-weighted |
| **ID1** | trades in the last hour | Continuous intraday, volume-weighted |
| **ID AEP** | the last 500 MW traded | The final intraday price (netztransparenz) |

Comparing these prices for the same quarter-hour shows **how far the market had moved at each stage**.

---

## Data

| Data | Source | Period | Real / synthetic |
|---|---|---|---|
| DA price (Sequence 1 = SDAC, checked against SMARD) | ENTSO-E | Jan – Nov 2026 | Real |
| Wind/solar: DA forecast, intraday forecast, actual | SMARD | Aug – Nov 2026 | Real |
| Load forecast | SMARD | Aug – Nov 2026 | Real |
| ID3, ID1, IDFull | EPEX SPOT | **2 days** (28–29 Nov) | Real *(licensed, not published)* |
| ID AEP (end-of-intraday index) | netztransparenz | **18 selected days** | Real |
| ID3 / ID1 / ID AEP for all other days | `src/synthetic.py` | Sep – Nov 2026 | **Synthetic** |

The 18 ID AEP days were **selected on purpose**: 10 days with the largest renewable forecast errors,
5 calm days (error < 1% of load) as a control group, plus the EPEX days. Averages over them are
**not representative of a normal month**.

Download instructions and file formats: [`data/README.md`](data/README.md).

---

## Method

**Step A — alignment.** All sources converted to UTC (SMARD/ENTSO-E are in local time and repeat
02:00–03:00 on the October clock change; netztransparenz is already UTC) and joined per quarter-hour.

**Step B — features.**
- Forecast error (ΔGen) = (actual − DA forecast) of wind + solar, **as % of the load forecast**
- Forecast revision = (intraday forecast − DA forecast), % of load — information available before delivery
- Spread (ΔP) = intraday price − DA price, for ID3, ID1 and ID AEP
- Ramp classes: strong negative / flat / strong positive at **±5%** of load
  (median |error| is 2.4%; ±5% marks the most extreme ~12% on each side; the blueprint's ±10% is also reported)

**Step C — analysis.** Correlation check, threshold tables, timing ladder, rule backtest.

---

## Results

### 1. Intraday spread vs forecast error (real, 18 days)

![Intraday spread vs forecast error](figures/02_intraday_spread_vs_error.png)

| Ramp class (±5% of load) | Quarter-hours | Mean ID AEP − DA | Median |
|---|---|---|---|
| Strong negative (less RES) | 440 | +59.1 | +16.4 |
| Flat | 989 | +13.6 | +4.9 |
| Strong positive (more RES) | 299 | −38.1 | −36.7 |

Grey points near 0% error with spreads of +200 €/MWh show that weather is not the only driver
(outages, load errors, cross-border flows are not modelled).

### 2. When does the market correct? (real, 2 EPEX days)

Share of the final move (ID AEP − DA) already priced at each stage, for quarter-hours with a move ≥ 20 €/MWh (n = 108):

| Stage | Share priced |
|---|---|
| ID3 (T-3h … T-30min) | **37%** |
| ID1 (last hour) | **46%** |
| ID AEP (final minutes) | 100% |

| Group (by final move) | ID3 − DA | ID1 − DA | ID AEP − DA |
|---|---|---|---|
| Final below DA | −0.2 | −0.1 | −15.5 |
| Middle | 11.2 | 12.7 | 16.2 |
| Final above DA | 26.4 | 32.5 | 67.6 |

When the price ended *below* DA, ID3 and ID1 had not moved at all — the whole drop came at the end.
Volatility also rises towards delivery (std on the EPEX days: DA 27 → ID3 37 → ID1 41 → ID AEP 56 €/MWh).
**Case study, 28 Nov 08:00 UTC:** DA 210 → ID3 285 → ID1 321 → ID AEP 404 €/MWh, during a 2–3 GW
solar shortfall in the morning ramp.

### 3. DA vs ID1, coloured by wind forecast error (Sep–Nov, real + synthetic)

![DA vs ID1](figures/04_da_vs_id1_by_wind_error.png)

Threshold table — average spread per stage, €/MWh (strong negative / strong positive):

| Threshold | ID3 − DA | ID1 − DA | ID AEP − DA |
|---|---|---|---|
| **±10%** of load | +23.2 / −26.6 | +28.5 / −34.8 | +56.1 / −80.3 |
| ±5% of load | +21.8 / −10.4 | +26.9 / −14.2 | +48.7 / −39.8 |

The spread grows at every stage — the staged reaction. At ±10% none of the strong cases are real EPEX days yet.

### 4. Trading rule (blueprint)

**Rule:** at T-3h, if the updated wind forecast is > 15% below DA (DA wind > 5 GW) → buy intraday;
mirror: > 15% above → sell. Entry at ID3, exit at ID1 (or ID AEP). Cost 0.75 €/MWh per side, 1 MW per quarter-hour.

| Rule | Trades | Days | Win rate | Avg €/MWh | Total € (1 MW) | Max drawdown € |
|---|---|---|---|---|---|---|
| Blueprint: buy on wind drop, ID3 → ID1 | 68 | 11 | 61.8% | 5.5 | 94 | −51 |
| Both sides, ID3 → ID1 | 323 | 33 | 59.1% | 3.5 | 286 | −102 |
| Both sides, ID3 → ID AEP | 323 | 33 | 78.6% | 34.9 | 2,816 | −65 |
| *WRONG: entry at DA price* | *323* | *33* | *70.3%* | *20.7* | *1,670* | *−55* |
| Real EPEX days only, both sides, ID3 → ID1 | 2 | 1 | 100% | 0.5 | 0.3 | 0 |

- Holding to the final minutes is far more profitable than exiting at ID1 — consistent with result 2.
- The **WRONG** row is shown on purpose: once the forecast change is known at T-3h, the DA price
  can no longer be traded. Using it as entry adds profit that was never available (look-ahead bias).
- **The rule results are mostly synthetic.** The synthetic ID1 is built to sit 9 percentage points
  further than ID3 (calibrated on the real days), so profit between ID3 and ID1 is partly built in.
  Only 2 trades are real.

### 5. Additional observation: tight vs normal system (real, 18 days)

![Tight vs normal](figures/03_tight_vs_normal.png)

Price reaction per 1% of load forecast error: **−5.5 €/MWh** (DA < 250) vs **−14.8 €/MWh** (DA ≥ 250).
On 9–11 Nov the forecast was almost perfect (error < 1%) but intraday still moved 59–78 €/MWh on
average — very high DA prices, i.e. a tight system where any surprise is expensive.
The "tight + strong negative" group has only 8 quarter-hours.

The same direction also appears in the imbalance price (reBAP) over Aug–Nov
(n = 10,276, Spearman −0.35, `figures/01_error_vs_spread.png`).

---

## How the synthetic data is built (`src/synthetic.py`)

Real values are never changed; synthetic values only fill gaps, and every row is flagged `real` / `synthetic`.

1. **Final intraday move** (ID AEP − DA), calibrated on the 18 real ID AEP days:
   `19.1 − 1.05·err − 4.13·err·DA/100` + a residual drawn from the real data.
   The last term makes the reaction stronger when the DA price is high (result 5).
2. **ID3 and ID1** = DA + **37% / 46%** of the final move (calibrated on the real EPEX days, result 2)
   + a residual drawn from the real data.

Re-calibrates automatically when new EPEX / ID AEP days are added.

**What synthetic data can show:** how the analysis and the rule behave over a realistic 3-month period.
**What it cannot show:** that the staged reaction exists — that evidence comes only from the real days.

---

## Limitations

- **Few real intraday days:** ID3/ID1 for 2 days, ID AEP for 18 selected days. Directions are
  consistent across sources; magnitudes are indicative only.
- **Quarter-hours are not independent** — neighbouring quarter-hours share weather and market state;
  the effective sample size is closer to the number of days.
- **Publication time of the SMARD intraday forecast is unknown.** If it is updated close to
  delivery, the "T-3h" signal may contain information a trader would not yet have had.
- **ID3 as entry price** is an average over T-3h … T-30min, not an executable price at exactly T-3h.
- **ID AEP is not ID1** — it covers only the last 500 MW traded (correlation with ID1 on the EPEX days: 0.85).
- **Intraday auctions (IDA1–3) not included.**
- Other price drivers (outages, load errors, cross-border flows, batteries) are not modelled.

---

## Repository structure

```
src/load_data.py            loaders for SMARD, ENTSO-E, netztransparenz, EPEX (all → UTC)
src/synthetic.py            calibration + synthetic ID3/ID1/ID AEP
notebooks/01_load_align     load and join all sources → data/processed/dataset_15min.csv
notebooks/02_features       forecast errors, spreads, ramp classes → features_15min.csv
notebooks/03_intraday_reaction   real-data analysis (results 1, 2, 5)
notebooks/04_synthetic      calibrate and generate the 3-month dataset
notebooks/05_results        blueprint deliverables (results 3, 4)
figures/                    charts and rule_performance.csv
```

**Reproduce:** download the data as described in `data/README.md`, create the environment
(`conda env create -f environment.yml`), then run notebooks 01 → 05 in order.

## Next steps

- Keep adding EPEX days (and IDA1–3) — the timing result and the real-trade rule test grow with every day.
- Add timestamps of forecast vintages to make the T-3h signal exact.
- Add other drivers (load forecast error, outages) to explain the "flat but expensive" quarter-hours.

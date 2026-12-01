# Day-Ahead → Intraday Price Spreads & Wind/Solar Forecast Deviations (DE-LU)

## In short

When the weather forecast changes after the Day-Ahead auction, intraday prices follow — but slowly.
On the days studied, **more than half of the price correction happened in the last minutes before
delivery**. That matters for traders, because reacting early to a forecast change is where the
opportunity is.

*German power market (DE-LU), 15-minute products, autumn 2026. Real market data, extended with
clearly labelled synthetic data where real intraday prices were not available.*

---

## The idea in 1 minute

- Every day at **12:00**, the **Day-Ahead auction** sets a price for each quarter-hour of the next day.
  Bids are based on the weather forecast available that morning.
- After the auction, the forecast keeps changing. If **less wind or sun** comes than expected,
  someone has to buy the missing power → the **intraday price rises above** the Day-Ahead price.
  If **more** comes, the opposite happens.
- The **intraday market** trades until a few minutes before delivery. By comparing its prices at
  different times (3 hours before, 1 hour before, the final minutes), we can see **when** traders
  react to the new forecast.

## Glossary

| Term | Meaning |
|---|---|
| **DA (Day-Ahead) price** | Price from the auction at 12:00 the day before delivery |
| **Intraday market** | Continuous trading after the DA auction, until minutes before delivery |
| **ID3** | Average intraday price of trades in the window **3 hours → 30 min** before delivery |
| **ID1** | Average intraday price of trades in the **last hour** before delivery |
| **ID AEP** | Average price of the **last trades** before the market closes (last 500 MW) — the "final" intraday price |
| **Forecast error** | Actual wind + solar minus the DA forecast. Expressed as **% of electricity demand** so different hours are comparable |
| **Spread** | Intraday price minus DA price. Positive = intraday more expensive |
| **Merit order** | Power plants are used from cheapest to most expensive. When extra power is needed, the next plant is more expensive — and the step gets steeper the more is needed |
| **Tight system** | A situation where expensive plants already set the price (here: DA price ≥ 250 €/MWh) |
| **Look-ahead bias** | Using information in a backtest that a trader could not have had at that moment |

---

## Key findings

| # | Finding | What it means for a trader |
|---|---|---|
| 1 | **Forecast errors move intraday prices in the expected direction.** Less wind/sun → intraday above DA; more → below. | The forecast update is a real price signal, not noise. |
| 2 | **The market reacts to information known before delivery**, not only to last-minute surprises. | A trader who follows forecast updates has something to act on. |
| 3 | **The reaction is asymmetric.** Too much wind/sun → steady, predictable price drops. Too little → usually small rises, sometimes huge spikes. | Being short power during a shortfall is far riskier than being long during a surplus. |
| 4 | **The market corrects late.** Only about a third of the final move was priced 3 hours before delivery, under half in the last hour — the rest came in the final minutes. | The early reaction is where the opportunity is; waiting means paying the full move. |
| 5 | **A tight system reacts more strongly** — the same forecast error moved prices about 3× more when the DA price was high. *(Hypothesis — few observations.)* | Size positions by the market situation, not only by the forecast error. |

---

## Results

### 1. Do intraday prices react to forecast errors? *(real data, 18 days)*

![Intraday spread vs forecast error](figures/02_intraday_spread_vs_error.png)

The black line falls from left to right: more renewables than forecast → lower intraday price.

| Forecast error (% of demand) | Quarter-hours | Average spread (€/MWh) | Typical spread (median) |
|---|---|---|---|
| Much less wind/sun (< −5%) | 440 | +59.1 | +16.4 |
| About as forecast (±5%) | 989 | +13.6 | +4.9 |
| Much more wind/sun (> +5%) | 299 | −38.1 | −36.7 |

- **Strength of the relationship:** rank correlation **−0.47** with the final forecast error
  (0 = no relationship, −1 = perfect). With the forecast update known *before* delivery: **−0.41** — almost as strong.
- **Asymmetry:** for shortfalls the *average* (+59) is much higher than the *typical* value (+16) — a few extreme spikes pull it up.
- **Not only weather:** grey points near 0% with spreads of +200 €/MWh show that other events
  (power plant outages, demand errors, cross-border flows) also move prices.

### 2. When does the market correct? *(real data, 2 days with full intraday data)*

For each quarter-hour: how much of the **final** price move had already happened at each stage?
(Only quarter-hours where the price moved at least 20 €/MWh; n = 108.)

| Stage | Share of the final move already priced |
|---|---|
| ID3 (3 h → 30 min before delivery) | **37%** |
| ID1 (last hour) | **46%** |
| Final minutes (ID AEP) | 100% |

| Quarter-hours where the final price ended… | ID3 − DA | ID1 − DA | Final − DA |
|---|---|---|---|
| below DA | −0.2 | −0.1 | −15.5 |
| close to DA | 11.2 | 12.7 | 16.2 |
| above DA | 26.4 | 32.5 | 67.6 |

When the price ended *below* DA, nothing had moved at ID3 or ID1 — the whole drop came at the end.

**Example — 28 Nov, 09:00 local time:** a solar shortfall of 2–3 GW during the morning.
The price climbed step by step: **DA 210 → ID3 285 → ID1 321 → final 404 €/MWh**.

### 3. DA vs intraday price, coloured by wind forecast error *(Sep–Nov, real + synthetic)*

![DA vs ID1](figures/04_da_vs_id1_by_wind_error.png)

Points above the dashed line (intraday more expensive than DA) are mostly **red** (less wind than forecast);
points below are mostly **blue**. Black circles = real intraday data.

Average spread at each stage for large forecast errors (€/MWh; less wind/sun / more wind/sun):

| Large error = more than… | ID3 − DA | ID1 − DA | Final − DA |
|---|---|---|---|
| **±10%** of demand | +23.2 / −26.6 | +28.5 / −34.8 | +56.1 / −80.3 |
| ±5% of demand | +21.8 / −10.4 | +26.9 / −14.2 | +48.7 / −39.8 |

The spread grows at every stage — the market reacts in steps.

### 4. A simple trading rule *(mostly synthetic data)*

**Rule:** 3 hours before delivery, if the updated wind forecast is more than **15% below** the DA forecast → **buy**;
if more than 15% above → **sell**. Buy/sell at ID3, close at ID1 (or in the final minutes).
Trading costs 0.75 €/MWh per trade side, 1 MW per quarter-hour.

| Rule | Trades | Days | Win rate | Avg profit €/MWh | Total € (1 MW) | Worst losing streak € |
|---|---|---|---|---|---|---|
| Buy on wind drop only, close at ID1 | 68 | 11 | 61.8% | 5.5 | 94 | −51 |
| Buy and sell, close at ID1 | 323 | 33 | 59.1% | 3.5 | 286 | −102 |
| Buy and sell, close in final minutes | 323 | 33 | 78.6% | 34.9 | 2,816 | −65 |
| *Mistake: pretend to buy at the DA price* | *323* | *33* | *70.3%* | *20.7* | *1,670* | *−55* |
| Real intraday days only (buy and sell, ID1) | 2 | 1 | 100% | 0.5 | 0.3 | 0 |

- **Holding until the final minutes earns far more than closing at ID1** — consistent with finding 4.
- **The "mistake" row is there on purpose:** once you learn about the forecast change, the DA auction
  is already over. Using the DA price as entry adds profit that never existed (look-ahead bias).
- **Read with care:** almost all trades are on synthetic days, and only 2 are real.

### 5. Extra observation: tight vs normal market *(real data, 18 days)*

![Tight vs normal](figures/03_tight_vs_normal.png)

| Market situation | Price change per 1% forecast error |
|---|---|
| Normal (DA < 250 €/MWh) | −5.5 €/MWh |
| Tight (DA ≥ 250 €/MWh) | **−14.8 €/MWh** |

On 9–11 Nov the forecast was almost perfect, yet intraday prices still moved 59–78 €/MWh on average:
DA prices were very high, so any small surprise was expensive.
*Only 8 quarter-hours fall into "tight + less wind/sun than forecast" — treat as a hypothesis.*

The same direction also appears in the German imbalance price (reBAP) over Aug–Nov
(10,276 quarter-hours, rank correlation −0.35).

---

## Data

| Data | Source | Real / synthetic |
|---|---|---|
| Day-Ahead prices | ENTSO-E | Real, Jan – Nov 2026 |
| Wind & solar: DA forecast, intraday forecast, actual | SMARD | Real, Aug – Nov 2026 |
| Electricity demand forecast | SMARD | Real, Aug – Nov 2026 |
| ID3, ID1 | EPEX SPOT | Real, **2 days** (licensed — not published) |
| Final intraday price (ID AEP) | netztransparenz | Real, **18 selected days** |
| ID3 / ID1 / final price for all other days | this project (`src/synthetic.py`) | **Synthetic**, Sep – Nov 2026 |

The 18 real days were **chosen on purpose**: 10 days with the largest forecast errors, 5 calm days
(forecast almost perfect) as a comparison group, plus the 2 days with full intraday data.
Their averages are **not representative of a normal month**.

### Why synthetic data, and what it can and cannot show

Full intraday price data is licensed and was available for only 2 days. To test the analysis and the
trading rule over a 3-month period, the missing intraday prices were generated **from the real data**:

1. The final intraday price reacts to the forecast error as observed on the 18 real days — more strongly when the DA price is high.
2. ID3 and ID1 sit at **37% and 46%** of that final move, as observed on the real intraday days.
3. Random noise is copied from the real data, so synthetic prices keep realistic swings and spikes.

Real values are never changed, and every row is labelled `real` or `synthetic`.
**It can show** how the analysis and the rule behave over a realistic period.
**It cannot prove** that the market reacts late — that evidence comes only from the real days.

---

## Limitations

- **Few real intraday days.** The direction of every result is consistent across sources; the exact numbers are indicative.
- **Quarter-hours are not independent.** Neighbouring quarter-hours share the same weather, so the real sample size is closer to the number of days than to the number of quarter-hours.
- **Exact timing of the intraday forecast update is unknown.** If it was published very close to delivery, the "3 hours before" signal may contain information a trader would not yet have had.
- **ID3 is an average**, not a price you could trade at exactly 3 hours before delivery.
- **The final intraday price (ID AEP) is not ID1** — it covers only the last trades (correlation with ID1: 0.85).
- **Not included:** intraday auctions (IDA1–3), power plant outages, demand errors, cross-border flows, batteries.

## Next steps

- Keep adding real intraday days (and the intraday auctions) — every day makes the timing result and the real-trade test stronger.
- Use exact publication times of forecast updates for a precise "3 hours before" signal.
- Add other price drivers to explain the price moves on days with an accurate forecast.

---

## Technical details

<details>
<summary>Method, formulas, data handling (click to expand)</summary>

**Alignment.** All sources converted to UTC. SMARD and ENTSO-E use local time (02:00–03:00 appears twice on the
25 Oct clock change); netztransparenz is already UTC. SMARD values are MWh per 15 min, converted to MW (×4).
The ENTSO-E file contains two price sequences; **Sequence 1 = SDAC** (checked against SMARD).

**Features.**
- Forecast error = (actual − DA forecast) of wind + solar, as % of the DA load forecast
- Forecast revision = (intraday forecast − DA forecast), as % of the load forecast
- Spread = price − DA price for ID3, ID1 and ID AEP
- Large-error classes at ±5% of demand (median |error| = 2.4%; ±5% marks the most extreme ~12% on each side) and at ±10% as in the original project plan

**Statistics.** Rank correlation = Spearman; linear slopes by least squares.

**Synthetic model** (`src/synthetic.py`), calibrated on real rows only:
- Final move = `19.1 − 1.05·err − 4.13·err·DA/100` + residual resampled from real data
- ID3 = DA + 0.37 · final move + residual; ID1 = DA + 0.46 · final move + residual
- Recalibrates automatically when new real days are added

**Trading rule.** Signal: SMARD intraday wind forecast vs DA wind forecast, only when DA wind > 5 GW.
Entry ID3, exit ID1 or ID AEP, 0.75 €/MWh per side, 1 MW (0.25 MWh) per quarter-hour.
"Worst losing streak" = maximum drawdown of cumulative profit.

**Volatility rises towards delivery** (standard deviation on the real intraday days: DA 27 → ID3 37 → ID1 41 → ID AEP 56 €/MWh).

</details>

### Repository structure

```
src/load_data.py               loaders for SMARD, ENTSO-E, netztransparenz, EPEX (all → UTC)
src/synthetic.py               calibration + synthetic intraday prices
notebooks/01_load_align        load and join all sources
notebooks/02_features          forecast errors, spreads, error classes
notebooks/03_intraday_reaction real-data analysis (results 1, 2, 5)
notebooks/04_synthetic         build the 3-month dataset
notebooks/05_results           scatter plot, threshold table, trading rule (results 3, 4)
figures/                       charts and rule_performance.csv
```

**Reproduce:** download the data as described in [`data/README.md`](data/README.md),
create the environment (`conda env create -f environment.yml`), run notebooks 01 → 05 in order.

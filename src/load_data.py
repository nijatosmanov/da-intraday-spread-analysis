"""Loaders for all raw data sources.

Every loader returns a DataFrame indexed by the delivery start of the quarter-hour
in UTC (index name: ``delivery_start_utc``), so all sources can be joined directly.

Sources and their quirks are described in ``data/README.md``.
"""
from pathlib import Path

import pandas as pd


def latest_file(folder, pattern):
    """Return the last file (by name) matching ``pattern`` in ``folder``.

    Lets you drop in a newer download (e.g. ``..._2026-08_2026-12.csv``)
    without changing any code.
    """
    files = sorted(Path(folder).glob(pattern))
    if not files:
        raise FileNotFoundError(f"No file matching {pattern} in {folder}")
    print(f"using {files[-1].name}")
    return files[-1]


# --------------------------------------------------------------------------
# Fundamentals and day-ahead prices
# --------------------------------------------------------------------------
def load_smard(path):
    """SMARD quarter-hour export (local German time, MWh per 15 min).

    Returns average MW per quarter-hour, indexed in UTC. The October clock change
    (02:00-03:00 appears twice) is resolved from the order of the rows.
    """
    df = pd.read_csv(path, sep=";", thousands=",", na_values="-", encoding="utf-8-sig")

    start = pd.to_datetime(df["Start date"], format="%b %d, %Y %I:%M %p")
    start = start.dt.tz_localize("Europe/Berlin", ambiguous="infer").dt.tz_convert("UTC")

    df = df.drop(columns=["Start date", "End date"])
    df.columns = [c.replace(" [MWh] Original resolutions", "") for c in df.columns]
    df = df * 4  # MWh per 15 min -> MW
    df.index = start
    df.index.name = "delivery_start_utc"
    return df


def load_da_price(path, sequence="Sequence 1"):
    """ENTSO-E day-ahead price export (local time). Keeps one auction sequence.

    For DE-LU, Sequence 1 is the SDAC day-ahead auction (checked against SMARD).
    """
    df = pd.read_csv(path)
    df = df[df["Sequence"] == sequence]
    start = pd.to_datetime(df["MTU (CET/CEST)"].str[:19], format="%d/%m/%Y %H:%M:%S")
    start = start.dt.tz_localize("Europe/Berlin", ambiguous="infer").dt.tz_convert("UTC")
    out = pd.DataFrame({"da_price": df["Day-ahead Price (EUR/MWh)"].values}, index=start)
    out.index.name = "delivery_start_utc"
    return out


# --------------------------------------------------------------------------
# netztransparenz (already in UTC)
# --------------------------------------------------------------------------
def load_rebap(path):
    """netztransparenz reBAP export (UTC, comma decimal, 'N.A.' = missing). EUR/MWh."""
    df = pd.read_csv(path, sep=";", decimal=",", na_values="N.A.",
                     dtype={"Datum": str, "von": str}, encoding="utf-8-sig")
    start = pd.to_datetime(df["Datum"] + " " + df["von"], format="%d.%m.%Y %H:%M")
    start = start.dt.tz_localize("UTC")
    out = pd.DataFrame({"rebap": df["reBAP unterdeckt"].values}, index=start)
    out.index.name = "delivery_start_utc"
    return out


def load_all_id_aep(folder):
    """Load every ``netztransparenz_id_aep_YYYY-MM-DD.csv`` (UTC, dot decimal). EUR/MWh."""
    files = sorted(Path(folder).glob("netztransparenz_id_aep_*.csv"))
    parts = []
    for f in files:
        df = pd.read_csv(f, sep=";", na_values="N.A.", dtype={"Datum": str, "von": str})
        start = pd.to_datetime(df["Datum"] + " " + df["von"], format="%d.%m.%Y %H:%M")
        start = pd.DatetimeIndex(start).tz_localize("UTC")
        parts.append(pd.DataFrame({"id_aep": df["ID AEP in EUR/MWh"].values}, index=start))
    out = pd.concat(parts)
    out = out[~out.index.duplicated()]
    out.index.name = "delivery_start_utc"
    print(f"ID AEP days loaded: {len(files)}")
    return out


# --------------------------------------------------------------------------
# EPEX SPOT continuous intraday (licensed - never committed)
# --------------------------------------------------------------------------
def load_epex(path, date):
    """EPEX continuous intraday results for one day, quarter-hour products only.

    ``date`` is 'YYYY-MM-DD'; the file itself contains only times (local German time).
    """
    df = pd.read_csv(path)
    df = df[df["Product"] == "Quarter-hour"]
    start = pd.to_datetime(date + " " + df["Delivery period"].str[:5], format="%Y-%m-%d %H:%M")
    start = start.dt.tz_localize("Europe/Berlin").dt.tz_convert("UTC")
    out = pd.DataFrame({
        "id_full": df["ID Full (EUR/MWh)"].values,
        "id3": df["ID3 (EUR/MWh)"].values,
        "id1": df["ID1 (EUR/MWh)"].values,
        "id_volume_mwh": df["Volume (MWh)"].values,
    }, index=start)
    out.index.name = "delivery_start_utc"
    return out


def load_all_epex(folder):
    """Load every ``epex_id_YYYY-MM-DD.csv``; the date is taken from the file name."""
    files = sorted(Path(folder).glob("epex_id_*.csv"))
    days = [load_epex(f, f.stem.replace("epex_id_", "")) for f in files]
    out = pd.concat(days)
    out = out[~out.index.duplicated()]
    print(f"EPEX days loaded: {len(files)}")
    return out

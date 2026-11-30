import pandas as pd
from pathlib import Path


def load_all_epex(folder):
    """Load every data/raw/epex_id_YYYY-MM-DD.csv file; the date comes from the file name."""
    files = sorted(Path(folder).glob("epex_id_*.csv"))
    days = [load_epex(f, f.stem.replace("epex_id_", "")) for f in files]
    print(f"EPEX days loaded: {len(files)}")
    return pd.concat(days)

def load_smard(path):
    """Read a SMARD quarter-hour export.
    Returns values in MW, indexed by delivery start in UTC."""
    df = pd.read_csv(path, sep=";", thousands=",", na_values="-", encoding="utf-8-sig")

    start = pd.to_datetime(df["Start date"], format="%b %d, %Y %I:%M %p")
    start = start.dt.tz_localize("Europe/Berlin", ambiguous="infer").dt.tz_convert("UTC")

    df = df.drop(columns=["Start date", "End date"])
    df.columns = [c.replace(" [MWh] Original resolutions", "") for c in df.columns]
    df = df * 4
    df.index = start
    df.index.name = "delivery_start_utc"
    return df
def load_rebap(path):
    """netztransparenz reBAP export (already in UTC). Returns EUR/MWh."""
    df = pd.read_csv(path, sep=";", decimal=",", na_values="N.A.",
                     dtype={"Datum": str, "von": str}, encoding="utf-8-sig")
    start = pd.to_datetime(df["Datum"] + " " + df["von"], format="%d.%m.%Y %H:%M")
    start = start.dt.tz_localize("UTC")
    out = pd.DataFrame({"rebap": df["reBAP unterdeckt"].values}, index=start)
    out.index.name = "delivery_start_utc"
    return out


def load_da_price(path, sequence):
    """ENTSO-E day-ahead price export. Keeps one auction sequence."""
    df = pd.read_csv(path)
    df = df[df["Sequence"] == sequence]
    start = pd.to_datetime(df["MTU (CET/CEST)"].str[:19], format="%d/%m/%Y %H:%M:%S")
    start = start.dt.tz_localize("Europe/Berlin", ambiguous="infer").dt.tz_convert("UTC")
    out = pd.DataFrame({"da_price": df["Day-ahead Price (EUR/MWh)"].values}, index=start)
    out.index.name = "delivery_start_utc"
    return out

def load_epex(path, date):
    """EPEX continuous intraday results for one day (quarter-hours only).
    date: 'YYYY-MM-DD' (the file itself has no date)."""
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
def load_all_id_aep(folder):
    """Load every data/raw/netztransparenz_id_aep_YYYY-MM-DD.csv (times in UTC)."""
    files = sorted(Path(folder).glob("netztransparenz_id_aep_*.csv"))
    parts = []
    for f in files:
        df = pd.read_csv(f, sep=";", na_values="N.A.", dtype={"Datum": str, "von": str})
        start = pd.to_datetime(df["Datum"] + " " + df["von"], format="%d.%m.%Y %H:%M")
        start = pd.DatetimeIndex(start).tz_localize("UTC")
        parts.append(pd.DataFrame({"id_aep": df["ID AEP in EUR/MWh"].values}, index=start))
    out = pd.concat(parts)
    out.index.name = "delivery_start_utc"
    print(f"ID AEP days loaded: {len(files)}")
    return out
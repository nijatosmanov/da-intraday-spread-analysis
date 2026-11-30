import pandas as pd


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
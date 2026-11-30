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
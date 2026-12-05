"""Synthetic intraday prices (ID AEP, ID3, ID1) for days without real intraday data.

All parameters are learned from the REAL rows only, and real values are never changed.
Every generated column gets a ``*_source`` column ('real' / 'synthetic').
See the README section "Why synthetic data" for what this can and cannot show.
"""
import numpy as np
import pandas as pd


def calibrate(df):
    """Learn the synthetic-market parameters from the REAL rows only."""
    # 1) final move (ID AEP - DA) vs forecast error, stronger when DA price is high
    a = df.dropna(subset=["id_aep", "err_pct_load", "da_price"])
    X = np.column_stack([np.ones(len(a)), a["err_pct_load"],
                         a["err_pct_load"] * a["da_price"] / 100])
    y = a["id_aep"] - a["da_price"]
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    res_final = (y - X @ beta).values

    # 2) staged reaction: share of the final move priced at ID3 and ID1
    e = df.dropna(subset=["id3", "id1", "id_aep", "da_price"])
    m = e["id_aep"] - e["da_price"]
    s3 = ((e["id3"] - e["da_price"]) * m).sum() / (m ** 2).sum()
    s1 = ((e["id1"] - e["da_price"]) * m).sum() / (m ** 2).sum()
    res3 = ((e["id3"] - e["da_price"]) - s3 * m).values
    res1 = ((e["id1"] - e["da_price"]) - s1 * m).values

    return dict(beta=beta, res_final=res_final, s3=s3, s1=s1, res3=res3, res1=res1,
                n_final_days=len(a) // 96, n_epex_days=len(e) // 96)


def generate(df, cal, seed=42):
    """Fill missing id_aep / id3 / id1 with synthetic values. Real values are never changed."""
    rng = np.random.default_rng(seed)
    out = df.copy()
    ok = out["da_price"].notna() & out["err_pct_load"].notna()

    need = ok & out["id_aep"].isna()
    b = cal["beta"]
    move = b[0] + b[1] * out["err_pct_load"] + b[2] * out["err_pct_load"] * out["da_price"] / 100
    out.loc[need, "id_aep"] = (out["da_price"] + move + rng.choice(cal["res_final"], len(out)))[need]
    out["id_aep_source"] = np.where(need, "synthetic", np.where(df["id_aep"].notna(), "real", None))

    final_move = out["id_aep"] - out["da_price"]
    for col, s, res in [("id3", cal["s3"], cal["res3"]), ("id1", cal["s1"], cal["res1"])]:
        need = ok & out[col].isna()
        synth = out["da_price"] + s * final_move + rng.choice(res, len(out))
        out.loc[need, col] = synth[need]
        out[col + "_source"] = np.where(need, "synthetic", np.where(df[col].notna(), "real", None))
    return out

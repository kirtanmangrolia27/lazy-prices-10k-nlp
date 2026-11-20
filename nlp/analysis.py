"""'Lazy Prices' test (Cohen, Malloy & Nguyen 2020): firms whose 10-K risk factors change a lot year over year
tend to underperform. Similarity = cosine similarity of TF-IDF vectors of consecutive Item 1A sections."""
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def pair_similarities(docs: dict) -> pd.DataFrame:
    """docs: ticker -> list of {filed, risk_factors}. Returns one row per consecutive-year pair."""
    rows, texts = [], []
    for t, lst in docs.items():
        lst = sorted([d for d in lst if len(d["risk_factors"]) > 5000], key=lambda d: d["filed"])
        for prev, cur in zip(lst, lst[1:]):
            rows.append({"ticker": t, "filed": cur["filed"], "prev_filed": prev["filed"],
                         "words_prev": len(prev["risk_factors"].split()), "words_cur": len(cur["risk_factors"].split())})
            texts.append((prev["risk_factors"], cur["risk_factors"]))
    if not rows:
        return pd.DataFrame()
    vec = TfidfVectorizer(stop_words="english", min_df=2, max_df=0.95, ngram_range=(1, 2), sublinear_tf=True)
    vec.fit([a for a, _ in texts] + [b for _, b in texts])
    A, Bm = vec.transform([a for a, _ in texts]), vec.transform([b for _, b in texts])
    sims = np.asarray((A.multiply(Bm)).sum(axis=1)).ravel()   # rows are L2-normalised, so dot = cosine
    df = pd.DataFrame(rows)
    df["similarity"] = sims
    df["length_change"] = df["words_cur"] / df["words_prev"] - 1
    df["_vec"] = list(zip(range(len(rows))))
    df.attrs["vectorizer"], df.attrs["A"], df.attrs["B"] = vec, A, Bm
    return df


def new_terms(df, i, k=8):
    """Terms whose TF-IDF weight rose the most from the prior year's filing (what got added)."""
    vec, A, Bm = df.attrs["vectorizer"], df.attrs["A"], df.attrs["B"]
    diff = (Bm[i] - A[i]).toarray().ravel()
    terms = np.array(vec.get_feature_names_out())
    return list(terms[np.argsort(diff)[::-1][:k]])


def forward_excess_returns(df, px: pd.DataFrame, horizons=(63, 126, 252), bench="SPY"):
    idx = px.index
    out = {f"excess_{h}d": [] for h in horizons}
    for _, r in df.iterrows():
        pos = idx.searchsorted(pd.Timestamp(r["filed"])) + 1           # enter the day after filing (no look-ahead)
        for h in horizons:
            if r["ticker"] not in px or pos + h >= len(idx):
                out[f"excess_{h}d"].append(np.nan); continue
            s, e = idx[pos], idx[pos + h]
            out[f"excess_{h}d"].append(px.at[e, r["ticker"]] / px.at[s, r["ticker"]] - px.at[e, bench] / px.at[s, bench])
    for k, v in out.items():
        df[k] = v
    return df


def tercile_test(df, col="excess_252d"):
    d = df.dropna(subset=[col]).copy()
    d["year"] = pd.to_datetime(d["filed"]).dt.year
    d = d[d.groupby("year")["similarity"].transform("size") >= 3]       # need 3+ filings per year to form terciles
    # rank within each filing year so the test compares firms filing at the same time
    d["tercile"] = d.groupby("year")["similarity"].transform(lambda s: pd.qcut(s.rank(method="first"), 3, labels=["Low (changers)", "Mid", "High (non-changers)"]))
    summ = d.groupby("tercile", observed=True)[col].agg(["count", "mean", "median", "std"])
    lo, hi = d.loc[d["tercile"] == "Low (changers)", col], d.loc[d["tercile"] == "High (non-changers)", col]
    t, p = stats.ttest_ind(hi, lo, equal_var=False)
    slope = stats.linregress(d["similarity"], d[col])
    return d, summ, {"high_minus_low": hi.mean() - lo.mean(), "t_stat": t, "p_value": p,
                     "slope_per_tenth": slope.slope * 0.1, "slope_p": slope.pvalue, "n": len(d)}

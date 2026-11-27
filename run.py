"""Measure year-over-year change in 10-K risk-factor language for 60 large caps and test whether it predicts returns.
python fetch.py   (downloads filings, ~5 min, cached)   then   python run.py"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import yfinance as yf

from nlp.analysis import pair_similarities, forward_excess_returns, tercile_test, new_terms

docs = {p.stem[3:]: json.loads(p.read_text()) for p in Path("data").glob("rf_*.json")}
df = pair_similarities(docs)
# similarity below 0.4 almost always means the Item 1A parser grabbed the wrong span (checked by hand); drop and report
bad = (df["similarity"] < 0.4).sum()
df = df[df["similarity"] >= 0.4].copy()
print(f"Dropped {bad} pairs with similarity < 0.4 (section-extraction failures)")
tick = sorted(df["ticker"].unique())
cache = Path("data/prices.csv")
if not cache.exists():
    yf.download(tick + ["SPY"], start="2017-01-01", auto_adjust=True, progress=False)["Close"].to_csv(cache)
px = pd.read_csv(cache, index_col=0, parse_dates=True)
df = forward_excess_returns(df, px)

print(f"{len(docs)} companies, {len(df)} year-over-year 10-K pairs ({df['filed'].min()} to {df['filed'].max()})")
print(f"Risk-factor similarity: mean {df['similarity'].mean():.3f}, min {df['similarity'].min():.3f}, max {df['similarity'].max():.3f}")
print(f"Median length change: {df['length_change'].median():+.1%}")

res = {}
for h in ["excess_63d", "excess_126d", "excess_252d"]:
    d, summ, test = tercile_test(df, h)
    res[h] = (summ, test)
    print(f"\n{h}: excess return vs SPY by similarity tercile (ranked within filing year)\n" + summ.round(4).to_string())
    print("  high − low = {high_minus_low:+.2%}, t = {t_stat:.2f}, p = {p_value:.3f}; slope per +0.1 similarity {slope_per_tenth:+.2%} (p {slope_p:.3f}), n = {n}".format(**test))

big = df.sort_values("similarity").head(8)
print("\nBiggest rewrites and the terms that were added")
rows = []
for i, r in big.iterrows():
    terms = new_terms(df, i)
    rows.append({"ticker": r["ticker"], "filed": r["filed"], "similarity": round(r["similarity"], 3), "added terms": ", ".join(terms)})
    print(f"  {r['ticker']:5s} {r['filed']}  sim {r['similarity']:.3f}  + {', '.join(terms)}")
yr = df.assign(year=pd.to_datetime(df["filed"]).dt.year).groupby("year")["similarity"].mean()
print("\nAverage similarity by filing year (lower = more rewriting)\n" + yr.round(3).to_string())

with pd.ExcelWriter("output/lazy_prices_results.xlsx", engine="openpyxl") as xw:
    df.drop(columns=["_vec"]).to_excel(xw, sheet_name="Filing pairs", index=False)
    for h, (summ, test) in res.items():
        summ.assign(**{k: v for k, v in test.items()}).to_excel(xw, sheet_name=f"Terciles {h}")
    pd.DataFrame(rows).to_excel(xw, sheet_name="Biggest rewrites", index=False)
    yr.to_frame("avg similarity").to_excel(xw, sheet_name="By year")

fig, ax = plt.subplots(1, 2, figsize=(11, 4))
ax[0].plot(yr.index, yr.values, "o-", color="#1F3864"); ax[0].set_title("Avg YoY similarity of 10-K risk factors"); ax[0].set_ylabel("cosine similarity"); ax[0].set_xlabel("10-K filing year")
summ = res["excess_252d"][0]
ax[1].bar(summ.index.astype(str), summ["mean"] * 100, color=["#C00000", "#7F7F7F", "#548235"])
ax[1].set_title("Next-12-month return vs SPY by similarity tercile"); ax[1].set_ylabel("mean excess return (%)"); ax[1].set_xlabel("similarity tercile (ranked within filing year)")
fig.tight_layout(); fig.savefig("output/lazy_prices.png", dpi=150)
print("\nWrote output/lazy_prices_results.xlsx and output/lazy_prices.png")

# Lazy Prices: NLP on 10-K Risk Factors

Measures how much 60 large-cap companies rewrite the Risk Factors section of their 10-K each year, using SEC EDGAR filings and TF-IDF text similarity, and tests whether those rewrites predict stock returns.

## Why it matters
*Lazy Prices* (Cohen, Malloy & Nguyen, *Journal of Finance*, 2020) found that most 10-Ks barely change from one year to the next, and that firms which *do* change their language go on to underperform. Investors seemed slow to read the edits. For an analyst this is a cheap, systematic way to spot companies whose risk profile is shifting before it shows up in the numbers. It is also a working example of using unstructured text from regulatory filings as an alpha or risk signal.

## Key results
From the run on 2026-11-27, using filings already downloaded by `fetch.py`:

- **Universe:** 60 companies, 238 year-over-year pairs of Risk Factors sections, filed 2020-12-17 to 2026-11-17. Two pairs with similarity below 0.4 were dropped as section-extraction failures.
- **Similarity:** mean cosine similarity was 0.828 (min 0.483, max 0.972). The median section got 2.0% longer each year.
- **Rewriting tracks real events:** average similarity fell from 0.865 for 2020 filings to 0.794 in 2021, when companies added COVID, supply-chain and inflation language. It recovered to 0.880 by 2026.
- **The biggest rewrites matched real corporate events:** FedEx's network reorganization plan (2023, similarity 0.483), Target adding "inventory shrink" (2023), and S&P Global adding Commodity Insights, IHS Markit and military-conflict risk after its merger and the war in Ukraine (2023).
- **No significant return effect in this sample.** "Non-changers minus changers" (top vs bottom similarity tercile, ranked within each filing year) returned:

| Horizon (excess return vs SPY) | High − Low | t-stat | p-value | n |
|---|---|---|---|---|
| 3 months | +0.19% | 0.08 | 0.935 | 231 |
| 6 months | +1.52% | 0.52 | 0.603 | 228 |
| 12 months | −2.04% | −0.36 | 0.721 | 191 |

The paper found the effect mostly in smaller, less-followed stocks. A sample of 60 heavily covered mega-caps over six years is too small, and these stocks are priced too efficiently, to show it. This null result is the honest finding.

![Similarity by year and returns by tercile](output/lazy_prices.png)

## Methodology
1. **Data:** `fetch.py` looks up each company's CIK ([SEC ticker map](https://www.sec.gov/files/company_tickers.json)), lists its filings via the [EDGAR submissions API](https://www.sec.gov/edgar/sec-api-documentation), and downloads the primary document of each 10-K from the past ~7 years.
2. **Section extraction:** the code strips the HTML and takes the longest span from "Item 1A" to "Item 1B", "Item 1C" or "Item 2". This skips the table of contents. 292 sections were usable.
3. **Text features:** a TF-IDF matrix (unigrams and bigrams, sublinear TF, English stop words removed) is fit on all sections.
4. **Change measure:** cosine similarity between each company's consecutive filings, where 1 means identical. The terms whose TF-IDF weight rose the most show what was added.
5. **Returns:** buy on the trading day after the filing. Measure 63-, 126- and 252-trading-day returns minus SPY (prices from Yahoo Finance via `yfinance`).
6. **Test:** within each filing year, rank pairs into similarity terciles. Compare the top and bottom terciles with a Welch t-test, and regress excess return on similarity.

## Project structure
```
fetch.py            download 10-Ks from EDGAR and extract Item 1A (cached in data/)
run.py              similarity, return tests, Excel + chart output
nlp/edgar.py        EDGAR API client and section extraction
nlp/analysis.py     TF-IDF similarity, forward returns, tercile test, added-term extraction
tests/test_nlp.py   section extraction, HTML cleaning, similarity sanity checks
output/             lazy_prices_results.xlsx (filing pairs, terciles, biggest rewrites, by-year) and lazy_prices.png
```

## How to run
```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python fetch.py   # ~5 minutes; downloads filings into data/
python run.py     # writes output/lazy_prices_results.xlsx and output/lazy_prices.png
pytest -q         # 3 tests
```

## Tech stack
Python 3.11+, pandas, NumPy, scikit-learn (TF-IDF), SciPy (t-tests), requests (SEC EDGAR API), yfinance, matplotlib, openpyxl.

## Limitations and next steps
- Some extracted spans run past Item 1A, so names and dates show up among the "added terms".
- The portfolios are equal-weighted, with no transaction costs. 60 stocks gives small terciles (about 65–78 filings each).
- Next steps: a broader universe including small caps, the paper's other similarity measures (Jaccard, minimum edit distance), and full-10-K and 10-Q comparisons.

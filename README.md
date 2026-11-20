# Lazy Prices: NLP on 10-K Risk Factors

Replicates the idea in *Lazy Prices* (Cohen, Malloy & Nguyen, Journal of Finance 2020) on a 60-stock large-cap universe: when a company rewrites its 10-K risk factors, is the market slow to price that news?

**Pipeline**
1. `fetch.py`: downloads ~7 years of 10-K filings for 60 large caps straight from SEC EDGAR (submissions API → primary document) and extracts the Item 1A "Risk Factors" section (the longest Item 1A → Item 1B/1C/2 span, which skips the table of contents). 292 usable sections.
2. NLP: TF-IDF (unigrams + bigrams, sublinear TF, stop words removed) fit across all sections; year-over-year **cosine similarity** for each company's consecutive filings (238 pairs, 2020–2026). The terms whose weight rose most show *what* was added.
3. Returns: buy the day after filing, measure 3-, 6- and 12-month returns in excess of SPY; rank filings into similarity terciles within each filing year; Welch t-test of non-changers minus changers, plus a slope regression.

```bash
pip install -r requirements.txt
python fetch.py   # ~5 min, cached in data/
python run.py     # writes output/lazy_prices_results.xlsx and output/lazy_prices.png
pytest -q         # 3 tests (section extraction, HTML cleaning, similarity sanity)
```

## Results
- Average risk-factor similarity dipped from 0.865 (2020 filings) to 0.794 in 2021, when firms added COVID, supply-chain and inflation language, then drifted back up to 0.880 in 2026.
- The biggest rewrites match real events: Target added "inventory shrink" (2023), S&P Global added Commodity Insights/IHS Markit and military-conflict risk after the merger and Ukraine (2023), FedEx reorganized around its network plan (2023).
- **No significant return effect in this sample**: non-changers minus changers was +1.5% over 6 months (t = 0.52) and −2.0% over 12 months (t = −0.36). That is consistent with the original paper finding the effect mostly in smaller, less-followed stocks; 60 heavily covered mega-caps over 6 years is too small and too efficient to show it.

**Limitations:** some extracted spans run past Item 1A (names and dates appear among "added terms"); 2 pairs below 0.4 similarity were extraction failures and are dropped; equal-weighted, no transaction costs.

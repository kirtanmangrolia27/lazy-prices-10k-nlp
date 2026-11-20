# Lazy Prices (10-K NLP) – study guide

**Idea:** companies change their annual-report language when something real changes, but most investors don't read 200-page 10-Ks year over year. If the market is "lazy", firms that quietly rewrite their risk factors should underperform later. The original paper found a long-short return of up to ~22% a year, mostly in smaller firms.

**How the text becomes a number**
- *TF-IDF:* each document becomes a vector of word weights; common words across all filings get down-weighted, distinctive ones up-weighted.
- *Cosine similarity:* the angle between this year's and last year's vector. 1.0 = identical, lower = more rewriting.
- *Added terms:* the words whose weight rose most, which tells you what changed (e.g. Target's "inventory shrink" in 2023).

**Testing it properly**
- Enter the day *after* the filing (no look-ahead).
- Compare to SPY (excess return) so the market's move doesn't drive the result.
- Rank within each year, because everyone rewrote in 2021 (COVID).
- Use t-stats; with 230 observations a 2% difference is noise.

**Talking points**
- The text features clearly capture real events (COVID, inflation, M&A, war) but don't predict mega-cap returns here, which I report honestly, along with *why* (efficient, heavily covered names; small sample).
- Next steps: extend to small caps (Russell 2000), use the Loughran-McDonald finance sentiment dictionary or FinBERT, and run a proper long-short portfolio with costs.

**Likely questions:** Why not just count negative words? (Generic dictionaries misclassify finance words like "liability".) What's the risk of data-mining? (Fixed hypothesis from published research, no parameter tuning.)

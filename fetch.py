import sys
from nlp.edgar import fetch_sections
TICKERS = ["AAPL","MSFT","AMZN","GOOGL","META","NVDA","JPM","BAC","WFC","C","GS","MS","XOM","CVX","JNJ","PFE","MRK","ABBV","KO","PEP",
           "PG","WMT","TGT","HD","LOW","MCD","NKE","DIS","NFLX","T","VZ","INTC","CSCO","ORCL","IBM","CAT","DE","BA","LMT","GE",
           "UNP","UPS","FDX","F","GM","AMGN","GILD","CVS","UNH","MMM","HON","SBUX","COST","ADBE","CRM","QCOM","TXN","AXP","BLK","SPGI"]
ok = 0
for t in TICKERS:
    try:
        rows = fetch_sections(t); good = sum(len(r["risk_factors"]) > 5000 for r in rows); ok += good
        print(t, len(rows), good, flush=True)
    except Exception as e:
        print(t, "ERR", str(e)[:80], flush=True)
print("usable sections:", ok)

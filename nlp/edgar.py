"""Download 10-K filings from SEC EDGAR and extract the Item 1A Risk Factors section."""
import json, re, time
from html import unescape
from pathlib import Path
import requests

UA = {"User-Agent": "lazy-prices-student-project contact@example.org"}
DATA = Path(__file__).resolve().parent.parent / "data"
DATA.mkdir(exist_ok=True)


def _get(url, as_json=False):
    r = requests.get(url, headers=UA, timeout=60); r.raise_for_status(); time.sleep(0.12)
    return r.json() if as_json else r.text


def cik_map():
    p = DATA / "company_tickers.json"
    if not p.exists():
        p.write_text(json.dumps(_get("https://www.sec.gov/files/company_tickers.json", True)))
    return {v["ticker"]: f"{int(v['cik_str']):010d}" for v in json.loads(p.read_text()).values()}


def ten_k_list(ticker, n=7):
    cik = cik_map()[ticker]
    sub = _get(f"https://data.sec.gov/submissions/CIK{cik}.json", True)["filings"]["recent"]
    out = [(sub["filingDate"][i], sub["accessionNumber"][i].replace("-", ""), sub["primaryDocument"][i])
           for i, f in enumerate(sub["form"]) if f == "10-K"]
    return cik, out[:n]


def html_to_text(h):
    h = re.sub(r"(?is)<(script|style).*?</\1>", " ", h)
    h = re.sub(r"(?is)<ix:header>.*?</ix:header>", " ", h)
    t = unescape(re.sub(r"<[^>]+>", " ", h))
    return re.sub(r"\s+", " ", t)


def risk_factors(text):
    """Item 1A text: the longest span between an 'Item 1A' heading and the next 'Item 1B'/'Item 2' heading
    (the longest match skips the table of contents)."""
    starts = [m.start() for m in re.finditer(r"(?i)item\s*1a\.?\s*[\-–—:.]?\s*risk\s+factors", text)]
    best = ""
    for s in starts:
        m = re.search(r"(?i)item\s*1b\.?\s*[\-–—:.]?\s*unresolved|item\s*1c\.?\s*[\-–—:.]?\s*cybersecurity|item\s*2\.?\s*[\-–—:.]?\s*properties", text[s + 200:])
        seg = text[s: s + 200 + m.start()] if m else ""
        if len(seg) > len(best):
            best = seg
    return best


def fetch_sections(ticker, n=7):
    cache = DATA / f"rf_{ticker}.json"
    if cache.exists():
        return json.loads(cache.read_text())
    cik, filings = ten_k_list(ticker, n)
    rows = []
    for date, acc, doc in filings:
        txt = html_to_text(_get(f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{acc}/{doc}"))
        rows.append({"filed": date, "risk_factors": risk_factors(txt)})
    cache.write_text(json.dumps(rows))
    return rows

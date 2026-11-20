from nlp.edgar import risk_factors, html_to_text
from nlp.analysis import pair_similarities

def test_risk_factor_extraction_skips_table_of_contents():
    body = "Item 1A. Risk Factors 12 Item 1B. Unresolved 20 " + "x " * 10 + "Item 1A. Risk Factors " + "We face competition. " * 400 + "Item 1B. Unresolved Staff Comments None"
    rf = risk_factors(body)
    assert rf.startswith("Item 1A") and "competition" in rf and len(rf) > 5000

def test_html_to_text():
    assert html_to_text("<p>Risk&nbsp;<b>Factors</b></p><script>x()</script>").strip() == "Risk Factors"

def test_identical_filings_have_similarity_one_and_changes_lower():
    base = " ".join(f"risk{i} supply demand rates competition regulation" for i in range(1200))
    changed = base.replace("competition", "tariffs pandemic litigation")
    docs = {"A": [{"filed": "2023-02-01", "risk_factors": base}, {"filed": "2024-02-01", "risk_factors": base}],
            "B": [{"filed": "2023-02-01", "risk_factors": base}, {"filed": "2024-02-01", "risk_factors": changed}]}
    df = pair_similarities(docs).set_index("ticker")
    assert abs(df.loc["A", "similarity"] - 1) < 1e-9 and df.loc["B", "similarity"] < 0.99

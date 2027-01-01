"""Keep public claims tied to the archived outputs, not the current extractor."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
PAGE = (SITE / "index.html").read_text(encoding="utf-8")


def report(name):
    return json.loads((ROOT / "docs" / "benchmarks" / name).read_text(encoding="utf-8"))


def test_static_site_has_no_note_submission_or_api():
    assert {item.name for item in SITE.iterdir()} == {".nojekyll", "index.html", "style.css"}
    assert "default-src 'none'" in PAGE
    assert not re.search(r"<(script|form|textarea|iframe)\b|localhost|127\.0\.0\.1", PAGE, re.I)
    assert re.findall(r"<input\b[^>]*type=\"([^\"]+)\"", PAGE) == ["radio"] * 4
    assert "Not for patient care" in PAGE
    for link in re.findall(r'href="https://github.com/ai-xps/clinical-nlp/blob/main/([^"]+)"', PAGE):
        assert (ROOT / link).is_file()


def test_examples_and_scores_match_frozen_runs():
    failures = {row["note_id"]: row for row in report("eval_v2.json")["rules_failures"]}
    excerpts = re.findall(r"(SYN-V2-\d+).*?<blockquote>(.*?)</blockquote>", PAGE, re.S)
    assert len(excerpts) == 4
    for note_id, excerpt in excerpts:
        assert re.sub(r"</?mark>", "", excerpt) in failures[note_id]["text"]
    rules = report("eval_v3.json")["all"]["exact_span"]
    hybrid = report("eval_v3_local_llm.json")["metrics"]["exact_span"]
    for result in (rules, hybrid):
        assert str(result["f1"]) in PAGE
        assert f"{result['tp']} correct · {result['fp']} false positives" in PAGE
    assert f"{hybrid['fp'] - rules['fp']} more false positives" in PAGE

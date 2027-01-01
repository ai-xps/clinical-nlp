import json
import re
import shutil
import subprocess
from collections import Counter
from pathlib import Path

import pytest
from pydantic import ValidationError

from clinical_nlp.corpus.v1_builder import build_v1_notes
from clinical_nlp.eval.agreement import Label, Response, Sheet, compare, exercise, select_training_notes
from clinical_nlp.io import write_jsonl
from scripts.annotation import read_sheet, render, run

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = (ROOT / "scripts" / "reader.html").read_text(encoding="utf-8")


@pytest.fixture(scope="module")
def notes():
    return build_v1_notes()


@pytest.fixture(scope="module")
def pack(notes):
    return exercise(notes, "test guide")


def empty_sheet(pack, reader):
    return Sheet(pack=pack["pack"], reader=reader, responses=[
        Response(case=item["case"], labels=[], done=True) for item in pack["cases"]
    ])


def label(assertion="present"):
    return Label(start=0, end=1, entity_type="finding", assertion=assertion, temporality="current", experiencer="patient")


def test_selection_is_balanced_blind_and_stable(notes, pack):
    selected = select_training_notes(notes)
    assert {n.split for n in selected} == {"train"}
    assert len({n.family_id for n in selected}) == 40
    assert Counter(n.family_id.split("-")[1] for n in selected) == {f"{i:02d}": 2 for i in range(1, 21)}
    assert exercise(list(reversed(notes)), "test guide") == pack
    assert exercise(notes, "changed guide")["pack"] != pack["pack"]
    assert exercise([n.model_copy(update={"mentions": []}) for n in notes], "test guide") == pack
    assert all(set(row) == {"case", "text"} for row in pack["cases"])
    for reader in "AB":
        html = render(TEMPLATE, pack, reader)
        assert all(term not in html for term in ("SYN-V1-", "mention_id", "family_id", "model_name", "synthetic_subject_id"))
        assert "default-src 'none'" in html
        assert not re.search(r"fetch\(|XMLHttpRequest|localStorage|https?://", html)
    assert "</script><script>alert" not in render(TEMPLATE, {"text": "</script><script>alert"}, "A")


def test_empty_is_not_perfect_and_unfinished_is_not_empty(pack):
    a, b = empty_sheet(pack, "A"), empty_sheet(pack, "B")
    result = compare(pack, a, b)
    assert result["joint_context_f1"] is result["typed_span_f1"] is None
    assert result["on_matched_typed_spans_only"]["assertion"]["kappa"] is None
    with pytest.raises(ValueError, match="reader B"):
        compare(pack, a, a)
    with pytest.raises(ValueError, match="current exercise"):
        compare(pack, a, b.model_copy(update={"pack": "stale"}))
    b.responses[0].done = False
    with pytest.raises(ValueError, match="unfinished"):
        compare(pack, a, b)
    b.responses[0] = b.responses[1]
    with pytest.raises(ValueError, match="exactly one"):
        compare(pack, a, b)


def test_unmatched_and_context_disagreements_are_both_visible(pack):
    a, b = empty_sheet(pack, "A"), empty_sheet(pack, "B")
    for i, (x, y) in enumerate([("present", "present"), ("absent", "absent"), ("absent", "present")]):
        a.responses[i].labels = [label(x)]
        b.responses[i].labels = [label(y)]
    a.responses[3].labels = [label()]
    report = compare(pack, a, b)
    assert report["typed_span_f1"] == 0.8571
    assert report["joint_context_f1"] == 0.5714
    assert report["cases_to_adjudicate"] == ["C03", "C04"]
    assert report["differences"][1]["B"] is None
    assert report["on_matched_typed_spans_only"]["assertion"] == {"paired": 3, "same": 2, "fraction": 0.6667, "kappa": 0.4}
    assert report["on_matched_typed_spans_only"]["temporality"]["kappa"] is None
    assert report["independence_verified"] is False
    assert all(row["text"] not in json.dumps(report) for row in pack["cases"])
    b.responses[3].labels = [label().model_copy(update={"entity_type": "symptom"})]
    assert compare(pack, a, b)["matched_typed_spans"] == 3


def test_refuse_invalid_offsets_duplicate_spans_and_free_text(pack, tmp_path):
    a, b = empty_sheet(pack, "A"), empty_sheet(pack, "B")
    for labels in [[label(), label()], [label().model_copy(update={"end": 9999})], [label().model_copy(update={"start": 2})]]:
        b.responses[0].labels = labels
        with pytest.raises(ValueError, match="invalid or duplicate"):
            compare(pack, a, b)
    with pytest.raises(ValidationError):
        Label.model_validate({**label().model_dump(), "start": False})
    path = tmp_path / "reader-A.json"
    path.write_text(json.dumps({**a.model_dump(), "notes": "private comment"}), encoding="utf-8")
    with pytest.raises(ValueError, match="Invalid response") as error:
        read_sheet(path)
    assert "private comment" not in str(error.value)


def test_prepare_compare_and_audit_are_local_only(tmp_path, notes):
    folder = tmp_path / "data" / "synthetic" / "notes-v1.0"
    write_jsonl(folder / "notes.jsonl", [n.model_dump() for n in notes])
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts" / "reader.html").write_text(TEMPLATE, encoding="utf-8")
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "ANNOTATION_GUIDE.md").write_text("guide", encoding="utf-8")
    out = run(tmp_path, "prepare")
    assert sorted(p.name for p in out.iterdir()) == ["guide.md", "reader-A.html", "reader-B.html"]
    for reader in "AB":
        sheet = empty_sheet(exercise(notes, "guide"), reader)
        (out / f"reader-{reader}.json").write_text(sheet.model_dump_json(), encoding="utf-8")
    result = run(tmp_path, "compare")
    report = json.loads(result.read_text(encoding="utf-8"))
    assert report["n_cases"] == 40
    events = json.loads((tmp_path / "audit_trail.json").read_text(encoding="utf-8"))
    assert [e["action"] for e in events] == ["annotation_prepare", "annotation_compare"]
    assert events[-1]["response_hashes"] == report["response_hashes"]
    (tmp_path / "docs" / "ANNOTATION_GUIDE.md").write_text("revised", encoding="utf-8")
    with pytest.raises(ValueError, match="current exercise"):
        run(tmp_path, "compare")
    events = json.loads((tmp_path / "audit_trail.json").read_text(encoding="utf-8"))
    assert events[-1]["status"] == "rejected"
    assert list(out.glob("agreement-*.json")) == [result]
    (folder / "notes.jsonl").write_text("unknown input", encoding="utf-8")
    with pytest.raises(ValueError, match="Invalid source corpus") as error:
        run(tmp_path, "prepare")
    assert "unknown input" not in str(error.value)
    write_jsonl(folder / "notes.jsonl", [notes[0].model_dump()])
    with pytest.raises(ValueError, match="unchanged"):
        run(tmp_path, "prepare")


@pytest.mark.skipif(not shutil.which("node"), reason="Optional Node runtime needed for offline page test")
def test_offline_reader_javascript(pack):
    # Exercise the embedded script in a local DOM stub; no browser or network.
    html = render(TEMPLATE, pack, "A")
    script = html.split("<script>")[1].split("</script>")[0]
    data = html.split('id="exercise">')[1].split("</script>")[0]
    harness = (ROOT / "tests" / "reader_harness.js").read_text(encoding="utf-8")
    code = harness.replace('"__READER_DATA__"', json.dumps(data)).replace("/* READER_SCRIPT */", script)
    subprocess.run(["node", "-"], input=code, text=True, encoding="utf-8", check=True, timeout=10)

from clinical_nlp.tokenize import tokenize


def test_tokenizer_preserves_offsets() -> None:
    text = "Held-out handover: CP to L arm."
    tokens = tokenize(text)
    assert tokens
    for token in tokens:
        assert text[token.start_char : token.end_char] == token.text
    surfaces = [token.text for token in tokens]
    assert "CP" in surfaces
    assert "L" in surfaces
    assert "arm" in surfaces


def test_tokenizer_keeps_complaint_shorthand() -> None:
    text = "c/o chest pain since 14:00 in the fiction."
    tokens = tokenize(text)
    assert tokens[0].text.lower() == "c/o"
    assert text[tokens[0].start_char : tokens[0].end_char] == "c/o"

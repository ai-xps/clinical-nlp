from clinical_nlp.perceptron import AveragedPerceptron


def test_perceptron_learns_negation_cue() -> None:
    model = AveragedPerceptron(epochs=12)
    model.fit(
        [
            (["LEFT=denies", "CUE=ABSENT"], "absent"),
            (["LEFT=no", "CUE=ABSENT"], "absent"),
            (["LEFT=reports"], "present"),
            (["LEFT=has"], "present"),
        ]
    )
    label, confidence = model.predict(["LEFT=denies", "CUE=ABSENT"])
    assert label == "absent"
    assert 0.0 < confidence <= 1.0

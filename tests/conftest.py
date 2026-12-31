from pathlib import Path

import pytest

from clinical_nlp.extract.classical import train_classical
from clinical_nlp.io import read_notes

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="session")
def corpus_notes():
    return read_notes(ROOT / "data" / "synthetic" / "notes-v0.1" / "notes.jsonl")


@pytest.fixture(scope="session")
def classical_model(corpus_notes):
    train = [note for note in corpus_notes if note.split == "train"]
    dev = [note for note in corpus_notes if note.split == "dev"]
    return train_classical(train, dev)

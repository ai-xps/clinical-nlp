import pytest

from clinical_nlp.extract.rules import extract_mentions
from clinical_nlp.profiles.registry import ProfileError, get_profile


def test_human_profile_is_registered() -> None:
    profile = get_profile("human")
    assert profile.subject_kind == "human"


def test_veterinary_profile_fails_closed() -> None:
    with pytest.raises(ProfileError):
        get_profile("veterinary")
    with pytest.raises(ProfileError):
        extract_mentions("chest pain", "SYN-NOTE-001", profile="veterinary")

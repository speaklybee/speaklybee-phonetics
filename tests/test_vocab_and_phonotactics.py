"""🧪 Unit tests for canonical 45-phoneme vocabulary, natural classes, and Dutch phonotactics."""

from __future__ import annotations

import sys

import speaklybee_phonetics as sp
from speaklybee_phonetics import (
    CANONICAL_VOCAB,
    CANONICAL_VOCAB_SET,
    CODA_CLUSTER_INVENTORY,
    CONSONANTS,
    FINAL_C_APPENDS,
    GLIDES,
    GOOGLE_TTS_IPA_MAP,
    HIGH_CONFUSION_CLUSTER_WEIGHTS,
    LIQUIDS,
    NASALS,
    OBSTRUENTS,
    ONSET_CLUSTER_INVENTORY,
    ONSET_TRICLUSTER_INVENTORY,
    PHONEME_TO_GRAPHEME,
    PHONETIC_CONFUSIONS,
    SCHWA,
    SIBILANTS,
    SONORANTS,
    UNASP_VOICING_STOP_MAP,
    VOWELS,
    get_phoneme_category,
)


def test_canonical_vocab_counts_and_ipa_g() -> None:
    """🧪 Verify exact 22 vowels, 23 consonants (U+0261 'ɡ' only), and 45 sorted tokens."""
    assert len(VOWELS) == 22
    assert len(CONSONANTS) == 23
    assert "ɡ" in CONSONANTS
    assert "g" not in CONSONANTS
    assert "g" not in CANONICAL_VOCAB_SET
    assert VOWELS.isdisjoint(CONSONANTS)
    assert len(CANONICAL_VOCAB) == 45
    assert len(CANONICAL_VOCAB_SET) == 45
    assert CANONICAL_VOCAB == tuple(sorted(VOWELS | CONSONANTS))
    assert SCHWA == "ə"
    assert SCHWA in VOWELS


def test_natural_classes_and_get_phoneme_category() -> None:
    """🧪 Verify consonant natural class partition and category helper."""
    assert SONORANTS == (LIQUIDS | NASALS | GLIDES)
    assert OBSTRUENTS == (CONSONANTS - SIBILANTS - SONORANTS)
    assert (SIBILANTS | SONORANTS | OBSTRUENTS) == CONSONANTS
    assert SIBILANTS.isdisjoint(SONORANTS)
    assert SIBILANTS.isdisjoint(OBSTRUENTS)
    assert SONORANTS.isdisjoint(OBSTRUENTS)

    assert get_phoneme_category("ə") == "schwa"
    assert get_phoneme_category("aː") == "vowel"
    assert get_phoneme_category("s") == "sibilant"
    assert get_phoneme_category("r") == "liquid"
    assert get_phoneme_category("ŋ") == "nasal"
    assert get_phoneme_category("ʋ") == "glide"
    assert get_phoneme_category("ɡ") == "obstruent"
    assert get_phoneme_category("?") == "unknown"


def test_phonetic_confusions_closed_under_vocab() -> None:
    """🧪 Verify PHONETIC_CONFUSIONS keys match CANONICAL_VOCAB_SET and values stay in-vocab."""
    assert set(PHONETIC_CONFUSIONS.keys()) == CANONICAL_VOCAB_SET
    for phoneme, confusions in PHONETIC_CONFUSIONS.items():
        assert len(confusions) > 0
        assert set(confusions) <= CANONICAL_VOCAB_SET
        assert phoneme not in confusions


def test_grapheme_and_google_tts_maps() -> None:
    """🧪 Verify PHONEME_TO_GRAPHEME and GOOGLE_TTS_IPA_MAP keys stay in vocab plus 'tʲ'."""
    allowed_keys = CANONICAL_VOCAB_SET | {"tʲ"}
    assert set(PHONEME_TO_GRAPHEME.keys()) == allowed_keys
    assert PHONEME_TO_GRAPHEME["tʲ"] == "tj"
    assert len(GOOGLE_TTS_IPA_MAP) == 9
    assert set(GOOGLE_TTS_IPA_MAP.keys()) <= allowed_keys
    assert GOOGLE_TTS_IPA_MAP["tʲ"] == "tj"


def test_cluster_inventories_and_stop_maps() -> None:
    """🧪 Verify all cluster inventories, appends, weights, and stop maps use canonical consonants."""
    for c1, c2 in ONSET_CLUSTER_INVENTORY:
        assert {c1, c2} <= CONSONANTS
    for c1, c2, c3 in ONSET_TRICLUSTER_INVENTORY:
        assert {c1, c2, c3} <= CONSONANTS
    for c1, c2 in CODA_CLUSTER_INVENTORY:
        assert {c1, c2} <= CONSONANTS
    assert set(FINAL_C_APPENDS) <= CONSONANTS
    assert set(UNASP_VOICING_STOP_MAP.keys()) <= CONSONANTS
    assert set(UNASP_VOICING_STOP_MAP.values()) <= CONSONANTS
    for cluster, weight in HIGH_CONFUSION_CLUSTER_WEIGHTS.items():
        assert set(cluster) <= CONSONANTS
        assert weight > 0.0


def test_zero_third_party_runtime_imports() -> None:
    """🧪 Verify importing speaklybee_phonetics does not pull numpy, torch, or pandas."""
    assert hasattr(sp, "CANONICAL_VOCAB")
    for forbidden in ("numpy", "torch", "pandas"):
        assert forbidden not in sys.modules

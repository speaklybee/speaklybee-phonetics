"""🧪 Unit tests for canonical Dutch `espeak-ng` G2P normalization and parallel caching."""

from __future__ import annotations

import itertools
import subprocess
from unittest.mock import patch

from speaklybee_phonetics.g2p import (
    CANONICAL_G2P_OVERRIDES,
    PHONEME_MAP,
    build_g2p_cache,
    get_phonemes,
    normalize_espeak_ipa,
)
from speaklybee_phonetics.vocab import CANONICAL_VOCAB_SET


def test_canonical_and_extra_overrides() -> None:
    """🧪 Verify base Dutch overrides ('een', 'restaurant', 'oh'), 'één', and extra_overrides."""
    assert get_phonemes("een") == ["ə", "n"]
    assert get_phonemes("EEN") == ["ə", "n"]
    assert get_phonemes("één") == ["eː", "n"]
    assert get_phonemes("restaurant") == list(CANONICAL_G2P_OVERRIDES["restaurant"])
    assert get_phonemes("oh") == ["oː"]

    extra = {"sarah": ("s", "aː", "r", "aː")}
    assert get_phonemes("sarah", extra_overrides=extra) == ["s", "aː", "r", "aː"]
    cache = build_g2p_cache(["een", "sarah", "oh"], extra_overrides=extra)
    assert cache["een"] == ["ə", "n"]
    assert cache["sarah"] == ["s", "aː", "r", "aː"]
    assert cache["oh"] == ["oː"]


def test_normalize_espeak_ipa_rules() -> None:
    """🧪 Verify multi-token splits, glide folding, duplicate 'r', removals, and OOV rejection."""
    # Multi-token splits with spaces ("eː d", "i s") checked before inner whitespace split.
    assert normalize_espeak_ipa("b_ˈeː d_ə_n") == ["b", "eː", "d", "ə", "n"]
    assert normalize_espeak_ipa("m_ˈi s") == ["m", "i", "s"]

    # -aai / -ooi / -oei folding to + "j"
    assert normalize_espeak_ipa("h_ˈaː_i") == ["h", "aː", "j"]
    assert normalize_espeak_ipa("m_ˈoː_i") == ["m", "oː", "j"]
    assert normalize_espeak_ipa("k_ˈu_i") == ["k", "u", "j"]
    assert normalize_espeak_ipa("h_aːi") == ["h", "aː", "j"]

    # Glottal stop "ʔ" and inline language tags "(en)", "(nl)" removal
    assert normalize_espeak_ipa("(en)_ʔ_k_ˈɑ_t_(nl)") == ["k", "ɑ", "t"]

    # ASCII "g" -> IPA U+0261 "ɡ"
    assert normalize_espeak_ipa("g_ˈoː_l") == ["ɡ", "oː", "l"]

    # Duplicate "r" collapse (ɾ_r -> single "r")
    assert normalize_espeak_ipa("d_ʋ_ˈɑ_ɾ_r_ə_l_ə_n") == [
        "d",
        "ʋ",
        "ɑ",
        "r",
        "ə",
        "l",
        "ə",
        "n",
    ]

    # OOV token returns None under strict_vocab=CANONICAL_VOCAB_SET
    assert normalize_espeak_ipa("θ_ɪ_ŋ", strict_vocab=CANONICAL_VOCAB_SET) is None
    assert normalize_espeak_ipa("θ_ɪ_ŋ", strict_vocab=None) == ["θ", "ɪ", "ŋ"]
    assert normalize_espeak_ipa("") is None
    assert PHONEME_MAP["eː d"] == ["eː", "d"]


def test_espeak_rr_and_apostrophe_plurals() -> None:
    """🧪 Verify <rr> words collapse to single 'r' and -'s plurals stay in CANONICAL_VOCAB_SET."""
    for word in ("dwarrelen", "herrie", "scharrelen"):
        phones = get_phonemes(word)
        assert phones is not None
        assert set(phones) <= CANONICAL_VOCAB_SET
        for left, right in itertools.pairwise(phones):
            assert not (left == "r" and right == "r")

    for word in ("auto's", "opa's", "menu's"):
        phones = get_phonemes(word)
        assert phones is not None
        assert phones[-1] == "s"
        assert set(phones) <= CANONICAL_VOCAB_SET


def test_build_g2p_cache_parallel_and_mismatch_fallback() -> None:
    """🧪 Verify parallel ThreadPoolExecutor batching and line-mismatch fallback to get_phonemes."""
    words = [
        "huis",
        "boom",
        "vis",
        "straat",
        "bloem",
        "school",
        "dwarrelen",
        "herrie",
        "een",
        "auto's",
    ]
    cache = build_g2p_cache(words, chunk_size=4, max_workers=4)
    assert set(cache.keys()) == set(words)
    for word, phones in cache.items():
        assert phones is not None
        assert set(phones) <= CANONICAL_VOCAB_SET
        assert phones == get_phonemes(word)

    # Simulate a chunk line-count mismatch so _run_espeak_chunk falls back to per-word get_phonemes.
    real_run = subprocess.run
    call_count = 0

    def _mock_run(*args, **kwargs):
        nonlocal call_count
        call_count += 1
        if "input" in kwargs and kwargs["input"] is not None:
            return subprocess.CompletedProcess(
                args=args[0],
                returncode=0,
                stdout="h_ˈœy_s\n",  # Only 1 line for a 2-word chunk!
                stderr="",
            )
        return real_run(*args, **kwargs)

    with patch("speaklybee_phonetics.g2p.subprocess.run", side_effect=_mock_run):
        fallback_cache = build_g2p_cache(["huis", "boom"], chunk_size=2, max_workers=1)

    assert call_count == 3  # 1 failed batch + 2 per-word fallback calls
    assert fallback_cache["huis"] == get_phonemes("huis")
    assert fallback_cache["boom"] == get_phonemes("boom")

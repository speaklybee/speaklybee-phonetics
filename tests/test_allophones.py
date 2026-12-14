"""🧪 Unit tests for CGN mapping, optional `-ən`, NW alignment, and Dutch allophone reconciliation."""

from __future__ import annotations

from unittest.mock import patch

from speaklybee_phonetics.allophones import (
    CGN_SAMPA_TO_IPA,
    align_phoneme_sequences,
    are_dutch_allophones_equivalent,
    is_dutch_allophone_slot_equivalent,
    map_cgn_phones_to_ipa,
    reconcile_allophones_to_target,
    reconcile_corpus_transcripts,
    reconcile_optional_schwa_n,
)
from speaklybee_phonetics.vocab import CANONICAL_VOCAB_SET


def test_reconcile_optional_schwa_n_str_and_int() -> None:
    """🧪 Verify optional word-final /n/ reconciliation for both str and int token lists."""
    # String sequences
    target_str = ["l", "oː", "p", "ə", "n"]
    spoken_str = ["l", "oː", "p", "ə"]
    assert reconcile_optional_schwa_n(target_str, spoken_str) == target_str
    assert spoken_str == ["l", "oː", "p", "ə"]  # Original list is not mutated

    # Short words (< min_len) like "een" ["ə", "n"] are not modified
    assert reconcile_optional_schwa_n(["ə", "n"], ["ə"]) == ["ə"]

    # Integer ID sequences
    target_int = [10, 20, 30, 5, 12]
    spoken_int = [10, 20, 30, 5]
    assert (
        reconcile_optional_schwa_n(target_int, spoken_int, schwa_token=5, n_token=12)
        == target_int
    )


def test_cgn_sampa_mapping() -> None:
    """🧪 Verify CGN SAMPA -> IPA mapping for SEG intervals and FON string fallback."""
    assert set(CGN_SAMPA_TO_IPA.values()) <= CANONICAL_VOCAB_SET

    phones, reason = map_cgn_phones_to_ipa(["_", "v", "r", "A+", "_"], "")
    assert reason is None
    assert phones == ("v", "r", "ʌʊ")

    # Internal silence rejects as stutter
    phones_stutter, reason_stutter = map_cgn_phones_to_ipa(["k", "_", "ɑ", "t"], "")
    assert phones_stutter is None
    assert reason_stutter == "internal_pause_stutter"

    # Fallback greedy tokenizer on raw_fon
    phones_fon, reason_fon = map_cgn_phones_to_ipa(None, "hY+s")
    assert reason_fon is None
    assert phones_fon == ("h", "œy", "s")


def test_align_phoneme_sequences() -> None:
    """🧪 Verify pure-Python Needleman-Wunsch alignment for strings, ints, and empty inputs."""
    labels, alignment = align_phoneme_sequences(["k", "ɑ", "t"], ["k", "ɑ", "t"])
    assert labels == [1.0, 1.0, 1.0]
    assert alignment == [("MATCH", 0, 0), ("MATCH", 1, 1), ("MATCH", 2, 2)]

    labels_swap, alignment_swap = align_phoneme_sequences(
        ["f", "ɪ", "n", "t", "ə"], ["v", "ɪ", "n", "d", "ə", "n"]
    )
    assert len(labels_swap) == 6
    assert any(op == "SWAP" for op, _, _ in alignment_swap)
    assert any(op == "INSERT" for op, _, _ in alignment_swap)

    # Integer sequences
    labels_int, _ = align_phoneme_sequences([1, 2, 3], [1, 4, 3])
    assert labels_int == [1.0, 0.0, 1.0]

    # Empty sequence handling
    assert align_phoneme_sequences([], ["k", "ɑ", "t"]) == ([0.0, 0.0, 0.0], [])
    assert align_phoneme_sequences(["k"], []) == ([], [])


def test_allophone_equivalence_rules() -> None:
    """🧪 Verify directional and position-aware Dutch allophone equivalence rules."""
    # Directional fricative devoicing: v -> f is canonical everywhere
    assert are_dutch_allophones_equivalent(["f", "r", "ʌʊ"], ["v", "r", "ʌʊ"])
    # Reverse s -> z is NOT canonical without adjacent right word sandhi
    assert not are_dutch_allophones_equivalent(["ɪ", "z"], ["ɪ", "s"])
    assert are_dutch_allophones_equivalent(
        ["ɪ", "z"], ["ɪ", "s"], has_adjacent_right_word=True
    )

    # Velar fricative voicing & glide w/ʋ equivalence
    assert are_dutch_allophones_equivalent(["x", "oː", "d"], ["ɣ", "oː", "d"])
    assert are_dutch_allophones_equivalent(["w", "ɑ", "t"], ["ʋ", "ɑ", "t"])

    # Phonemic contrasts must never be considered equivalent
    assert not are_dutch_allophones_equivalent(
        ["m", "ɑ", "k", "ə", "n"], ["m", "aː", "k", "ə", "n"]
    )
    assert not are_dutch_allophones_equivalent(["b", "oː", "r"], ["b", "u", "r"])
    assert not is_dutch_allophone_slot_equivalent("y", "ɵ", ["b", "y", "r"], 1)
    assert not is_dutch_allophone_slot_equivalent("i", "ɪ", ["v", "i", "s"], 1)
    assert not is_dutch_allophone_slot_equivalent("ɛɪ", "i", ["k", "ɛɪ", "k"], 1)


def test_reconcile_corpus_transcripts_fast_path_and_projection() -> None:
    """🧪 Verify O(1) canonical fast path, vocab guard, lexical preservation, and vetted projection."""
    # O(1) canonical fast path must NOT call align_phoneme_sequences
    with patch(
        "speaklybee_phonetics.allophones.align_phoneme_sequences",
        side_effect=AssertionError("align_phoneme_sequences should not be called"),
    ):
        # vrouw: lexical target preserved over spoken allophone variant
        assert reconcile_corpus_transcripts("v r ʌʊ", "f r ʌʊ ʋ", 1) == (
            "v r ʌʊ",
            "v r ʌʊ",
            1,
        )
        # ort_tag="u" preserves spoken actual_phonemes
        assert reconcile_corpus_transcripts("v r ʌʊ", "b l ɑ", 1, ort_tag="u") == (
            "b l ɑ",
            "b l ɑ",
            1,
        )
        # OOV guard on canonical fast path returns ("", "", 1)
        assert reconcile_corpus_transcripts("v r θ", "v r θ", 1) == ("", "", 1)
        assert reconcile_corpus_transcripts("", "", 1) == ("", "", 1)

    # vinden: [f ɪ n t ə] -> v projects from f, medial d->t stays error -> "v ɪ n t ə"
    assert reconcile_corpus_transcripts("v ɪ n d ə n", "f ɪ n t ə", 0) == (
        "v ɪ n d ə n",
        "v ɪ n t ə",
        0,
    )

    # Non-erasure of real phonemic errors: maken [m ɑ k ə n], boer [b oː r], is [ɪ z]
    assert reconcile_corpus_transcripts("m aː k ə n", "m ɑ k ə n", 0) == (
        "m aː k ə n",
        "m ɑ k ə n",
        0,
    )
    assert reconcile_corpus_transcripts("b u r", "b oː r", 0) == (
        "b u r",
        "b oː r",
        0,
    )
    assert reconcile_corpus_transcripts("ɪ s", "ɪ z", 0) == (
        "ɪ s",
        "ɪ z",
        0,
    )

    # Promotion to canonical=1 when vetted projection + optional -ən matches target
    assert reconcile_corpus_transcripts("v ɪ n d ə n", "f ɪ n d ə", 0) == (
        "v ɪ n d ə n",
        "v ɪ n d ə n",
        1,
    )

    # OOV guard on non-canonical path returns ("", "", 0)
    assert reconcile_corpus_transcripts("v ɪ n", "v ɪ θ", 0) == ("", "", 0)

    # Direct reconcile_allophones_to_target check
    assert reconcile_allophones_to_target(
        ["v", "ɪ", "n", "d", "ə", "n"], ["f", "ɪ", "n", "t", "ə"]
    ) == ["v", "ɪ", "n", "t", "ə"]

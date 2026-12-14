"""💡 CGN SAMPA mapping, optional `-ən` reconciliation, Needleman-Wunsch alignment, and Dutch allophone rules."""

from __future__ import annotations

from collections.abc import Sequence
from typing import cast

from speaklybee_phonetics.vocab import (
    CANONICAL_VOCAB_SET,
    CONSONANTS,
    NASALS,
    SCHWA,
    VOWELS,
)

# 💡 CGN/JASMIN SAMPA phone inventory -> SpeaklyBee 45-phoneme IPA.
CGN_SAMPA_TO_IPA: dict[str, str] = {
    "p": "p",
    "b": "b",
    "t": "t",
    "d": "d",
    "k": "k",
    "g": "ɡ",
    "f": "f",
    "v": "v",
    "s": "s",
    "z": "z",
    "S": "ʃ",
    "Z": "ʒ",
    "x": "x",
    "G": "ɣ",
    "h": "h",
    "m": "m",
    "n": "n",
    "N": "ŋ",
    "J": "n",
    "l": "l",
    "r": "r",
    "w": "ʋ",
    "j": "j",
    "I": "ɪ",
    "E": "ɛ",
    "A": "ɑ",
    "O": "ɔ",
    "Y": "ɵ",
    "@": "ə",
    "i": "i",
    "y": "y",
    "u": "u",
    "e": "eː",
    "2": "øː",
    "o": "oː",
    "a": "aː",
    "E+": "ɛɪ",
    "Y+": "œy",
    "A+": "ʌʊ",
    "E:": "ɛː",
    "O:": "ɔː",
    "Y:": "øː",
}

_CGN_SAMPA_KEYS_DESC: tuple[str, ...] = tuple(
    sorted(CGN_SAMPA_TO_IPA.keys(), key=len, reverse=True)
)
_SILENCE_MARKERS: frozenset[str] = frozenset({"", "_", "[]", "#"})
_EMPTY_MARKERS: frozenset[str] = frozenset({"", "_", "[]"})

# 💡 Allophone equivalence helper sets.
_TENSE_DIPHTHONG_VARIANTS: frozenset[frozenset[str]] = frozenset(
    {
        frozenset({"i", "iː"}),
        frozenset({"ɛɪ", "ɛj"}),
        frozenset({"oː", "ɔː"}),
        frozenset({"eː", "ɛː"}),
    }
)
_STOP_VOICING_PAIRS: frozenset[frozenset[str]] = frozenset(
    {
        frozenset({"p", "b"}),
        frozenset({"t", "d"}),
        frozenset({"k", "ɡ"}),
    }
)
_ALLOPHONE_OBSTRUENTS: frozenset[str] = frozenset(
    {"p", "b", "t", "d", "k", "ɡ", "f", "v", "s", "z", "ʃ", "ʒ", "x", "ɣ"}
)
_VELAR_OBSTRUENTS: frozenset[str] = frozenset({"k", "ɡ", "x", "ɣ"})
_HIATUS_J_PRECEDING: frozenset[str] = frozenset({"i", "iː", "eː", "ɛɪ"})
_HIATUS_V_PRECEDING: frozenset[str] = frozenset({"u", "oː", "ʌʊ", "œy"})


def reconcile_optional_schwa_n[TSeq: (list[str], list[int])](
    target_seq: TSeq,
    true_seq: TSeq,
    schwa_token: str | int | None = SCHWA,
    n_token: str | int | None = "n",
    min_len: int = 3,
) -> TSeq:
    """💡 Append optional word-final /n/ to `true_seq` when `target_seq` ends in /ə n/.

    When `target_seq` has length >= `min_len` and ends in `[..., schwa_token, n_token]`
    while `true_seq` has length >= `min_len - 1` and ends in `[..., schwa_token]`,
    returns a copy of `true_seq` with `n_token` appended so evaluation aligns with
    the canonical dictionary form.
    """
    out = list(true_seq)
    if schwa_token is None or n_token is None:
        return cast(TSeq, out)

    if (
        len(target_seq) >= min_len
        and target_seq[-2] == schwa_token
        and target_seq[-1] == n_token
        and len(out) >= min_len - 1
        and out[-1] == schwa_token
    ):
        out.append(n_token)

    return cast(TSeq, out)


def _tokenize_cgn_sampa_string(
    raw_fon: str,
) -> tuple[tuple[str, ...] | None, str | None]:
    """💡 Greedy longest-match CGN SAMPA tokenizer used when `<SPK>_SEG` is absent."""
    fon = raw_fon.strip()
    if fon in _EMPTY_MARKERS:
        return None, "empty"
    if "#" in fon:
        return None, "non_speech"
    if "~" in fon:
        return None, "foreign_or_unmapped_phone"

    phones: list[str] = []
    idx = 0
    while idx < len(fon):
        if fon[idx].isspace() or fon[idx] == "-":
            idx += 1
            continue
        matched = False
        for key in _CGN_SAMPA_KEYS_DESC:
            if fon.startswith(key, idx):
                phones.append(CGN_SAMPA_TO_IPA[key])
                idx += len(key)
                matched = True
                break
        if not matched:
            return None, "foreign_or_unmapped_phone"

    if not phones:
        return None, "empty"
    return tuple(phones), None


def map_cgn_phones_to_ipa(
    seg_labels: Sequence[str] | None,
    raw_fon: str,
) -> tuple[tuple[str, ...] | None, str | None]:
    """💡 Map `<SPK>_SEG` phone intervals (or fallback `<SPK>_FON`) to canonical SpeaklyBee IPA.

    Rejects words with an internal silent/non-speech interval strictly between speech
    phones (`internal_pause_stutter`) and any unmapped or nasalized foreign phone
    (`foreign_or_unmapped_phone`).
    """
    if seg_labels is None or len(seg_labels) == 0:
        return _tokenize_cgn_sampa_string(raw_fon)

    cleaned = [label.strip() for label in seg_labels]
    speech_indices = [
        idx for idx, label in enumerate(cleaned) if label not in _SILENCE_MARKERS
    ]
    if not speech_indices:
        return None, "empty"

    first_idx = speech_indices[0]
    last_idx = speech_indices[-1]
    for idx in range(first_idx + 1, last_idx):
        if cleaned[idx] in _SILENCE_MARKERS:
            return None, "internal_pause_stutter"

    phones: list[str] = []
    for label in cleaned[first_idx : last_idx + 1]:
        if "~" in label or label not in CGN_SAMPA_TO_IPA:
            return None, "foreign_or_unmapped_phone"
        phones.append(CGN_SAMPA_TO_IPA[label])

    return tuple(phones), None


def align_phoneme_sequences[T: (str, int)](
    true_seq: Sequence[T],
    target_seq: Sequence[T],
) -> tuple[list[float], list[tuple[str, int | None, int | None]]]:
    """💡 Pure-Python Needleman-Wunsch dynamic programming phoneme sequence alignment.

    Aligns `true_seq` (spoken/actual) to `target_seq` (transcript) with bit-identical
    scoring (`match=+2.0`, `mismatch=-1.0`, `gap=-1.5`) and tie-breaking to
    `speaklybee-lab/src/utils.py:align_sequences`.

    Returns `(labels, alignment)` where `labels` has length `len(target_seq)`
    (`1.0` for `MATCH`, `0.0` otherwise) and `alignment` is a list of
    `(operation, true_idx, target_idx)` tuples.
    """
    m, n = len(true_seq), len(target_seq)
    if m == 0 or n == 0:
        return [0.0] * n, []

    gap_penalty = -1.5
    mismatch_penalty = -1.0
    match_score = 2.0

    dp: list[list[float]] = [[0.0] * (n + 1) for _ in range(m + 1)]
    for i in range(m + 1):
        dp[i][0] = i * gap_penalty
    for j in range(n + 1):
        dp[0][j] = j * gap_penalty

    for i in range(1, m + 1):
        row = dp[i]
        prev_row = dp[i - 1]
        true_item = true_seq[i - 1]
        for j in range(1, n + 1):
            score = match_score if true_item == target_seq[j - 1] else mismatch_penalty
            match = prev_row[j - 1] + score
            delete = prev_row[j] + gap_penalty
            insert = row[j - 1] + gap_penalty
            row[j] = max(match, delete, insert)

    labels = [0.0] * n
    alignment: list[tuple[str, int | None, int | None]] = []
    i, j = m, n

    while i > 0 and j > 0:
        current_score = dp[i][j]
        is_match = true_seq[i - 1] == target_seq[j - 1]
        score = match_score if is_match else mismatch_penalty

        if abs(current_score - (dp[i - 1][j - 1] + score)) < 1e-5:
            labels[j - 1] = 1.0 if is_match else 0.0
            alignment.append(("MATCH" if is_match else "SWAP", i - 1, j - 1))
            i -= 1
            j -= 1
        elif abs(current_score - (dp[i - 1][j] + gap_penalty)) < 1e-5:
            alignment.append(("DELETE", i - 1, None))
            i -= 1
        else:
            labels[j - 1] = 0.0
            alignment.append(("INSERT", None, j - 1))
            j -= 1

    while i > 0:
        alignment.append(("DELETE", i - 1, None))
        i -= 1
    while j > 0:
        labels[j - 1] = 0.0
        alignment.append(("INSERT", None, j - 1))
        j -= 1

    alignment.reverse()
    return labels, alignment


def _normalize_allophone_sequence(seq: Sequence[str]) -> tuple[str, ...]:
    """💡 Apply sequence-level Dutch allophone normalizations (glides, hiatus, diminutives, geminates, syncope)."""
    items = list(seq)

    # 1. Normalize 3-token diminutive palatalization ("s t j" / "s t ʃ" -> "ʃ")
    #    and suffix -lijk ("l ɛɪ k" / "l ɛj k" -> "l ə k") first.
    step1: list[str] = []
    i = 0
    while i < len(items):
        if i + 2 < len(items):
            tri = (items[i], items[i + 1], items[i + 2])
            if tri[0] == "s" and tri[1] == "t" and tri[2] in {"j", "ʃ"}:
                step1.append("ʃ")
                i += 3
                continue
            if tri in {("l", "ɛɪ", "k"), ("l", "ɛj", "k")}:
                step1.extend(("l", "ə", "k"))
                i += 3
                continue
        step1.append(items[i])
        i += 1

    # 2. Normalize 2-token sequences (diminutives & homorganic diphthong/glide pairs).
    step2: list[str] = []
    i = 0
    while i < len(step1):
        if i + 1 < len(step1):
            pair = (step1[i], step1[i + 1])
            if pair == ("t", "ʃ"):
                step2.extend(("t", "j"))
                i += 2
                continue
            if pair == ("s", "j"):
                step2.append("ʃ")
                i += 2
                continue
            if pair in {("ʌʊ", "ʋ"), ("ʌʊ", "w")}:
                step2.append("ʌʊ")
                i += 2
                continue
            if pair in {("i", "ʋ"), ("i", "w"), ("i", "u"), ("y", "ʋ"), ("y", "w")}:
                step2.append("yʊ")
                i += 2
                continue
            if pair in {("eː", "ʋ"), ("eː", "w")}:
                step2.append("eʊ")
                i += 2
                continue
            if pair in {("aː", "i"), ("oː", "i"), ("u", "i")}:
                step2.extend((pair[0], "j"))
                i += 2
                continue
        step2.append(step1[i])
        i += 1

    # 3. Strip optional hiatus glides ("j" after front vowels, "ʋ"/"w" after back/rounded vowels) before a vowel.
    step3: list[str] = []
    for idx, phone in enumerate(step2):
        if 0 < idx < len(step2) - 1 and step2[idx + 1] in VOWELS:
            prev_phone = step2[idx - 1]
            if phone == "j" and prev_phone in _HIATUS_J_PRECEDING:
                continue
            if phone in {"ʋ", "w"} and prev_phone in _HIATUS_V_PRECEDING:
                continue
        step3.append(phone)

    # 4. Collapse compound consonant geminates (c, c) -> (c,).
    step4: list[str] = []
    for phone in step3:
        if step4 and phone == step4[-1] and phone in CONSONANTS:
            continue
        step4.append(phone)

    # 5. Apply optional connected-speech compound/syncope/cluster reductions:
    #    - compound linking -ən- before consonant: ("ə", "n", C) -> ("ə", C)
    #    - schwa syncope before -rə / -lə: ("ə", "r", "ə") -> ("r", "ə"), ("ə", "l", "ə") -> ("l", "ə")
    #    - 3-consonant medial stop drop: ("n", "t", "s") -> ("n", "s"), ("ŋ", "k", "t") -> ("ŋ", "t"),
    #      ("m", "b", "t") / ("m", "p", "t") -> ("m", "t")
    step5: list[str] = []
    i = 0
    while i < len(step4):
        if i + 2 < len(step4):
            a, b, c = step4[i], step4[i + 1], step4[i + 2]
            if a == SCHWA and b == "n" and c in CONSONANTS:
                step5.append(SCHWA)
                i += 2
                continue
            if a == SCHWA and b in {"r", "l"} and c == SCHWA:
                step5.extend((b, SCHWA))
                i += 3
                continue
            if (a, b, c) == ("n", "t", "s"):
                step5.extend(("n", "s"))
                i += 3
                continue
            if (a, b, c) == ("ŋ", "k", "t"):
                step5.extend(("ŋ", "t"))
                i += 3
                continue
            if a == "m" and b in {"b", "p"} and c == "t":
                step5.extend(("m", "t"))
                i += 3
                continue
        step5.append(step4[i])
        i += 1

    return tuple(step5)


def is_dutch_allophone_slot_equivalent(
    target_phone: str,
    actual_phone: str,
    target_seq: Sequence[str],
    target_idx: int,
    has_adjacent_right_word: bool = False,
    *,
    non_schwa_vowel_count: int | None = None,
) -> bool:
    """💡 Check whether `actual_phone` is a vetted Dutch allophonic realization of `target_phone` at `target_idx`."""
    if target_phone == actual_phone:
        return True

    length = len(target_seq)
    if target_idx < 0 or target_idx >= length:
        return False

    # Velar fricative voicing (bidirectional everywhere).
    if (target_phone, actual_phone) in {("ɣ", "x"), ("x", "ɣ")}:
        return True

    # Bilabial vs. labiodental glide (espeak-ng "w" vs. CGN "ʋ").
    pair = frozenset((target_phone, actual_phone))
    if pair == frozenset(("w", "ʋ")):
        return True

    # Pre-/r/ <eer> / <eur> neutralization (e.g., weer, meer, keer, interieur).
    if (
        target_idx + 1 < length
        and target_seq[target_idx + 1] == "r"
        and (target_phone, actual_phone) in {("iː", "eː"), ("ɪ", "eː"), ("ɵ", "øː")}
    ):
        return True

    # Labiodental & alveolar fricative devoicing (DIRECTIONAL: v->f, z->s everywhere;
    # reverse f->v, s->z ONLY word-finally with adjacent right word sandhi).
    if (target_phone, actual_phone) in {("v", "f"), ("z", "s")}:
        return True
    if (target_phone, actual_phone) in {("f", "v"), ("s", "z")}:
        return target_idx == length - 1 and has_adjacent_right_word

    # Tense vowel / diphthong espeak-ng variants.
    if pair in _TENSE_DIPHTHONG_VARIANTS:
        return True

    # Unstressed non-initial syllable -ig / -lijk / -isch schwa-ɪ convention
    # (ONLY when preceded by at least one vowel in target, i.e. syllable >= 2).
    if pair == frozenset((SCHWA, "ɪ")):
        return any(p in VOWELS for p in target_seq[:target_idx])

    # espeak-ng unstressed "e" -> "ɛ" where Dutch has "ə"
    # (ONLY when target has >= 2 full non-schwa vowels, e.g. mevrouw, plattegrond, bommel;
    # never on monosyllables like pet or trochees like bedden/lekker/werken*f).
    if target_phone == "ɛ" and actual_phone == SCHWA:
        vowel_count = (
            sum(1 for p in target_seq if p in VOWELS and p != SCHWA)
            if non_schwa_vowel_count is None
            else non_schwa_vowel_count
        )
        return vowel_count >= 2

    # Post-/s/ unaspirated stops.
    if (
        target_idx > 0
        and target_seq[target_idx - 1] == "s"
        and pair in _STOP_VOICING_PAIRS
    ):
        return True

    # Internal obstruent cluster voicing assimilation (voetballer, boodschap, uitdrukken).
    if (
        target_idx + 1 < length
        and target_seq[target_idx + 1] in _ALLOPHONE_OBSTRUENTS
        and pair in _STOP_VOICING_PAIRS
    ):
        return True

    # Internal nasal place assimilation before velars (ongeluk).
    if (
        target_idx + 1 < length
        and target_seq[target_idx + 1] in _VELAR_OBSTRUENTS
        and pair == frozenset(("n", "ŋ"))
    ):
        return True

    # Word-final regressive assimilation (only with adjacent right word).
    if target_idx == length - 1 and has_adjacent_right_word:
        if pair in _STOP_VOICING_PAIRS:
            return True
        if target_phone in NASALS and actual_phone in NASALS:
            return True

    return False


def _are_aligned_slots_equivalent(
    actual: tuple[str, ...],
    target: tuple[str, ...],
    has_adjacent_right_word: bool,
) -> bool:
    """💡 Check 1-to-1 directional and position-aware Dutch allophone rules on equal-length sequences."""
    length = len(target)
    if len(actual) != length:
        return False

    non_schwa_vowel_count = sum(1 for p in target if p in VOWELS and p != SCHWA)
    for k in range(length):
        if not is_dutch_allophone_slot_equivalent(
            target[k],
            actual[k],
            target,
            k,
            has_adjacent_right_word=has_adjacent_right_word,
            non_schwa_vowel_count=non_schwa_vowel_count,
        ):
            return False
    return True


def are_dutch_allophones_equivalent(
    actual: Sequence[str],
    target: Sequence[str],
    has_adjacent_right_word: bool = False,
) -> bool:
    """💡 Determine whether spoken `actual` IPA is a canonical Dutch allophonic realization of `target`."""
    actual_tuple = tuple(actual)
    target_tuple = tuple(target)
    if actual_tuple == target_tuple:
        return True

    norm_actual = _normalize_allophone_sequence(actual_tuple)
    norm_target = _normalize_allophone_sequence(target_tuple)

    # 💡 Build small candidate sets allowing optional word-final -ən <-> -ə when len(target) >= 3.
    target_variants: list[tuple[str, ...]] = [target_tuple]
    if norm_target != target_tuple:
        target_variants.append(norm_target)
    if len(target_tuple) >= 3 and target_tuple[-2:] == (SCHWA, "n"):
        target_variants.append(target_tuple[:-1])
    if len(norm_target) >= 3 and norm_target[-2:] == (SCHWA, "n"):
        target_variants.append(norm_target[:-1])

    actual_variants: list[tuple[str, ...]] = [actual_tuple]
    if norm_actual != actual_tuple:
        actual_variants.append(norm_actual)
    if len(actual_tuple) >= 3 and actual_tuple[-2:] == (SCHWA, "n"):
        actual_variants.append(actual_tuple[:-1])
    if len(norm_actual) >= 3 and norm_actual[-2:] == (SCHWA, "n"):
        actual_variants.append(norm_actual[:-1])

    seen_t = list(dict.fromkeys(target_variants))
    seen_a = list(dict.fromkeys(actual_variants))

    for tgt_var in seen_t:
        for act_var in seen_a:
            if _are_aligned_slots_equivalent(act_var, tgt_var, has_adjacent_right_word):
                return True
    return False


def reconcile_allophones_to_target(
    target_seq: Sequence[str],
    actual_seq: Sequence[str],
) -> list[str]:
    """💡 Project vetted allophonic `"SWAP"` slots in `actual_seq` onto `target_seq`."""
    projected = list(actual_seq)
    if not target_seq or not projected:
        return projected

    _, alignment = align_phoneme_sequences(projected, target_seq)
    non_schwa_vowel_count = sum(1 for p in target_seq if p in VOWELS and p != SCHWA)

    for op, a_idx, t_idx in alignment:
        if (
            op == "SWAP"
            and a_idx is not None
            and t_idx is not None
            and a_idx < len(projected)
            and is_dutch_allophone_slot_equivalent(
                target_seq[t_idx],
                projected[a_idx],
                target_seq,
                t_idx,
                has_adjacent_right_word=False,
                non_schwa_vowel_count=non_schwa_vowel_count,
            )
        ):
            projected[a_idx] = target_seq[t_idx]

    return projected


def reconcile_corpus_transcripts(
    target_phonemes: str,
    actual_phonemes: str,
    is_canonical: int,
    ort_tag: str = "",
) -> tuple[str, str, int]:
    """💡 Reconcile corpus `(target_phonemes, actual_phonemes, is_canonical)` rows safely.

    Uses an O(1) vocabulary-guarded fast path when `int(is_canonical) == 1` (preserving
    spoken `actual_phonemes` for `*u`/`*n` tags and lexical `target_phonemes` otherwise),
    and vetted slot projection + optional `-ən` promotion when `int(is_canonical) == 0`.
    """
    if int(is_canonical) == 1:
        chosen = (actual_phonemes if ort_tag in {"u", "n"} else target_phonemes).strip()
        tokens = chosen.split()
        if not tokens or not all(t in CANONICAL_VOCAB_SET for t in tokens):
            return ("", "", 1)
        canonical_str = " ".join(tokens)
        return (canonical_str, canonical_str, 1)

    t_list = target_phonemes.split()
    a_list = actual_phonemes.split()
    if (
        not t_list
        or not a_list
        or not all(t in CANONICAL_VOCAB_SET for t in t_list)
        or not all(a in CANONICAL_VOCAB_SET for a in a_list)
    ):
        return ("", "", 0)

    projected_actual = reconcile_allophones_to_target(t_list, a_list)
    target_str = " ".join(t_list)
    if reconcile_optional_schwa_n(t_list, projected_actual) == t_list:
        return (target_str, target_str, 1)

    return (target_str, " ".join(projected_actual), 0)

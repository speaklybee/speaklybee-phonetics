"""💡 Canonical parallel Dutch `espeak-ng` G2P engine and IPA normalization."""

from __future__ import annotations

import re
import subprocess
from collections.abc import Iterable, Mapping, Sequence
from collections.abc import Set as AbstractSet
from concurrent.futures import ThreadPoolExecutor

from speaklybee_phonetics.vocab import CANONICAL_VOCAB_SET

# 💡 Canonical `espeak-ng` Dutch IPA normalization map.
PHONEME_MAP: dict[str, list[str] | str | None] = {
    # Multi-token splits
    "eː d": ["eː", "d"],
    "i s": ["i", "s"],
    "ɔɪ": ["ɔ", "j"],
    "tʲ": ["t", "j"],
    "aːi": ["aː", "j"],
    "ai": ["aː", "j"],
    "oːi": ["oː", "j"],
    "oi": ["oː", "j"],
    "uːi": ["u", "j"],
    "ui": ["u", "j"],
    # One-to-one consonants
    "g": "ɡ",
    "ɹ": "r",
    "ɾ": "r",
    "ɐ": "r",
    "ð": "d",
    "ɲ": "n",
    "tʃ": "ʃ",
    "dʒ": "ʒ",
    # One-to-one vowels
    "ɒ": "ɔ",
    "ɜː": "ɛː",
    "ɑː": "aː",
    "ɑ̃": "ɑ",
    "ɪː": "iː",
    "eə": "eː",
    "a": "ɑ",
    "o": "ɔ",
    "e": "ɛ",
    "uː": "u",
    "aɪ": "ɛj",
    "eɪ": "eː",
    # Removals
    "(nl)": None,
    "(en)": None,
    "ʔ": None,
}

# 💡 Language-wide Dutch overrides where isolated `espeak-ng -v nl` disagrees with standard Dutch.
CANONICAL_G2P_OVERRIDES: dict[str, tuple[str, ...]] = {
    "een": ("ə", "n"),
    "restaurant": ("r", "ɛ", "s", "t", "oː", "r", "ɑ", "n", "t"),
    "oh": ("oː",),
}

_STRESS_AND_TIE_TRANSLATOR = str.maketrans("", "", "ˈˌ͜͡")
_LANG_SWITCH_TAG_RE = re.compile(r"\([a-z]{2}\)")
_GLIDE_FOLD_PAIRS: frozenset[tuple[str, str]] = frozenset(
    {("aː", "i"), ("oː", "i"), ("u", "i")}
)


def _apply_phoneme_map_token(
    token: str,
    phoneme_map: Mapping[str, list[str] | str | None] | None,
    out: list[str],
) -> None:
    """💡 Map a single cleaned token through `phoneme_map` and append to `out`."""
    if phoneme_map is not None and token in phoneme_map:
        replacement = phoneme_map[token]
        if replacement is None:
            return
        if isinstance(replacement, list):
            out.extend(replacement)
        else:
            out.append(replacement)
        return
    out.append(token)


def normalize_espeak_ipa(
    ipa_line: str,
    phoneme_map: Mapping[str, list[str] | str | None] | None = PHONEME_MAP,
    *,
    strict_vocab: AbstractSet[str] | None = CANONICAL_VOCAB_SET,
) -> list[str] | None:
    """💡 Normalize a single `espeak-ng --ipa --sep=_` line into canonical Dutch IPA tokens.

    Strips stress/tie markers and inline language-switch tags, checks multi-token keys
    containing spaces (such as `"eː d"` and `"i s"`) before splitting inner whitespace,
    folds `-aai`/`-ooi`/`-oei` vowel+`i` pairs into vowel+`j`, collapses adjacent `"r"`,
    and returns `None` if empty or out-of-vocabulary under `strict_vocab`.
    """
    raw_line = _LANG_SWITCH_TAG_RE.sub("", ipa_line).strip()
    if not raw_line:
        return None

    mapped: list[str] = []
    for raw_chunk in raw_line.split("_"):
        token = raw_chunk.translate(_STRESS_AND_TIE_TRANSLATOR).strip()
        if not token:
            continue

        if phoneme_map is not None and token in phoneme_map:
            _apply_phoneme_map_token(token, phoneme_map, mapped)
            continue

        if " " in token:
            for sub in token.split():
                sub_clean = sub.translate(_STRESS_AND_TIE_TRANSLATOR).strip()
                if not sub_clean:
                    continue
                _apply_phoneme_map_token(sub_clean, phoneme_map, mapped)
            continue

        mapped.append(token)

    # 💡 Fold adjacent -aai / -ooi / -oei 2-token sequences to match CGN glide convention.
    folded: list[str] = []
    idx = 0
    while idx < len(mapped):
        if idx + 1 < len(mapped):
            pair = (mapped[idx], mapped[idx + 1])
            if pair in _GLIDE_FOLD_PAIRS:
                folded.append(pair[0])
                folded.append("j")
                idx += 2
                continue
        folded.append(mapped[idx])
        idx += 1

    # 💡 Collapse adjacent duplicate "r" (e.g., espeak-ng ɾ_r on Dutch <rr> words).
    normalized: list[str] = []
    for phone in folded:
        if phone == "r" and normalized and normalized[-1] == "r":
            continue
        normalized.append(phone)

    if not normalized:
        return None
    if strict_vocab is not None and any(p not in strict_vocab for p in normalized):
        return None
    return normalized


def _resolve_overrides(
    extra_overrides: Mapping[str, Sequence[str]] | None,
) -> dict[str, tuple[str, ...]]:
    """💡 Merge language-wide `CANONICAL_G2P_OVERRIDES` with optional caller `extra_overrides`."""
    if not extra_overrides:
        return dict(CANONICAL_G2P_OVERRIDES)
    merged = dict(CANONICAL_G2P_OVERRIDES)
    for key, value in extra_overrides.items():
        merged[key.strip().lower()] = tuple(value)
    return merged


def _validate_override_sequence(
    seq: Sequence[str],
    strict_vocab: AbstractSet[str] | None,
) -> list[str] | None:
    """💡 Validate an override phoneme sequence against `strict_vocab`."""
    tokens = list(seq)
    if not tokens:
        return None
    if strict_vocab is not None and any(p not in strict_vocab for p in tokens):
        return None
    return tokens


def get_phonemes(
    word: str,
    phoneme_map: Mapping[str, list[str] | str | None] | None = PHONEME_MAP,
    *,
    strict_vocab: AbstractSet[str] | None = CANONICAL_VOCAB_SET,
    extra_overrides: Mapping[str, Sequence[str]] | None = None,
) -> list[str] | None:
    """💡 Resolve canonical Dutch IPA phonemes for a single word using `espeak-ng`.

    Applies merged `CANONICAL_G2P_OVERRIDES` and `extra_overrides` when `phoneme_map`
    is not `None`, then falls back to `espeak-ng -q -v nl --ipa --sep=_ <word>`.
    """
    if not isinstance(word, str) or not word.strip():
        return None

    cleaned_word = word.strip()
    if phoneme_map is not None:
        overrides = _resolve_overrides(extra_overrides)
        lower_word = cleaned_word.lower()
        if lower_word in overrides:
            return _validate_override_sequence(overrides[lower_word], strict_vocab)

    result = subprocess.run(
        ["espeak-ng", "-q", "-v", "nl", "--ipa", "--sep=_", cleaned_word],
        text=True,
        capture_output=True,
        check=True,
    )
    lines = [line for line in result.stdout.splitlines() if line.strip()]
    if not lines:
        return None
    return normalize_espeak_ipa(
        " ".join(lines),
        phoneme_map=phoneme_map,
        strict_vocab=strict_vocab,
    )


def _run_espeak_chunk(
    chunk: list[str],
    phoneme_map: Mapping[str, list[str] | str | None] | None,
    strict_vocab: AbstractSet[str] | None,
    extra_overrides: Mapping[str, Sequence[str]] | None,
) -> list[tuple[str, list[str] | None]]:
    """💡 Run batched `espeak-ng` on a word chunk with per-word line-mismatch fallback."""
    payload = "\n".join(chunk) + "\n"
    result = subprocess.run(
        ["espeak-ng", "-q", "-v", "nl", "--ipa", "--sep=_"],
        input=payload,
        text=True,
        capture_output=True,
        check=True,
    )
    lines = result.stdout.splitlines()
    if len(lines) != len(chunk):
        # ⚠️ Line count mismatch (e.g. internal punctuation): fall back to per-word calls.
        return [
            (
                word,
                get_phonemes(
                    word,
                    phoneme_map=phoneme_map,
                    strict_vocab=strict_vocab,
                    extra_overrides=extra_overrides,
                ),
            )
            for word in chunk
        ]

    return [
        (
            word,
            normalize_espeak_ipa(
                line,
                phoneme_map=phoneme_map,
                strict_vocab=strict_vocab,
            ),
        )
        for word, line in zip(chunk, lines, strict=True)
    ]


def build_g2p_cache(
    words: Iterable[str],
    phoneme_map: Mapping[str, list[str] | str | None] | None = PHONEME_MAP,
    *,
    strict_vocab: AbstractSet[str] | None = CANONICAL_VOCAB_SET,
    extra_overrides: Mapping[str, Sequence[str]] | None = None,
    chunk_size: int = 256,
    max_workers: int = 8,
) -> dict[str, list[str] | None]:
    """🚀 Resolve Dutch IPA phonemes for `words` via parallel batched `espeak-ng`."""
    if chunk_size < 1:
        raise ValueError(f"⚠️ chunk_size must be >= 1, got {chunk_size}")

    overrides = _resolve_overrides(extra_overrides) if phoneme_map is not None else {}
    cache: dict[str, list[str] | None] = {}
    words_to_query: list[str] = []

    unique_words = sorted({w for w in words if w and w.strip() and "\n" not in w})
    for word in unique_words:
        lower_word = word.strip().lower()
        if lower_word in overrides:
            cache[word] = _validate_override_sequence(
                overrides[lower_word], strict_vocab
            )
        else:
            words_to_query.append(word)

    if not words_to_query:
        return cache

    chunks = [
        words_to_query[i : i + chunk_size]
        for i in range(0, len(words_to_query), chunk_size)
    ]

    if len(chunks) == 1 or max_workers <= 1:
        for chunk in chunks:
            for word, phones in _run_espeak_chunk(
                chunk, phoneme_map, strict_vocab, extra_overrides
            ):
                cache[word] = phones
        return cache

    def _worker(chunk: list[str]) -> list[tuple[str, list[str] | None]]:
        return _run_espeak_chunk(chunk, phoneme_map, strict_vocab, extra_overrides)

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        for chunk_results in executor.map(_worker, chunks):
            for word, phones in chunk_results:
                cache[word] = phones

    return cache

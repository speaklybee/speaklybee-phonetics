"""💡 Canonical 45-phoneme SpeaklyBee Dutch IPA inventory and natural phonological classes."""

from __future__ import annotations

SCHWA: str = "ə"

# 💡 Exact 22 Dutch vowels in the canonical SpeaklyBee IPA inventory.
VOWELS: frozenset[str] = frozenset(
    {
        "ɑ",
        "aː",
        "ɛ",
        "eː",
        "ɪ",
        "i",
        "ɔ",
        "oː",
        "ɵ",
        "øː",
        "ə",
        "y",
        "u",
        "ɛɪ",
        "œy",
        "ʌʊ",
        "eʊ",
        "yʊ",
        "ɛː",
        "ɔː",
        "iː",
        "ɛj",
    }
)

# 💡 Exact 23 Dutch consonants in the canonical SpeaklyBee IPA inventory
# (uses IPA U+0261 "ɡ" exclusively; ASCII "g" U+0067 is excluded).
CONSONANTS: frozenset[str] = frozenset(
    {
        "p",
        "b",
        "t",
        "d",
        "k",
        "ɡ",
        "f",
        "v",
        "s",
        "z",
        "ʃ",
        "ʒ",
        "x",
        "ɣ",
        "h",
        "m",
        "n",
        "ŋ",
        "l",
        "r",
        "ʋ",
        "j",
        "w",
    }
)

# 💡 Exact 45 sorted canonical SpeaklyBee Dutch IPA tokens.
CANONICAL_VOCAB: tuple[str, ...] = tuple(sorted(VOWELS | CONSONANTS))
CANONICAL_VOCAB_SET: frozenset[str] = frozenset(CANONICAL_VOCAB)

# 💡 Closed-class natural phonological consonant categories of Dutch.
LIQUIDS: frozenset[str] = frozenset({"l", "r"})
NASALS: frozenset[str] = frozenset({"m", "n", "ŋ"})
GLIDES: frozenset[str] = frozenset({"j", "ʋ", "w"})
SIBILANTS: frozenset[str] = frozenset({"s", "z", "ʃ", "ʒ"})
SONORANTS: frozenset[str] = LIQUIDS | NASALS | GLIDES
OBSTRUENTS: frozenset[str] = CONSONANTS - SIBILANTS - SONORANTS

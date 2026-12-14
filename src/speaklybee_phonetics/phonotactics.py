"""💡 Dutch phonotactic cluster inventories, confusion maps, grapheme mappings, and TTS IPA map."""

from __future__ import annotations

from speaklybee_phonetics.vocab import (
    GLIDES,
    LIQUIDS,
    NASALS,
    OBSTRUENTS,
    SCHWA,
    SIBILANTS,
    VOWELS,
)


def get_phoneme_category(phoneme: str) -> str:
    """💡 Classify a single IPA phoneme into its natural Dutch phonological category."""
    if phoneme == SCHWA:
        return "schwa"
    if phoneme in VOWELS:
        return "vowel"
    if phoneme in SIBILANTS:
        return "sibilant"
    if phoneme in LIQUIDS:
        return "liquid"
    if phoneme in NASALS:
        return "nasal"
    if phoneme in GLIDES:
        return "glide"
    if phoneme in OBSTRUENTS:
        return "obstruent"
    return "unknown"


# 💡 Voicing map for post-/s/ unaspirated stop allophony in Dutch.
UNASP_VOICING_STOP_MAP: dict[str, str] = {
    "t": "d",
    "p": "b",
    "k": "ɡ",
}

# 💡 Licit Dutch onset clusters as (first, second) pairs — closed linguistic
# constants of standard Dutch phonotactics in the corpus phoneme inventory
# (writes /ɣ/ for <g> and /ʋ/ for <w>, with no /gn/ or /sw/ onsets).
ONSET_CLUSTER_INVENTORY: frozenset[tuple[str, str]] = frozenset(
    {
        # s + plosive/fricative/nasal/liquid ("spot", "school" = s x, "sfeer")
        ("s", "p"),
        ("s", "t"),
        ("s", "k"),
        ("s", "x"),
        ("s", "f"),
        ("s", "m"),
        ("s", "n"),
        ("s", "l"),
        # plosive/fricative + liquid ("blaas", "breek", "kraak", "fluit")
        ("p", "l"),
        ("p", "r"),
        ("b", "l"),
        ("b", "r"),
        ("t", "r"),
        ("d", "r"),
        ("k", "l"),
        ("k", "r"),
        ("f", "l"),
        ("f", "r"),
        ("v", "l"),
        ("v", "r"),
        ("ɣ", "l"),
        ("ɣ", "r"),
        # plosive/fricative + glide (the Dutch <w> series, written ʋ here)
        ("t", "ʋ"),
        ("d", "ʋ"),
        ("k", "ʋ"),
        ("k", "v"),
        ("z", "ʋ"),
        # sonorant-onset leftover ("wraak"-type)
        ("ʋ", "r"),
    }
)

# 💡 Licit Dutch 3-consonant onset triclusters as (s, C2, C3) tuples.
ONSET_TRICLUSTER_INVENTORY: frozenset[tuple[str, str, str]] = frozenset(
    {
        ("s", "p", "r"),
        ("s", "t", "r"),
        ("s", "x", "r"),
        ("s", "p", "l"),
        ("s", "k", "r"),
    }
)

# 💡 Cluster target weighting biasing expansion toward high-confusion Dutch clusters.
HIGH_CONFUSION_CLUSTER_WEIGHTS: dict[tuple[str, ...], float] = {
    ("s", "x", "r"): 2.5,
    ("ɣ", "r"): 2.5,
    ("x", "r"): 2.0,
    ("s", "p"): 2.0,
    ("s", "t"): 1.5,
}

# 💡 Licit Dutch word-final coda clusters as (first, second) pairs — closed
# linguistic constants (word-final obstruents are devoiced, so no /b d z/ appear).
CODA_CLUSTER_INVENTORY: frozenset[tuple[str, str]] = frozenset(
    {
        # nasal + obstruent ("lamp", "ambt", "dans", "kant", "bank", "langs")
        ("m", "p"),
        ("m", "t"),
        ("m", "s"),
        ("n", "t"),
        ("n", "s"),
        ("ŋ", "k"),
        ("ŋ", "t"),
        ("ŋ", "s"),
        # liquid + obstruent/nasal ("helm", "elf", "melk", "als", "wilt",
        # "werk", "arm", "hoorn", "worp", "korf", "pers", "hart", "merg")
        ("l", "p"),
        ("l", "f"),
        ("l", "k"),
        ("l", "m"),
        ("l", "s"),
        ("l", "t"),
        ("r", "k"),
        ("r", "m"),
        ("r", "n"),
        ("r", "p"),
        ("r", "f"),
        ("r", "s"),
        ("r", "t"),
        ("r", "x"),
        # obstruent + obstruent ("rasp", "last", "lift", "nacht", "bakt",
        # "slept", "iets", "box")
        ("s", "p"),
        ("s", "t"),
        ("f", "t"),
        ("x", "t"),
        ("k", "t"),
        ("p", "t"),
        ("t", "s"),
        ("k", "s"),
        ("x", "s"),
        ("p", "s"),
    }
)

# 💡 Word-final consonants appended after a final vowel ("k u" -> "k u n").
FINAL_C_APPENDS: tuple[str, ...] = ("n", "t", "d", "s", "k", "l", "r")

# 💡 Dutch phonetic confusion sets for all 45 canonical SpeaklyBee phonemes.
PHONETIC_CONFUSIONS: dict[str, list[str]] = {
    # --- VOWELS (Acoustic Confusions) ---
    # 💡 Pilot-observed same-class additions (wp16): ə>eː/aː, ɑ>ɛ, ɛ>aː.
    "aː": ["ɑ"],
    "ɑ": ["aː", "ɛ"],
    "eː": ["ɛ", "ɪ"],
    "ɛ": ["eː", "ɪ", "aː"],
    "oː": ["ɔ", "ɔː"],
    "ɔ": ["oː"],
    "iː": ["i", "ɪ"],
    "ɪ": ["i", "eː"],
    "y": ["øː", "ɵ"],
    "øː": ["y", "eː"],
    "u": ["y", "oː"],
    "ɵ": ["ə", "y"],
    "ə": ["ɛ", "ɪ", "ɵ", "eː", "aː"],
    "œy": ["ʌʊ", "ɛɪ", "y"],
    "ɛɪ": ["ɛj", "eː", "ɛ"],
    "ɛj": ["ɛɪ", "j"],
    "ʌʊ": ["eʊ", "oː"],
    "eʊ": ["ʌʊ", "oː"],
    "yʊ": ["u", "y"],
    "ɛː": ["eː", "ɛ"],
    "ɔː": ["oː", "ɔ"],
    "i": ["iː", "ɪ"],
    # --- GLIDES & LIQUIDS (Gliding Pathologies) ---
    # 💡 Pilot-observed addition (wp16): l>n.
    "j": ["ɛj", "i", "l", "r"],
    "l": ["r", "j", "ʋ", "w", "n"],
    "r": ["l", "j", "ʋ", "w"],
    "ʋ": ["w", "v", "l", "r"],
    "w": ["ʋ", "j"],
    # --- FRICATIVES & PLOSIVES (Stopping & Fronting Pathologies) ---
    # 💡 Pilot-observed additions (wp16): z>t.
    "b": ["p", "d"],
    "p": ["b", "t"],
    "d": ["t", "z", "b"],
    "t": ["d", "s", "k", "p"],
    "v": ["f", "b", "ʋ"],
    "f": ["v", "p", "s"],
    "z": ["s", "d", "v", "t"],
    "s": ["z", "t", "f", "ʃ"],
    "ʒ": ["ʃ", "z"],
    "ʃ": ["s", "z"],
    # --- VELARS & GLOTTALS (Hardest Child Sounds) ---
    # 💡 Pilot-observed additions (wp16): ɣ>k/ʋ, k>d.
    "ɡ": ["k", "ɣ", "d"],
    "k": ["ɡ", "x", "t", "p", "d"],
    "ɣ": ["x", "ɡ", "v", "z", "h", "k", "ʋ"],
    "x": ["ɣ", "h", "k", "s", "f"],
    "h": ["x", "ɣ"],
    # --- NASALS (Denasalization & Place Confusions) ---
    # 💡 Pilot-observed addition (wp16): n>r.
    "ŋ": ["n", "m"],
    "m": ["n", "b"],
    "n": ["m", "ŋ", "d", "r"],
}

# 💡 Canonical phoneme-to-Dutch-grapheme display mapping (preserves "tʲ": "tj").
PHONEME_TO_GRAPHEME: dict[str, str] = {
    "aː": "aa",
    "b": "b",
    "d": "d",
    "eʊ": "eeuw",
    "eː": "ee",
    "f": "f",
    "h": "h",
    "i": "ie",
    "iː": "ie",
    "j": "j",
    "k": "k",
    "l": "l",
    "m": "m",
    "n": "n",
    "oː": "oo",
    "p": "p",
    "r": "r",
    "s": "s",
    "t": "t",
    "tʲ": "tj",
    "u": "oe",
    "v": "v",
    "w": "w",
    "x": "ch",
    "y": "uu",
    "yʊ": "uw",
    "z": "z",
    "øː": "eu",
    "ŋ": "ng",
    "œy": "ui",
    "ɑ": "a",
    "ɔ": "o",
    "ɔː": "oo",
    "ə": "e",
    "ɛ": "e",
    "ɛj": "ij",
    "ɛɪ": "ei",
    "ɛː": "e",
    "ɡ": "g",
    "ɣ": "g",
    "ɪ": "i",
    "ɵ": "u",
    "ʃ": "sj",
    "ʋ": "w",
    "ʌʊ": "ou",
    "ʒ": "zj",
}

# 💡 SpeaklyBee (espeak-ng) IPA tokens rejected by Google Cloud Dutch TTS
# (nl-NL / nl-BE), mapped to Google's accepted Dutch IPA equivalents so
# <phoneme alphabet='ipa' ...> never silently falls back to orthography.
GOOGLE_TTS_IPA_MAP: dict[str, str] = {
    "r": "ɾ",
    "ɣ": "x",
    "h": "ɦ",
    "œy": "œʏ",
    "ʌʊ": "ʌu",
    "ɵ": "ʏ",
    "tʲ": "tj",
    "eʊ": "eːʋ",
    "yʊ": "yʋ",
}

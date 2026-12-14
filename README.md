# `speaklybee-phonetics`

Canonical, **zero-runtime-dependency** Dutch phonetics, IPA vocabulary, parallel `espeak-ng` G2P, CGN SAMPA mapping, phonotactics, and allophone reconciliation package shared across all SpeaklyBee repositories (`speaklybee-jasmin-corpus`, `speaklybee-childes-asymmetries-corpus`, `speaklybee-cv-corpus`, `speaklybee-lab`, and `speaklybee-api`).

## Features

- **Canonical 45-Phoneme Dutch IPA Inventory (`vocab.py`)**: Exact 22 `VOWELS`, 23 `CONSONANTS` (IPA `ɡ` `U+0261` exclusively; no ASCII `g`), `CANONICAL_VOCAB`, `CANONICAL_VOCAB_SET`, and natural phonological classes (`SCHWA`, `LIQUIDS`, `NASALS`, `GLIDES`, `SIBILANTS`, `SONORANTS`, `OBSTRUENTS`).
- **Dutch Phonotactics & TTS Maps (`phonotactics.py`)**: `get_phoneme_category`, onset/coda cluster inventories, `FINAL_C_APPENDS`, `UNASP_VOICING_STOP_MAP`, `HIGH_CONFUSION_CLUSTER_WEIGHTS`, `PHONETIC_CONFUSIONS`, `PHONEME_TO_GRAPHEME`, and `GOOGLE_TTS_IPA_MAP`.
- **Parallel Dutch `espeak-ng` G2P (`g2p.py`)**: `PHONEME_MAP`, language-wide `CANONICAL_G2P_OVERRIDES` + extensible `extra_overrides`, `normalize_espeak_ipa`, `get_phonemes`, and `ThreadPoolExecutor`-parallel `build_g2p_cache`.
- **CGN SAMPA & Dutch Allophone Reconciliation (`allophones.py`)**: `CGN_SAMPA_TO_IPA`, `map_cgn_phones_to_ipa`, `reconcile_optional_schwa_n`, pure-Python Needleman-Wunsch `align_phoneme_sequences`, `is_dutch_allophone_slot_equivalent`, `are_dutch_allophones_equivalent`, `reconcile_allophones_to_target`, and `reconcile_corpus_transcripts`.

## Installation

Add `speaklybee-phonetics` to your `pyproject.toml` using `uv`:

```toml
[project]
dependencies = [
    "speaklybee-phonetics",
]

[tool.uv.sources]
speaklybee-phonetics = { git = "https://github.com/speaklybee/speaklybee-phonetics.git", tag = "v1.0.0" }
```

> **System dependency for G2P:** `get_phonemes` and `build_g2p_cache` invoke `espeak-ng` (`brew install espeak-ng` on macOS, `apt-get install espeak-ng` on Debian/Ubuntu). All vocabulary, phonotactics, CGN mapping, alignment, and allophone utilities run in pure Python with zero external binaries or runtime dependencies.

### Upgrading to a New Tag

Update the `tag` in `[tool.uv.sources]` (for example, `v1.1.0`) and refresh the lockfile:

```bash
uv lock --upgrade-package speaklybee-phonetics
uv sync
```

### Rebuilding Pre-Rename Historical Checkouts

To reproduce a pre-rename checkout whose lockfile still references the legacy GitHub URL without modifying `~/.gitconfig`, use a command-scoped `url.insteadOf` override:

```bash
GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=url.https://github.com/speaklybee/speaklybee-phonetics.git.insteadOf GIT_CONFIG_VALUE_0=https://github.com/speaklee/speaklee-phonetics.git uv sync --frozen
```

## Quick Usage

```python
from speaklybee_phonetics import (
    CANONICAL_VOCAB,
    build_g2p_cache,
    get_phonemes,
    reconcile_corpus_transcripts,
)

assert len(CANONICAL_VOCAB) == 45

# Single-word and batched G2P with corpus-specific extra_overrides
phones = get_phonemes("een")  # ["ə", "n"]
cache = build_g2p_cache(
    ["dwarrelen", "auto's", "sarah"],
    extra_overrides={"sarah": ("s", "aː", "r", "aː")},
)

# Reconcile corpus transcripts safely
target, actual, is_canonical = reconcile_corpus_transcripts(
    "v ɪ n d ə n", "f ɪ n t ə", is_canonical=0
)
# ("v ɪ n d ə n", "v ɪ n t ə", 0)
```

## Development & Quality Gate

```bash
uv sync
uv run ruff check --fix src tests && uv run ruff format src tests
uv run ty check
uv run pytest
```

## Contributing

Please see [CONTRIBUTING.md](CONTRIBUTING.md) for SpeaklyBee's Gitflow branching model (`main`, `dev`, `feature/*`, `bugfix/*`, `release/*`, `hotfix/*`) and Conventional Commits guidelines.

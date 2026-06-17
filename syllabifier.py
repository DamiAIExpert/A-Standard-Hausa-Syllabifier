"""Rule-based Hausa syllabification utilities.

The implementation is intentionally transparent: it tokenizes Hausa
orthographic graphemes, identifies vocalic nuclei, and assigns intervocalic
consonants by a maximum-onset rule constrained by Hausa syllable structure.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable


VOWELS = frozenset("aeiou")
LONG_VOWELS = frozenset({"aa", "ee", "ii", "oo", "uu"})
DIPHTHONGS = frozenset({"ai", "au"})

# Orthographic sequences that are treated as one consonantal unit for
# syllabification. The list includes common Hausa digraphs and labialized or
# palatalized consonants represented by two characters in practical spelling.
CONSONANT_GRAPHEMES = (
    "ƙw",
    "ƙy",
    "kw",
    "ky",
    "gw",
    "gy",
    "sh",
    "ts",
    "fy",
)

SINGLE_CONSONANTS = frozenset(
    "bcdfghjklmnpqrstvwxyzɓɗƙƴ'’"
)


@dataclass(frozen=True)
class Grapheme:
    text: str
    kind: str


@dataclass(frozen=True)
class SyllableResult:
    word: str
    syllables: list[str]
    pattern: str

    @property
    def syllabified(self) -> str:
        return "-".join(self.syllables)


def normalize_word(word: str) -> str:
    """Normalize apostrophes and surrounding whitespace without losing case."""
    return word.strip().replace("`", "'").replace("‘", "'").replace("’", "'")


def _match_consonant_grapheme(text: str, index: int) -> str | None:
    lower = text[index:].lower()
    for grapheme in CONSONANT_GRAPHEMES:
        if lower.startswith(grapheme):
            return text[index : index + len(grapheme)]
    return None


def tokenize(word: str) -> list[Grapheme]:
    """Convert a Hausa word into vowel and consonant grapheme tokens."""
    text = normalize_word(word)
    tokens: list[Grapheme] = []
    i = 0
    while i < len(text):
        char = text[i]
        lower = char.lower()

        if lower in {"-", " ", "\t", "\n"}:
            i += 1
            continue

        if lower in VOWELS:
            tokens.append(Grapheme(char, "V"))
            i += 1
            continue

        consonant = _match_consonant_grapheme(text, i)
        if consonant is not None:
            tokens.append(Grapheme(consonant, "C"))
            i += len(consonant)
            continue

        if lower in SINGLE_CONSONANTS:
            tokens.append(Grapheme(char, "C"))
            i += 1
            continue

        # Unknown letters are conservatively treated as consonantal material.
        tokens.append(Grapheme(char, "C"))
        i += 1

    return tokens


def _is_vowel_token(token: Grapheme) -> bool:
    return token.kind == "V"


def _read_nucleus(tokens: list[Grapheme], index: int) -> tuple[list[Grapheme], int]:
    nucleus = [tokens[index]]
    if index + 1 < len(tokens) and _is_vowel_token(tokens[index + 1]):
        pair = (tokens[index].text + tokens[index + 1].text).lower()
        if pair in LONG_VOWELS or pair in DIPHTHONGS:
            nucleus.append(tokens[index + 1])
            return nucleus, index + 2
    return nucleus, index + 1


def _pattern_for_syllable(syllable: str) -> str:
    tokens = tokenize(syllable)
    pattern: list[str] = []
    i = 0
    while i < len(tokens):
        if _is_vowel_token(tokens[i]):
            if i + 1 < len(tokens) and _is_vowel_token(tokens[i + 1]):
                pair = (tokens[i].text + tokens[i + 1].text).lower()
                if pair in LONG_VOWELS or pair in DIPHTHONGS:
                    pattern.append("VV")
                    i += 2
                    continue
            pattern.append("V")
        else:
            pattern.append("C")
        i += 1
    return "".join(pattern)


def syllable_pattern(syllables: Iterable[str]) -> str:
    return "-".join(_pattern_for_syllable(s) for s in syllables)


def syllabify(word: str) -> SyllableResult:
    """Syllabify a Hausa word and return both boundaries and CV pattern."""
    normalized = normalize_word(word)
    tokens = tokenize(normalized)
    if not tokens:
        return SyllableResult(normalized, [], "")

    syllables: list[list[Grapheme]] = []
    pending_onset: list[Grapheme] = []
    current: list[Grapheme] = []
    i = 0

    while i < len(tokens):
        token = tokens[i]
        if not _is_vowel_token(token):
            if current:
                pending_onset.append(token)
            else:
                pending_onset.append(token)
            i += 1
            continue

        if current:
            if pending_onset:
                if len(pending_onset) == 1:
                    syllables.append(current)
                    current = pending_onset[:]
                else:
                    current.extend(pending_onset[:-1])
                    syllables.append(current)
                    current = pending_onset[-1:]
                pending_onset = []
            else:
                syllables.append(current)
                current = []
        else:
            current = pending_onset[:]
            pending_onset = []

        nucleus, i = _read_nucleus(tokens, i)
        current.extend(nucleus)

    if current:
        current.extend(pending_onset)
        syllables.append(current)
    elif pending_onset:
        syllables.append(pending_onset)

    rendered = ["".join(token.text for token in syllable) for syllable in syllables]
    return SyllableResult(normalized, rendered, syllable_pattern(rendered))


def boundary_positions(syllabified: str) -> set[int]:
    """Return character offsets after which syllable boundaries occur."""
    positions: set[int] = set()
    offset = 0
    parts = [part for part in syllabified.split("-") if part]
    for part in parts[:-1]:
        offset += len(part)
        positions.add(offset)
    return positions

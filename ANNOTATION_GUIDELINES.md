# Hausa Syllabification Annotation Guidelines

These guidelines define how to create and review a gold-standard Hausa
syllabification dataset for the rule-based syllabifier.

## Annotation Format

Use one row per word with these fields:

- `word`: the unsyllabified Hausa word.
- `gold_syllabified`: the expected syllable boundaries, using hyphens.
- `category`: the main linguistic category represented by the item.
- `notes`: a short explanation of the item or difficulty.

Example:

```csv
word,gold_syllabified,category,notes
gida,gi-da,CV,common noun
ƙwace,ƙwa-ce,CV,labialized ejective onset
raanaa,raa-naa,CVV,long vowels written double
```

## Core Principles

1. Every syllable must contain a vowel nucleus.
2. Long vowels written as doubled vowels, such as `aa`, `ii`, and `oo`, are
   treated as a single heavy nucleus.
3. The vowel sequences `ai` and `au` are treated as diphthong-like nuclei
   when they occur within one syllable.
4. Hausa consonantal digraphs such as `sh` and `ts` are treated as one
   consonantal unit.
5. Labialized and palatalized sequences such as `kw`, `gw`, `ky`, `gy`,
   `ƙw`, and `ƙy` are treated as one onset unit when they precede a vowel.
6. A single intervocalic consonant is assigned to the onset of the following
   syllable: `gida -> gi-da`.
7. In an intervocalic consonant sequence, the final consonant begins the next
   syllable and the preceding consonant closes the previous syllable:
   `gwamna -> gwam-na`.
8. Word-final consonants are assigned to the coda of the final syllable:
   `mutum -> mu-tum`.

## Recommended Expansion Protocol

For journal-level evaluation, expand the pilot dataset in stages:

1. Collect 1,000-5,000 Hausa word forms from dictionaries, educational texts,
   news, radio transcripts, and existing Hausa corpora where licensing allows.
2. Stratify the list by syllable type, word length, source domain, and item
   type: native words, Arabic loans, English loans, names, and morphologically
   complex words.
3. Have at least two Hausa linguists or trained native-speaker annotators
   syllabify the same validation subset independently.
4. Resolve disagreements through adjudication and document the decision rule.
5. Report inter-annotator agreement and evaluate the syllabifier only against
   the adjudicated gold standard.
6. Keep a held-out test set that is not used while revising rules.

## Disagreement Log

When annotators disagree, record:

- the word;
- each proposed syllabification;
- the reason for disagreement;
- the adjudicated form;
- the rule or literature source used to justify the final decision.

# Supplementary Materials

This package supports the manuscript:

**Hausa Syllable Structure and Rule-Based Syllabification: A Linguistic and Computational Analysis**

## Core Files

- `syllabifier.py`: rule-based Hausa syllabification engine.
- `app.py`: Flask web interface.
- `templates/index.html`: web interface template.
- `evaluate_syllabifier.py`: evaluation script for the pilot gold-standard CSV.
- `data/hausa_syllabification_gold_pilot.csv`: 91-item curated pilot gold standard.
- `ANNOTATION_GUIDELINES.md`: guidelines for expanding the pilot set into a larger expert-validated corpus.
- `tools/build_figures.py`: script for generating manuscript figures.
- `tools/build_revised_manuscript.py`: script for regenerating the revised DOCX/Markdown manuscript.

## Raw Corpus Files

The `data/raw_drive/` directory contains raw Hausa text files downloaded from the project Google Drive folder for candidate word extraction. These files are treated as source material for annotation, not as a public syllabification gold standard.

## Reproduce Evaluation

```bash
python evaluate_syllabifier.py
```

Expected pilot conformance output:

```text
Items: 91
Exact word accuracy: 1.000
Boundary precision: 1.000
Boundary recall: 1.000
Boundary F1: 1.000
Baseline exact word accuracy: 0.604
Baseline boundary precision: 0.715
Baseline boundary recall: 0.802
Baseline boundary F1: 0.756
```

These scores are pilot conformance scores only. They should not be interpreted as broad Hausa lexical accuracy.

## Regenerate Manuscript

```bash
python tools/build_revised_manuscript.py
```

This regenerates:

- `A_Rule-Based_Hausa_Syllabifier_JWAL_REVISED.docx`
- `A_Rule-Based_Hausa_Syllabifier_JWAL_REVISED.md`
- `JWAL_Resubmission_Cover_Letter.docx`

## Repository/Archive Requirement

Repository:

`https://github.com/DamiAIExpert/A-Standard-Hausa-Syllabifier`

For final publication, also consider archiving a release on Zenodo, OSF, or an
institutional repository to obtain a permanent DOI.

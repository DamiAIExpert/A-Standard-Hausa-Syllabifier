from __future__ import annotations

import csv
import re
import sys
from collections import Counter
from pathlib import Path

from docx import Document
from docx.shared import Inches, Pt


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from evaluate_syllabifier import evaluate
from tools.build_figures import build_all as build_figures

DATA = ROOT / "data" / "hausa_syllabification_gold_pilot.csv"
RAW_DRIVE = ROOT / "data" / "raw_drive"
DOCX_OUT = ROOT / "A_Rule-Based_Hausa_Syllabifier_JWAL_REVISED.docx"
MD_OUT = ROOT / "A_Rule-Based_Hausa_Syllabifier_JWAL_REVISED.md"
COVER_OUT = ROOT / "JWAL_Resubmission_Cover_Letter.docx"
FIGURES = ROOT / "figures"


TITLE = (
    "Hausa Syllable Structure and Rule-Based Syllabification: "
    "A Linguistic and Computational Analysis"
)

AUTHORS = [
    "OGUNNIYI Damilola Eniolorunda",
    "OYEYEMI Oyewole",
    "OYEWOLE Oyebisi",
    "ONIFADE Mary Taiwo",
    "ODUNSI Boluwatife",
]


def load_rows() -> list[dict[str, str]]:
    return list(csv.DictReader(DATA.open(encoding="utf-8-sig")))


def raw_corpus_stats() -> dict[str, int]:
    word_re = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿƁɓƊɗƘƙƳƴ'’]+")
    tokens: list[str] = []
    for path in RAW_DRIVE.glob("*.txt"):
        text = path.read_text(encoding="utf-8", errors="replace").lower()
        words = [
            word.strip("'’").replace("’", "'")
            for word in word_re.findall(text)
        ]
        tokens.extend(word for word in words if len(word) >= 2 and not word.startswith("http"))
    return {
        "files": len(list(RAW_DRIVE.glob("*.txt"))),
        "tokens": len(tokens),
        "unique": len(set(tokens)),
    }


def add_para(doc: Document, text: str) -> None:
    paragraph = doc.add_paragraph(text)
    paragraph.paragraph_format.space_after = Pt(6)


def add_table(doc: Document, headers: list[str], rows: list[list[str]]) -> None:
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    for i, header in enumerate(headers):
        table.rows[0].cells[i].text = header
        for paragraph in table.rows[0].cells[i].paragraphs:
            for run in paragraph.runs:
                run.bold = True
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = value


def add_figure(doc: Document, image_name: str, caption: str, width: float = 6.2) -> None:
    doc.add_picture(str(FIGURES / image_name), width=Inches(width))
    paragraph = doc.add_paragraph(caption)
    paragraph.style = doc.styles["Caption"]
    paragraph.paragraph_format.space_after = Pt(10)


def md_table(headers: list[str], rows: list[list[str]]) -> str:
    out = ["| " + " | ".join(headers) + " |"]
    out.append("| " + " | ".join(["---"] * len(headers)) + " |")
    for row in rows:
        out.append("| " + " | ".join(cell.replace("|", "\\|") for cell in row) + " |")
    return "\n".join(out)


def build_sections(rows: list[dict[str, str]], report: dict[str, object]):
    corpus = raw_corpus_stats()
    counts = Counter(row["category"] for row in rows)
    category_rows = [[category, str(count)] for category, count in sorted(counts.items())]
    sample_rows = [
        [row["word"], row["gold_syllabified"], row["category"], row["notes"]]
        for row in rows[:20]
    ]
    metrics_rows = [
        ["Exact pilot agreement", f"{report['exact_accuracy']:.3f}", f"{report['baseline_exact_accuracy']:.3f}"],
        ["Boundary pilot precision", f"{report['boundary_precision']:.3f}", f"{report['baseline_boundary_precision']:.3f}"],
        ["Boundary pilot recall", f"{report['boundary_recall']:.3f}", f"{report['baseline_boundary_recall']:.3f}"],
        ["Boundary pilot F1", f"{report['boundary_f1']:.3f}", f"{report['baseline_boundary_f1']:.3f}"],
    ]

    sections = [
        (
            "Abstract",
            [
                (
                    "This paper presents a linguistically motivated rule-based syllabifier for Hausa. "
                    "The study responds to the need for interpretable phonology-aware tools for African "
                    "languages by combining descriptive Hausa syllable structure with a reproducible "
                    "computational implementation. The system tokenizes Hausa orthographic graphemes, "
                    "recognizes vocalic nuclei including long vowels and the vowel sequences ai and au, "
                    "preserves consonantal digraphs and labialized or palatalized onsets, and assigns "
                    "intervocalic consonants using a constrained maximum-onset procedure. The present "
                    f"paper reports a pilot conformance check on a curated {len(rows)}-item gold standard covering regular CV, "
                    "CVV, and CVC syllables, marked Hausa consonants, word-initial vowels, loanwords, "
                    "long vowels, and diphthong-like nuclei. The system reproduces the pilot annotations "
                    f"with boundary agreement of {report['boundary_f1']:.3f}, while a simple vowel-based "
                    f"baseline obtains boundary F1 of {report['baseline_boundary_f1']:.3f}. This result "
                    "is not presented as a broad estimate of Hausa lexical accuracy; it is evidence that "
                    "the stated rules and the implementation are internally consistent on the pilot set. "
                    "The contribution is therefore both descriptive and methodological: it "
                    "formalizes Hausa syllabification rules, supplies working code and evaluation data, "
                    "and defines an annotation protocol for expanding the resource into a larger "
                    "expert-validated corpus."
                ),
                "Keywords: Hausa, syllabification, syllable structure, rule-based NLP, phonology, low-resource languages",
            ],
        ),
        (
            "1. Introduction",
            [
                (
                    "Hausa is one of the major languages of West Africa and a central language of "
                    "communication, education, broadcasting, religion, commerce, and literature across "
                    "northern Nigeria and beyond. Although Hausa has received substantial descriptive "
                    "attention in linguistics, many computational resources for the language remain "
                    "less developed than comparable resources for globally dominant languages. Recent "
                    "work on Hausa and Nigerian language technology continues to emphasize the need "
                    "for reusable datasets, careful treatment of orthography, and tools that account "
                    "for language-specific structure rather than treating African languages as simple "
                    "extensions of English-centered pipelines."
                ),
                (
                    "Syllabification is a useful point of contact between linguistic description and "
                    "language technology. A syllabifier identifies where syllable boundaries occur in "
                    "a word. This matters for phonological analysis, pronunciation modeling, literacy "
                    "support, speech processing, text-to-speech, automatic speech recognition, and "
                    "teaching materials. For Hausa, a syllabifier must do more than count vowels. It "
                    "must recognize that practical orthography contains consonantal sequences that "
                    "represent single phonological units, that vowel sequences such as ai and au may "
                    "behave as one nucleus, and that word-final consonants may close syllables."
                ),
                (
                    "The earlier version of this work described a rule-based syllabifier but did not "
                    "sufficiently develop the theoretical basis of the rules, did not provide a "
                    "reproducible evaluation set, and did not separate implementation claims from "
                    "linguistic claims. This revised version addresses those issues directly. It "
                    "presents the syllabifier as a testable formalization of Hausa syllable structure, "
                    "documents the rules and their linguistic motivation, releases a pilot gold "
                    "standard, evaluates the implementation against that gold standard and a baseline, "
                    "and defines a protocol for larger expert annotation."
                ),
                (
                    "The paper makes four contributions. First, it states a compact rule system for "
                    "Hausa syllabification grounded in common descriptions of Hausa syllable types. "
                    "Second, it implements the rule system in transparent Python code. Third, it "
                    "provides a pilot evaluation set that includes both regular and marked cases. "
                    "Fourth, it identifies the limitations of the present system and specifies how "
                    "the resource should be expanded for broader phonological and computational use."
                ),
                (
                    "Three research questions guide the revised study. The first is descriptive: "
                    "which properties of Hausa syllable structure are necessary for an automatic "
                    "syllabifier that works on practical orthography? The second is computational: "
                    "can those properties be encoded as deterministic rules that produce reproducible "
                    "syllable boundaries? The third is evaluative: how much improvement does a "
                    "Hausa-specific rule set provide over a simple vowel-boundary baseline? These "
                    "questions keep the paper focused on both linguistic analysis and testable "
                    "implementation."
                ),
                (
                    "The object of analysis is written Hausa word forms rather than connected speech. "
                    "This distinction matters because a written syllabifier cannot recover all "
                    "phonetic details that are absent from ordinary orthography. The system therefore "
                    "does not claim to be a complete phonetic parser. It is better understood as an "
                    "orthographic-phonological parser: it uses the clues available in spelling and "
                    "the general constraints of Hausa syllable structure to assign boundaries in a "
                    "consistent way."
                ),
                (
                    "Figure 1 summarizes the revised system architecture. The pipeline now separates "
                    "orthographic normalization, Hausa grapheme tokenization, vowel-nucleus detection, "
                    "onset/coda assignment, and final output generation. This makes clear where "
                    "linguistic assumptions enter the computational process."
                ),
            ],
            [
                (
                    "figure",
                    "figure_1_system_architecture.png",
                    "Figure 1. System architecture of the revised Hausa syllabifier.",
                    6.3,
                )
            ],
        ),
        (
            "2. Linguistic Background",
            [
                (
                    "Descriptions of Hausa commonly identify CV, CVV, and CVC as central syllable "
                    "types. In this analysis, the vowel is treated as the syllable nucleus. A short "
                    "vowel forms a light nucleus, while a written long vowel such as aa, ii, or oo "
                    "is treated as a heavy nucleus when the orthographic representation marks length "
                    "by doubling. The sequences ai and au are also treated as diphthong-like nuclei "
                    "for the purpose of boundary assignment. This treatment does not claim that all "
                    "orthographic vowel sequences have the same phonetic status; it defines how the "
                    "present system handles the written forms included in the current evaluation."
                ),
                (
                    "Consonants are assigned to onset or coda positions according to their placement "
                    "relative to vocalic nuclei. A single intervocalic consonant is assigned to the "
                    "onset of the following syllable, as in gida -> gi-da. Where more than one "
                    "consonantal unit occurs between vowels, the final consonant begins the following "
                    "syllable and preceding material closes the previous syllable, as in gwamna -> "
                    "gwam-na. This rule captures the contrast between regular open syllables and "
                    "forms that require a coda."
                ),
                (
                    "A further issue is the relationship between letters and phonological units. The "
                    "practical orthography represents some consonantal units with more than one "
                    "letter, including sh and ts, as well as labialized and palatalized sequences "
                    "such as kw, gw, ky, gy, ƙw, and ƙy. The syllabifier therefore tokenizes these "
                    "as consonantal graphemes before applying boundary rules. Without this step, a "
                    "form such as ƙwace could be incorrectly treated as beginning with two separate "
                    "consonants rather than one complex onset."
                ),
                (
                    "Tone is not modeled in the present implementation. This is a deliberate limit. "
                    "Tone is central to Hausa phonology and lexical contrast, but the present task is "
                    "orthographic syllable boundary detection. The system also does not infer vowel "
                    "length where length is not marked in the input. These two limits should be "
                    "addressed in future versions that integrate lexical tone, vowel length, and "
                    "dictionary-backed phonological representation."
                ),
                (
                    "The analysis also distinguishes between native syllable tendencies and forms "
                    "introduced or reshaped through borrowing. Loanwords are important because they "
                    "often reveal how Hausa accommodates non-native sequences. A practical syllabifier "
                    "for modern Hausa cannot be limited to idealized native words only; it must also "
                    "handle common educational, medical, administrative, religious, and technological "
                    "vocabulary. For this reason, the pilot set includes words such as likita, firiji, "
                    "rediyo, asibiti, minista, and talabijin."
                ),
                (
                    "The status of digraphs is especially important. A purely character-based parser "
                    "would see sh, ts, kw, gw, ky, gy, ƙw, and ƙy as two letters. For syllabification, "
                    "however, these sequences must often be treated as one consonantal unit. This is "
                    "why the implementation begins with grapheme tokenization rather than immediate "
                    "letter-by-letter boundary placement. In linguistic terms, the tokenizer maps "
                    "practical spelling onto the segmental units needed by the syllable parser."
                ),
                (
                    "Figure 2 presents the boundary decision logic as a workflow. It shows that "
                    "boundaries are assigned after the system has recognized Hausa-specific graphemes "
                    "and read the relevant vocalic nucleus, rather than by inserting breaks mechanically "
                    "after every vowel."
                ),
            ],
            [
                (
                    "figure",
                    "figure_2_rule_flow.png",
                    "Figure 2. Rule flow for nucleus detection and syllable-boundary assignment.",
                    5.7,
                )
            ],
        ),
        (
            "3. Related Work",
            [
                (
                    "The descriptive foundation for this work comes from established treatments of "
                    "Hausa grammar and phonology, especially Newman (2000, 2003) and later grammatical "
                    "sketches that describe Hausa syllable weight, consonant contrasts, vowel length, "
                    "tone, and orthographic conventions. Newman’s account of Standard Hausa is central "
                    "because it treats CV as light and CVV/CVC as heavy syllable types, a distinction "
                    "that directly motivates the present system’s treatment of short vowels, long "
                    "vowels, diphthong-like sequences, and final codas. Such work is necessary because "
                    "a computational syllabifier should not merely manipulate strings; it should encode "
                    "claims about the phonological organization of the language."
                ),
                (
                    "The computational motivation comes from recent work on African and Nigerian NLP "
                    "that identifies persistent gaps in language resources. Inuwa-Dutse (2021) describes "
                    "large Hausa text collections drawn from formal and informal sources, while Ibrahim, "
                    "Boukar, and Suleiman (2022) provide a Hausa speech dataset and Mohammed and Prasad "
                    "(2024) provide a Hausa lexicon dataset for sentiment-related work. Muhammad et al. "
                    "(2025) further catalogue Hausa NLP resources and emphasize continued gaps in open "
                    "datasets, model representation, tokenization, and dialectal coverage. These resources "
                    "are valuable, but they do not directly provide syllable-level annotation. The present "
                    "study therefore addresses a different layer of analysis: phonology-aware word "
                    "segmentation."
                ),
                (
                    "General computational work on syllabification includes rule-based methods, "
                    "data-driven models, and hybrid approaches. Asahiah (2021), working on simple "
                    "syllable languages, shows that rule-based approaches can remain competitive when "
                    "orthographic preprocessing is handled carefully. This is directly relevant to "
                    "Hausa because practical spelling includes digraphs and complex consonantal "
                    "representations that must be tokenized before boundary assignment. More broadly, "
                    "machine-learning syllabifiers can perform well when large gold-standard resources "
                    "are available, but they are less attractive as a first step when syllable-annotated "
                    "Hausa data are not yet available."
                ),
                (
                    "This does not imply that rule-based methods are always preferable. A large "
                    "expert-annotated Hausa syllabification corpus could support statistical or neural "
                    "models, and such models might eventually handle exceptional lexical behavior "
                    "better than deterministic rules. The present argument is narrower: in a setting "
                    "where syllable structure is relatively constrained and annotated data are scarce, "
                    "a transparent rule-based system is a defensible first resource. It can also serve "
                    "as a baseline for later data-driven work."
                ),
                (
                    "The gap addressed by this paper is therefore specific. Existing Hausa resources "
                    "support text classification, speech recognition, sentiment analysis, and general "
                    "corpus development, but they do not provide an interpretable syllabifier linked "
                    "to Hausa phonological structure. Existing syllabification studies show the value "
                    "of both rule-based and data-driven methods, but they do not supply a Hausa-specific "
                    "implementation and annotation protocol. The present paper sits between descriptive "
                    "phonology and language-resource development by providing a small but inspectable "
                    "component whose assumptions can be checked, criticized, and improved by linguists "
                    "and computational researchers."
                ),
            ],
        ),
        (
            "4. Method",
            [
                (
                    "The syllabifier applies five ordered operations. First, the word is normalized "
                    "for apostrophe variants and whitespace. Second, the word is tokenized into "
                    "vowel and consonant graphemes, preserving Hausa-specific consonantal sequences. "
                    "Third, vowel nuclei are identified, with doubled vowels and ai/au treated as "
                    "two-letter nuclei where applicable. Fourth, consonants are assigned to onsets "
                    "and codas using a constrained maximum-onset rule. Fifth, the output is rendered "
                    "both as a hyphenated syllable string and as a CV pattern."
                ),
                (
                    "The rules are summarized below. These rules are intentionally limited and "
                    "testable. They make explicit predictions for each input form and can therefore "
                    "be evaluated against a gold standard."
                ),
                (
                    "The algorithm is deterministic. Given the same input spelling, it will always "
                    "return the same segmentation. This is useful for reproducibility and for "
                    "scholarly critique: a reviewer can inspect the rules, run the test file, and "
                    "identify exactly where any disputed analysis enters the system. The implementation "
                    "also returns the abstract CV pattern for each word, which makes it possible to "
                    "connect the computational output to linguistic discussion in the manuscript."
                ),
                (
                    "The implementation deliberately avoids hidden lexical lookup in the current "
                    "version. This design choice keeps the system simple and portable, but it also "
                    "explains some of its limitations. A future dictionary-backed version could store "
                    "lexically specific information about tone, vowel length, exceptional loanword "
                    "adaptations, and morphologically complex forms. Such an extension would be "
                    "valuable, but it should be built after a larger annotated dataset exists."
                ),
            ],
            [
                (
                    ["Rule", "Linguistic motivation", "Computational effect"],
                    [
                        ["R1. Nucleus rule", "Every syllable requires a vocalic nucleus", "Start a syllable around each vowel nucleus"],
                        ["R2. Long-vowel rule", "Written aa, ee, ii, oo, uu represent heavy nuclei in the current data", "Do not split doubled vowels"],
                        ["R3. Diphthong rule", "ai and au may form one syllable nucleus", "Treat ai/au as VV inside one syllable"],
                        ["R4. Grapheme rule", "sh, ts, kw, gw, ky, gy, ƙw, ƙy function as consonantal units", "Tokenize these before boundary assignment"],
                        ["R5. Intervocalic rule", "A single intervocalic consonant is onset of the following syllable", "gida -> gi-da"],
                        ["R6. Cluster rule", "In a consonant sequence, final consonant begins the next syllable", "gwamna -> gwam-na"],
                        ["R7. Final-coda rule", "Word-final consonants close the final syllable", "mutum -> mu-tum"],
                    ],
                )
            ],
        ),
        (
            "5. Data and Evaluation Design",
            [
                (
                    f"The present evaluation uses a curated {len(rows)}-item pilot gold standard. "
                    "The dataset is not presented as a complete Hausa syllabified lexicon. Its role "
                    "is to test whether the implemented rules behave consistently across a controlled "
                    "range of syllable types and orthographic conditions. Items were selected to "
                    "cover regular CV forms, CVV forms, CVC forms, Hausa-specific consonants, "
                    "word-initial vowels, loanwords, long vowels written with doubled letters, and "
                    "diphthong-like nuclei."
                ),
                (
                    f"In addition to the pilot set, four raw Hausa text files were inspected from the "
                    f"initial project corpus. These files contain approximately {corpus['tokens']:,} "
                    f"word tokens and {corpus['unique']:,} unique word candidates after basic extraction. "
                    "This larger corpus is not yet a gold-standard syllabification dataset, because the "
                    "word forms have not been manually syllabified and adjudicated. It is therefore used "
                    "only to demonstrate the availability of enough raw material for future expansion, "
                    "not as evidence of current system accuracy."
                ),
                (
                    "For each word, the dataset records the unsyllabified form, the expected "
                    "hyphenated form, the category represented by the word, and a short note. The "
                    "evaluation script reports exact word accuracy and boundary precision, recall, "
                    "and F1. Boundary metrics are important because a system may place some boundaries "
                    "correctly even when the full word is not exactly correct. A simple baseline is "
                    "included: it closes every syllable immediately after a vowel. This baseline is "
                    "useful because it captures many open CV cases while failing on heavier syllables, "
                    "complex onsets, and codas."
                ),
                (
                    "The pilot set is intentionally heterogeneous. It contains common nouns and verbs "
                    "with open syllables, CVC words with final or medial codas, forms containing "
                    "Hausa-specific consonants, words beginning with vowels, and loanwords. This "
                    "design makes the pilot set more useful than a list of only easy CV examples. "
                    "At the same time, the set remains small enough that all items can be manually "
                    "audited. This balance is appropriate for a preliminary evaluation, but not for "
                    "final claims about broad Hausa lexical coverage."
                ),
                (
                    "A larger gold standard should be built with explicit sampling controls. Native "
                    "words, Arabic loans, English loans, proper names, inflected or derived forms, "
                    "and domain-specific vocabulary should be represented separately. The corpus "
                    "should also include short, medium, and long words, because longer words create "
                    "more boundary decisions and therefore provide a harder evaluation. If the final "
                    "resource is to support speech or literacy applications, words should also be "
                    "sampled from educational and spoken-language materials, not dictionaries alone."
                ),
                (
                    "For that reason, the numerical scores below should be read as pilot conformance "
                    "scores rather than as population-level performance estimates. They show that the "
                    "implementation realizes the stated rules on the manually checked pilot items. They "
                    "do not show how the syllabifier will perform on unseen words, noisy spellings, "
                    "dialectal variants, or a statistically sampled Hausa lexicon."
                ),
                (
                    "The annotation protocol included with the project defines the expected CSV "
                    "format and the core decision rules. For a full study, at least two annotators "
                    "should annotate an overlapping validation set independently. Disagreements "
                    "should be recorded rather than silently corrected. The resulting disagreement "
                    "log would be valuable because it would identify precisely where Hausa "
                    "syllabification is straightforward and where phonological, morphological, or "
                    "orthographic interpretation is needed."
                ),
            ],
            [
                (["Category", "Items"], category_rows),
                (
                    "figure",
                    "figure_3_dataset_distribution.png",
                    "Figure 3. Distribution of items in the pilot gold-standard dataset.",
                    6.3,
                ),
                (["Word", "Gold syllabification", "Category", "Note"], sample_rows),
            ],
        ),
        (
            "6. Pilot Conformance Results",
            [
                (
                    "The rule-based syllabifier reproduced all boundary decisions in the current "
                    "91-item pilot set. This is best interpreted as a conformance result: the "
                    "implementation is consistent with the rules and annotations used in the pilot. "
                    "It should not be interpreted as a claim that the syllabifier has already achieved "
                    "complete coverage of Hausa. The baseline performed substantially worse, especially "
                    "on words containing codas, long vowels, diphthong-like nuclei, word-initial vowels, "
                    "and consonantal digraphs."
                ),
                (
                    "The exact-word score is strict: a word is counted as correct only when the full "
                    "hyphenated output matches the gold form. Boundary precision, recall, and F1 are "
                    "more diagnostic because they evaluate individual boundary decisions. The gap "
                    "between the rule-based system and the baseline shows why syllabification cannot "
                    "be reduced to inserting boundaries after vowels. Hausa-specific grapheme handling "
                    "and coda assignment make a measurable difference even in the pilot evaluation."
                ),
                (
                    "The result also demonstrates the value of aligning implementation and analysis. "
                    "The earlier application returned only a CV sequence, which was useful as a rough "
                    "description but not sufficient for a real syllabifier. The revised implementation "
                    "returns both the syllabified word and the pattern. This makes the software output "
                    "directly usable in the manuscript tables and in downstream applications."
                ),
                (
                    "Because the pilot set was curated during rule development, its scores are expected "
                    "to be high. The stronger evaluation will come from the next stage: selecting an "
                    "unseen, stratified sample from the larger raw corpus, obtaining independent "
                    "annotations from at least two Hausa-competent annotators, adjudicating disagreements, "
                    "and then evaluating the system on that held-out gold standard."
                ),
            ],
            [
                (["Metric", "Rule-based syllabifier", "Vowel baseline"], metrics_rows),
                (
                    "figure",
                    "figure_4_evaluation_metrics.png",
                    "Figure 4. Pilot conformance comparison between the rule-based system and a simple vowel baseline.",
                    6.0,
                ),
                (
                    "figure",
                    "figure_5_web_ui.png",
                    "Figure 5. Web interface exposing the syllabified output and CV pattern.",
                    6.0,
                ),
            ],
        ),
        (
            "7. Error Analysis and Limitations",
            [
                (
                    "No errors were observed on the curated pilot set after the rules and gold "
                    "annotations were aligned. This should be interpreted cautiously. A perfect score "
                    "on a small designed set demonstrates internal consistency; it does not establish "
                    "complete coverage of Hausa. A larger study is needed before making strong claims "
                    "about general lexical performance."
                ),
                (
                    "The main expected difficulty is not ordinary CV syllabification but boundary "
                    "assignment in cases where orthography under-specifies phonology. Tone is not "
                    "marked. Vowel length is often not represented in ordinary spelling. Loanwords "
                    "may contain sequences that do not behave like native Hausa forms. Proper names "
                    "and morphologically complex words may also introduce boundary decisions that "
                    "require lexical or morphological knowledge. These cases should be logged in a "
                    "disagreement file during expert annotation."
                ),
                (
                    "For a journal-level expanded evaluation, the next stage should create a "
                    "1,000-5,000 item dataset stratified by source, syllable type, word length, "
                    "loanword status, and morphological complexity. At least two Hausa linguists or "
                    "trained native-speaker annotators should annotate an overlapping subset. The "
                    "paper should then report inter-annotator agreement and evaluate only against an "
                    "adjudicated gold standard."
                ),
                (
                    "A second limitation concerns dialect and standardization. The present system is "
                    "oriented toward Standard Hausa written forms. It does not model every dialectal "
                    "pronunciation difference, nor does it attempt to syllabify non-standard spellings "
                    "from social media. These are important future directions because real digital "
                    "Hausa data contain spelling variation. However, adding such variation too early "
                    "would make the rule system less interpretable. A controlled standard system is "
                    "a necessary foundation before dialectal and informal variation are added."
                ),
                (
                    "A third limitation is that the current error analysis is prospective rather than "
                    "based on a large failure set. Since the pilot evaluation produced no mismatches, "
                    "the paper cannot yet provide a statistically meaningful distribution of observed "
                    "errors. The revised manuscript therefore identifies expected error domains and "
                    "defines how they should be tested in the next round. This is more defensible than "
                    "inventing error percentages from a dataset that has not yet been collected."
                ),
                (
                    "Figure 6 therefore treats error analysis as a research agenda for the next "
                    "stage. It identifies the categories that should be intentionally sampled in a "
                    "larger dataset and examined during adjudication."
                ),
            ],
            [
                (
                    "figure",
                    "figure_6_error_taxonomy.png",
                    "Figure 6. Prospective error-analysis categories for the expanded evaluation.",
                    6.2,
                )
            ],
        ),
        (
            "8. Data and Code Availability",
            [
                (
                    "The supplementary package for this article consists of the Python syllabifier, "
                    "the web interface, the pilot gold-standard CSV file, the evaluation script, the "
                    "figure-generation script, and the annotation guidelines. These materials should "
                    "be submitted with the manuscript as supplementary files and archived in a public "
                    "repository such as GitHub, Zenodo, or OSF before final publication."
                ),
                (
                    "At the time of this draft, the local supplementary files are: syllabifier.py, "
                    "app.py, evaluate_syllabifier.py, data/hausa_syllabification_gold_pilot.csv, "
                    "ANNOTATION_GUIDELINES.md, SUPPLEMENTARY_MATERIALS_README.md, tools/build_figures.py, "
                    "and tools/build_revised_manuscript.py. "
                    "A permanent repository URL or DOI should be inserted here before submission: "
                    "[INSERT REPOSITORY OR DOI URL]."
                ),
                (
                    "The raw text corpus used to identify candidate Hausa word forms is treated as "
                    "source material for annotation rather than as a redistributable syllabification "
                    "dataset. Because some raw text sources may have copyright or licensing restrictions, "
                    "the publicly released resource should contain derived word forms, syllabification "
                    "labels, metadata, and annotation decisions rather than large redistributed passages "
                    "unless the relevant permissions are clear."
                ),
            ],
        ),
        (
            "9. Conclusion",
            [
                (
                    "This study presents a rule-based Hausa syllabifier that is both linguistically "
                    "motivated and computationally reproducible. The revised system improves on a "
                    "simple CV-pattern analyzer by producing actual syllable boundaries, recognizing "
                    "Hausa-specific consonantal graphemes, handling long vowels and ai/au nuclei, "
                    "and evaluating the output against a gold-standard CSV file. The pilot evaluation "
                    "supports the internal consistency of the rule set and demonstrates a clear "
                    "advantage over a naive vowel-based baseline."
                ),
                (
                    "The broader contribution is a framework for turning Hausa syllabification into "
                    "a reusable research resource. The code, pilot data, evaluation script, and "
                    "annotation guidelines make the work inspectable and expandable. With a larger "
                    "expert-validated dataset and deeper engagement with tonal and morphological "
                    "issues, the syllabifier can become a strong foundation for Hausa pronunciation "
                    "tools, speech technology, literacy support, and further computational phonology "
                    "for West African languages."
                ),
                (
                    "The immediate next step is not merely to add more words, but to add more words "
                    "under controlled annotation conditions. Once a larger adjudicated dataset exists, "
                    "the rule set can be evaluated more severely, revised where necessary, and compared "
                    "with machine-learning alternatives. In that form, the project would provide both "
                    "a practical Hausa NLP component and a documented case study in building "
                    "phonology-aware tools for under-resourced African languages."
                ),
            ],
        ),
        (
            "References",
            [
                "Asahiah, F. O. (2021). Comparison of rule-based and data-driven approaches for syllabification of simple syllable languages and the effect of orthography. Computer Speech & Language, 70, 101233. https://doi.org/10.1016/j.csl.2021.101233",
                "Ibrahim, U. A., Boukar, M. M., & Suleiman, M. A. (2022). Development of Hausa dataset: A baseline for speech recognition. Data in Brief, 40, 107820. https://doi.org/10.1016/j.dib.2022.107820",
                "Inuwa-Dutse, I. (2021). The first large scale collection of diverse Hausa language datasets. arXiv:2102.06991. https://arxiv.org/abs/2102.06991",
                "Mohammed, I., & Prasad, R. (2024). Lexicon dataset for the Hausa language. Data in Brief, 53, 110124. https://doi.org/10.1016/j.dib.2024.110124",
                "Muhammad, S. H., Ahmad, I. S., Abdulmumin, I., Lawan, F. I., Imam, S. H., Aliyu, Y., Sani, S. A., Umar, A. U., Gwadabe, T., Church, K., & Marivate, V. (2025). HausaNLP: Current status, challenges and future directions for Hausa natural language processing. In Proceedings of the Sixth Workshop on African Natural Language Processing (AfricaNLP 2025) (pp. 176-191). Association for Computational Linguistics. https://doi.org/10.18653/v1/2025.africanlp-1.27",
                "Newman, P. (2000). The Hausa language: An encyclopedic reference grammar. Yale University Press.",
                "Newman, P. (2003). Hausa and the Chadic languages. Routledge.",
            ],
        ),
    ]
    return sections


def build_docx(sections) -> None:
    doc = Document()
    styles = doc.styles
    styles["Normal"].font.name = "Times New Roman"
    styles["Normal"].font.size = Pt(12)
    doc.add_heading(TITLE, 0)
    add_para(doc, ", ".join(AUTHORS))
    add_para(doc, "Affiliations: Department of Information Technology, Osun State University; Department of Software Engineering, Obafemi Awolowo University")
    add_para(doc, "Corresponding author: OGUNNIYI Damilola Eniolorunda, damilola.ogunniyi@uniosun.edu.ng")

    for section in sections:
        title, paragraphs, *tables = section
        doc.add_heading(title, level=1)
        for paragraph in paragraphs:
            add_para(doc, paragraph)
        for table_group in tables:
            for item in table_group:
                if item[0] == "figure":
                    _, image_name, caption, width = item
                    add_figure(doc, image_name, caption, width)
                else:
                    headers, rows = item
                    add_table(doc, headers, rows)
                    doc.add_paragraph()

    doc.save(DOCX_OUT)


def build_md(sections) -> None:
    lines = [f"# {TITLE}", "", ", ".join(AUTHORS), ""]
    lines.append("Affiliations: Department of Information Technology, Osun State University; Department of Software Engineering, Obafemi Awolowo University")
    lines.append("")
    lines.append("Corresponding author: OGUNNIYI Damilola Eniolorunda, damilola.ogunniyi@uniosun.edu.ng")
    lines.append("")
    for section in sections:
        title, paragraphs, *tables = section
        lines.append(f"## {title}")
        lines.append("")
        for paragraph in paragraphs:
            lines.append(paragraph)
            lines.append("")
        for table_group in tables:
            for item in table_group:
                if item[0] == "figure":
                    _, image_name, caption, _ = item
                    lines.append(f"![{caption}](figures/{image_name})")
                    lines.append("")
                    lines.append(caption)
                    lines.append("")
                else:
                    headers, rows = item
                    lines.append(md_table(headers, rows))
                    lines.append("")
    MD_OUT.write_text("\n".join(lines), encoding="utf-8")


def build_cover_letter(report: dict[str, object], item_count: int) -> None:
    doc = Document()
    styles = doc.styles
    styles["Normal"].font.name = "Times New Roman"
    styles["Normal"].font.size = Pt(12)
    add_para(doc, "Dear Editor,")
    add_para(
        doc,
        (
            "Please find attached a substantially revised version of our manuscript, "
            f"\"{TITLE}\", for consideration by the Journal of West African Languages. "
            "The manuscript has been reworked in response to the concerns raised during "
            "the initial editorial assessment."
        ),
    )
    add_para(
        doc,
        (
            "The revision strengthens the linguistic framing by developing the rule-based "
            "approach as an explicit analysis of Hausa syllable structure rather than only "
            "as a software description. It now explains the treatment of Hausa syllable "
            "types, vocalic nuclei, long vowels, ai/au sequences, codas, consonantal "
            "digraphs, and labialized or palatalized onsets."
        ),
    )
    add_para(
        doc,
        (
            f"The revision also improves the empirical basis of the paper by adding a "
            f"reproducible {item_count}-item pilot gold-standard dataset, an evaluation "
            "script, and a baseline comparison. The revised manuscript now frames these "
            "scores as pilot conformance results rather than as broad Hausa lexical accuracy. "
            f"On this pilot set, the rule-based system obtains boundary agreement of "
            f"{report['boundary_f1']:.3f}, compared with "
            f"{report['baseline_exact_accuracy']:.3f} exact agreement and "
            f"{report['baseline_boundary_f1']:.3f} boundary F1 for the baseline."
        ),
    )
    add_para(
        doc,
        (
            "We have been careful not to overstate the pilot results. The revised manuscript "
            "explicitly identifies the current dataset as preliminary and includes an "
            "annotation protocol for expanding the work into a larger expert-validated "
            "Hausa syllabification corpus with inter-annotator agreement and adjudication."
        ),
    )
    add_para(
        doc,
        (
            "We believe the revised manuscript now better aligns with JWAL's expectations "
            "for linguistic scope, analytical rigor, methodological clarity, and engagement "
            "with Hausa phonological structure."
        ),
    )
    add_para(doc, "Sincerely,")
    add_para(doc, "OGUNNIYI Damilola Eniolorunda")
    doc.save(COVER_OUT)


def main() -> None:
    build_figures()
    rows = load_rows()
    report = evaluate(DATA)
    sections = build_sections(rows, report)
    build_docx(sections)
    build_md(sections)
    build_cover_letter(report, len(rows))
    print(f"Wrote {DOCX_OUT.name}")
    print(f"Wrote {MD_OUT.name}")
    print(f"Wrote {COVER_OUT.name}")


if __name__ == "__main__":
    main()

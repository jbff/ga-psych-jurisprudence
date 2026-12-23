# Georgia Psychology Jurisprudence Exam — Pure Study Corpus

This directory contains **ALL and ONLY** the substantive legal source material that needs to be studied for the Georgia Psychology Jurisprudence Examination.

There is **zero duplication**: every piece of material exists in exactly a single canonical copy. Non-testable administrative logistics (PSI testing fees, application forms, test-center driving directions, check-in dress codes) and non-statutory secondary commentary have been strictly excluded.

---

## Directory Contents (Single Canonical Copy of Each Source)

- **`STATUTES_OC_GA.md`**  
  The single, consolidated, unabridged statutory corpus comprising 56 Official Code of Georgia sections, assembled from the per-section files in `../sources/` (text copied from FindLaw's public copy of the Code on 2026-12-22, and from the 2025 Supplement for §§ 43-1-17 and 43-1-26; compared word for word on 2026-12-22 with the official Code on the General Assembly's LexisNexis public-access site and corrected where it differed; the July 1, 2027 versions of §§ 43-1-19 and 43-1-27 are included and marked as not yet in force):
  - OCGA §§ 43-39-1 through 43-39-20 (Psychology Practice Act; § 43-39-11 is reserved) and §§ 43-39-21, 43-39-22 (Psychology Interjurisdictional Compact)
  - OCGA §§ 16-6-3, 16-6-4, 16-6-5 (Statutory rape, child molestation, enticing a child; incorporated by reference into child abuse reporting)
  - OCGA § 16-6-5.1 (Psychotherapist sexual misconduct / position of trust)
  - OCGA §§ 16-13-110 through 16-13-114 (Controlled substances license sanctions)
  - OCGA § 19-7-5 (Mandated child abuse reporting with 2025 recodification notes)
  - OCGA § 24-5-501 (privileged communications) and its repealed predecessor § 24-9-21 (kept with a repeal notice)
  - OCGA §§ 30-5-3, 30-5-4, 30-5-8 (Disabled adult and elder abuse: definitions, reporting, penalties)
  - OCGA §§ 31-7-160 through 31-7-165 (Health service provider psychologists / hospital privileges)
  - OCGA §§ 37-3-1, 37-3-41, 37-3-42 (Definitions; emergency examination certificates and court orders; emergency custody by peace officers)
  - OCGA § 43-1-17 and §§ 43-1-19 through 43-1-27 (General licensing provisions; § 43-1-26 limit on board rulemaking; § 43-1-27 felony notification). Amended versions of §§ 43-1-19 and 43-1-27 take effect July 1, 2027 and are not yet held.

- **`RULES_510_FULL.md`**  
  The single, consolidated, unabridged official Rules of the Georgia State Board of Examiners of Psychologists (Department 510):
  - Chapters 510-1 through 510-10 complete, including Chapter 510-4 (APA Ethics Code adopted verbatim) and Chapter 510-5 (Supplemental Code of Conduct).

- **`EXAM_SYLLABUS_AND_TOPIC_MAPPING.md`**  
  The pure substantive examination blueprint: the 6 domains, 50 item topics, domain weightings, and exact statutory/rule cross-references, with zero administrative filler.

---

## What Was Excluded & Why

| Excluded Material | Original Location | Reason for Exclusion |
|---|---|---|
| **PSI Administrative Logistics** | PSI bulletin (not held; see `sources/psi/README.md`) | Exam fees, test-center directions, registration forms, check-in rules, and ID requirements will **not** appear as questions on the exam. |
| **Board Fee Schedule** | Published separately by the Secretary of State (not held) | The rules refer to it (e.g. Rule 510-1-.05) but state no dollar amounts, and the Board may change them. What the rules say about fees is covered. |
| **Non-Statutory Case Law** | — | Court decisions are not held. The examination is drawn from the statutes and Board rules, so case law is left to clinical practice commentary and the oral exam. |
| **Reserved Statute Placeholder** | `OCGA § 43-39-11` | Reserved in the Code; no statutory text. (`§ 43-1-26` is no longer reserved: it was enacted effective July 1, 2026 and is held.) |

---

## How to Study This Corpus
1. **Upload to NotebookLM**: Add `STATUTES_OC_GA.md`, `RULES_510_FULL.md`, and `EXAM_SYLLABUS_AND_TOPIC_MAPPING.md` as sources.
2. **Review High-Weight Domains First**:
   - Professional Relationships: 14 questions (28%)
   - Licensure and Regulations: 13 questions (26%)
   - Competence: 9 questions (18%)
   Together, these three domains account for **72% of the examination** (36 out of 50 questions).
3. **Master Atomic Testable Facts**: Review the 1,416 tested facts in `../data/fact_inventory.json`.
4. **Practice with Spaced Repetition**: Use the 542-card Core deck in `../anki/gamb_deck_core.tsv` (then, if wanted, the Extended deck), the practice exams in `../pdfs/` and `../docs/study_materials/`, or the zero-install web quizzer in `../web/index.html`.

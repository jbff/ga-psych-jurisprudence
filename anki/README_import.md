# GAMB Anki Deck Import Instructions

> [!WARNING]
> **LEGAL & REGULATORY DISCLAIMER & EXAM REALITY NOTICE**:
> This flashcard deck is an **independently authored study aid** and is **NOT official examination material** from the Georgia State Board of Examiners of Psychologists, PSI Services LLC, or the Association of State and Provincial Psychology Boards (ASPPB). While based on public Georgia statutes (O.C.G.A.) and Board Rules (Chapter 510), this material **has not been verified, reviewed, or approved by any licensing board, testing vendor, or regulatory authority**.
>
> **Field Validation & Exam Format Reality**: In an *n*=1 sample, the author passed the actual Georgia Psychology Jurisprudence Examination (GAMB) administered at PSI after studying solely from Version 1.0 of this question pool and flashcard deck. The repository has since been expanded in Version 2.0 (11/06/2026) to be even more thorough. **However, candidates must be aware that the format, details, narrative structure, complexity, and approach of the questions on the actual GAMB exam are NOT AT ALL like the direct, fact-checking cards in this package.** The actual examination heavily features applied clinical vignettes, practical decision-making, and indirect scenarios. While it has been our deliberate **aim to cover all testable legal and regulatory facts** so that candidates have the raw statutory knowledge necessary to reason through complex questions on the real exam, **we make no claim, representation, or guarantee that all testable facts are covered**, or that studying this material will result in a passing score. Laws and regulations change, and these materials may contain errors or omissions. Use of these materials is entirely at your own risk. The author and contributors disclaim all liability for any claims, damages, direct or consequential losses, examination outcomes, or reliance upon these materials.

---

1. Open Anki 2.1 and choose **File > Import**.
2. Select `gamb_deck.tsv` and set **Note type** to **Basic**.
3. Ensure fields map to `front`, `back`, and `tags`; choose an existing deck named **GA Jurisprudence GAMB** (or create it).
4. Deck contains **1336 cards**, one per question in the pool, drawn from the Georgia jurisprudence corpus held in `sources/` (56 O.C.G.A. sections and the 10 Department 510 rule chapters) and from the PSI bulletin, which is referenced but not held.
5. Ten cards tagged `exam-logistics` cover exam-day facts from the PSI bulletin (number of questions, time, passing score, fee, identification). They are study-only and are never drawn into simulated exams; suspend that tag if you do not want them. All other cards test statute or rule content.
   A further 148 cards tagged `study-only-compact` cover housekeeping provisions of the Psychology Interjurisdictional Compact (the Commission's governance, finances, rulemaking, oversight, enforcement against states, withdrawal, amendment and construction). The tag is off by default, so these items can also appear in simulated exams and practice forms; suspend that tag to skip the cards. To keep them out of exams, add `"study-only-compact"` to `NON_EXAM_SUBTOPICS` in `gamb_exam/generator.py` and run `gamb-exam build-assets`.
6. Tagged by the official 6 exam outline domains:
   - `licensure` (828 cards)
   - `competence` (206 cards)
   - `prof-relationships` (149 cards)
   - `assessment` (61 cards)
   - `privacy` (51 cards)
   - `recordkeeping` (41 cards)
7. Study schedule: add ~30 new cards/day starting today to finish new-card introductions in ~45 days and be review-clean by November 6.
8. Each card is atomic: one fact per card, with an exact legal citation such as `(OCGA 43-39-7)` or `(Rule 510-5-.04)`.
9. Tags on each card: the domain, the source family (for example `rules-510-5`, `43-39`, `19-7-5`), and `fact:<id>` linking the card to `data/fact_inventory.json`. Card *n* is the card for question *n* in the pool.

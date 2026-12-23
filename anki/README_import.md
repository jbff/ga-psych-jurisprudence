# GAMB Anki Deck Import Instructions

> [!WARNING]
> **LEGAL & REGULATORY DISCLAIMER & EXAM REALITY NOTICE**:
> This flashcard deck is an **independently authored study aid** and is **NOT official examination material** from the Georgia State Board of Examiners of Psychologists, PSI Services LLC, or the Association of State and Provincial Psychology Boards (ASPPB). While based on public Georgia statutes (O.C.G.A.) and Board Rules (Chapter 510), this material **has not been verified, reviewed, or approved by any licensing board, testing vendor, or regulatory authority**.
>
> **Field Validation & Exam Format Reality**: In an *n*=1 sample, the author passed the actual Georgia Psychology Jurisprudence Examination (GAMB) administered at PSI after studying solely from Version 1.0 of this question pool and flashcard deck. The repository has since been expanded in Version 2.0 and, in Version 3.0 (12/23/2026), re-checked item by item against the source text and split into a Core and an Extended set. **However, candidates must be aware that the format, details, narrative structure, complexity, and approach of the questions on the actual GAMB exam are NOT AT ALL like the direct, fact-checking cards in this package.** The actual examination heavily features applied clinical vignettes, practical decision-making, and indirect scenarios. While it has been our deliberate **aim to cover all testable legal and regulatory facts** so that candidates have the raw statutory knowledge necessary to reason through complex questions on the real exam, **we make no claim, representation, or guarantee that all testable facts are covered**, or that studying this material will result in a passing score. Laws and regulations change, and these materials may contain errors or omissions. Use of these materials is entirely at your own risk. The author and contributors disclaim all liability for any claims, damages, direct or consequential losses, examination outcomes, or reliance upon these materials.

---

1. Open Anki 2.1 and choose **File > Import**.
2. Select `gamb_deck_core.tsv` and set **Note type** to **Basic**. This is the **Core deck: 542 cards** on what a candidate most needs. Start here.
3. Ensure fields map to `front`, `back`, and `tags`; choose an existing deck named **GA Jurisprudence GAMB** (or create it).
4. Optional second pass: import `gamb_deck_extended.tsv`, the **Extended deck: 513 cards** on governance, procedure, criminal penalty ranges, compact commission mechanics and other fine detail. `gamb_deck.tsv` holds both sets together (1055 cards, one per question in the pool, card *n* for question *n*).
5. Every card was read on its own against its source in the Version 3.0 review. A front is a plain question; a back is the answer in at most about 200 characters followed by its citation, such as `(OCGA 43-39-7)` or `(Rule 510-5-.04)`. Long cards from the earlier pool were shortened or split into one card per point. No card is about the test itself.
6. Tags on each card: the domain, the source family (for example `rules-510-5`, `43-39`, `19-7-5`), the tier (`tier1` main rule, `tier2` supporting number, deadline, condition or exception, `tier3` fine detail), the set (`core` or `extended`), and one `fact:<id>` per fact the card carries, linking the card to `data/fact_inventory.json`.
7. Cards by exam outline domain (all cards, with Core in brackets):
   - `licensure` (623 cards; 276 Core)
   - `competence` (175 cards; 93 Core)
   - `prof-relationships` (137 cards; 80 Core)
   - `assessment` (51 cards; 40 Core)
   - `privacy` (38 cards; 28 Core)
   - `recordkeeping` (31 cards; 25 Core)
8. Study schedule: at ~30 new cards/day the Core deck takes about 18 days of new-card introductions.

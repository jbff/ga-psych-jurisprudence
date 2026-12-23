# Changelog

Each line names the review finding it closes (ids from the December 2026 full review:
SRC = sources, ANS = answers, COV = coverage, CAT = categories, GEN = generators, MISC = other).

## Unreleased (labelled Version 3.0)

Not yet tagged or released. The files carry the label Version 3.0 dated 12/23/2026; set the date again on the day of release.

### Item-by-item review, Core and Extended

- Every one of the 835 questions and every one of the 835 flash cards was read on its own against the source it cites and given a written verdict: keep, rewrite, split or drop, with the reason and the supporting source line. Questions: 296 kept, 371 rewritten, 163 split, 5 dropped. Cards: 400 kept, 267 rewritten, 163 split, 5 dropped. The verdicts are in `data/item_review.json`.
- No answer key was found wrong. Rewrites shorten long "matrix" options (shared words moved to the stem, options carry only what differs), replace "which statement is accurate" stems with direct questions, remove give-away wording, and restore source wording where an item had drifted from it. Card fronts no longer open with a citation and no card back runs past about 200 characters before its citation.
- Splits: 163 over-loaded items became one item per point, each with its own card.
- Removed four items on how the examinations themselves are run (who writes or owns the test, passing score, time and place, identification, accommodation request) and one repeat; the whole-set pass removed five more repeats. No item is about the test itself, and a test keeps such items from returning.
- A second reader then answered all 1,060 resulting questions with the key hidden and agreed with every key, and checked each card against its question, source and facts. The 46 items that reader flagged (card wording, give-away option length, a fact attached to the wrong item) were corrected and read again.
- Whole-set pass: repeats across sources removed, every fact confirmed to sit on an item that teaches it, answer letters balanced (A 262, B 267, C 262, D 264).
- Pool: 1055 questions and cards in two sets. **Core** (542) is the default: simulated exams, practice forms and the first drill draw only from it. **Extended** (513) holds governance, procedure, penalty ranges, compact commission mechanics and other fine detail for an optional second pass. Words per question fell from 122 to about 59, the level of Version 1.0.
- New: `"set"` field on every item; `gamb-exam study --set core|extended|all`; set buttons in the web quiz; `anki/gamb_deck_core.tsv` and `anki/gamb_deck_extended.tsv`; `python -m gamb_exam.review_ledger`, with a test that fails when a question or card is changed or added without being re-read.
- Cheat sheets: every figure on both sheets was checked again against the rule and Code text and all agree. The numbers sheet gains rows for Core figures it lacked (oral exam timing and retake, application valid one year, two years of statutory experience, three academic years of graduate study, five years of licensure for endorsement, the 80% and 20% supervision shares, CE for the newly licensed, three-month suspension on a first controlled substance conviction, and the ages 16, 18 and 65). Dropped the passing-score row (about the test itself) and the 120-day emergency-rule row (an editor's note in the rules compilation, not a rule, and no question rests on it).
- Internship versus postdoctoral experience: Rule 510-2-.05 was compared letter for letter with the official text at rules.sos.ga.gov and is identical. In the rule "SWE" means only the 1,500-hour postdoctoral experience; the predoctoral internship is a separate 2,000 hours. Thirty-six questions and cards that used a bare "SWE", or left the scope open, now name which experience they mean, and the two headline cards state the contrast. The cheat sheets label the rows "Predoctoral Internship" and "Postdoctoral SWE", separate the three supervision figures (two hours a week for clinical, counseling and school internships; one hour per 30 hours of postdoctoral SWE; one hour per 20 hours for supervisees in employment settings), and say what each 500-hour figure counts. A second reader answered the reworded items with the key hidden and agreed with every key.

The notes below describe the earlier stages of this unreleased work; the counts in them (835 items) predate the item-by-item review.

### Sources

- Refreshed all Chapter 39 statute files to current wording ("this article"), including the Board's PSYPACT and fingerprint-check authority in § 43-39-6 and the fingerprint requirement in § 43-39-8(b)(6). (SRC-001, SRC-002)
- Added the Psychology Interjurisdictional Compact, O.C.G.A. §§ 43-39-21 and 43-39-22. (SRC-003)
- Replaced the paraphrased files for §§ 16-6-3, 16-6-4 and 16-6-5 with the statute text. (SRC-004)
- Marked § 24-9-21 as repealed (recodified as § 24-5-501); no question or card cites it any more. (SRC-005)
- Added § 43-1-26 (limit on board rulemaking, effective July 1, 2026), which earlier notes called "reserved". (SRC-006)
- Added the versions of §§ 43-1-19 and 43-1-27 that take effect on July 1, 2027 as separate files marked "not yet in force"; the current versions stay the basis for every question and card. (SRC-007)
- Cleaned every statute file to bare text with its source URL and retrieval date. (SRC-008)
- Added sections that questions or rules rely on: §§ 30-5-3, 30-5-8, 37-3-1, 37-3-42, 43-1-17. (SRC-009)
- Statute text is FindLaw's public copy ("Current as of March 28, 2024"), retrieved 2026-12-22; §§ 43-1-17 and 43-1-26 come from the 2025 Supplement. On 2026-12-22 all sections were compared word for word with the official Code on the General Assembly's LexisNexis public-access site (current through the 2026 sessions): 51 files were identical and five were corrected to the official wording.
- Corrections from that comparison: § 43-39-22 (PSYPACT Article III, subsection F has no item 3 in the Georgia text); § 19-7-5 (United States Space Force added to the armed-forces definition); § 24-5-501 (new paragraph (a)(10), victim centered practices and victim-offender dialogues, effective July 1, 2025); §§ 37-3-41 and 37-3-42 ("As used in" replaces "For purposes of", effective July 1, 2026). No question, card or cheat-sheet row depended on the changed wording.

### Questions and flashcards

- Q443: reporting to the designated person in charge does satisfy the child-abuse reporting duty (§ 19-7-5(c)(2)); the key was reversed. (ANS-001)
- Q442: rewritten to the statutory definition of sexual abuse in § 19-7-5(b). (ANS-002)
- Q441: only application fees are non-refundable; other refunds may be requested in writing within one year (Rule 510-1-.05). (ANS-003)
- Q440: replaced an invented "public roster" with the actual content of Rule 510-1-.04. (ANS-004)
- Q463, Q464: the exam has 50 questions in 60 minutes, pass mark 38; five to ten unscored experimental questions may be added. (ANS-005)
- Q104: key and explanation now both state APA Standard 2.02. (ANS-006)
- Q453: penalty for aggravated child molestation corrected to § 16-6-4(d)(1). (ANS-007)
- Q462: fingerprint record check re-cited to § 43-39-8(b)(6). (ANS-008)
- Q61, Q62, Q355, Q356: privilege items rewritten to § 24-5-501. (ANS-009)
- Q449: corrected the condition for the enhanced statutory-rape penalty (§ 16-6-3). (ANS-010)
- Q460: now tests only what § 24-5-501 says. (ANS-011)
- Q423 and related cards: removed the unsupported "Fulton County". (ANS-012)
- Q353, Q354, Q428: nolo and first-offender dispositions now stated with the "directly relates" limit of § 43-1-19(q). (ANS-013)
- Corrected section or paragraph citations on 17 items. (ANS-014)
- Removed details the sources do not contain from 31 items. (ANS-015)
- Near-duplicates: four slots now carry new content, with the question number kept. Q180 → Rule 510-10-.04 (exceptions); Q173 → Rule 510-5-.10(1)(b); Q240 → Rule 510-5-.07(5)(e)2; Q250 → O.C.G.A. § 43-1-19(l). Their former content remains at Q69, Q102, Q153 and Q172. (ANS-016)
- Cards 92 and 391 now ask and answer the same point as their questions. (ANS-017)
- Added 63 questions and cards (Q473–Q535) for provisions that had none, including the 15 APA standards with no question. (COV-004, COV-005)
- A second, independent read of all 535 items against the sources led to 72 further corrections of detail, citation and card wording; a third read of the items changed in that pass led to 4 more (Q79, Q237, Q300, Q331).
- A further sweep of every held source file, provision by provision, for testable facts with no question led to 246 more questions and cards (Q536–Q781). They cover the five remaining procedural gaps (O.C.G.A. § 43-39-5(e), § 43-39-21, Rules 510-1-.06, 510-1-.07, 510-3-.03, and Rule 510-6-.02 in detail) and, among others, the working rules of the Psychology Interjurisdictional Compact (§ 43-39-22), the grounds and procedure of § 43-1-19, the licensing exemptions of § 43-39-7, the involuntary-treatment definitions and hearing rights of § 37-3-1, child and adult abuse definitions, continuing education documentation, supervision rules and further APA standards. Each new item was written from the held text and then checked against it by a second reader; 39 were corrected in that check, and 17 options were reworded to meet the pool's style tests. (COV-004)
- Q81 (immunity under § 30-5-4(c)) and Q136 (APA 9.08) reworded to the source's terms.
- The lower-value facts left by that sweep were then written up as well: 555 more questions and cards (Q782–Q1336), so that each testable fact in the held text has a question and a card. They cover the rest of the Psychology Interjurisdictional Compact (205 items: definitions, the conditions for telepsychology and temporary practice, the Commission's organisation, rulemaking, oversight, default, withdrawal and construction), Rules 510-2-.01, 510-2-.04, 510-2-.05, 510-3-.01 and 510-3-.02 (111), the child and adult abuse reporting and sexual offence statutes (67), further APA standards (44), the involuntary-treatment, health records and prescription statutes (39), Rules 510-5 and 510-6 (35), §§ 43-39-1 to 43-39-21 (20), §§ 43-1-19 to 43-1-27 and § 24-5-501 (20) and Rules 510-7 to 510-10 (14). Each item was written from the held text and checked against it by a second reader; 78 were corrected in that check and none removed. (COV-004)
- Not written, because the text they depend on is not held in `sources/`: definitions and conditions given only by cross-reference to other Code sections (for example § 30-5-4(b)(1)(B), § 19-7-5(b)(2), several definitions in §§ 30-5-3, 16-6-5.1, 16-13-110 and 37-3-1, and the sentencing clauses that refer to §§ 17-10-6.1, 17-10-6.2 and 17-10-7), the fee schedule, and the stale cross-references in Rules 510-8-.02(7) and 510-8-.03(3).
- A further independent read of all 801 items added since Q535 (Q536–Q1336) against the source text corrected 5 (Q541, Q619, Q620, Q693, Q962) and removed none. Q926 was reworded to meet the pool's style tests.
- Pool after those sweeps: 1,336 questions and cards. That pool was not released; see "Consolidation" below for the pool that replaces it. Question numbers in the entries above from Q536 upward refer to that unreleased pool.

### Consolidation

The 1,336-item pool had grown by writing one question for every fact in the held text, which put 228 Compact items and hundreds of single-detail items on equal footing with the core rules. It was first replaced by a 766-item pool covering the same facts, then refined to the present 835 items (see "After consolidation" below).

- Every item has a `tier` (1 core rule, 2 supporting rule, 3 single detail) and an outline `topic`. Counts in the present pool: tier 1 193, tier 2 360, tier 3 282.
- The 801 items added after Q535 were folded into 290 items that each test several related particulars; no fact was dropped. Compact (§ 43-39-22) items went from 228 to 56.
- 59 near-duplicates, each confirmed by a second reader, were merged into the item that already tested the point.
- Q1–Q535 keep their numbers where the item survives. The numbers of the merged duplicates below 536 were reused for combined items, so about 59 low numbers now carry different content. `data/consolidation_id_map.json` maps every former number (1–1336) to its present one.
- The fact inventory links many facts to one item; validation fails if any former fact is left without an item.
- Exam sampling (CLI, web quiz, Forms A–C, mock): domain quotas unchanged (14/13/9/6/5/3); items are drawn across outline topics, weighted 6:3:1 by tier; at most one tier 3 item per domain and five per exam; at most one Compact item per exam; at most three items from any one section or rule. In 3,000 simulated exams the average is 30.6 tier 1, 17.3 tier 2 and 2.1 tier 3 items, and 0.7 Compact items (never more than one).
- Drill mode and `gamb-exam study --tier` can select core rules, supporting rules or all details.
- Independent answer-key check without the key: fresh readers answered all 825 pre-merge items from the source alone and matched the key on all 815 that have a held source; 41 items had wording corrected in the explanation or card.
- Wrong options were rewritten on 704 items, because most answers could be picked without knowing the law (the keyed option was the longest on 54–79% of items; wrong options used absolutes or were implausible). Keys, stems and explanations were not changed. A further reader then judged every option of every item against the source.
- Deliberately out of scope: the Board fee schedule. The rules refer to it (for example Rule 510-1-.05, "Refer to separate Fee Schedule") but state no amounts; the Secretary of State publishes it separately and the Board may change it. What the rules themselves say about fees is covered. Also out of scope: sentencing provisions of Title 17 (§§ 17-10-6.1, 17-10-6.2, 17-10-7), which govern sentencing procedure, not the practice of psychology.

### After consolidation

- Removed the ten exam-logistics questions and cards (number of questions, time, pass mark, fee, rescheduling, test-centre rules, identification, open or closed book). They came from the PSI bulletin, not from the Code or the Board rules, and are about the test itself. No item cites the bulletin any more; the `exam-logistics` tag is gone; the cheat sheet no longer gives the pass mark. The exam format remains in the README as a note and as the basis for the generator's quotas and timer. The id map lists the removed numbers under `removed`. (Supersedes ANS-005 and the study-only handling under CAT-004.)
- Split 65 items that each carried more than four facts into 144 items by sub-topic; no item now carries more than four facts and every fact stays linked. The id map lists the parts under `split`.
- Reworded or repaired 53 items whose question gave the answer away or whose options were open to challenge, from the source text.
- Added an excerpt of O.C.G.A. § 19-9-3 (lead-in to (a)(3), (a)(3)(O) and (a)(7)), copied from the official Code on 2026-12-22, and one item on the immunity of a court-appointed custody evaluator (referred to by Rule 510-5-.08(6)).
- Balanced answer lengths: the keyed option is now the single longest on 21% of items and the single shortest on 22% (chance is 25% each), in every domain between 16% and 25%.
- Merged one exact duplicate (records needed for emergency treatment, APA 6.03).
- A fresh reader then judged every option of all 314 changed items against the source with the key hidden: 313 had exactly one true option; one (§ 16-13-111) had a second true option, which was replaced, and seven wordings were brought back to the source's terms. A giveaway test on the 191 new questions led to new wrong options on 72; their re-read found two more options that could be defended (APA 7.07, Compact Art. X(D)), both replaced.
- A no-source guessing test was then run on the whole pool: 84 of 825 items tested (10%) could still be picked from the options alone, 39 of them tier 1. Twenty items were rebuilt (the ten listed as doubtful, on what the provision expressly names, and ten still guessable); a key-hidden read found one defensible wrong option (Rule 510-5-.09(1)(a)), replaced. Ten of those twenty remain guessable from plain word meaning or plausibility.
- Pool: 835 questions and cards; by domain 475 licensure, 138 competence, 111 professional relationships, 45 assessment, 37 privacy, 29 record keeping. In 3,000 simulated exams the average exam has 30.6 tier 1, 17.2 tier 2 and 2.2 tier 3 items, at most one Compact item (in 69% of exams) and at most three items from one section or rule.

### Fact inventory

- Rebuilt `data/fact_inventory.json`: 1,423 facts, one per tested point (a question may test several), each with its citation, the source file it was checked against, and the question and card that test it. The former 205-fact inventory, which contained wrong and mis-linked facts, is replaced. (COV-001, COV-002)
- Validation now fails if a fact links to a question or card that cites a different provision, or if any question is unlinked. (COV-003)

### Categories

- Child-abuse and elder-abuse reporting items moved to Licensure and Regulations, as in the official outline. (CAT-001)
- Supervision-requirement, delegation and employee/contractor items moved to Licensure and Regulations. (CAT-002)
- Sex-offence statutes (§§ 16-6-3, 16-6-4, 16-6-5) grouped with § 16-6-5.1 under Professional Relationships. (CAT-003)
- The ten PSI exam-logistics items were first tagged study-only and have since been removed from the pool (see "After consolidation"). (CAT-004)
- The `study-only-compact` tag is gone. Compact items are limited in exams by the sampling rule instead (see "Consolidation").
- Six scattered items moved; every `subtopic` now names the item's source family. (CAT-005)
- Items per domain: Professional Relationships 111, Licensure 475, Competence 138, Assessment 45, Privacy 37, Recordkeeping 29. (CAT-006, partly)

### Generators and practice forms

- Practice Forms A, B and C share no question (150 distinct questions). (GEN-001, GEN-006)
- `mocks/mock_questions.md` and `mock_key.md` regenerated from the current pool. (GEN-002)
- Domain targets on score worksheets round up so each is at least 70%. (GEN-003)
- Mock 1: answer positions rebalanced (A 13, B 13, C 12, D 12); two citations corrected; wording of Q16, Q23, Q36 and Q44 brought into line with the source text. (GEN-004)
- An existing local database is updated when the shipped pool changes; practice history is kept. (GEN-005)

### Cheat sheets and documentation

- Both cheat sheets rewritten from the source text, from one set of rows for Markdown and PDF. Corrected among others: internship 2,000 hours; minors' records until three years after majority; CE areas (Area I max 20, Area II 10–20 if used, Area III max 40); CE records four years; passing score 38 of 50. (MISC-001)
- Cheat-sheet citations corrected (PSYPACT § 43-39-22, Rule 510-5-.11, Rule 510-7-.02, Rule 510-9-.02/.04, § 43-39-3, § 19-7-5(g), § 16-6-5.1(d), Rule 510-5-.04(2)). (MISC-002)
- README: exam format is 50 questions in 60 minutes; counts updated. (MISC-003)
- Anki import guide: card counts per domain and the note on logistics cards corrected. (MISC-005)
- MANIFEST and study corpus README updated to the 56 sections held. (SRC-006)
- Syllabus mapping: corrected more than 20 statements and rule pinpoints that the source text does not support (for example late renewal "through April 30", minors' records, second-degree improper sexual contact as a felony, Rule 510-5-.01 and 510-5-.08 pinpoints).
- Removed the PSI Candidate Information Bulletin (PDF and text) and a third-party prep guide, which are other parties' copyrighted documents. `sources/psi/README.md` now gives the official URL, the edition used, and the exam-format facts in the project's own words. `corpus_combined/` is gone. (MISC-004)
- Removed `corpus_combined/STATUTES_OC_GA.md` and `RULES_510_FULL.md`, byte-identical copies of the files in `study_corpus/` that nothing reads. (MISC-007, partly)

### Tests

- Added regression tests that tie corrected answers to wording in the source files, and checks that every cited statute section is held and that no question cites a repealed section. (MISC-006)
- Added tests for non-overlapping forms, absence of exam-logistics items, target rounding, database update, fact linking, tiers, sampling caps and the id map. 145 tests.

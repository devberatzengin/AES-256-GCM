# Prior-art check: solver-specific null distribution of spurious-solution scores, conformal p-values per cipher family, abstention, and parameter-count penalties

Proposed contribution: for each cipher family and each ciphertext length, run the breaker on texts it cannot solve. Collect the language-model scores of its best wrong decryptions. That gives a null distribution. For a new ciphertext, compute a conformal p-value per family, pick the family with the smallest p, and accept only if p < alpha (otherwise abstain). The claimed results are a controlled false-acceptance rate, no hand-tuned complexity penalties or minimum-length rules, and an empirical "effective unicity length" per family.

Access log: I fetched and read the full text of every primary item below except two. The Mainz pages by Pommerening now return 404, and the Wayback Machine has no snapshot, so that item rests on search snippets. For Z340 I read only the arXiv version, not the Cryptologia typeset version. Scratch copies were downloaded and extracted with pdftotext/curl and are not kept in the repo.

## Q1. GitHub: personals-solver, cipher-detective-ai, ciphersleuth, and similar tools

### Takeaway
Frostbyrne/personals-solver selects the cipher family with a fixed linear parameter-count penalty: score − 3 × key parameters. Monoalphabetic counts as 26 parameters and Vigenère/Beaufort as p. It also already tests each candidate against a per-instance Monte Carlo control: the same solver is run on 30 shuffled versions of the ciphertext. This is the closest prior art found. It is a heuristic margin test, though, not a calibrated p-value, and it is not per family or pooled per length. PiperFirefly/ciphersleuth uses exactly the kind of hand-set minimum-length rule that the proposal wants to replace. cipher-detective-ai calibrates classifier confidence with isotonic regression; it does not calibrate solver scores.

### Cited Findings
- **personals-solver, repo facts.** Created 2026-12-10, last pushed 2026-12-10, default branch `master`. Description: "Solver for short, OCR-damaged classical ciphertexts (Victorian newspaper personals)". The README states it was "Developed with AI assistance (Claude, Anthropic)" — [GitHub API](https://api.github.com/repos/Frostbyrne/personals-solver), [README](https://github.com/Frostbyrne/personals-solver/blob/master/README.md)
- **personals-solver, family selection (README, verbatim):** "Families: monoalphabetic, Vigenère periods 1–8 and Beaufort periods 1–8 (Caesar and Atbash are special cases). The winning family is chosen by penalised score: score − 3 × key parameters." — [README](https://github.com/Frostbyrne/personals-solver/blob/master/README.md)
- **personals-solver, FROZEN.md:** "Selection. Families are mono, Vigenère p1–8 and Beaufort p1–8. The winner maximises score − PEN × key parameters." Frozen values: "λ = 2.0, PEN = 3.0". The values were chosen on a dev set of 60 items — [FROZEN.md](https://github.com/Frostbyrne/personals-solver/blob/master/FROZEN.md)
- **personals-solver, how parameters are counted (src/wordsa_batch.c, line 63):** `double sel=best_score-PENP*(fam?p:26);`. Mono costs 26 parameters and Vigenère/Beaufort cost p, the period. The penalty is a constant per parameter. It does not depend on length and has no 1/sqrt(n) term — [wordsa_batch.c](https://github.com/Frostbyrne/personals-solver/blob/master/src/wordsa_batch.c)
- **personals-solver, verification protocol (FROZEN.md):** "Thirty controls are solved at effort 0.25: 20 letter-shuffled and 10 type-shuffled (repetition kept)."
  - "C1. The real best score per letter beats every control's best score per letter by ≥ 0.15."
  - "C2. The real dictionary rate is ≥ 0.6 and beats every control's dictionary rate by ≥ 0.3."
  - C3 is a blind second solve and C4 is a context check. "All four must pass before anything is claimed." — [FROZEN.md](https://github.com/Frostbyrne/personals-solver/blob/master/FROZEN.md)
- **personals-solver, outcome.** Of 68,031 candidates, 610 survived the screen and 4 passed C1+C2. "The four C1+C2 passes are all false positives", and "Verified new decryptions: 0". Three were OCR-garbled English that near-identity keys turned into readable text. The fix was an ad hoc rule, R1: reject if "≥ 50% of the occurring cipher letters map to themselves" (mono) or "≥ 50% of the key letters are A" (Vigenère). On the test set, R1 "flags 0 of 345 true mono keys". — [FROZEN.md](https://github.com/Frostbyrne/personals-solver/blob/master/FROZEN.md)
- **PiperFirefly/ciphersleuth, breaker.py.** The code comment says: "Heavy search-based attacks overfit short ciphertexts into plausible-sounding garbage that can out-score the true decode. They need enough text to be reliable, and the amount scales with the key's degrees of freedom." The table is `MIN_LENGTH = {"vigenere": 40, "rail_fence": 20, "columnar": 20, "simple_columnar": 20, "substitution": 120 # ~26 degrees of freedom, "playfair": 220}`. Family selection is otherwise the raw maximum quadgram `score_avg` across candidates, with no penalty and no significance test. Last pushed 2026-09-01 — [breaker.py](https://github.com/PiperFirefly/ciphersleuth/blob/HEAD/ciphersleuth/breaker.py), [README](https://github.com/PiperFirefly/ciphersleuth)
- **systemslibrarian/cipher-detective-ai.** It is a classifier covering 81 cipher types, combining heuristics with a fine-tuned Transformer; last pushed 2026-11-25. Its calibration: "An isotonic map (fit on the validation split …) … cutting expected calibration error from 0.18 to 0.04". This calibrates the confidence of the type classifier. I found no null distribution of solver scores, no p-values and no abstention on decryptions — [README](https://github.com/systemslibrarian/cipher-detective-ai)
- **Other "CipherSleuth" repos.** RENSOCK, Onze981, Fleuveroi, BetterBy0x01 and juyucoding were found by GitHub search. They have no description or are unrelated (CTF tools, a kids' game). I did not read their code — [GitHub search API](https://api.github.com/search/repositories?q=ciphersleuth)
- **jackaugustyn/CipherModeProbe** is ML classification of cipher family and mode. I saw only its description (classification) and did not inspect penalties or significance — [GitHub](https://github.com/jackaugustyn/CipherModeProbe)

### Inferences
- **Parameter-count penalty:** already done. personals-solver uses `score − 3·k`, with k = 26 for mono and k = p for periodic families. The proposal's C/sqrt(n) variant differs only in form. Neither can be claimed as new.
- **Running the same solver on shuffled controls:** done per instance in personals-solver, as a hand-set margin test. It "beats every control by ≥ 0.15 per letter", which is effectively an empirical p-value of at most 1/31 with an extra margin.
- What personals-solver does not do:
  - turn the controls into a p-value with a stated alpha and a finite-sample guarantee;
  - pool the null per (family, length) offline and reuse it;
  - use the null to pick among families instead of the penalty;
  - report an empirical unicity length.
- **Its own documented failure mode is a warning for the proposal.** Shuffled-text controls did not capture near-identity "solutions" of OCR-garbled English, which is structured non-ciphertext. A null built from "texts the breaker cannot solve" must include such adversarial or structured non-cipher inputs, or the false-acceptance guarantee only holds relative to that null.

### Gaps
- GitHub code search for terms like "penal", "p-value" and "null distribution" across all cipher repos needs authentication. I searched repository names and descriptions only, so smaller repos with such code may exist.
- The gh CLI is not installed. All GitHub data came from the public REST API and raw.githubusercontent.

## Q2. Lasry PhD thesis (Kassel 2018): scoring, spurious keys, acceptance decision

### Takeaway
I read the full text from KOBRA. Lasry explicitly defines and discusses "spurious high scores" and a "minimal length for statistical significance". He also covers Reeds's and Deavours's "effective unicity distance" for a given scoring statistic, with values computed analytically. He does not build an empirical null distribution of best-wrong scores, compute p-values or define an automatic accept/abstain rule. Correctness is judged by readability.

### Cited Findings
- **Source.** Full text: KOBRA item handle 123456789/15274. The PDF is `kup_9783737604598.pdf` and the text extract is bitstream d902c8e5-…; ISBN 978-3-7376-0458-1 — [KOBRA text bitstream](https://kobra.uni-kassel.de/server/api/core/bitstreams/d902c8e5-e7ea-442c-af1c-4eeaece816d2/content), [KOBRA PDF](https://kobra.uni-kassel.de/server/api/core/bitstreams/14232b6a-d443-4cfd-b66f-fbc245b3a545/content)
- **Ch. 1, challenges:** "For any scoring method, there is a minimal length of the message under which the score is noisy and insignificant. This minimal length for statistical significance is usually greater than the Unicity Distance." He adds: "Paradoxically, the more powerful the search method, the more likely it is to produce spurious scores, sometimes higher than the score for the correct key." — [Lasry 2018](https://kobra.uni-kassel.de/server/api/core/bitstreams/d902c8e5-e7ea-442c-af1c-4eeaece816d2/content)
- **§3.2.4, selectivity:** "for short ciphertexts, a selective scoring method should also prevent or mitigate spurious scores, that is, high scores obtained by decrypting the ciphertext with a key mostly or entirely incorrect." — same source
- **§3.2.5, Unicity Distance and Scoring Functions:** "There is no guarantee that spurious keys will not be found when using local search metaheuristics, and those spurious keys would be an additional source of spurious high scores … no scoring method can be protected from spurious keys … with ciphertexts shorter than U." — same source
- **§3.2.6, Extended Definitions:** Reeds "uses the redundancy of the statistical measure employed in a specific cryptanalytic attack". For mono substitution with bigrams, "the 'effective' unicity distance … is Ueff = log2(26!)/1.13 = 78". Deavours gives 65 for bigrams, 55 for trigrams and 38 for 8-grams. For the Hagelin M-209 with monograms, Reeds gives Ueff = 491, and for the extended-cage IC attack, Ueff = 1210. Lasry concludes: "More research is needed to assess whether those concepts can be effectively applied to other cipher systems, in order to analytically compute some bounds …". The underlying references are Deavours, "Unicity Points in Cryptanalysis", Cryptologia 1(1) 1977, and Reeds, "Entropy Calculations and Particular Methods of Cryptanalysis", Cryptologia 1977 — same source
- **How success is decided.** One example procedure: "HCouter is invoked multiple times, with multiple restarts, until a readable decryption is obtained." No hypothesis test or score threshold against a null was found. A search of the full text for "p-value", "false positive" and "threshold" found thresholds only as internal search pruning, in an Enigma-style double-score algorithm in §5 — same source

### Inferences
- **The phrase "effective unicity distance" has prior art.** It goes back to Reeds and Deavours, 1977, as summarized by Lasry. Their version is analytic, computed from the redundancy of the scoring statistic. The proposal's version would be empirical, defined from the null of the actual breaker at a given alpha and power. That operational, solver-specific definition is a defensible difference. The term itself must be credited.
- Lasry identifies the exact problem: powerful search produces spurious scores, and the significance length exceeds the unicity distance. He calls for more research on it. That is good motivation text to cite.

### Gaps
- I did not visually check the page numbers for these quotes. The section numbers come from the table of contents in the text extract.

## Q3. Z340 solution paper (Oranchak, Blake, Van Eycke)

### Takeaway
Correctness was argued qualitatively: contemporary references, no forced words, and a methodical transposition rather than anagramming. They also used von zur Gathen's analytic unicity bound (at most 152, versus length 340). Shuffle-based significance testing appears only for ciphertext features such as bigram repeats and the L-shapes. There is no null distribution of solver scores on spurious solutions.

### Cited Findings
- The paper is arXiv 2403.17350, "The Solution of the Zodiac Killer's 340-Character Cipher". The authors are David Oranchak, Sam Blake and Jarl Van Eycke. The task prompt's "Blankenship" appears to be an error: the co-author is Sam Blake — [arXiv HTML](https://arxiv.org/html/2403.17350v1)
- **Validation criteria cited for other claimed solutions:** "standards of testing for correctness, such as having sufficient unicity distance … and demonstrating uniqueness of the deciphered message, such that no other equally plausible messages can be generated with the same approach." — [arXiv](https://arxiv.org/html/2403.17350v1)
- **§6, on von zur Gathen:** the unicity distance was "determined to be at most 152. Since the discovered Z340 message has length 340, it is well beyond this limit, and can be concluded to be the only plausible decryption". The bound is from von zur Gathen, [IACR ePrint 2021/1620](https://eprint.iacr.org/2021/1620) — [arXiv](https://arxiv.org/html/2403.17350v1)
- **Their own evidence:** "contemporary references to events involving Zodiac, the lack of forced words and phrases, and the application of methodical transposition methods rather than random rearrangement." — same
- **Score handling.** AZdecrypt uses a composite of n-gram score and entropy to avoid "n-gram spaghetti". When reprocessing 655,088 transpositions, they were "paying closer attention to the AZdecrypt scores and their relationship to cipher length". This is informal length normalization, with no formal null — same
- **Shuffle tests, ciphertext features only.** Example: the repeating-bigram total "is 7.52 standard deviations from the mean observed for random shuffles of Z408's ciphertext". The paper also warns about the "look-elsewhere effect" — same
- **On Z13/Z32:** "there is no known test that can scientifically falsify or validate candidate solutions" — same

### Inferences
- Z340 shows that the field validates with analytic unicity plus human judgment, not with solver-score p-values. The proposal is complementary. Its look-elsewhere remark supports doing a multiplicity correction across families and transposition variants.

### Gaps
- I did not access the Cryptologia version: there is a Taylor & Francis paywall and I could not confirm the DOI. The year (2023 versus 2024) is also unverified. Content may differ slightly from arXiv v1.

## Q4. NLP decipherment literature (Knight, Ravi, Hauer, Kambhatla, Aldarrab, Reddy)

### Takeaway
None of the papers read computes p-values against a null of solver scores, reports false-acceptance rates on unsolvable inputs, or abstains. The closest item is Ravi & Knight 2008, who measure empirical equivocation curves versus cipher length per LM order, an empirical unicity analysis. Hauer & Kondrak 2016 choose the plaintext language by the maximum trial-decipherment probability, with no penalty and no null.

### Cited Findings
- **Knight, Nair, Rathod 2006 (P06-2065), "Unsupervised Analysis for Decipherment Problems".** A grep of the full text for significance, p-value, spurious, reject and unicity found no such concept. The only selection rule found: "From among the restarts, we select the one with the best post-EM P(c), not the best accuracy on the task." — [ACL Anthology](https://aclanthology.org/P06-2065.pdf)
- **Ravi & Knight 2008 (D08-1085), §5 "Shannon Equivocation and Unicity Distance".** "We also empirically explore the concepts in Shannon's (1949) paper … We provide quantitative plots for uncertainty in decipherment, including the famous unicity distance". Their figures plot "Average key equivocation observed (bits) vs. cipher length (letters), for 1-gram, 2-gram and 3-gram models". The analytic values are "U = 173 (1-gram) U = 74 (2-gram) U = 50 (3-gram)", and they note: "these predicted unicity distances are a bit too rosy, according to our empirical message equivocation curves." Equivocation is estimated by sampling up to 100,000 decipherments around the optimum. This measures uncertainty, not a test — [ACL Anthology](https://aclanthology.org/D08-1085.pdf)
- **Hauer, Hayward, Kondrak 2014 (C14-1218).** "Significance" refers only to comparing methods: "Our approach achieves a statistically significant improvement on ciphers of length 8 and 16". There is no acceptance test — [ACL Anthology](https://aclanthology.org/C14-1218.pdf)
- **Hauer & Kondrak 2016 (TACL, Q16-1006), "Decoding Anagrammed Texts Written in an Unknown Language and Script".**
  - Trial decipherment: "The decipherment with the highest probability indicates the most likely plaintext language". McNemar's test is used only to compare methods.
  - On the Voynich: the in-vocabulary percentage "is significantly higher for Hebrew than for the other languages". They caution that results may be "artifacts of the combinatorial power of anagramming and language models".
  - They select by maximum score across hypotheses (languages) with no null calibration. The caution is an informal acknowledgement of spurious-fit risk. — [ACL Anthology](https://aclanthology.org/Q16-1006.pdf)
- **Kambhatla, Mansouri Bigvand, Sarkar 2018 (D18-1102).** The only significance claim is "significantly better error rates". No p-value or abstention — [ACL Anthology](https://aclanthology.org/D18-1102.pdf)
- **Aldarrab & May 2021 (ACL, 2021.acl-long.561), "Can Sequence-to-Sequence Models Crack Substitution Ciphers?"** "we create 1:1 substitution ciphers for 14 languages … English … Catalan, Danish, Dutch, Finnish, French, German, Hungarian, Italian, Latin, Norwegian, Portuguese, Spanish, and Swedish." **Turkish is not included.** No p-value or abstention — [ACL Anthology](https://aclanthology.org/2021.acl-long.561.pdf)
- **Ravi & Knight 2011 (P11-1025)** on Bayesian Zodiac/homophonic decipherment. A grep found no significance or abstention concept — [ACL Anthology](https://aclanthology.org/P11-1025.pdf)
- **Reddy & Knight 2011 (W11-1511), "What We Know About The Voynich Manuscript".** They use a scrambled-word control document for topic burstiness, which is a shuffle null for a text statistic. They do not use a solver-score null — [ACL Anthology](https://aclanthology.org/W11-1511.pdf)

### Inferences
- The NLP decipherment line treats the solver's argmax as the answer and evaluates by error rate on synthetic ciphers with a known key. Controlled false acceptance on unsolvable inputs, and abstention, are absent from all papers read.
- Ravi & Knight 2008 is the main prior art for empirically measuring unicity. Any "empirical effective unicity length" claim must cite it and Reeds/Deavours. The defensible difference is a definition tied to the solver's false-acceptance rate at alpha and its power, not to entropy.

### Gaps
- I did not read Nuhn et al. 2013 or Aldarrab 2017.

## Q5. Plaintext recognition, significance and conformal methods

### Takeaway
Classical plaintext-recognition theory already frames "is this plaintext?" as a hypothesis test with fixed error rates. The prime example is Pommerening's notes on Friedman's MFL test, Sinkov's log-weight test and Kullback's statistics. Brute-force engines such as the EFF DES cracker use a cheap filter and then software verification. These methods use a null of random text, or a fixed property of single keys. They do not use the maximum over a search, the best wrong solution found by an optimizer. I found no source applying conformal prediction, selective prediction or abstention to decipherment.

### Cited Findings
- **Pommerening, Mainz lecture notes, "Recognizing Plaintext: FRIEDMAN's Most-Frequent-Letters Test".** As reported by search snippets: "the statistician usually bounds one of the two errors by a fixed amount, usually 5% or 1%" (error of the first kind α), and "The complementary value 1−β is called the power". MFL test: "power of ≈ 67% for English textstrings of length 10" at α of about 2.4%. Threshold values are "chosen in a way that the error rate is at most 5%". The reference is random text: the ETOANIRSHD letters make up 73.9% of English but "only 10/26 ≈ 38.5% of a random text". The notes also cover Sinkov's log-weight test and Kullback's statistic (LWt, Chi pages). — [MFL.html](https://www.staff.uni-mainz.de/pommeren/Cryptology/Classic/3_Coincid/MFL.html), [chapter index](https://www.staff.uni-mainz.de/pommeren/Cryptology/Classic/3_Coincid/) (**as of 2026-12-15 these URLs return HTTP 404 and the Wayback Machine has no snapshot; the quotes are from search-engine snippets only and the two snippets disagree on whether the 67% figure is for English or German**)
- **EFF "Cracking DES" (1998), ch. 2.** Hardware rejects a key if any plaintext byte falls outside an allowed set (PlaintextVector / PlaintextByteMask). Keys that pass are re-checked in software: "Perform a DES operation at the local computer to check the key." No false-positive-rate analysis appeared in the snippet — [mirror of ch. 2](https://mirrorservice.org/sites/ftp.wiretapped.net/pub/security/info/books/cracking-des/chap-2.html) (seen via search snippet; I did not read the full chapter)
- **"Automated Cryptanalysis" (IGI chapter; also on ResearchGate/Academia).** Snippets say a ciphertext-only exhaustive search "requires a test that recognizes valid plaintext". They model language as a Markov process and recommend a multi-layer filter: "First filter should be very fast, with very low error probability." — [ResearchGate](https://www.researchgate.net/publication/314425963_Automated_Cryptanalysis), [IGI](https://igi-global.com/chapter/automated-cryptanalysis/10245) (snippet only; I did not read the full text)
- **Conformal or selective prediction for decipherment:** an extended search returned only general conformal-abstention work, such as conformal abstention for Text-to-SQL ([arXiv 2611.31190](https://arxiv.org/html/2611.31190v1)), and none for cipher solving.
- **Cipher-type detection.** NCID (Kopal and colleagues) is a closed-set classifier. A 2024–25 thesis notes that "ciphertexts of an unseen cipher type will be classified as the wrong cipher type". No reject option was found — [UT DSpace](https://dspace.ut.ee/items/67639999-6464-48e5-a7ef-4b312a121490/full), [NCID](https://legacy.cryptool.org/en/cto/ncid)

### Inferences
- "Plaintext recognition as a hypothesis test with a fixed type-I error" is old: Friedman, Sinkov and Kullback, in the classical textbook tradition. The proposal cannot claim the hypothesis-test framing itself.
- **What the proposal adds:** the null is the distribution of the best score an optimizer achieves over a huge key space on non-solvable input. That is an extreme-value, search-aware null. Classical recognizers are calibrated for one fixed candidate against random text. Lasry ("the more powerful the search method, the more likely … spurious scores") and Z340 (the look-elsewhere effect) both identify this gap. Neither closes it.

### Gaps
- Pommerening's pages could not be opened; the reported numbers need checking against a copy of his lecture-notes PDF if one is found.
- I did not find COPACOBANA-specific plaintext-recognition papers in the time available.

## Q6. Model selection (MDL/BIC/Bayes factors) for cipher type or key length

### Takeaway
I found no paper that uses BIC, MDL or Bayes factors to choose cipher type or period from LM scores. The practice in tools is either a raw argmax (ciphersleuth, Hauer & Kondrak) or an ad hoc linear parameter penalty (personals-solver: −3 per key parameter).

### Cited Findings
- An extended search for MDL, BIC or Bayes factors with cipher type or key length returned only general MDL material and cipher papers using classifiers or neural key-length prediction. One example is a 2024 Cryptologia paper on a neural network for Vigenère key length — [tandfonline](https://www.tandfonline.com/doi/pdf/10.1080/01611194.2024.2351117) (snippet only)
- personals-solver's `score − PEN·k` (k = 26 or p) is in effect an AIC-like penalty with an uncalibrated weight (PEN = 3, tuned on dev) — [wordsa_batch.c](https://github.com/Frostbyrne/personals-solver/blob/master/src/wordsa_batch.c)
- Lasry/Reeds tie effective unicity to H(K) divided by the redundancy of the statistic, which is implicitly a parameter-count scaling — [Lasry 2018](https://kobra.uni-kassel.de/server/api/core/bitstreams/d902c8e5-e7ea-442c-af1c-4eeaece816d2/content)

### Inferences
- **Novelty verdict.**
  - **Already done** (cite, do not claim):
    - Penalizing families by key parameter count (personals-solver).
    - Per-family minimum-length rules tied to degrees of freedom (ciphersleuth).
    - Running the solver on shuffled controls of the same ciphertext with a fixed margin (personals-solver C1/C2).
    - Plaintext recognition as a hypothesis test with a fixed error rate (Friedman/Sinkov/Kullback via Pommerening).
    - Analytic effective unicity per statistic (Reeds 1977, Deavours 1977).
    - Empirical equivocation versus length per LM order (Ravi & Knight 2008).
    - Recognition that powerful search creates spurious high scores (Lasry 2018).
  - **Apparently new** (nothing found):
    1. An offline, pooled null of the breaker's best-wrong-solution scores, per (family, length), used to give conformal or Monte Carlo p-values with a finite-sample false-acceptance guarantee under exchangeability.
    2. Using those p-values to select the family across a heterogeneous family set, replacing penalty weights, with abstention when no family reaches alpha. This needs a multiplicity correction across families, for example Bonferroni or min-p calibration.
    3. An operational "empirical effective unicity length": the shortest length at which the breaker achieves a target power at a given alpha.
  - **Suggested honest phrasing:** "We recast cipher-family selection and solution acceptance as a calibrated test against the solver's own spurious-solution distribution. Plaintext recognition as a hypothesis test (Friedman, Sinkov, Kullback), analytic effective unicity (Reeds, Deavours), empirical equivocation (Ravi & Knight 2008) and per-instance shuffled controls (e.g., personals-solver) exist. To our knowledge, no prior work calibrates the best-of-search score of a metaheuristic breaker into conformal p-values with a stated false-acceptance guarantee, or uses them to replace complexity penalties and minimum-length rules in family selection."
  - **Caveat to state:** the guarantee holds only relative to the chosen null population. personals-solver's OCR near-identity false positives show that shuffled-text nulls miss structured non-cipher inputs.

### Gaps
- Searches were not exhaustive over Google Scholar: Scholar itself was not queried directly, and Semantic Scholar's API returned HTTP 429. There may be Cryptologia or HistoCrypt papers that use solver-on-random-text thresholds without using the terms searched.

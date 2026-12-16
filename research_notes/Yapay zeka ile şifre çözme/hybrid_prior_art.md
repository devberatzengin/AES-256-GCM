# Prior Art: Hybrid Statistical Breaker + LLM Repair/Judge Loop for Classical Cryptanalysis (Turkish focus)

Research date: 2026-12-15. Access notes: the Cryptologia full text of the DescryptTool paper returned HTTP 403, the Olson 2007 PDF could not be text-extracted, and the Hauer et al. 2014 ACL page had no abstract. Statements about those works are limited to what could be verified (see the Gaps sections).

## Q1. Neural LMs / LLMs as the scoring function or key-proposer inside classical cipher search

### Takeaway
Using neural LMs as the scorer inside classical-cipher search is well established (2018–2021, Knight / Sarkar / May groups). Prompting LLMs directly to decrypt is also benchmarked (2025). Both are prior art for "a better LM inside the search", but neither is the proposed loop in which an LLM rewrites the solver's output and the correction is fed back.

### Cited Findings
- Kambhatla, Mansouri Bigvand & Sarkar, EMNLP 2018 (D18-1102), "Decipherment of Substitution Ciphers with Neural Language Models". Beam search scores the *entire* candidate plaintext with a neural LM at each step, adds a neural rest-cost estimate, and improves over the n-gram beam search of Nuhn et al. (2013) on hard ciphers such as Beale. — [ACL Anthology D18-1102](https://aclanthology.org/D18-1102/)
- The related SFU M.Sc. thesis describes this as, to the authors' knowledge, the first use of a large pre-trained neural LM for decipherment. — [SFU Summit thesis](https://summit.sfu.ca/item/18588)
- Chu, Valenti & Knight, EMNLP 2020, "Solving Historical Dictionary Codes with a Neural Language Model". They build a lattice of candidate plaintext words per cipher word and search it with a neural LM, on the Wilkinson / Spanish Crown letters: "We are able to decipher 75.1% of the cipher-word tokens correctly." — [ACL Anthology 2020.emnlp-main.471](https://aclanthology.org/2020.emnlp-main.471/)
- Aldarrab & May, ACL 2021, "Can Sequence-to-Sequence Models Crack Substitution Ciphers?": "We propose an end-to-end multilingual model for solving simple substitution ciphers". Robust to noise, with no explicit language ID. — [ACL Anthology 2021.acl-long.561](https://aclanthology.org/2021.acl-long.561/); [arXiv 2012.15229](https://arxiv.org/abs/2012.15229)
- Hauer, Hayward & Kondrak, COLING 2014, "Solving Substitution Ciphers with Combined Language Models" (pp. 2314–2325). It combines LMs for substitution solving. Details could not be verified from the landing page. — [ACL Anthology C14-1218](https://aclanthology.org/C14-1218/)
- Megyesi, Sikora, Fornmark, Waldispühl, Kopal, Mikhalev, HistoCrypt, "Historical Language Models in Cryptanalysis: Case Studies on English and German". It tests whether hill climbing / simulated annealing on homophonic ciphers improve when the LM is trained on historical text. This is LM choice inside the SA fitness function. — [HistoCrypt / LiU ECP PDF](https://www.ecp.ep.liu.se/index.php/histocrypt/article/download/701/607/718)
- Korrapati et al., arXiv 2508.10235 (Aug 2025), "Can Transformers Break Encryption Schemes via In-Context Learning?". Given (ciphertext, plaintext) example pairs, a transformer infers mono-alphabetic substitution / Vigenère and must "decode a new cipher text word". There is no classical solver in the loop. — [arXiv 2508.10235](https://arxiv.org/abs/2508.10235)
- CipherBank (arXiv 2504.19093, 2025) benchmarks LLM decryption. It reports advanced models reach "only 45.14" on tasks solvable by human cryptanalysts, and it includes noised plaintexts. LLM-only, no hybrid solver described. — [arXiv 2504.19093](https://arxiv.org/html/2504.19093)
- "Benchmarking Large Language Models for Cryptanalysis and Side-Channel Vulnerabilities" (arXiv 2505.24621, 2025): zero/few-shot LLM decryption accuracy on classical and modern ciphers. — [arXiv 2505.24621](https://arxiv.org/html/2505.24621v2)
- Bastian, Esslinger, Hermann, Kopal, Lampesberger, HistoCrypt 2025, "Enhancing Classical Cipher Type Detection: Prompt Engineering with Common LLMs versus Usage of Custom AI Models". LLMs are used for cipher-type identification (a pre-search step), not repair. — [DSpace UT](https://dspace.ut.ee/items/0d1e8740-c53c-435a-b7f6-547c86a840e5)

### Inferences
- "Better LM inside the SA/beam scorer" is not new; neural LMs have been used as scorers since 2018. A project should not claim novelty for "LM-scored search" per se.
- None of the verified works above has an LLM *rewrite* a partial decryption and convert the rewrite back into key constraints.

### Gaps
- I did not find a paper that uses a modern instruction-tuned LLM (GPT-4 class) as the *per-step* fitness function inside SA. It is likely too slow and expensive; not confirmed either way.

## Q2. LLM post-correction of partial decryptions; agentic systems combining solvers and LLMs (DECRYPT/DESCRYPT, CrypTool, CTF agents)

### Takeaway
The closest prior art is **Kopal & Megyesi (2026), "The DescryptTool: agentic LLM-based workbench for decipherment of historical ciphers", Cryptologia**. An LLM agent orchestrates solvers (CrypTool-style hill climbing) and post-processes the output. I could not read the full text, so whether it feeds LLM corrections back into the key (the crib loop) is **unverified**. CTF agents (Cybench, NYU CTF, D-CIPHER, EnIGMA, KryptoPilot) write and run code, but they are general-purpose and not designed around a solver→repair→key-refit loop.

### Cited Findings
- DescryptTool: Kopal, N. & Megyesi, B. (2026). Cryptologia, 1–36, doi:10.1080/01611194.2026.2693460. Listed on the DESCRYPT project site. — [DESCRYPT site](https://descrypt.org/); [Tandfonline (403 to my fetcher)](https://www.tandfonline.com/doi/full/10.1080/01611194.2026.2693460)
- **UNVERIFIED (search-engine snippet summary only; full text inaccessible):** the agent reportedly launches a hill-climbing, score-based Vigenère solver to get best key and plaintext, then runs LLM correction/translation as post-processing. It also reportedly notes a failure mode in which the agent "repairs" words by guessing completions, which can mislead when the underlying mapping is still wrong. — [Tandfonline DOI page, as summarized by search](https://www.tandfonline.com/doi/full/10.1080/01611194.2026.2693460). The report writer should treat this as a lead to confirm, not as a fact.
- Search-result metadata describes DescryptTool as an agentic, LLM-driven workbench combining transcription, solver-based analysis, plaintext output and documentation, with a "dual-role agent architecture". Kopal's LinkedIn calls it a prototype that has since been substantially revised. — [search listing / LinkedIn](https://www.linkedin.com/in/nils-kopal-398b451a2/) (secondary; not fetched directly)
- Kopal, N. presented "The Automatic Decipherment of Rare Writings: The DescryptTool" at the Workshop on Philology Meets AI, Stockholm University, May 4–5, 2026. — [DESCRYPT site](https://descrypt.org/)
- CrypLLM (Kopal, Kray, Esslinger, HistoCrypt 2026, pp. 192–196) is a built-in chat assistant for CrypTool 2. The LLM calls tools that access application state to help build and analyze cryptographic workflows. — [DSpace UT CrypLLM](https://dspace.ut.ee/items/f1307c04-1b33-4829-8a67-fd0ed51d45c9/full); [handle](https://hdl.handle.net/10062/122099)
- Press coverage: Schneier (June 3, 2026): "Researchers are using machine learning algorithms to decrypt historical pencil-and-paper ciphers", linking a BBC Future article. The post does not describe LLM repair loops. — [Schneier on Security](https://www.schneier.com/blog/archives/2026/06/ai-used-to-decrypt-medieval-ciphers.html); [BBC Future](https://www.bbc.com/future/article/20260527-plots-love-letters-and-diplomacy-the-medieval-secrets-being-revealed-by-ai)
- Cybench: 40 professional CTF tasks. In v1, Claude 3.5 Sonnet solved 17.5% without subtask guidance. — [arXiv 2408.08926](https://arxiv.org/html/2408.08926v2)
- NYU CTF Bench: 200 CSAW challenges, open-source framework. — [arXiv 2406.05590](https://arxiv.org/html/2406.05590v3)
- D-CIPHER, a multi-agent CTF framework (Planner/Executor/Auto-prompter), reports 22.0% on NYU CTF Bench and 22.5% on Cybench. — [arXiv 2502.10931](https://arxiv.org/html/2502.10931v2)
- HackSynth-GRPO / "random-crypto" benchmark has procedurally generated crypto challenges with a "Classical" archetype (Caesar, Vigenère, substitution). — [arXiv 2506.02048](https://arxiv.org/html/2506.02048v1)
- KryptoPilot (arXiv 2601.09129, Jan 2026) is a knowledge-augmented LLM agent for crypto CTF exploitation. Its v2 (Sep 2026) was **withdrawn** by the authors, who say it should not be cited as valid. — [arXiv 2601.09129](https://arxiv.org/abs/2601.09129)
- CryptanalysisBench (Fluri, Shafran, Carlini, Jagielski, Nasr, Dunkelman, Ronen, Tramèr; arXiv 2607.18538, July 2026): 191 tasks on modern primitives (NIST competitions). Not classical ciphers. — [arXiv 2607.18538](https://arxiv.org/abs/2607.18538)

### Inferences
- DescryptTool is very likely the nearest neighbor: an LLM agent plus a statistical solver plus LLM post-processing on historical ciphers. If its full text shows the LLM-corrected plaintext being re-imposed as constraints on the key (a crib-like loop), the remaining novelty narrows to (i) Turkish, (ii) explicit loop design and evaluation, and (iii) the LLM-judge component.
- The reported "guessing completions" failure mode (if confirmed) is directly relevant. The proposed loop should *validate* LLM repairs by re-deriving the key and re-scoring with the n-gram LM, rather than trusting the LLM text.
- CTF agents solve classical ciphers ad hoc (writing scripts, trying decoders). I found no CTF paper describing a structured solver→LLM-repair→key-refit loop.

### Gaps
- DescryptTool full text (architecture, feedback loop, languages, evaluation) is not accessible here (403). It needs institutional access or the author's preprint.
- I could not verify how the EnIGMA / InterCode-CTF agents handle classical ciphers specifically; they were not fetched.

## Q3. LLM-as-judge for plaintext recognition / spurious-solution detection

### Takeaway
I found no published work that specifically uses an LLM as the judge of "is this candidate decryption meaningful text" inside a brute-force or SA pipeline. Existing tools use statistical or dictionary checkers.

### Cited Findings
- Ciphey has a cipher-detection module plus a customisable NLP "Language Checker Interface" that detects when text becomes plaintext. This is rule/statistics-based, not an LLM. — [Bournemouth CERT mirror of Ciphey description](https://cert.bournemouth.ac.uk/cipheyautomated-decryption-tool-input-encrypted-text-get-the-decrypted-text-back/)
- Generic LLM-as-judge literature exists, with noted reliability issues, but not for plaintext detection. — [CSA blog](https://cloudsecurityalliance.org/blog/2025/10/28/using-an-llm-as-a-judge)

### Inferences
- The LLM-judge step (especially for short Turkish ciphertexts, where n-gram scores give spurious high-fitness solutions) appears under-explored. It is plausibly novel as an evaluated component, though conceptually a straightforward application.

### Gaps
- Ciphey's current source was not inspected for any LLM plug-in. Third-party forks may exist.

## Q4. Pre-LLM prior art for the "repair" step (crib / word-pattern / dictionary refinement)

### Takeaway
"Partial decryption → word completion → key refinement" is classical: dictionary / word-pattern attacks and crib dragging. The LLM-repair step is a modern instance of that idea, so the novelty lies in the LLM doing context-aware completion, not in the loop concept itself.

### Cited Findings
- Olson (2007), "Robust Dictionary Attack of Short Simple Substitution Ciphers", Cryptologia. This is a dictionary/word-pattern attack. — [PDF (U. Michigan APRIL lab)](https://april.eecs.umich.edu/media/pdfs/olson2007crypt.pdf). (Title and venue are from my background knowledge; the PDF text could not be extracted for exact quotes, so verify.)
- Chu et al. 2020 (above) search word-candidate lattices with a neural LM. This is word-level completion constrained by the cipher. — [ACL Anthology](https://aclanthology.org/2020.emnlp-main.471/)
- Hill climbing works on historical ciphers because partially correct keys yield partially correct plaintext (poor diffusion). This is exactly the property the repair loop exploits. — [ResearchGate, Polybius-like cipher hill climbing](https://www.researchgate.net/publication/376385227_Cryptanalysis_of_a_Special_Polybius-Like_Cipher_Using_Hill-Climbing)
- Lasry's methodology for classical cipher cryptanalysis (SA/HC with LM scoring). — [Kassel UP open-access](https://www.uni-kassel.de/upress/online/OpenAccess/978-3-7376-0458-1.OpenAccess.pdf); [CrypTool talk PDF](https://www.cryptool.org/media/post-contents/20-years-cryptool/CT20years_Modern_Cryptanalysis_of_Historical_Ciphers.pdf)

### Inferences
- A good paper framing: "LLM-as-crib-generator". The LLM proposes likely plaintext words, which act as cribs to constrain the key, and the statistical solver verifies them. This connects explicitly to the crib/dictionary tradition.

### Gaps
- Hauer et al. 2014 details (whether word-level LMs refine partial keys) were not verified.

## Q5. Turkish / morphologically rich languages; GitHub projects (2023–2026)

### Takeaway
I found no Turkish-specific LLM-assisted (or even well-documented n-gram) classical cipher solver in the literature or on GitHub. Multilingual work exists (Aldarrab & May; HistoCrypt English/German LMs), but none of it targets agglutinative Turkish. Public SA solver repos are English n-gram only, with no LLM step.

### Cited Findings
- A Turkish-language search returned only English sources (generic n-gram hill-climbing tutorials). Language-specific n-gram models are necessary: "A French or German plaintext needs a French/German n-gram model." — [AMU crypto book ch. 9](https://bnaskrecki.faculty.wmi.amu.edu.pl/crypto/book/part3_polygraphic_ciphers/ch09_automated_cryptanalysis.html)
- Representative GitHub SA/HC solvers have no LLM component: theikkila/substitution-cipher-SA-solver (trigram SA), keeratpreet/substitution-cipher-cryptanalysis (C++ quadgram SA), Nickory/SABCA, pnasis/RuneBreaker ("multilingual ... character n-gram language models and heuristic search"), beldenge/Zenith (homophonic), stblake/colossus. — [theikkila](https://github.com/theikkila/substitution-cipher-SA-solver); [keeratpreet](https://github.com/keeratpreet/substitution-cipher-cryptanalysis); [SABCA](https://github.com/Nickory/SABCA---Simulated-Annealing-Based-Cipher-Analysis); [RuneBreaker](https://github.com/pnasis/RuneBreaker); [Zenith](https://github.com/beldenge/Zenith); [colossus](https://github.com/stblake/colossus)
- Historical-LM work by Megyesi et al. shows that LM *language/period* matters for SA success, which supports building Turkish-specific LMs. — [HistoCrypt PDF](https://www.ecp.ep.liu.se/index.php/histocrypt/article/download/701/607/718)

### Inferences
- Turkish adds specific challenges: agglutination (long words, many suffixes, so word-dictionary attacks are weak), the 29-letter alphabet, and dotted/dotless i. These make LLM-based morphology-aware repair (e.g., GUVENKIGI → GUVENLIGI) more valuable than dictionary lookup. This is a defensible contribution angle.
- **Novelty verdict (honest):** The individual pieces are prior art: LM-scored SA/beam search (2014–2021), LLM orchestration of classical solvers with LLM post-processing (DescryptTool 2026, CrypLLM 2026), LLM-only decryption benchmarks (2025), and crib/dictionary refinement (pre-LLM). What appears new, within what could be verified, is: (1) a *closed loop* in which LLM-repaired plaintext is converted back into key constraints and re-verified by the statistical scorer; (2) an LLM-as-judge for spurious-solution rejection, evaluated quantitatively; (3) application to and evaluation on **Turkish**. Claim (1) is at risk until the DescryptTool full text is checked.
- Suggested phrasing (Turkish): "Bildiğimiz kadarıyla, istatistiksel anahtar aramasını (benzetimli tavlama + n-gram dil modeli) bir büyük dil modelinin kısmi çözümü onarması ve bu onarımın anahtara geri beslenmesi (crib benzeri döngü) ile birleştiren ve bunu Türkçe klasik şifreler üzerinde sistematik olarak değerlendiren bir çalışma bulunmamaktadır. En yakın çalışma, tarihî şifrelerde LLM ajanının çözücüleri yönettiği ve çıktıyı sonradan işlediği DescryptTool'dur (Kopal & Megyesi, 2026); nöral dil modellerinin arama içinde puanlayıcı olarak kullanımı ise 2018'den beri bilinmektedir (Kambhatla vd., 2018)."

### Gaps
- GitHub code search for "LLM + annealing cipher" returned no hits; private or unindexed repos cannot be ruled out.
- No Turkish academic (DergiPark / YÖK Tez) sources were searched directly. A DergiPark search for "klasik şifre kriptanaliz Türkçe n-gram" is recommended before final claims.

## UPDATE: DescryptTool full text read (open access, tandfonline, 2026-12-15)
Kopal & Megyesi, "The DescryptTool: agentic LLM-based workbench for decipherment of historical ciphers", Cryptologia, published online 07 Sep 2026, https://www.tandfonline.com/doi/full/10.1080/01611194.2026.2693460 (Open access).
- LLM agent (Observer / Orchestrator) calls local solvers (simple substitution, Vigenère, homophonic) via tool calls; agent forms cipher-family hypothesis from statistics, runs solver, "validate the result, and either rerun ... switch to another plausible solver, or stop and report uncertainty".
- Languages in evaluation: English, German, Latin (historical ciphers Borg, Maximilian II, UCL Brougham). No Turkish.
- NO feedback loop from LLM repair to key. Quote: "when presented with partially correct output, the agent may attempt to 'repair' words by guessing completions, which can push the plaintext in the wrong direction if the underlying mapping is still incorrect. Consequently, homophonic solutions ... benefit from human inspection and iterative refinement (e.g., locking confirmed mappings) before a ciphertext is considered definitively solved."
- Quote: "Any translation, normalized reading, or LLM-written linguistic correction is reported separately as interpretive post-processing and should not be conflated with the cryptanalytic solver output."
- Failures: "convergence to a fluent but incorrect plaintext that scores well under the solver's used n-gram language model ... especially for short ciphertexts, which can 'fool' the agent."
=> Verdict: the closed loop (LLM proposes word repairs -> converted to locked key mappings -> solver re-runs and n-gram score verifies) is NOT in DescryptTool; they name it (by humans) as needed and flag unverified LLM repair as a risk. Our idea directly addresses their stated limitation.

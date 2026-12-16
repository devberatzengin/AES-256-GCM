# Applications, Benchmarks and Evaluation Practices for a Novel Contribution: Automatic Classical-Cipher Identification and Breaking (Turkish focus)

Verification legend: [V] = page or abstract fetched or seen in search results during this session. [B] = standard bibliographic record given from background knowledge and **not re-fetched in this session**. Check [B] items before citing them.

## Q1. Benchmarks and datasets for classical cipher identification and breaking: is there a standard short-text, multilingual (non-English) benchmark?

### Takeaway
There is **no standard benchmark for short-text, multilingual classical-cipher identification and breaking**. The de facto identification "benchmark" is NCID's generator: 55–56 ACA cipher types with English Project Gutenberg plaintexts, produced synthetically. LLM-era benchmarks (CipherBank, Maskey et al., CipherBench) are English-only, and they test decryption *given the cipher*, not blind identification, breaking or abstention. Non-English work is limited to historical decipherment (DECODE/DECRYPT, Swedish/English homophonic) and isolated Turkish theses or papers. **A Turkish (or multilingual) short-text identify+break+abstain benchmark is a real, fillable gap.**

### Cited Findings
- **Nuhn & Knight (2014), "Cipher Type Detection", EMNLP 2014, pp. 1769–1773, DOI 10.3115/v1/D14-1185.** This is the founding ML paper on cipher-type detection. It frames the pipeline as (1) identify method, (2) find key, (3) decrypt. It notes that the ACA defines 56 cipher types and that earlier work covered only a couple, and it compares against a single earlier browser-based classifier trained on 16,800 ciphertexts. [V] — [ACL Anthology](https://aclanthology.org/D14-1185/)
- A later paper summarizes the 2014 state as "58.5% of the evaluated ciphertexts correctly associated with the right cipher type". [V, secondary] — [Bastian et al. 2025 record](https://dspace.ut.ee/items/67639999-6464-48e5-a7ef-4b312a121490)
- **Leierzopf, Kopal, Esslinger, Lampesberger, Hermann (2021), "A Massive Machine-Learning Approach For Classical Cipher Type Detection Using Feature Engineering", HistoCrypt 2021, DOI 10.3384/ecp183164.** The study covers 56 ACA cipher types, releases the NCID suite, and reports a best model at 80.24%, "improving state of the art by 37%". [V] — [HistoCrypt 2021](https://ecp.ep.liu.se/index.php/histocrypt/article/view/164)
- **NCID GitHub (cryptool-org/ncid).** The models are FFNN, LSTM, Transformer and Naive Bayes, trained on the 55 ACA ciphers, with a later extension to rotor machines (Enigma, M-209, Purple, Sigaba, Typex). Plaintexts come from **Project Gutenberg** and are downloaded automatically by train.py and eval.py. In other words, the dataset is a generator, not a fixed public test set. An ensemble figure of **82.78%** is quoted. [V] — [GitHub NCID](https://github.com/cryptool-org/ncid); [CrypTool NCID page](https://legacy.cryptool.org/en/cto/ncid). Note: 82.78% (later ensemble, AusDM 2021 "Detection of Classical Cipher Types with Feature-Learning Approaches", [preprint PDF](https://www.cryptool.org/download/ncid/Detect-Classical-Cipher-Types-with-Feature-Learning_AusDM2021_PrePrint.pdf)) and 80.24% (HistoCrypt 2021) are two different papers and figures. I could not extract the AusDM PDF text, so its length and language details are unverified.
- **Bastian, Esslinger et al. (2025), "Enhancing Classical Cipher Type Detection: Prompt Engineering with Common LLMs versus Usage of Custom AI Models", HistoCrypt 2025 (Poznań, 16–18 June 2025), pp. 1–11.** The paper tests open-source LLMs and ChatGPT on the same 60 cipher classes (55 ACA plus 5 WWII). **NCID still significantly outperforms LLMs** at cipher-type detection. [V] — [FH OÖ record](https://pure.fh-ooe.at/en/publications/enhancing-classical-cipher-type-detection-prompt-engineering-with/); [UT DSpace](https://dspace.ut.ee/items/67639999-6464-48e5-a7ef-4b312a121490)
- **Dalton & Stamp (2023), "Classifying World War II Era Ciphers with Machine Learning", arXiv:2307.00501.** The paper classifies Enigma, M-209, Sigaba, Purple and Typex with SVM, k-NN, **Random Forest**, MLP, LSTM, ELM and CNN. Accuracy exceeds 97% at **1,000 characters** with random keys and plaintext. **Classic ML ≥ deep learning.** Length effects are studied, but no numbers appear in the abstract. [V] — [arXiv](https://arxiv.org/abs/2307.00501). This supports a Random-Forest design but shows that evaluations use long texts.
- **DECODE / DECRYPT (Megyesi et al.).** DECODE is a database of over 8,000 encrypted historical sources (14th century to 1965) with metadata. DECRYPT is a pipeline covering cataloguing, transcription, cryptanalysis and context, with simple and homophonic substitution solvers in CrypTool. Reference: Megyesi et al., "Decryption of historical manuscripts: the DECRYPT project", *Cryptologia* 44(6), 2020, 545–559, DOI 10.1080/01611194.2020.1716410. [V, via search snippets] — [SU project page](https://su.se/english/research/research-projects/decipherment-of-historical-manuscripts); [UvA record](https://dare.uva.nl/id/9db9c73b-4f87-4cec-bea4-8a14f5b7d3c5); [SLTC 2024 abstract](https://sltc2024.github.io/abstracts/megyesi.pdf). These are real historical manuscripts, mostly homophonic and nomenclator ciphers in European languages, and **not a benchmark of short modern ciphertexts with ground-truth type labels for the 7 classes you use**.
- **Bruton, Beloucif, Megyesi (June 2026), "Attention-Augmented LSTMs for Automatic Homophonic Ciphertext Decipherment", arXiv:2606.05078.** The model reaches near-perfect character accuracy on historical **English and Swedish** texts (1500–1899), assuming a known homophone pool. It does no type identification. [V] — [arXiv](https://arxiv.org/abs/2606.05078). This is evidence that recent non-English work is historical-homophonic, not modern triage.
- **CipherBank (Li, Pei, Sun, … Lijun Wu, 2025), arXiv:2504.19093, Findings of ACL 2025.** The benchmark has 2,358 problems from 262 plaintexts and 9 algorithms (Rot13, Atbash, Polybius, Vigenère, Reverse, SwapPairs, and the custom DualAvgCode, ParityShift and WordShift). The best 3-shot average is Claude-3.5-Sonnet at 45.14 and o1 at 40.59. The examples are English and no non-English plaintext is mentioned. [V] — [arXiv HTML](https://arxiv.org/html/2504.19093v1); [ACL Findings PDF](https://preview.aclanthology.org/display_plenaries/2025.findings-acl.309.pdf)
- **Maskey, Zhu, Naseem (2025), "Benchmarking LLMs for Cryptanalysis and Mismatched-Generalization" / "…and Side-Channel Vulnerabilities" (title changed between versions), arXiv:2505.24621.** The dataset has 4,509 samples: 501 English plaintexts × 9 ciphers (Caesar shift 3, Atbash, Morse, Bacon, Rail Fence, Playfair, Vigenère with **fixed key "SECRETKEY"**, RSA, AES). It contains 76 short texts (≤100 characters) and 68 long ones (~300 characters). **English only.** No peer-reviewed venue is listed. [V] — [arXiv v2](https://arxiv.org/html/2505.24621v2)
- **"CipherBench" = Handa, Zhang, Saeidi, Kumbhar, Baral (2024), "When 'Competency' in Reasoning Opens the Door to Vulnerability: Jailbreaking LLMs via Novel Complex Ciphers", arXiv:2402.10601** (named "CipherBench" by Maskey et al.). [V, via the Maskey et al. reference list] — [arXiv](https://arxiv.org/abs/2402.10601)
- **Turkish-specific cryptanalysis.** Arda, Buluş, Yerlikaya (Trakya Univ., EMO papers) study a Turkish-alphabet Vigenère (29×29 table) using Kasiski and IC. They give a Turkish IC of about 0.059 and conclude that cryptanalysis is language-dependent. [V, snippets only] — [EMO PDF 1](https://www.emo.org.tr/ekler/1da609c519d77b2_ek.pdf); [EMO PDF 2](https://www.emo.org.tr/ekler/4f2ebeab937ca12_ek.pdf). A YÖK thesis covers "Attacking Turkish texts encrypted by homophonic cipher". [V, record only] — [YÖK Açık Bilim](https://acikbilim.yok.gov.tr/handle/20.500.12812/87017). A differential-evolution Vigenère paper notes key spaces of 29^m for Turkish vs 26^m for English. [V, snippet] — [Academia](https://www.academia.edu/146010620/Cryptanalysis_of_Polyalphabetic_Cipher_Using_Differential_Evolution_Algorithm)
- **Non-LLM multilingual decipherment.** Kambhatla et al. / Aldarrab & May line of work: "Can Sequence-to-Sequence Models Crack Substitution Ciphers?" (arXiv:2012.15229) solves 1:1 substitution ciphers in **14 languages** without explicit language identification. [V, search snippet] — [ar5iv](https://ar5iv.labs.arxiv.org/html/2012.15229). Author attribution not re-verified; the arXiv ID is reliable.

### Inferences
- The identification literature (Nuhn & Knight → NCID → Bastian 2025) evaluates **type accuracy only**, on English synthetic text, usually at hundreds of characters or more. The LLM literature evaluates **decryption given known cipher and often a fixed key**. Neither evaluates the **end-to-end chain** (unknown blob → encoding/hash/cipher → type → key-less break → accept or abstain), which is exactly what your system does.
- A small, released **Turkish short-text triage benchmark** would be the first non-English benchmark in this space that we could find. Suggested content: lengths of 20/40/80/160/320 characters; 7 classical classes plus encodings, hashes and AES-GCM packets plus "random/unknown" negatives; nested layers; a fixed test split with seeds. This needs only modest effort, because the generator already exists in your codebase.

### Gaps
- I did not search Kaggle or CTF challenge datasets (e.g., CTFtime archives, picoCTF crypto). No verified benchmark of that kind is listed here.
- The NCID AusDM 2021 length-vs-accuracy curves and minimum ciphertext length are unverified (PDF text not extractable).
- I did not confirm whether DECODE exposes a downloadable, labeled cipher-type split.

## Q2. Evaluation practices: end-to-end accuracy, false acceptance, selective prediction / risk–coverage, calibration — has any cryptanalysis paper used them?

### Takeaway
**I found no cryptanalysis or cipher-identification paper that reports selective-prediction (risk–coverage), calibration (ECE / reliability diagrams), conformal sets, or false-acceptance of wrong decrypts.** Cipher papers report top-1 type accuracy. LLM-cipher papers report EM, BLEU and normalized Levenshtein. Your "false acceptances 30% → 3% with abstention" result maps directly onto the selective-classification framework and appears to be **novel in this domain**.

### Cited Findings
- Cipher-ID papers report plain classification accuracy (80.24% in HistoCrypt 2021; 82.78% for the NCID ensemble; >97% at 1,000 characters in Dalton & Stamp). [V] — [HistoCrypt 2021](https://ecp.ep.liu.se/index.php/histocrypt/article/view/164); [NCID](https://github.com/cryptool-org/ncid); [arXiv 2307.00501](https://arxiv.org/abs/2307.00501)
- Maskey et al. use Exact Match, BLEU and Normalized Levenshtein (plus BERTScore in the appendix). They note that NL gives random "Lorem Ipsum" output about 0.18–0.19, so high NL or BLEU can coexist with zero exact decryption. This is a "plausible-but-wrong output" problem analogous to your optimized wrong decrypts. [V] — [arXiv 2505.24621v2](https://arxiv.org/html/2505.24621v2)
- A targeted search for cryptanalysis combined with reject option, selective prediction or conformal returned **no cipher-identification hits**. The closest results were general reject-option work and conformal prediction *on* encrypted data, which is a different problem. [V] — Szabadváry et al. 2025, ML with reject option via conformal prediction, error–reject curves: [arXiv 2506.21802](https://arxiv.org/abs/2506.21802); Balinsky et al. (Cardiff), conformal prediction under a deterministic cipher: [ORCA PDF](https://orca.cardiff.ac.uk/id/eprint/189541/1/BKB_privacy.pdf)
- Security analogue: conformal prediction has been used to defer low-confidence predictions in Windows PE malware classification (2025, per search snippet). [V, snippet only; exact paper not pinned down] — [search result arXiv 2512.18495](https://arxiv.org/pdf/2512.18495v1). Verify before citing.
- **Foundational references [B]:**
  - Chow, C. K. (1970), "On optimum recognition error and reject tradeoff", *IEEE Trans. Information Theory* 16(1):41–46, DOI [10.1109/TIT.1970.1054406](https://doi.org/10.1109/TIT.1970.1054406).
  - El-Yaniv & Wiener (2010), "On the Foundations of Noise-free Selective Classification", *JMLR* 11:1605–1641, [JMLR](https://www.jmlr.org/papers/v11/el-yaniv10a.html).
  - Geifman & El-Yaniv (2017), "Selective Classification for Deep Neural Networks", NeurIPS 2017, [arXiv:1705.08500](https://arxiv.org/abs/1705.08500). Introduces risk–coverage curves and SGR guaranteed-risk thresholds.
  - Guo, Pleiss, Sun, Weinberger (2017), "On Calibration of Modern Neural Networks", ICML 2017, [arXiv:1706.04599](https://arxiv.org/abs/1706.04599). Covers ECE, reliability diagrams and temperature scaling.
  - Angelopoulos & Bates (2021), "A Gentle Introduction to Conformal Prediction and Distribution-Free Uncertainty Quantification", [arXiv:2107.07511](https://arxiv.org/abs/2107.07511).
  - Vovk, Gammerman, Shafer (2005), *Algorithmic Learning in a Random World*, Springer.

### Inferences
- **A cheap, high-value evaluation upgrade:**
  - Report **risk–coverage curves and AURC** for the final "accept decrypt" decision.
  - Report **ECE and reliability diagrams** for the confidence score.
  - Report the **false-acceptance rate at fixed coverage**.
  - Optionally use split-conformal thresholds that guarantee FAR ≤ α (e.g., 5%) on the calibration set. This is a principled replacement for a hand-tuned threshold.
  - Your calibration on *optimized wrong decrypts* (hard negatives produced by the breaker itself) is the key methodological point. Standard calibration uses held-out natural errors, but here the adversary is the optimizer, which pushes wrong keys toward high LM scores.
- Separate the reported **errors by stage**: identification error, break failure, and false acceptance. No prior cipher paper breaks errors down this way.

### Gaps
- I did not exhaustively search Cryptologia for "confidence" or "false positive" in solvers (e.g., CrypTool's own plaintext-scoring thresholds). Absence is based on searches, not a full literature sweep.

## Q3. Forensics / CTF / SOC triage tools and LLM cipher-solving performance (short, non-English)

### Takeaway
Practical triage tools (CyberChef Magic, Ciphey) do layered decode+crack but are **English-scored** and **not formally evaluated**. Forensics research focuses on encrypted vs compressed byte fragments (EnCoD), not text ciphers. LLMs solve Caesar, Atbash and Morse well but fail on Vigenère, Playfair and transposition. LLMs also underperform NCID at type identification, and **no LLM study varies the plaintext language**. A "lightweight Turkish statistical system vs frontier LLMs on short Turkish ciphertexts" comparison is open territory.

### Cited Findings
- **CyberChef "Magic" (GCHQ).**
  - Detects encodings (Base64, hex, Gzip…) by pattern matching and recurses to a configurable depth.
  - **Scores candidates with a chi-squared test against English Wikipedia byte frequencies.** For Turkish text this is a mismatched language prior.
  - [V] — [CyberChef wiki](https://www.github.com/gchq/CyberChef/wiki/Automatic-detection-of-encoded-data-using-CyberChef-Magic)
- **Ciphey.**
  - "Fully automated decryption/decoding/cracking" tool covering 50+ encodings, classical ciphers and hashes.
  - Uses an NLP plaintext detector and an "AuSearch" search over decodings.
  - Benchmarks against CyberChef are **self-reported** (e.g., 42× Base64 in ~2 s vs ~6 s).
  - No peer-reviewed evaluation and no third-party benchmark were found.
  - [V] — [Ciphey GitHub](https://de.github.com/Ciphey/Ciphey); [PyPI](https://pypi.org/project/ciphey/5.13.0/)
  - These are the **closest functional competitors** to your system and must be baselines.
- **EnCoD (De Gaspari et al., 2020/2022).**
  - Entropy is a poor proxy because compressed data is also high-entropy, and existing tests "cannot reliably tell apart encryption and compression".
  - EnCoD's learned classifier reaches 86% on 512-byte fragments (94% encrypted vs pure zip/gzip).
  - Journal version: *Neural Computing and Applications*, DOI 10.1007/s00521-022-07586-7.
  - [V] — [arXiv 2010.07754](https://arxiv.org/abs/2010.07754); [Springer](https://link.springer.com/article/10.1007/s00521-022-07586-7)
  - Related: [arXiv 2103.17059](https://arxiv.org/pdf/2103.17059) compares methods on a standardized dataset; a [TalTech thesis](https://digikogu.taltech.ee/en/Download/3b18c60d-8d50-4dce-be32-56783e30fe75) covers entropy-based encryption identification.
  - Relevance: your AES-GCM-packet vs random vs encoding branch belongs to this line of work.
- **FLOSS (Mandiant FLARE Obfuscated String Solver)** automatically extracts and deobfuscates strings from malware. [B] — [GitHub mandiant/flare-floss](https://github.com/mandiant/flare-floss). This is binary-level, not cipher identification.
- **LLM performance (Maskey et al. 2025, English).**
  - Zero-shot EM by cipher:
    - Caesar: Claude 3.5 Sonnet 0.98, GPT-4o 0.66.
    - Atbash: Claude 0.92, GPT-4o 0.12.
    - Morse: Claude 0.96, GPT-4o 0.81.
  - **Near-zero EM for all models** on Bacon, Rail Fence, Playfair and Vigenère (fixed key!), AES and RSA.
  - Overall zero-shot EM: Claude 0.32, GPT-4o 0.18. Gemini 1.5 Pro and Mistral 7B were near 0.
  - **Short texts were not harder for LLMs.** GPT-4o was 0.29 short vs 0.19 long, Claude 0.42 vs 0.41.
  - [V] — [arXiv 2505.24621v2](https://arxiv.org/html/2505.24621v2)
- **CipherBank failure modes.** LLMs insert, omit or rewrite content, substitute plausible synonyms ("shortcut reasoning from semantics"), mis-decrypt names, and are sensitive to noise (Claude-3.5 fell from 59.17 to 25.08 with noise). Encrypting numbers also hurts. [V] — [arXiv 2504.19093](https://arxiv.org/html/2504.19093v1). Implication: LLM outputs are *fluent but wrong*, which is exactly the false-acceptance risk a calibrated abstaining system is meant to control.
- A 2025 in-context cipher study (arXiv:2508.10235) finds GPT-4-class models decrypt "a substantial fraction of simple classical ciphers", but success "does not extend to harder cases" (monoalphabetic substitution, Vigenère). [V, search snippet only] — [arXiv 2508.10235](https://www.arxiv.org/pdf/2508.10235)
- For type identification, **NCID significantly outperforms LLMs** (Bastian et al., HistoCrypt 2025). [V] — [FH OÖ](https://pure.fh-ooe.at/en/publications/enhancing-classical-cipher-type-detection-prompt-engineering-with/)
- **No LLM cipher evaluation with non-English plaintext was found.** A search explicitly for this returned only English benchmarks. The closest multilingual result is "Decipherment-Aware Multilingual Learning in Jointly Trained Language Models" (arXiv:2406.07231), which uses an English/Fake-English setup, and an observation that cipher embeddings can overlap with low-resource languages. [V, snippet] — [arXiv 2406.07231](https://arxiv.org/pdf/2406.07231)

### Inferences
- **LLM-comparison angle with expected outcomes (hypotheses, to be tested):**
  - On Turkish short ciphertexts, frontier LLMs will probably still handle Caesar, Atbash and Base64.
  - They will likely do worse than in English for substitution, Vigenère and transposition. Turkish characters (ç, ğ, ı, İ, ö, ş, ü), the 29-letter alphabet, and BPE tokenization of Turkish all add difficulty.
  - They will **never abstain**.
  - A few-MB statistical system with calibrated abstention could match or beat them on Vigenère and transposition at a tiny fraction of the cost, and the system's main advantage would be **a much lower false-acceptance rate**.
  - Report cost/latency alongside accuracy.
- Ciphey and CyberChef Magic should be baselines on the Turkish benchmark. Their English-frequency scoring makes them a natural strawman for "language-mismatched plaintext scoring". Treat this as a hypothesis and verify by running them.

### Gaps
- I found no peer-reviewed evaluation of Ciphey or CyberChef Magic accuracy.
- I found no published LLM results on Turkish ciphertext. This must be measured by the project itself.
- I did not search SOC / malware-triage papers on Base64/XOR/hex "encoding detection" in scripts (e.g., PowerShell obfuscation detection). This area is relevant but not covered here.

## Q4. Low-resource-language cipher/encoding obfuscation as a security issue (content moderation, LLM jailbreaks), Turkish angle

### Takeaway
Cipher and encoding jailbreaks (CipherChat; Base64/Caesar obfuscation) and low-resource-language jailbreaks are well documented. Defenses that **decode before classifying** exist (DecipherGuard), and multilingual jailbreak data is acknowledged to be scarce. **No work combines the two (cipher/encoding obfuscation of *Turkish* text) or studies Turkish moderation evasion via encodings.** A Turkish "decode-then-moderate" preprocessor with calibrated abstention is a plausible, novel application, and your system is essentially that preprocessor.

### Cited Findings
- **CipherChat: Yuan, Jiao, Wang, Huang, He, Shi, Tu (2023/2024), "GPT-4 Is Too Smart To Be Safe: Stealthy Chat with LLMs via Cipher", ICLR 2024, arXiv:2308.06463.**
  - Covers 11 unsafe domains in **English and Chinese**.
  - The best English cipher (ASCII) bypassed safety at 23.7% on GPT-3.5-Turbo and 72.1% on GPT-4. The best Chinese cipher (Unicode) reached 17.4% and 45.2%.
  - More capable models produced less safe responses under ciphers.
  - "SelfCipher" (role-play only) outperformed real ciphers.
  - [V] — [arXiv](https://arxiv.org/abs/2308.06463v2); [ICLR 2024 poster](https://www.iclr.cc/virtual/2024/poster/18817)
- **Yong, Menghini, Bach (2023), "Low-Resource Languages Jailbreak GPT-4", arXiv:2310.02446, NeurIPS 2023 workshop.** Translating unsafe prompts into low-resource languages raised the GPT-4 bypass rate from <1% to 79%. High- and mid-resource languages had much lower success. [V] — [arXiv](https://arxiv.org/abs/2310.02446v1). Turkish membership in their 12 languages is **unverified**. Another study ("The Achilles Heel of LLMs", arXiv:2401.13136) classes Turkish as **high-resource**. [V, snippet] — [ar5iv](https://ar5iv.labs.arxiv.org/html/2401.13136). The "low-resource" framing for Turkish is therefore weak. Frame it as "non-English / morphologically rich / non-ASCII alphabet" instead.
- **Handa et al. (2024), arXiv:2402.10601.** Jailbreaking via novel complex ciphers; reasoning competence opens vulnerability. [V via citation] — [arXiv](https://arxiv.org/abs/2402.10601)
- **Bijection learning (arXiv:2410.01294).** "Endless jailbreaks" using arbitrary learned character bijections, which are in effect substitution ciphers. [V, search result] — [arXiv](https://arxiv.org/html/2410.01294v2)
- **Defenses:**
  - **DecipherGuard** (Yang, Fu, Tantithamthavorn, Arora, Chua). arXiv:2509.16870, APSEC 2026 (per arXiv listing). A local guardrail with a "lightweight deciphering layer" before safety classification. Evaluated on more than 22,000 queries and 10 jailbreak methods, it reports a 94% defense success rate. A search snippet says the layer handles Base64 and Caesar and translates non-English prompts to English, but the abstract does not list decoders. [V] — [arXiv](https://arxiv.org/abs/2509.16870)
  - **OmniGuard** (arXiv:2505.23856) treats low-resource languages and "cipher languages" (base64/caesar) as one detection problem. [V, snippet] — [arXiv](https://arxiv.org/html/2505.23856v1)
  - **CPT-Filtering** (arXiv:2510.26847) flags encoded prompts by characters-per-token without decoding. [V] — [arXiv](https://arxiv.org/html/2510.26847v1)
  - **AWS Bedrock Guardrails** blog notes nested encodings (ROT13 → hex → Base64) and recommends output filtering. [V] — [AWS blog](https://aws.amazon.com/blogs/security/protect-your-generative-ai-applications-against-encoding-based-attacks-with-amazon-bedrock-guardrails)
  - A 2026 paper (arXiv:2606.11202) observes that multilingual jailbreak data is scarce, especially in low-resource languages. [V, snippet; title not confirmed] — [arXiv](https://arxiv.org/html/2606.11202v1)
- **Turkish moderation datasets:**
  - Çöltekin (LREC 2020), 36,232 tweets, about 77% F1. [V] — [ACL Anthology](https://aclanthology.org/2020.lrec-1.758)
  - TOLID (Kurt & Yücel Demirel, *Electrica* 2026). [V] — [record](https://avesis.iuc.edu.tr/publication/details/ea9ab27b-1f3e-455e-b16b-32a053a132e6/tolid-turkish-offensive-language-identification-dataset-and-transformer-based-benchmarks)
  - Overfit-GM turkish-toxic-language (~77.8k). [V] — [HF](https://huggingface.co/datasets/Overfit-GM/turkish-toxic-language)
  - **None of these addresses obfuscation, leetspeak or encoding-based evasion.** [V, absence in search]

### Inferences
- **Application story:**
  - Encoded or enciphered Turkish payloads (Base64, ROT-n over the 29-letter alphabet, Vigenère, Atbash, nested layers) can evade both Turkish moderation classifiers and LLM guardrails.
  - Generic decoders score candidates with English statistics (CyberChef Magic) or translate to English (DecipherGuard). A Turkish-LM-scored, calibrated decoder is a missing component.
  - Abstention matters operationally. A decoder that hallucinates a "plausible Turkish" decrypt on benign random strings would create moderation false positives, so the low FAR result is the selling point.
- A safe evaluation design, with no harmful content required:
  - Take benign Turkish sentences and Turkish toxic-dataset samples (e.g., Çöltekin 2020).
  - Encode or encipher them.
  - Measure (a) the Turkish toxicity classifier's F1 on obfuscated vs decoded-by-your-system input, and (b) false alarms on random or benign encoded strings.
  - Jailbreak experiments against live LLMs are optional and ethically heavier. The moderation framing is safer for a student project.

### Gaps
- I found no evidence (paper or dataset) of real-world Turkish social-media users using ciphers or encodings to evade filters. The threat is plausible but **undocumented**. Claim it as a hypothesized or constructed threat model, not an observed phenomenon.
- Whether current frontier LLMs (2026) remain vulnerable to Turkish-language CipherChat-style attacks is not established in the sources found.

## Q5. Candidate cohesive novelty framings (3–5), with evidence for and against

### Takeaway
The strongest single framing combines the three verified gaps (no end-to-end evaluation, no abstention or calibration in cryptanalysis, no non-English short-text benchmark) into **one** claim: **"Calibrated, abstaining end-to-end triage of unknown short Turkish ciphertext, with a released benchmark and a risk–coverage comparison against Ciphey, CyberChef and frontier LLMs."** It needs only modest code changes: an evaluation harness, a benchmark export, a conformal threshold, and plots.

### Cited Findings
(Evidence is drawn from the sections above; each item cites its source.)

**F1 (recommended). "Know when you can't decrypt: selective, calibrated end-to-end triage of short Turkish ciphertexts"**
- *Contribution:*
  - (i) Formalize triage as selective prediction over {encoding, hash, AES-GCM packet, 7 classical types, unknown}.
  - (ii) Calibrate on **optimizer-generated hard negatives**, i.e., the best wrong decrypts found by the breaker.
  - (iii) Report risk–coverage/AURC, ECE and FAR@coverage, plus an optional split-conformal FAR ≤ α guarantee.
  - (iv) Release a Turkish short-length benchmark (20–320 characters).
- *For novelty:*
  - Cipher-ID work reports accuracy only ([HistoCrypt 2021](https://ecp.ep.liu.se/index.php/histocrypt/article/view/164); [arXiv 2307.00501](https://arxiv.org/abs/2307.00501)).
  - LLM work reports EM/BLEU/NL only ([arXiv 2505.24621](https://arxiv.org/html/2505.24621v2)).
  - The search found no reject-option or conformal work in cryptanalysis ([arXiv 2506.21802](https://arxiv.org/abs/2506.21802) is generic).
  - All benchmarks found are English ([CipherBank](https://arxiv.org/html/2504.19093v1); [NCID](https://github.com/cryptool-org/ncid)).
- *Against:*
  - The individual components (RF classifier, n-gram hill climbing, thresholding) are classical.
  - Novelty rests on the problem formulation, evaluation and benchmark, not on algorithms. Reviewers at crypto venues may see it as engineering.
  - Best venues: HistoCrypt, Cryptologia, a TR national conference (e.g., ISCTurkey/UBMK/SİU), or a DFRWS-style applied track.

**F2. "Complexity-penalized model selection for short-text cipher identification" (an MDL/BIC view of "which cipher explains this text")**
- *Contribution:*
  - Treat the classifier as a candidate generator.
  - Choose among optimized decrypts by LM score minus a parameter-count penalty. This explains why 25-parameter substitution keys overfit short texts and produce false acceptances.
  - Show that the penalty plus calibration cuts FAR from 30% to 3%.
- *For:* No cipher-ID paper found models identification as identify-by-breaking with model selection. Nuhn & Knight and NCID classify from ciphertext statistics only ([D14-1185](https://aclanthology.org/D14-1185/); [NCID](https://github.com/cryptool-org/ncid)).
- *Against:*
  - Unicity distance (Shannon 1949) and solver practice already know that short texts admit spurious substitution solutions, so the idea is "known in spirit".
  - The novelty is modest unless it is framed as a theory-backed selection criterion with an empirical length threshold for Turkish (a unicity-distance estimate for the Turkish trigram LM).
  - This framing works best as a **sub-component of F1**.

**F3. "Decode-before-moderate for Turkish: detecting and reversing cipher/encoding obfuscation of Turkish text"**
- *Contribution:* A Turkish-LM-scored, abstaining preprocessor placed before a Turkish toxicity classifier or LLM guardrail. Evaluate F1 recovery on obfuscated Turkish toxic text and false alarms on benign encoded strings.
- *For:*
  - Cipher and multilingual jailbreaks are established ([CipherChat](https://arxiv.org/abs/2308.06463v2); [Yong et al.](https://arxiv.org/abs/2310.02446v1)).
  - Decode-then-classify defenses exist but are English-centric or translate to English ([DecipherGuard](https://arxiv.org/abs/2509.16870); [OmniGuard](https://arxiv.org/html/2505.23856v1)).
  - Turkish moderation datasets ignore obfuscation ([Çöltekin 2020](https://aclanthology.org/2020.lrec-1.758)).
- *Against:*
  - The real-world prevalence of encoded Turkish evasion is undocumented.
  - Turkish is often classed as high-resource ([ar5iv 2401.13136](https://ar5iv.labs.arxiv.org/html/2401.13136)).
  - This direction needs a toxicity classifier and dataset, which adds scope.
- Best used as the **motivating application section of F1** rather than a separate paper.

**F4. "Lightweight statistics vs frontier LLMs on short Turkish ciphers: accuracy, false acceptance and cost"**
- *Contribution:* Run the F1 benchmark through 2–3 LLMs (zero/few-shot) plus Ciphey and CyberChef Magic, then compare EM, FAR and cost per sample.
- *For:*
  - LLMs fail on Vigenère, Playfair and transposition even in English ([arXiv 2505.24621](https://arxiv.org/html/2505.24621v2)) and produce fluent-wrong outputs ([CipherBank](https://arxiv.org/html/2504.19093v1)).
  - NCID beats LLMs on type identification ([Bastian 2025](https://pure.fh-ooe.at/en/publications/enhancing-classical-cipher-type-detection-prompt-engineering-with/)).
  - No non-English LLM cipher evaluation was found.
- *Against:*
  - LLM results go stale quickly, and API cost and reproducibility are concerns.
  - The comparison can be dismissed as "obviously" favoring specialized tools.
  - Best positioned as **the main experimental table of F1**.

**F5. "Unified unknown-blob triage: encodings, hashes, authenticated-encryption packets and classical ciphers under one calibrated decision"**
- *For:*
  - Tools (CyberChef, Ciphey) do this heuristically without evaluation ([CyberChef wiki](https://www.github.com/gchq/CyberChef/wiki/Automatic-detection-of-encoded-data-using-CyberChef-Magic); [Ciphey](https://de.github.com/Ciphey/Ciphey)).
  - Forensics research covers only encrypted vs compressed bytes ([EnCoD](https://arxiv.org/abs/2010.07754)).
- *Against:*
  - Broad scope invites "jack of all trades" criticism.
  - Hash identification and AES weak-password attacks are not novel by themselves.
  - Keep this as system context, not the claimed contribution.

### Inferences
- **Recommended single story = F1 (core), with F2 as the mechanism, F4 as the main comparison, and F3 as the motivating application.** One-sentence claim: *"For short Turkish ciphertexts, an end-to-end triage system that treats identification as candidate generation, selects among breaks with a complexity penalty, and calibrates acceptance on its own optimized wrong decrypts achieves X% end-to-end accuracy at Y% coverage with FAR ≤ 3%, whereas Ciphey, CyberChef and LLMs, which never abstain, show FAR of Z%."*
- **Minimal implementation delta:**
  1. Freeze and export the benchmark (seeded generator, splits by length × class, including negatives and nested layers).
  2. Write an evaluation script that outputs a risk–coverage curve, AURC, ECE, a reliability diagram, a per-stage error breakdown and accuracy by length.
  3. Add a split-conformal threshold for FAR ≤ α.
  4. Add a baseline runner for Ciphey and CyberChef (or a chi-squared English-scoring reimplementation) and an optional LLM runner on a ~300-sample subset.
  5. Run an ablation: no complexity penalty, no hard-negative calibration, classifier-only (no candidate generation).

### Gaps
- Novelty claims rest on searches (~15 queries), not a systematic review. Before submission, run a targeted Google Scholar check for "cipher identification" combined with "abstain", "calibration" or "unknown class / open-set".
- I did not verify that Ciphey supports Turkish or non-English plaintext scoring. The project README suggests English-centric NLP, but this is unverified.
- I did not find any Turkish-language LLM cipher-solving result. Your measurement would be the first that I could locate, but absence of evidence is not proof.

# Automatic Classical Cipher Type Identification and "What Is This Data" Triage: Prior Work Map (to Dec 2026)

Scope note: the HistoCrypt 2021, AusDM 2021 and Kopal 2020 PDFs were downloaded and their text was extracted and read directly. Other items are from abstract pages, READMEs or search snippets, and are marked as such. Items marked [UNVERIFIED] were not read at the primary source.

## Q1. NCID (Leierzopf, Kopal, Esslinger et al.) and follow-ups: classes, features, models, accuracy vs length, language

### Takeaway
NCID is the reference system. It covers 55–56 ACA cipher types (later also 5 WWII rotor machines), plus a plaintext class. Its best accuracy is about 80–83% at a fixed length of 100 characters and about 71% for variable lengths of 51–428 characters. All training data is synthetic English (Project Gutenberg). Neither the papers nor the repo describe an unknown/abstention class or any calibration study.

### Cited Findings
- **Kopal 2020 (precursor).** N. Kopal, "Of Ciphers and Neurons – Detecting the Type of Ciphers Using Artificial Neural Networks," HistoCrypt 2020, LiU ECP no. 171, pp. 77–86. FFNN (TensorFlow/Keras) with 5 classes: simple substitution, Vigenère, Playfair, Hill and columnar transposition. Plaintexts are English, 100 characters long. Inputs are 704 features (IoC, unigram and bigram frequencies). Total accuracy rises from 74% to 79% to 86% across configurations. Example per-class rates: transposition 100%, Playfair 80–99%, Hill 32–70%, Vigenère 54–75%. It solved about 90% of the MysteryTwister C3 "Cipher ID" challenge (Stamp 2019; 500 ciphertexts, 5 types). The paper also "propose[s] a first idea of a detection (and solving) method for ciphertexts with unknown cipher types". This is an early identify-plus-solve idea. — [Kopal 2020 PDF](https://ep.liu.se/ecp/171/011/ecp2020_171_011.pdf)
- **Leierzopf et al. 2021a (HistoCrypt 2021).** E. Leierzopf, N. Kopal, B. Esslinger, H. Lampesberger, E. Hermann, "A Massive Machine-Learning Approach For Classical Cipher Type Detection Using Feature Engineering," HistoCrypt 2021 (LiU ECP). Covers 56 ACA cipher types. The best FFNN reaches 80.24%, which the authors describe as "improves the current state of the art by 37%". Other models: RF 71.15% (1000 estimators, depth 30) or 74.35% (small RF using LDI_STATS); DT 61.68%; Naive Bayes 54.17%. All use 20 features at a plaintext length of 100. The 20 features are SDD, DIC, FREQ, HAS_0, HAS_H, HAS_J, HAS_X, HAS_SP, IoC, LDI, LDI_STATS, LR, BDI, PTX, MKA, NIC, MIC, NOMOR, PHIC and ROD. Many derive from BION's statistics. Data: "14 GB of English texts" from Project Gutenberg, with data generated on the fly. Cost: more than 100 models, each needing about 1 day on an NVIDIA DGX-1. The FFNN used 200–250M records; RF used about 3M records but peaked at about 350 GB of RAM. Future work they list: "training models with texts from different languages or with texts including errors". — [HistoCrypt 2021 PDF](https://ecp.ep.liu.se/index.php/histocrypt/article/download/164/120), [article page](https://ecp.ep.liu.se/index.php/histocrypt/article/view/164), [DBLP](https://dblp.uni-trier.de/rec/conf/histocrypt/LeierzopfKELH21.html)
- **Related-work table in Leierzopf 2021a** (self-reported numbers that I have not re-verified):

  | Author | # features | Accuracy | Text length | Classes | Model |
  |---|---|---|---|---|---|
  | Nuhn and Knight 2014 | 58 | 58.5% | random | 50 ACA | Vowpal Wabbit |
  | Kopal 2020 | – | 90% | 100 | 5 | FFNN |
  | Sivagurunathan et al. 2010 | 12 | 84.75% | 1,000 | 3 (Playfair, Hill, Vigenère) | FFNN |
  | Abd and Al-Janabi 2019 | 7 | 99.6% | 1,000,000 | 11 (incl. plaintext) | 3-level classifier |
  | Krishna 2019 (SJSU MSc) | – | 100% / 71% / 100% | 200 / 155 / 155 | 4 | SVM, HMM+CNN, HMM+SVM |
  | Zhao et al. 2018 | 54 | 47.8–89.5% | 512,000 | 6 modern block ciphers | SVM over NIST SP 800-22 features |
  | Tan and Ji 2016 | – | 39% | 100,000 | 5 modern | SVM |
  | Manjula and Anitha 2011 | 10 | 72.2% | 1–2,000 bytes | 11 modern | C4.5 DT |
  | Chandra et al. 2007 | 46 | 80% | 12,800 | 3 modern | FFNN |

  — [HistoCrypt 2021 PDF](https://ecp.ep.liu.se/index.php/histocrypt/article/download/164/120)
- **Nuhn and Knight 2014.** M. Nuhn and K. Knight, "Cipher Type Detection," EMNLP 2014. 50 ACA cipher types, English plaintexts, 58.5% accuracy. — [ACL Anthology D14-1185](https://aclanthology.org/D14-1185.pdf)
- **Leierzopf et al. 2021b (AusDM 2021).** Leierzopf, Mikhalev, Kopal, Esslinger, Lampesberger, Hermann, "Detection of Classical Cipher Types with Feature-Learning Approaches," AusDM 2021 (Springer CCIS). LSTM and Transformer models on 55 ACA types, with transfer learning. On 10M ciphertexts of 100 characters, the Transformer reaches 72.33%, "slightly worse" than feature engineering. A weighted FE+FL ensemble (FFNN, NB, RF, LSTM, Transformer) reaches 82.78%. The FE-only ensemble gets 78.67% and the FL-only ensemble 76.10%. FL models do 10–20% better on some ciphers (e.g., Myszkowski), and FE models do better on others. Plaintexts: English Gutenberg, lowercased. The paper notes that one prior 99.6% result relies on 1M-character ciphertexts, which it calls "unrealistic". — [AusDM preprint PDF](https://www.cryptool.org/download/ncid/Detect-Classical-Cipher-Types-with-Feature-Learning_AusDM2021_PrePrint.pdf), [DBLP](https://dblp.org/rec/conf/ausdm/LeierzopfMKELH21)
- **NCID repo and model zoo (accuracy vs length).**
  - Length 100: FFNN 78.31%, RF 73.50%, Transformer 72.33%, LSTM 72.16%, NB 52.79%, weighted ensemble 82.78%.
  - Lengths 51–428: best single model FFNN 67.43%, ensembles about 70.8%.
  - Extended variable-length models (100–1000 characters; ACA plus Enigma, M209, Purple, Sigaba, Typex): RF 74.12%, FFNN 72.98%, Transformer 67.54%, LSTM 66.40%, NB 53.50%. A rotor-only SVM gets 61.50%.
  - Only English Gutenberg plaintexts are mentioned, and there is no unknown/abstention class.
  - Stefano Sala's 2025 BA thesis ports NCID to PyTorch.

  — [github.com/cryptool-org/ncid](https://github.com/cryptool-org/ncid), [Sala BA thesis](https://www.cryptool.org/media/publications/theses/BA_Stefano-Sala.pdf), [PyTorchNCID](https://github.com/DorisBehrendt/PyTorchNCID), [NCID web tool](https://legacy.cryptool.org/en/cto/ncid)
- **Bastian, Esslinger, Hermann, Kopal, Lampesberger, HistoCrypt 2025.** "Enhancing Classical Cipher Type Detection: Prompt Engineering with Common LLMs versus Usage of Custom AI Models," NEALT Proceedings Series 58. Tests chain-of-thought and in-context prompting on open-source LLMs and ChatGPT across 60 classes (55 ACA, 5 WWII rotor) plus plaintext. Finding: "NCID still significantly outperforms" LLMs. The paper also notes that trained ML models only cover their fixed training classes. [Exact LLM accuracy figures UNVERIFIED: the PDF host refused connection.] — [DSpace record](https://dspace.ut.ee/items/67639999-6464-48e5-a7ef-4b312a121490), [PDF](https://dspace.ut.ee/bitstreams/a4c4cfd2-0ef8-4075-84cc-786bf1b2c976/download)
- **Independent evidence that NCID and BION are English-bound.** Bean, Gannon and Lang ("The cipher of Emperor Rudolf II's 'Alchemical Hand Bell'," HistoCrypt proceedings, about 2024) used BION and NCID on a probably Latin, Greek or German cipher. They note that the reference statistics "are based on enciphered English plaintext using English keywords, which would have different statistical properties to Latin, Greek or German plaintext". Both tools return percentage "probability" rankings. — [PDF](https://ecp.ep.liu.se/index.php/histocrypt/article/download/690/596/707)

### Inferences
- The project's 7-class Turkish setup (about 61% at 30 letters, about 85% at 400) cannot be compared head-to-head with NCID. NCID covers far more classes (56–61), uses English, and only goes as short as 51 characters. NCID also gives no per-length curve below 100 characters in the published papers.
- Accuracy vs length below 100 letters (e.g., 30–75) is essentially unreported for multi-class classical ID.

### Gaps
- I did not obtain the LLM-vs-NCID accuracy numbers from the HistoCrypt 2025 paper.
- I did not confirm whether a separate peer-reviewed paper exists for the rotor-cipher NCID extension. It appears in the repo and is referenced in the 2025 paper.

## Q2. ACA / hobbyist tools: BION, CryptoCrack, Nicodemus, Sam Dallas, CrypTool 2, dCode, Boxentriq

### Takeaway
Practitioner identifiers rank candidate types using reference statistics (IoC, DIC, repeat stats), largely from BION's 2005 *Cryptogram* "Reference Statistics" article. BION also offers RF and ANN classifiers in the browser. All are English/ACA-oriented. They output ranked scores, not calibrated probabilities.

### Cited Findings
- CryptoCrack's "Identify Cipher" is based on BION's Reference Statistics article (*The Cryptogram*, May–June 2005). It computes IoC, digraphic IoC and repeat statistics, then ranks types so that the lowest score is most likely. — [CryptoCrack Identify Cipher](https://sites.google.com/site/cryptocrackprogram/user-guide/tools-tab/identify-cipher)
- CryptoCrack's "AI Cipher Identifier" combines CrypTool's NCID with ACA member BION's classifiers. BION's classifiers are browser-based JavaScript and use two methods: random decision forests and a set of neural networks. BION clusters near-identical variants, so confusion inside a cluster is not counted as an error. — [CryptoCrack AI Cipher Identifier](https://sites.google.com/site/cryptocrackprogram/user-guide/tools-tab/ai-cipher-identifier)
- BION's gadgets site: [bionsgadgets.appspot.com](https://bionsgadgets.appspot.com/) (cited in Bean et al.). Some descriptions are on the [bionspot site](https://sites.google.com/site/bionspot/numbered-key-ciphers/what-are-they).
- Other online identifiers exist, for example the [Boxentriq Cipher Identifier](https://www.boxentriq.com/analysis/cipher-identifier) and an [ensemble-SVM GitHub demo](https://github.com/HappyHackingOrange/Ciphertext-Classification-Ensemble-SVM). Their methods were not verified.

### Inferences
- These tools are the de facto practitioner baseline. They have no published accuracy-vs-length evaluation, except via NCID comparisons.

### Gaps
- dCode's cipher identifier: its method (reportedly a neural net trained on dCode's ciphers) was NOT verified, and I found no technical documentation.
- Nicodemus and Sam Dallas tools, and CrypTool 2's "Cipher type analyzer": I found no primary documentation within budget [UNVERIFIED].

## Q3. Academic ML/DL papers for cipher identification (classical; modern briefly)

### Takeaway
Most work uses English synthetic data. It either has few classes with long texts and very high accuracy, or many classes (ACA) with about 60–83% accuracy. Deep models do not clearly beat engineered features. The 2025–2026 LLM benchmarks show LLMs are weak at blind identification.

### Cited Findings
- **Sivagurunathan, Rajendran, Purusothaman (2010).** Back-propagation NN classifying Playfair, Vigenère and Hill. Reported 84.75% at 1,000 characters with 12 features (figures via the Leierzopf 2021 table). They found Hill and Vigenère hard to separate. — [Leierzopf 2021 PDF](https://ecp.ep.liu.se/index.php/histocrypt/article/download/164/120); original via [CORE](https://core.ac.uk/download/215423175.pdf) [not read]
- **Ahmadzadeh et al. 2022.** "A Deep Bidirectional LSTM-GRU Network Model for Automated Ciphertext Classification," IEEE Access 10:3228–3237, DOI 10.1109/ACCESS.2022.3140342. Reports up to 95.8% on two public classical-cipher datasets and compares against a 1D-CNN. [Number of classes and lengths not verified.] — [DOAJ](https://doaj.org/article/5b97819f86ce437dba9f1515246ec180), [AMiner](https://aminer.org/pub/61efe11e5244ab9dcbfbbaee/a-deep-bidirectional-lstm-gru-network-model-for-automated-ciphertext-classification)
- **CipherSniffer (Artley and Mehdiyev, arXiv 2306.08116, 2023).** Classifies transposition, substitution, text reversal, word reversal, sentence shift and unencrypted text using tokenizer-model combinations. [Accuracy not verified.] — [arXiv](https://arxiv.org/abs/2306.08116)
- **Dalton and Stamp 2023.** "Classifying World War II Era Ciphers with Machine Learning," arXiv 2307.00501. Covers Enigma, M-209, Sigaba, Purple and Typex. Reports above 97% at 1000 characters. Classic ML (SVM, kNN, RF) is "at least as well" as deep models (MLP, LSTM, ELM, CNN). — [arXiv](https://arxiv.org/abs/2307.00501)
- **Springer 2023 chapter** (DOI 10.1007/978-981-99-3734-9_25). Search snippets say it frames cipher identification with CNN and Transformer comparisons [UNVERIFIED: paywalled]. — [Springer](https://link.springer.com/chapter/10.1007/978-981-99-3734-9_25)
- **Maskey, Zhu, Naseem.** "Benchmarking Large Language Models for Cryptanalysis and Side-Channel Vulnerabilities," EMNLP 2025 Findings, arXiv 2505.24621. Evaluates LLM decryption across ciphers. A search snippet says zero-shot cipher-type F1 is 0.43 for GPT-4o and 0.37 for Claude Sonnet, rising to 0.69 few-shot for GPT-4o [F1 figures UNVERIFIED at source]. — [arXiv](https://arxiv.org/abs/2505.24621)
- **ACTS (Ibrahim and Salama, arXiv 2609.26893, 2026; Expert Systems with Applications vol. 332).** 7-way blind identification, apparently of modern/padded encryption, since the abstract mentions randomized PKCS7 and ISO 10126 padding. LLMs score 71.7% with full metadata and 30.8% blind (chance is 14.3%). RF on byte-level features scores 69.2% on 7,000 files. The abstract does not mention abstention or calibration. — [arXiv](https://arxiv.org/abs/2609.26893)
- **Modern ciphers (brief).** Chandra 2007, Manjula and Anitha 2011, Tan and Ji 2016 and Zhao 2018 all used SVM/DT/FFNN on randomness features, reaching about 39–90% for distinguishing block ciphers. With different keys, accuracy falls near chance (e.g., Tan and Ji: 35–39%). — [Leierzopf 2021 PDF](https://ecp.ep.liu.se/index.php/histocrypt/article/download/164/120)
- **Adjacent work (decipherment, not ID).** Bruton, Beloucif and Megyesi, "Attention-Augmented LSTMs for Automatic Homophonic Ciphertext Decipherment" (arXiv 2606.05078, June 2026). Uses historical English and Swedish (1500–1899). This is one of the few non-English neural works, but it is decipherment rather than type identification. — [arXiv](https://arxiv.org/abs/2606.05078)

### Inferences
- A Random Forest on a few interpretable features is consistent with the literature, where RF and engineered features are competitive with DL (Leierzopf 2021; Dalton and Stamp 2023). Novelty therefore cannot rest on the model choice.

### Gaps
- Pandey et al. was not located within budget. The Krishna SJSU thesis URL was not confirmed. A candidate is [SJSU ScholarWorks etd_projects/699](https://scholarworks.sjsu.edu/etd_projects/699) [UNVERIFIED match].

## Q4. Data-format/encoding/hash triage tools: CyberChef Magic, Ciphey/Ares, pyWhat, Name-That-Hash, hashID, hash-identifier

### Takeaway
Triage tools rely on regex/pattern matching plus speculative decoding, scored by entropy, character frequency or English checkers. They support multi-layer decoding (CyberChef Magic, Ciphey). None outputs calibrated probabilities, and I found no academic evaluation of them.

### Cited Findings
- **CyberChef Magic (GCHQ).**
  - For each matching input pattern, Magic speculatively executes the corresponding operation and recurses to a chosen depth.
  - It ranks branches by entropy, preferring lower entropy.
  - It compares output byte frequencies to many languages using Pearson's chi-squared goodness-of-fit (about 38 languages, or many more with extensive language support).
  - Output is a ranked list. I found no documented numeric confidence.

  — [CyberChef wiki: Magic](https://github.com/gchq/CyberChef/wiki/Automatic-detection-of-encoded-data-using-CyberChef-Magic)
- **Ciphey (Python 5.x) and the Rust rewrite (ex-"Ares", now titled "ciphey").**
  - Search: A* over decoder chains, stopping at the first plausible plaintext, with a 5 s default timeout. Multi-layer chains are supported (e.g., ROT13 → hex → Base64).
  - Plaintext checks: quadgram/trigram/dictionary English checkers with per-decoder sensitivity, plus an optional BERT "gibberish-or-not" model (about 500 MB). Format checks use LemmeKnow (the Rust pyWhat, 120+ formats) and about 500 regexes.
  - Ranking: a `cipher_identifier` heuristic orders the decoders.
  - Coverage: 16–24 decoders in Rust, versus about 50 in Python Ciphey.
  - There is no overall confidence score and the checkers are English-only.

  — [github.com/bee-san/Ares](https://github.com/bee-san/Ares), [github.com/Ciphey/Ciphey](https://github.com/Ciphey/Ciphey)
- **pyWhat.** Uses a regex database (`regex.json`) plus file signatures. Each match carries a "rarity" score, and matches below 0.1 are hidden by default. `--top` sorts by rarity. Covers URLs, emails, cryptocurrency addresses, API keys, and so on. — [github.com/bee-san/pyWhat](https://github.com/bee-san/pyWhat)
- **Name-That-Hash.** Recognizes 300+ hash types using a regex database originally taken from hashID and hash-identifier, then heavily modified. Ranks results by popularity (e.g., NTLM before Skype) and gives no numeric confidence. hashID was last updated in 2015 and hash-identifier in 2011. — [github.com/HashPals/Name-That-Hash](https://github.com/HashPals/Name-That-Hash)

### Inferences
- The project's rule-based layer (Base64, hex, Base32, Morse, URL, ROT47, JWT, MD5/SHA/bcrypt, custom AES-GCM packets) duplicates functionality that already exists in these tools. It is not novel by itself.
- What these tools lack is a Turkish plaintext model, calibrated confidence, and an evaluated (benchmarked) pipeline.

### Gaps
- I found no peer-reviewed paper that benchmarks CyberChef Magic, Ciphey, pyWhat or Name-That-Hash for accuracy.

## Q5. Turkish or other non-English, morphologically rich languages; end-to-end pipelines

### Takeaway
I found no cipher-type identification work for Turkish, or for any other morphologically rich language. Every major ID system trains on English, and the HistoCrypt literature itself flags this as an open limitation. I also found no single evaluated pipeline that combines format detection, hash ID, classical cipher ID and breaking. Ciphey combines decode and break, but without classical type classification or evaluation.

### Cited Findings
- NCID: "14 GB of English texts" from Gutenberg. Its stated future work is "texts from different languages". — [HistoCrypt 2021 PDF](https://ecp.ep.liu.se/index.php/histocrypt/article/download/164/120), [NCID repo](https://github.com/cryptool-org/ncid)
- Kopal 2020 used English plaintexts. — [Kopal 2020](https://ep.liu.se/ecp/171/011/ecp2020_171_011.pdf)
- BION and NCID statistics are English-based, so they are a poor fit for Latin, Greek or German plaintext. — [Bean et al., HistoCrypt](https://ecp.ep.liu.se/index.php/histocrypt/article/download/690/596/707)
- Turkish-language and Arabic/Persian searches returned no relevant cipher-ID work. The only non-English neural work found was Swedish decipherment (Bruton et al. 2026), not ID. — [arXiv 2606.05078](https://arxiv.org/abs/2606.05078)
- Kopal 2020 proposed an identify-then-solve idea for unknown types. Ciphey/Ares perform search-based decode and crack with English checks but no classifier evaluation. — [Kopal 2020](https://ep.liu.se/ecp/171/011/ecp2020_171_011.pdf), [Ares](https://github.com/bee-san/Ares)

### Inferences
- The defensible novelty claims are:
  1. Ciphertext-only type ID for Turkish, using Turkish-specific features (trigram score, vowel ratio, Turkish chi-square).
  2. An explicit accuracy-vs-length curve down to 30 letters.
  3. A single evaluated pipeline covering encodings, hashes, an AES-GCM packet check, classical ID and breaking.
- None of these is a new ML method. Each claim should be phrased as "to our knowledge" and limited to the sources searched.

### Gaps
- DergiPark/YÖK Tez were not searched directly. A Turkish thesis on the topic could exist; checking is recommended before claiming novelty.

## Q6. Abstention / "unknown" class / confidence calibration

### Takeaway
I found no cipher-ID work that evaluates abstention, open-set "unknown cipher" rejection, or calibration (ECE, reliability diagrams). Existing tools output ranked "probabilities" or scores. This looks like a real gap, with the caveat that my search was limited.

### Cited Findings
- NCID and BION output percentage rankings. The NCID repo describes no unknown or abstention mechanism. — [NCID repo](https://github.com/cryptool-org/ncid), [Bean et al.](https://ecp.ep.liu.se/index.php/histocrypt/article/download/690/596/707)
- The HistoCrypt 2025 LLM paper notes that trained models only cover their fixed training classes. This is a closed-set limitation. — [DSpace](https://dspace.ut.ee/items/67639999-6464-48e5-a7ef-4b312a121490)
- Triage tools: pyWhat's rarity threshold (0.1) and Ciphey's sensitivity thresholds are heuristic filters, not calibrated confidence. — [pyWhat](https://github.com/bee-san/pyWhat), [Ares](https://github.com/bee-san/Ares)
- ACTS (2026) does not mention calibration or abstention in its abstract. — [arXiv 2609.26893](https://arxiv.org/abs/2609.26893)

### Inferences
- Adding a calibrated RF (Platt or isotonic scaling, with ECE reported) and a reject option (an "unknown/uncertain" output below a confidence threshold, with a risk-coverage curve) would be a credible, low-cost novelty point.

### Gaps
- I did not search the general open-set recognition literature applied to cryptanalysis. A narrow work could exist.

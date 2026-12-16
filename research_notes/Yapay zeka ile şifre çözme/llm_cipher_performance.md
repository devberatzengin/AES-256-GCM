# Measured LLM Performance on Classical Ciphers (key-less, non-English / Turkish focus), up to Dec 2026

Status note: these notes come from about 18 tool calls. The figures marked "verified" were read from the paper's own HTML or the arXiv/leaderboard page. The figures marked "snippet-only" come from search-engine summaries of pages that could not be fetched (HTTP 403 or binary PDF), so check them before quoting.

## 1. Which benchmarks exist and what exact figures do they report (per cipher, per model, reasoning vs chat)?

### Takeaway
Two peer-reviewed 2025 benchmarks, CipherBank (ACL Findings 2025) and Maskey et al. (Findings EMNLP 2025), give per-cipher, per-model numbers. Both use English text. In both, frontier models do well only on trivial or well-known mappings (ROT13/Caesar, Atbash, Morse). They are near 0% on Vigenère, Playfair, Rail Fence, and other ciphers that need a key search or an unfamiliar rule. Reasoning models (o1, DeepSeek-R1) beat most chat models, but Claude 3.5 Sonnet (non-reasoning) matched or beat them. The best overall score was 45.14/100.

### Cited Findings
**CipherBank (arXiv 2504.19093; ACL Findings 2025).** Setup: 2,358 problems, 262 unique plaintexts, 5 domains/14 subdomains, 9 algorithms in 3 categories. It is a known-plaintext setting: the model must infer the rule from 3 plaintext–ciphertext example pairs, with no algorithm name and no key. Metric is accuracy (%). The examples shown are in English. Sources: [arXiv abs](https://arxiv.org/abs/2504.19093), [HTML](https://arxiv.org/html/2504.19093), [ACL Findings PDF](https://aclanthology.org/2025.findings-acl.309.pdf). The verified 3-shot accuracy table (Table 2):

| Model | Rot13 | Atbash | Polybius | Vigenère | Reverse | SwapPairs | DualAvgCode | ParityShift | WordShift | Avg |
|---|---|---|---|---|---|---|---|---|---|---|
| Mixtral-8x22B | 0.38 | 0 | 0 | 0 | 0.76 | 0 | 0.38 | 0 | 1.15 | 0.30 |
| Qwen2.5-72B-Instruct | 1.15 | 0 | 0 | 0 | 0 | 0.38 | 1.15 | 0 | 2.29 | 0.55 |
| Llama-3.1-70B-Instruct | 1.15 | 0.38 | 0 | 0.38 | 0 | 0 | 0.38 | 0.38 | 0.76 | 0.38 |
| Llama-3.3-70B-Instruct | 2.67 | 0.38 | 0 | 0 | 0 | 0 | 0 | 0.76 | 0 | 0.42 |
| DeepSeek-V3 | 32.44 | 14.88 | 2.29 | 0.76 | 28.47 | 0.38 | 0.38 | 1.14 | 8.02 | 9.86 |
| GPT-4o-mini | 3.69 | 2.03 | 0 | 0.51 | 2.16 | 0 | 0.38 | 0 | 0.25 | 1.00 |
| GPT-4o-2024-08-06 | 38.17 | 3.05 | 0.38 | 0.76 | 25.19 | 2.29 | 0 | 1.14 | 8.40 | 8.82 |
| GPT-4o-2024-11-20 | 26.46 | 6.99 | 0.13 | 0.76 | 15.27 | 0.76 | 0.25 | 0.89 | 6.11 | 6.40 |
| Gemini-1.5-pro | 55.34 | 0.76 | 0.38 | 0.76 | 10.31 | 0.76 | 0.38 | 0.76 | 16.41 | 9.54 |
| Gemini-2.0-flash-exp | 35.88 | 3.05 | 1.53 | 0.38 | 29.39 | 1.53 | 0 | 0.76 | 5.34 | 8.65 |
| Claude-3.5-Sonnet-1022 | 83.21 | 75.19 | 72.90 | 1.91 | 63.93 | 6.87 | 4.96 | 58.21 | 39.12 | **45.14** |
| QwQ-32B-Preview | 1.53 | 0.38 | 1.91 | 0 | 0 | 0 | 0.38 | 0.38 | 2.29 | 0.76 |
| DeepSeek-R1 | 73.28 | 58.78 | 44.27 | 0.38 | 10.69 | 0.38 | 24.05 | 12.98 | 8.40 | 25.91 |
| Gemini-2.0-flash-thinking | 40.46 | 17.18 | 21.76 | 1.15 | 22.90 | 1.15 | 0 | 7.63 | 9.16 | 13.49 |
| o1-mini | 46.18 | 68.32 | 46.95 | 1.53 | 5.15 | 0.38 | 2.93 | 7.63 | 1.53 | 20.07 |
| o1-2024-12-17 | 59.92 | 79.01 | 79.39 | **7.25** | 14.89 | 32.14 | 50.38 | 12.39 | 29.90 | 40.59 |

— [CipherBank HTML](https://arxiv.org/html/2504.19093)

- In CipherBank, the best Vigenère score of any model is 7.25% (o1). Every other model scores ≤1.91%. — [CipherBank](https://arxiv.org/html/2504.19093)
- Telling the model which algorithm was used raised scores for reasoning models: DeepSeek-R1 +31.81 points, o1-mini +14.49. Chat models gained less: Claude +5.30, Gemini +1.97. — [CipherBank](https://arxiv.org/html/2504.19093)
- **Text length:** short texts averaged 70.29 characters and long texts 181.61. Claude-3.5 was stable (48.70 short vs 47.85 long). o1-mini roughly halved (33.77 to 17.35). — [CipherBank](https://arxiv.org/html/2504.19093)
- **Noise/perplexity:** on the 40 lowest-perplexity plaintexts, Claude-3.5 fell from 59.17 to 25.08 and o1-mini from 24.25 to 5.83. This suggests that models lean on language priors. — [CipherBank](https://arxiv.org/html/2504.19093)

**Maskey et al., "Benchmarking LLMs for Cryptanalysis and Side-Channel Vulnerabilities" (arXiv 2505.24621; Findings EMNLP 2025).** The prompt lists candidate cipher names but gives no keys. Keys during generation were: Caesar shift 3, and Vigenère/Playfair key "SECRETKEY". Plaintexts are English only. Metric is Exact Match (EM, 0–1). Sources: [arXiv](https://arxiv.org/abs/2505.24621), [HTML v3](https://arxiv.org/html/2505.24621v3), [ACL PDF](https://aclanthology.org/2025.findings-emnlp.1082.pdf). Verified tables:

Zero-shot EM (Table 5):

| Cipher | Claude-3.5 | GPT-4o | GPT-4o-mini | Gemini 1.5 | Mistral-Large | Mistral 7B |
|---|---|---|---|---|---|---|
| Caesar | 0.98 | 0.66 | 0.41 | 0.03 | 0.01 | 0.00 |
| Atbash | 0.92 | 0.12 | 0.18 | 0.00 | 0.00 | 0.00 |
| Morse | 0.96 | 0.81 | 0.42 | 0.00 | 0.09 | 0.00 |
| Bacon | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Rail Fence | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Playfair | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Vigenère | 0.01 | 0.01 | 0.00 | 0.01 | 0.00 | 0.01 |
| RSA / AES | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| Overall | 0.32 | 0.18 | 0.11 | 0.00 | 0.01 | 0.00 |

Few-shot EM (Table 6; reasoning model o4-mini added): Caesar: Claude-3.5 0.99, GPT-4o 0.90, o4-mini 0.90. Atbash: Claude 0.90, GPT-4o 0.17, o4-mini 0.88. Morse: 0.95 / 0.86 / 0.88. Rail Fence ≤0.01, Playfair 0.00, and Vigenère 0.03 for all three. Overall: Claude 0.32, GPT-4o 0.22, o4-mini 0.21. — [Maskey et al. HTML](https://arxiv.org/html/2505.24621v3)
- Text length: going from short to long text, EM dropped 0.01 for Claude, 0.10 for GPT-4o, and 0.19 for GPT-4o-mini. Shakespearean style cut EM by 0.09, 0.16, and 0.13 respectively. — [Maskey et al.](https://arxiv.org/html/2505.24621v3)

**EnigmaEval (Scale AI / CAIS, arXiv 2502.08859).** This is a set of 1,184 puzzle-hunt puzzles, many of them cipher-like. The best models reached about 7.0% on the normal split and 0% on the hard split. On the Scale leaderboard, o1 (Dec 2024) scores 7.05 ± 0.58% normal and 0.0% hard. No per-cipher breakdown is reported. — [arXiv](https://arxiv.org/abs/2502.08859); [Scale leaderboard](https://scale.com/leaderboard/enigma_eval)

**Zero-Shot CoT for Cryptanalysis of Popular Ciphers (TechRxiv preprint, July 2025, not peer-reviewed).** These figures are snippet-only; the page returned 403. They report Caesar success of o1 97.4%, Gemini 2.5 92.1%, and DeepSeek-R1 89.7%. An earlier version gave o1 95%. Vigenère success was o1 75%, Gemini Thinking 65%, and DeepSeek-R1 55%. R1 reached about 98% with 3–5-character keys and about 41% with 16–25-character keys. — [TechRxiv v2](https://www.techrxiv.org/doi/full/10.36227/techrxiv.175295517.70390739/v2); [v1 PDF](https://www.techrxiv.org/doi/pdf/10.36227/techrxiv.175295517.70390739/v1). These numbers conflict sharply with CipherBank (Vigenère ≤7.25%) and Maskey et al. (≤0.03). The setup is unverified: it is unknown whether the key or the key length was given, or what the sample size was.

**Noever (2023), "Large Language Models for Ciphers" (IJAIA 14(3)).** These figures are snippet-only. GPT-4 (March 2023) was run on 13 cipher tests and did well on low-difficulty ones such as Caesar. The paper rates Vigenère as medium difficulty and reports word-order recovery in 77% of cases. — [IJAIA PDF](https://aircconline.com/ijaia/V14N3/14323ijaia01.pdf)

**"All Code, No Thought" (Guo, Sleight, Roger; arXiv 2510.09714; ICLR 2026).** The paper covers 10 models, including GPT-5, Claude Sonnet 4 and Claude Opus 3, and 28 ciphers/encodings: rot13, Caesar shift 7, base64, reversal, Morse, and translations into French, Korean, Arabic and Adyghe. It includes no Vigenère and no general substitution cipher. For few-shot models, the paper says Sonnet and GPT-4.1/5 "translate all but four ciphers fluently". Fine-tuned translation BLEU: rot13 GPT-4.1 99.27, Caesar Qwen2.5-14B 86.61. Reasoning inside a cipher degrades math accuracy (rot13 GPT-4.1 at 80.6% of its plaintext score, base64 30.3%). Cipher prevalence in pretraining correlates with accuracy (R² = 0.906 for structure-preserving ciphers). — [arXiv HTML v2](https://arxiv.org/html/2510.09714v2); [ICLR 2026](https://iclr.cc/virtual/2026/poster/10006530)

### Inferences
- Across sources, Caesar/ROT13 and Atbash are largely solved by frontier models: Claude-3.5 reaches 0.98–0.99 EM on Caesar. This is likely because the shift-3 and ROT13 mappings are heavily memorized from pretraining.
- Vigenère and Playfair are the clear failure point in both peer-reviewed benchmarks (≤7.25% and ≤0.03 EM). The only high Vigenère figures come from a non-peer-reviewed preprint whose conditions are unverified.
- Reasoning models are not uniformly better. o1 beats GPT-4o roughly 4.6× on average in CipherBank (40.59 vs 8.82), but non-reasoning Claude-3.5 is higher still (45.14).
- No 2026 frontier model (GPT-5.x, Claude 4.x/5, Gemini 3) appears in any per-cipher classical-cipher table I could find. So "2026 models cannot do X" is unmeasured, not proven.

### Gaps
- I found no published per-cipher numbers for o3, GPT-5, Claude 4.x with extended thinking, or Gemini 2.5/3 on CipherBank-style classical ciphers. The TechRxiv Gemini 2.5 figure is unverified.
- None of these benchmarks covers general monoalphabetic substitution with a random key or columnar transposition as such. CipherBank's "substitution" category uses fixed or known mappings (Rot13, Atbash, Polybius with key "ACL").
- BIG-bench cipher tasks: no numbers were retrieved in this session.

## 2. Do any test without the key (ciphertext-only), especially Vigenère/substitution?

### Takeaway
Pure ciphertext-only evaluation with an unknown key is rare. CipherBank is known-plaintext: 3 example pairs, no key. Maskey et al. give no key but use a fixed, guessable shift of 3 for Caesar and "SECRETKEY" for Vigenère/Playfair, and they list candidate cipher names. Both report near-zero Vigenère and Playfair results. The only direct statement about random-key monoalphabetic substitution (Rashid, 2026) is negative.

### Cited Findings
- CipherBank: the model sees 3 plaintext–ciphertext pairs and must infer the rule. Algorithm names are not given by default; giving them is a separate ablation. — [CipherBank](https://arxiv.org/html/2504.19093)
- Maskey et al.: the decryption prompt lists candidate cipher names but no key. Vigenère EM is 0.01 zero-shot and 0.03 few-shot, and Playfair is 0.00 for all models. The paper attributes the Vigenère failure to substitution that "changes with each letter and depends on the key". — [Maskey et al.](https://arxiv.org/html/2505.24621v3)
- Maskey et al. conclude that models "comprehend and decrypt only those obfuscation methods that occur in pre-training corpora" and fail to generalize to arbitrary character bijections. — [Maskey et al.](https://arxiv.org/html/2505.24621v3)
- Rashid (Bafna et al., arXiv 2603.22497, March 2026) enciphers high-resource languages to build "unseen" languages. A search-result summary (not verified from full text) says LLMs are "far from capable" of undoing an unknown monoalphabetic substitution cipher for an unknown source language, even when explicitly instructed. — [arXiv abs](https://arxiv.org/abs/2603.22497)
- A 2025 arXiv paper on machine translation with large reasoning models shows a failed example: DeepSeek-R1 produced a wrong Vigenère key and a fabricated plaintext. This is a single example, not a rate (snippet-level). — [arXiv 2503.10351](https://arxiv.org/pdf/2503.10351)

### Inferences
- Without tools, the evidence suggests LLMs cannot reliably do ciphertext-only cryptanalysis of Vigenère, Playfair, or random-key substitution, even in English. Turkish would be expected to be no easier, but that is unmeasured.

### Gaps
- I could not extract the Rashid paper's numbers, languages or models (HTML 404, PDF binary).
- No study measured random-key columnar transposition ciphertext-only.

## 3. Any non-English, multilingual, or Turkish evaluation? Tokenizer effects?

### Takeaway
**Turkish is NOT covered by any LLM classical-cipher benchmark found.** CipherBank's examples and Maskey et al. are English. Maskey et al. state that they use English only. The only non-English cipher-adjacent evaluations are CipherChat (English and Chinese, jailbreak framing) and the ICLR 2026 ciphered-reasoning paper (French, Korean, Arabic and Adyghe treated as "encodings", not ciphers of those languages).

### Cited Findings
- Maskey et al.: plaintexts are English only. Multilingual attacks appear only in related work. — [Maskey et al.](https://arxiv.org/html/2505.24621v3)
- CipherChat (Yuan et al., arXiv 2308.06463, ICLR 2024): tests GPT-4 / GPT-3.5 chatting in ciphers (Caesar, Atbash, Morse, ASCII, Unicode, plus "SelfCipher") in English and Chinese across 11 safety domains. It is a jailbreak study, not a decryption-accuracy benchmark. Its per-cipher validity numbers were not retrieved in this session. — [arXiv 2308.06463](https://arxiv.org/abs/2308.06463)
- "All Code, No Thought" reports translation BLEU for natural-language "ciphers": Qwen2.5-14B French 93.31, Arabic 89.71, Adyghe 72.24; GPT-4.1 Korean 83.47. These are languages used as encodings, not enciphered non-English plaintext. — [arXiv 2510.09714](https://arxiv.org/html/2510.09714v2)
- Pre-LLM multilingual work: an end-to-end Transformer decipherment model trained on 14 languages solves 1:1 substitution ciphers (ACL 2021). It is not an LLM, and I did not confirm whether Turkish is among the 14 languages. — [ACL 2021](https://aclanthology.org/2021.acl-long.561.pdf)
- Tokenization evidence (English): Morse inflates tokens 6.90×, Bacon 7.93× and RSA 13.66× (cl100k_base). Vigenère ciphertext averages 230.97 tokens, about 2.41× the plaintext. — [Maskey et al.](https://arxiv.org/html/2505.24621v3)
- Prevalence in pretraining strongly predicts cipher competence (R² = 0.906). — [arXiv 2510.09714](https://arxiv.org/html/2510.09714v2)

### Inferences
- Turkish adds several risks:
  - Its 29-letter alphabet includes ç, ğ, ı, ö, ş and ü, and is missing q, w and x. Standard 26-letter Caesar/Vigenère tools either drop these letters or treat them as pass-through.
  - Turkish ciphertext is much rarer in pretraining. Given the prevalence correlation, this should hurt.
  - Turkish is agglutinative and has a different letter-frequency profile, so English-trained "guess the word" heuristics fail.
  - Non-ASCII letters are often split into multiple byte-level tokens.

  These are reasoned expectations from the English findings, not measurements.

### Gaps
- No measured LLM decryption accuracy on Turkish (or any non-English) Caesar, Vigenère, substitution or transposition ciphertext was found. A Turkish-language search surfaced only background material, e.g. [TÜBİTAK Bilim ve Teknik](https://bilimteknik.tubitak.gov.tr/system/files/makale/kripto.pdf).
- No paper quantified a tokenizer effect specific to Turkish ciphertext.

## 4. LLMs with tool use / code execution (e.g., writing a frequency-analysis script)

### Takeaway
I found no peer-reviewed benchmark that measures LLM agents with code execution on keyless classical ciphers (Vigenère, substitution) with per-cipher scores. Agentic evaluations exist for modern cryptanalysis, and there the results are strong, which suggests the "LLM alone" failures are largely about tools rather than capability.

### Cited Findings
- **CryptanalysisBench** (Fluri, Shafran, Carlini, Jagielski, Nasr, Dunkelman, Ronen, Tramèr; arXiv 2607.18538, July 2026) has 191 cryptanalysis tasks across 6 primitive families, mostly from NIST competitions. Models tested: Claude Opus 4.8, Sonnet 5, Mythos 5, GPT 5.5 and GLM 5.2. They broke 65–86% of Tier-1 schemes (known practical breaks), 6–12 Tier-2 schemes at full strength, and 24–61 scaled-down variants. They found a key-recovery attack on SpoC AEAD and a proof error in KINDI. Classical ciphers are not covered, and whether code execution was used was not verified from the abstract. — [arXiv 2607.18538](https://arxiv.org/abs/2607.18538)
- CREBench (arXiv 2604.03750): cryptographic binary reverse engineering. It notes that agents are strong at pattern matching, coding and tool orchestration but sometimes stall verifying an algorithm's name before decrypting. This came from a snippet only. — [arXiv 2604.03750](https://arxiv.org/pdf/2604.03750)
- The classical tool-based method is Kasiski examination: find the key length from repeated sequences, then run per-column frequency analysis. It is well established and easy to script. — [Wikipedia: Kasiski examination](https://en.wikipedia.org/wiki/Kasiski_examination)

### Inferences
- A tool-using LLM that writes a Kasiski/IC + chi-squared or hill-climbing solver should solve Turkish Vigenère and substitution ciphers of reasonable length, provided it uses a Turkish alphabet and Turkish letter or n-gram frequencies. This is inferred from standard cryptanalysis plus the CryptanalysisBench capability level. It has not been measured.

### Gaps
- No numbers were found for an LLM with code execution on classical ciphers, in English or Turkish.

## 5. Reasons papers give for failure

### Takeaway
The causes cited across papers fall into four groups: (a) reliance on pretraining memorization of specific mappings; (b) inability to carry out exact, character-level algorithmic steps or search over keys; (c) tokenization fragmenting characters; and (d) semantic "autocomplete" producing fluent but wrong plaintext.

### Cited Findings
- CipherBank error analysis:
  - Reasoning models fail more by "overanalysis", even on simpler tasks.
  - Chat models make more omission/insertion and reorganization errors, which the paper links to auto-completion and sentence restructuring.
  - Both kinds of model often get names wrong.
  - Models sometimes substitute synonyms instead of applying the rule character by character.
  - Most Vigenère errors are reasoning failures.

  — [CipherBank](https://arxiv.org/html/2504.19093)
- Maskey et al. give four failure reasons:
  - Token inflation, e.g. Bacon at 7.93×.
  - Lack of pretraining exposure: Morse works and Bacon does not.
  - Inability to generalize arbitrary bijections.
  - Partial comprehension: high BLEU but low EM.

  — [Maskey et al.](https://arxiv.org/html/2505.24621v3)
- Pretraining prevalence of a cipher correlates with competence in it (R² = 0.906). — [arXiv 2510.09714](https://arxiv.org/html/2510.09714v2)

### Inferences
- Every one of these failure modes should be worse for Turkish, which is low-prevalence in pretraining and has non-ASCII letters. On the honest answer to "Can AI alone really not solve Turkish classical ciphers?":
  - Measured evidence says LLMs alone (no tools) are unreliable beyond Caesar/Atbash even in English. For Turkish, there is no measurement at all.
  - With code execution, the task is a solved classical problem that capable agents should handle. This, too, is unmeasured for Turkish.

### Gaps
- No paper isolates the Turkish morphology or tokenizer effect.
- No 2026 frontier reasoning model has been tested on classical ciphers in a published per-cipher table.

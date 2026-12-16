"""Experiment 3: can AI solve Turkish classical ciphers? LLM alone vs breaker vs both.

Three methods on the same Turkish ciphertexts (test text, never used for training or tuning):
  llm      : the LLM alone, cipher type and key unknown (llm_repair.llm_decrypt)
  breaker  : our system alone (breaker.auto_break: type recognition + keyless breaking)
  hybrid   : breaker, then the repair loop (llm_repair.repair_loop: LLM repairs,
             the repair is turned into a key and checked)

Success = at least 90% of the letters correct (same rule as experiment2).

By default only breaker and hybrid run (minutes); add --llm-alone for the slow third method.

LLM: Claude Code (claude -p, on the Claude subscription) by default; LLM_PROVIDER=claude
switches to the paid Anthropic API. Run it in YOUR OWN terminal: a program started
inside a Claude app session cannot use the subscription sign-in. Start small:
    python experiment3.py --n 2            (checks that everything works)
    python experiment3.py --n 20           (the full run)
"LLM alone" gets CLAUDE_CODE_TIMEOUT (180 s) per ciphertext; no answer in time = not solved.
If the subscription usage limit is reached the run stops; run the same command later to continue.

Output (output/ folder):
  exp3_samples_n<N>_seed<S>.csv : one row per sample (texts, results, LLM log); written
                     after every sample, and an interrupted run continues from it
  exp3_summary.csv : success rate per cipher x length x method
Default cells: Vigenere 30/50, substitution 100/150/200 (see CELLS).
"""
import argparse
import csv
import json
import os
import random
import time

import breaker
import classic
import language_model
import llm_repair

OUTPUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "output")
# Cells: lengths where our breaker is often PARTLY right, i.e. where an LLM repair can help
# (experiment2: Vigenere succeeds 42% at 30 and 85% at 50 letters, substitution 27% at 100
# and 75% at 200). --types/--lengths replace this list with their cross product.
CELLS = [("vigenere", 30), ("vigenere", 50), ("substitution", 100), ("substitution", 150), ("substitution", 200)]


def correct(result: str, truth: str) -> bool:
    result, truth = classic.clean(result), classic.clean(truth)
    if not truth or len(result) != len(truth):
        return False
    return sum(a == b for a, b in zip(result, truth)) / len(truth) >= 0.9


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=20, help="samples per cipher x length")
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--types", default="")
    ap.add_argument("--lengths", default="")
    ap.add_argument("--llm-alone", action="store_true",
                    help="also run the slow 'LLM alone' method (up to CLAUDE_CODE_TIMEOUT s per sample)")
    args = ap.parse_args()
    os.makedirs(OUTPUT, exist_ok=True)
    rnd = random.Random(args.seed)
    test = language_model.test_text()
    if args.types or args.lengths:
        types = args.types.split(",") if args.types else sorted({t for t, _ in CELLS})
        lengths = list(map(int, args.lengths.split(","))) if args.lengths else sorted({n for _, n in CELLS})
        cells = [(t, n) for t in types for n in lengths]
    else:
        cells = CELLS
    path = os.path.join(OUTPUT, f"exp3_samples_n{args.n}_seed{args.seed}.csv")
    # Resume: rows already in the file are kept and those samples are skipped (the random
    # sequence is replayed, so every sample stays the same as in an uninterrupted run).
    rows = []
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                for k in ("llm_ok", "breaker_ok", "hybrid_ok"):
                    r[k] = None if r[k] == "" else r[k] == "True"  # "" = method not run
                rows.append(r)
    done = {(r["cipher"], int(r["length"]), int(r["i"])) for r in rows}
    if done:
        print(f"Resuming: {len(done)} samples already done in {path}")
    for ctype, n in cells:
            for i in range(args.n):
                plain = breaker.window(test, n, rnd)
                cipher = breaker.encrypt_type(plain, ctype, breaker.random_key(ctype, rnd))
                if (ctype, n, i) in done:
                    continue
                t0 = time.time()
                try:
                    llm_alone = llm_repair.llm_decrypt(cipher) if args.llm_alone else None
                    first = breaker.auto_break(cipher, aes_attack=False)
                    b_plain = first.get("plaintext") or ""
                    rep = llm_repair.repair_break(cipher, first.get("type"), b_plain)
                except Exception as e:  # LLM unreachable even after retries: stop, the file keeps what was done
                    print(f"Stopped at {ctype} {n} #{i}: {type(e).__name__}: {str(e)[:150]}")
                    print("Run the same command again to continue from here.")
                    return
                row = {
                    "model": llm_repair.model_name(), "cipher": ctype, "length": n, "i": i, "plaintext": plain, "ciphertext": cipher,
                    "llm_result": llm_alone or "", "llm_ok": "" if llm_alone is None else correct(llm_alone, plain),
                    "breaker_type": first.get("type"), "breaker_result": b_plain,
                    "breaker_ok": correct(b_plain, plain),
                    "hybrid_result": rep["plaintext"], "hybrid_ok": correct(rep["plaintext"], plain),
                    "repair_type": rep["type"], "repair_tried": "+".join(rep["tried"]),
                    "repair_changed": rep["changed"], "repair_log": json.dumps(rep["log"], ensure_ascii=False),
                    "seconds": round(time.time() - t0, 1),
                }
                rows.append(row)
                new_file = not os.path.exists(path)
                with open(path, "a", newline="", encoding="utf-8") as f:  # saved after every sample
                    w = csv.DictWriter(f, fieldnames=list(row))
                    if new_file:
                        w.writeheader()
                    w.writerow(row)
                print(f"{ctype:12s} {n:3d} #{i:<2d} llm={row['llm_ok'] if args.llm_alone else '-'!s:5s} breaker={row['breaker_ok']!s:5s} "
                      f"hybrid={row['hybrid_ok']!s:5s}  LLM calls {llm_repair.USAGE['calls']}", flush=True)
    summary = []
    for ctype, n in cells:
            cell = [r for r in rows if r["cipher"] == ctype and int(r["length"]) == n]
            if not cell:
                continue
            for m in ("llm", "breaker", "hybrid"):
                if m == "llm":
                    cell_m = [r for r in cell if r["llm_ok"] not in (None, "")]
                    if not cell_m:
                        continue
                    summary.append({"cipher": ctype, "length": n, "method": m,
                                    "success": sum(bool(r["llm_ok"]) for r in cell_m) / len(cell_m), "n": len(cell_m)})
                    continue
                summary.append({"cipher": ctype, "length": n, "method": m,
                                "success": sum(r[f"{m}_ok"] for r in cell) / len(cell), "n": len(cell)})
    with open(os.path.join(OUTPUT, "exp3_summary.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(summary[0])); w.writeheader(); w.writerows(summary)
    for s in summary:
        print(f"{s['cipher']:12s} {s['length']:3d} {s['method']:8s} %{100 * s['success']:.0f}")
    print(f"Model: {llm_repair.model_name()} · LLM calls: {llm_repair.USAGE['calls']} · "
          f"tokens in/out: {llm_repair.USAGE['input_tokens']}/{llm_repair.USAGE['output_tokens']} · "
          f"cost ${llm_repair.cost_usd():.2f}")


if __name__ == "__main__":
    main()

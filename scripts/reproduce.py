"""One-command experiment pipeline.

    python scripts/reproduce.py --quick            # smoke run: tiny n, fake/no LLM, output/v2_quick/ (~10 min)
    python scripts/reproduce.py --full             # everything with the paper's n (hours; LLM stages need
                                                   #   Ollama and/or GEMINI_API_KEY, capped by LLM_BUDGET_USD)
    python scripts/reproduce.py --full --stage e2  # one stage (e0 e1 e2 e3 e4 e5 e6 e7 report)

Stages read the cached corpus (src/data/corpus) and n-gram tables (src/data/cache, built on first
use). LLM calls are logged to output/v2/llm_logs/ and replayed from there, so re-running a stage
with the same settings costs nothing.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXP = os.path.join(ROOT, "src", "experiments")
LOCAL = "ollama:qwen2.5:3b,ollama:gemma2:2b"
API = "gemini:gemini-3.8-flash"

FULL = {
    "e0": ["e0_corpus.py"],
    "e1": ["e1_classifier.py"],
    "e2": ["e2_breakers.py"],
    "e4": ["e4_threshold.py", "--models", f"{LOCAL},{API}"],
    "e3": ["e3_llm.py", "--models", f"{LOCAL},{API},gemini:gemini-pro-latest"],
    "e5": ["e5_alphabet.py"],
    "e6": ["e6_robustness.py"],
    "e7": ["e7_binary.py"],
    "report": ["report.py"],
}
QUICK = {
    "e0": ["e0_corpus.py"],
    "e1": ["e1_classifier.py", "--n-train", "60", "--n-test", "6", "--models", "rf,lgbm"],
    "e2": ["e2_breakers.py", "--n", "3", "--arms", "legacy3,kn5+dict+morph",
           "--cells-json", '{"caesar": [20], "vigenere": [80], "substitution": [150]}'],
    "e4": None,  # needs real LLM hallucinations; not part of the smoke run
    "e3": ["e3_llm.py", "--models", "fake:oracle", "--n", "2", "--cells", "vigenere:50,substitution:100",
           "--conditions", "plain_k1,marked_k3"],
    "e5": ["e5_alphabet.py", "--parts", "info"],
    "e6": ["e6_robustness.py", "--parts", "crib", "--n", "2"],
    "e7": ["e7_binary.py"],
    "report": ["report.py"],
}
ORDER = ["e0", "e1", "e2", "e4", "e3", "e5", "e6", "e7", "report"]


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--quick", action="store_true")
    g.add_argument("--full", action="store_true")
    ap.add_argument("--stage", default="", help="comma-separated subset of " + " ".join(ORDER))
    args = ap.parse_args()
    plan = QUICK if args.quick else FULL
    stages = args.stage.split(",") if args.stage else ORDER
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    if args.quick:
        env["V2_OUTPUT"] = os.path.join(ROOT, "output", "v2_quick")
        env["V2_MODELS"] = os.path.join(ROOT, "output", "v2_quick", "models")
        env["LLM_QUICK_FAKE"] = "1"  # registers the fake:oracle model (answers with the breaker's own text)
    for st in stages:
        cmd = plan.get(st)
        if cmd is None:
            print(f"[{st}] skipped in this mode", flush=True)
            continue
        t0 = time.time()
        print(f"[{st}] python {' '.join(cmd)}", flush=True)
        subprocess.run([sys.executable, os.path.join(EXP, cmd[0])] + cmd[1:], check=True, env=env,
                       cwd=os.path.join(ROOT, "src"))
        print(f"[{st}] done in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()

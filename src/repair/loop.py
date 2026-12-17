"""Verified LLM repair loop, v2: breaker searches, LLM proposes, the KEY decides.

One round:
  1. the breaker's plaintext is shown to the LLM, either plainly or with its low-confidence letters
     marked (confidence.py) and the breaker's runner-up letters listed;
  2. the LLM returns k candidate repairs (k = 1 or top-k self-consistency);
  3. every candidate is turned into a key (keyfit.fit) with consistency T; candidates with
     T < threshold are rejected as "not explained by one key" (likely invented);
  4. among the rest, the candidate maximising  T x language-confidence(plaintext of its key)  wins;
     its locked key parts are fixed and the breaker searches the remainder again (keyfit.apply);
  5. repeat until nothing changes (max `rounds`).
The LLM is a hypothesis generator, the key fitter is the referee.

The threshold comes from data/calibration_v2.json (experiment E4); default 0.60 (original system).
"""
from __future__ import annotations

import json
import math
import os
from dataclasses import dataclass, field

import numpy as np

import ciphers
import solver
from llm import providers
from repair import confidence, keyfit, prompts

FOLDER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAL_FILE = os.path.join(FOLDER, "data", "calibration_v2.json")
DEFAULT_THRESHOLD = 0.60
SUPPORTED = tuple(t for t in ciphers.CIPHER_TYPES if t != "plain")


def _cal() -> dict:
    if os.path.exists(CAL_FILE):
        with open(CAL_FILE) as f:
            return json.load(f)
    return {}


def threshold() -> float:
    """T threshold of the calibrated acceptance rule (E4), else the plain T threshold."""
    c = _cal()
    return float(c.get("rule", {}).get("threshold", c.get("threshold", DEFAULT_THRESHOLD)))


def min_gain() -> float | None:
    """Minimum gain of the full language score per letter required to accept a repair (E4 joint
    rule); None = no language gate."""
    g = _cal().get("rule", {}).get("min_gain")
    return None if g in (None, "yok") else float(g)


def language_confidence(sc, x) -> float:
    """Logistic squash of the full score relative to the calibration distribution of real text
    (mean / std stored by E4; defaults are rough TR26 values)."""
    mu, sd = -2.45, 0.25
    if os.path.exists(CAL_FILE):
        with open(CAL_FILE) as f:
            c = json.load(f).get("lm", {}).get(sc.a.name)
        if c:
            mu, sd = c["mu"], c["sd"]
    z = (sc.full(np.asarray(x)) - mu) / sd
    return 1 / (1 + math.exp(-1.7 * (z + 1.5)))


@dataclass
class RepairConfig:
    model: str = "claude-code:claude-haiku-5-5"
    mode: str = "plain"          # plain | marked
    k: int = 1                   # candidates per call (top-k self-consistency when > 1)
    rounds: int = 3
    threshold: float | None = None
    min_gain: float | None = -1.0   # -1 = from calibration; None = no language gate
    timeout: int = 60
    max_tokens: int = 4096
    experiment: str = "adhoc"
    meta: dict = field(default_factory=dict)


def repair(c, ctype: str, sol, sc, cfg: RepairConfig, llm=None) -> dict:
    """c: ciphertext ints; sol: solver.Solution from the breaker. `llm(prompt) -> text` overrides
    the provider (tests). Returns final plaintext/key and a per-round log."""
    c = np.asarray(c, dtype=np.int64)
    a = sc.a
    thr = cfg.threshold if cfg.threshold is not None else threshold()
    gain = min_gain() if cfg.min_gain == -1.0 else cfg.min_gain
    current, cur_sol = np.asarray(sol.plain), sol
    key = sol.key
    log, statuses = [], []
    if ctype not in SUPPORTED or not ciphers.supported(ctype, a.m):
        return {"plain": current, "key": key, "changed": False, "log": log, "statuses": statuses,
                "note": f"{ctype}: not supported by the repair loop"}
    for rnd_i in range(cfg.rounds):
        sus, alts = None, None
        if cfg.mode == "marked":
            conf, alts = confidence.position_confidence(c, ctype, cur_sol, sc)
            sus = confidence.suspicious(conf)
        prompt = prompts.build(current, a, cfg.mode, cfg.k, sus, alts)
        entry = {"round": rnd_i + 1, "mode": cfg.mode, "k": cfg.k,
                 "input": a.to_text(current), "marked": prompts.marked_text(current, sus, a) if sus is not None else None}
        if llm is not None:
            text, status = llm(prompt), "ok"
        else:
            r = providers.complete(prompt, cfg.model, max_tokens=cfg.max_tokens, timeout=cfg.timeout,
                                   experiment=cfg.experiment, meta={**cfg.meta, "round": rnd_i + 1})
            text, status = r.text, r.status
        statuses.append(status)
        entry["status"] = status
        if status != "ok":
            entry.update(accepted=False, reason=f"LLM {status}")
            log.append(entry)
            break
        cands = prompts.parse_candidates(text, len(current), a, cfg.k, a.to_text(current))
        entry["candidates"] = cands
        if not cands:
            entry.update(accepted=False, reason="LLM answer unusable (wrong length or empty)")
            log.append(entry)
            break
        if all(cd == a.to_text(current) for cd in cands):
            entry.update(accepted=False, reason="LLM found nothing to change")
            log.append(entry)
            break
        scored = []
        for cd in cands:
            r_x = a.to_numbers(cd, cleaned=True)
            kf = keyfit.fit(ctype, c, r_x, sc)
            item = {"candidate": cd, "T": round(kf.T, 4), "period": kf.period, "locks": len(kf.locks)
                    if isinstance(kf.locks, dict) else 0}
            if kf.T >= thr:
                new_plain, new_key = keyfit.apply(ctype, c, kf, sc)
                lc = language_confidence(sc, new_plain)
                item.update(lang_conf=round(lc, 4), select=round(kf.T * lc, 4),
                            result=a.to_text(new_plain), key=ciphers.key_to_str(ctype, new_key, a))
                scored.append((kf.T * lc, new_plain, new_key, item))
            else:
                item.update(rejected="T below threshold")
            entry.setdefault("scored", []).append(item)
        entry["T_max"] = max(i["T"] for i in entry["scored"])
        if not scored:
            entry.update(accepted=False, reason=f"no candidate explained by one key (T < {thr:.2f}; likely guessed)")
            log.append(entry)
            break
        _, new_plain, new_key, best = max(scored, key=lambda z: z[0])
        entry.update(chosen=best["candidate"], T=best["T"], result=best["result"], key=best["key"],
                     lm_before=round(sc.full(current), 4), lm_after=round(sc.full(new_plain), 4))
        if np.array_equal(new_plain, current):
            entry.update(accepted=False, reason="key unchanged")
            log.append(entry)
            break
        if gain is not None and sc.full(new_plain) - sc.full(current) <= gain:
            entry.update(accepted=False, reason=f"language score did not improve (gain <= {gain})")
            log.append(entry)
            break
        entry["accepted"] = True
        log.append(entry)
        current, key = np.asarray(new_plain), new_key
        cur_sol = solver.Solution(ctype, current, key, sc.full(current), _extra(ctype, key, a.m))
    return {"plain": current, "key": key, "changed": any(e.get("accepted") for e in log), "log": log,
            "statuses": statuses}


def _extra(ctype, key, m):
    if ctype == "substitution" and key is not None and not isinstance(key, dict):
        d = np.empty(m, dtype=np.int64)
        d[np.asarray(key)] = np.arange(m)
        return {"decrypt_table": d}
    return {}


def llm_alone(cipher_text: str, a, model: str, timeout: int = 120, max_tokens: int = 4096,
              experiment: str = "adhoc", meta=None, llm=None) -> dict:
    """Baseline: the LLM alone, cipher type and key unknown."""
    prompt = prompts.decrypt_prompt(cipher_text, a)
    if llm is not None:
        return {"plain": prompts.parse_decryption(llm(prompt), a), "status": "ok"}
    r = providers.complete(prompt, model, max_tokens=max_tokens, timeout=timeout, experiment=experiment, meta=meta)
    return {"plain": prompts.parse_decryption(r.text, a) if r.status == "ok" else "", "status": r.status,
            "latency_s": r.latency_s}

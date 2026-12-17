"""One interface for every LLM used in the experiments, with a fixed budget and full logging.

Model spec = "provider:model", e.g.
  claude-code:claude-opus-5-5     Claude through the Claude Code CLI (subscription), tools off
  claude-code:claude-haiku-5-5
  anthropic:claude-opus-5-5       Anthropic API (ANTHROPIC_API_KEY)
  gemini:gemini-2.5-flash         Google Gemini REST API (GEMINI_API_KEY)
  ollama:qwen2.5:3b               local model through Ollama, temperature 0, fixed seed
  openai:<model>@http://host:8000 any OpenAI-compatible server (vLLM, llama.cpp server)
  fake:<name>                     tests; answers come from a registered Python function

complete() never raises for model-side problems: it returns an LLMResult whose status is one of
  ok | timeout | error | refusal | truncated
so experiments can report "time ran out" separately from "answered wrongly".
Every call (prompt, parameters, raw answer, tokens, latency, status) is appended to a JSONL log
and cached by (model, parameters, prompt): re-running an experiment replays the log at no cost and
an interrupted run continues where it stopped.
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import threading
import time
from dataclasses import asdict, dataclass

import requests

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LOG_DIR = os.path.join(os.environ.get("V2_OUTPUT") or os.path.join(ROOT, "output", "v2"), "llm_logs")

# fixed budget, identical for every model of an experiment
DEFAULT_MAX_TOKENS = 4096  # space-less upper-case Turkish costs ~1 token per 1-2 letters
DEFAULT_TIMEOUT = 60
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434")

# USD per million tokens (input, output) for the cost column; subscription CLI calls report their own
PRICES = {"claude-opus-5-5": (4.0, 20.0), "claude-sonnet-5-5": (2.4, 12.0), "claude-haiku-5-5": (0.8, 4.0),
          "gemini-2.5-pro": (1.25, 10.0), "gemini-2.5-flash": (0.30, 2.50),
          # current Gemini models: conservative estimates (list prices may be lower)
          "gemini-pro-latest": (2.50, 15.0), "gemini-3.8-flash": (0.50, 3.0),
          "gemini-flash-lite-latest": (0.25, 1.5)}
GEMINI_THINKING = 512    # fixed thinking budget for "pro" models; added to the output cap
GEMINI_THINK_EXTRA = 8192  # thinking-only Gemini 3 flash models ignore thinkingBudget (measured: ~2.5-5k
                           # thought tokens at level "low"); this allowance is added so the VISIBLE answer
                           # still gets the same max_tokens as every other model


@dataclass
class LLMResult:
    text: str
    status: str
    model: str
    latency_s: float = 0.0
    input_tokens: int = 0
    output_tokens: int = 0
    cost_usd: float = 0.0
    cached: bool = False
    error: str = ""


class Budget:
    """Spending cap in USD across all calls of the process (API providers)."""

    def __init__(self, cap_usd: float = 20.0):
        self.cap, self.spent, self.calls = cap_usd, self.logged_spend(), 0
        self.lock = threading.Lock()

    @staticmethod
    def logged_spend() -> float:
        """Spend already recorded in every experiment log, so the cap holds across runs."""
        total = 0.0
        if os.path.isdir(LOG_DIR):
            for root, _, files in os.walk(LOG_DIR):
                for fn in files:
                    if fn.endswith(".jsonl"):
                        with open(os.path.join(root, fn), encoding="utf-8") as f:
                            for line in f:
                                try:
                                    total += float(json.loads(line).get("cost_usd") or 0)
                                except ValueError:
                                    pass
        return total

    def add(self, usd: float):
        with self.lock:
            self.spent += usd
            self.calls += 1

    def exceeded(self) -> bool:
        return self.spent >= self.cap


BUDGET = Budget(float(os.environ.get("LLM_BUDGET_USD", "20")))
_FAKES = {}
_lock = threading.Lock()


def register_fake(name: str, fn):
    """fn(prompt) -> str; used as model 'fake:<name>'."""
    _FAKES[name] = fn


def _redact(text: str) -> str:
    """Remove secrets from error texts before they reach a log (API keys in URLs, bearer tokens)."""
    import re
    for secret in (gemini_key(), os.environ.get("ANTHROPIC_API_KEY"), os.environ.get("OPENAI_API_KEY")):
        if secret:
            text = text.replace(secret, "[REDACTED]")
    return re.sub(r"(key=|Bearer )[A-Za-z0-9_\-\.]{8,}", r"\1[REDACTED]", text)


def _key(model, params, prompt):
    return hashlib.sha1(json.dumps([model, params, prompt], ensure_ascii=False, sort_keys=True).encode()).hexdigest()


class CallLog:
    """JSONL log + replay cache for one experiment."""

    def __init__(self, experiment: str):
        self.dir = os.path.join(LOG_DIR, experiment)
        os.makedirs(self.dir, exist_ok=True)
        self.cache = {}
        for fn in os.listdir(self.dir):
            if fn.endswith(".jsonl"):
                with open(os.path.join(self.dir, fn), encoding="utf-8") as f:
                    for line in f:
                        try:
                            r = json.loads(line)
                        except ValueError:
                            continue
                        if r.get("status") in ("ok", "timeout", "refusal", "truncated"):
                            self.cache[r["key"]] = r

    def get(self, key):
        return self.cache.get(key)

    def write(self, record: dict):
        fn = os.path.join(self.dir, record["model"].replace(":", "_").replace("/", "_") + ".jsonl")
        with _lock:
            with open(fn, "a", encoding="utf-8") as f:
                f.write(json.dumps(record, ensure_ascii=False) + "\n")
            self.cache[record["key"]] = record


_logs = {}


def call_log(experiment: str) -> CallLog:
    if experiment not in _logs:
        _logs[experiment] = CallLog(experiment)
    return _logs[experiment]


def complete(prompt: str, model: str, *, temperature: float = 0.0, max_tokens: int = DEFAULT_MAX_TOKENS,
             timeout: int = DEFAULT_TIMEOUT, experiment: str = "adhoc", meta: dict | None = None,
             seed: int = 0) -> LLMResult:
    params = {"temperature": temperature, "max_tokens": max_tokens, "timeout": timeout, "seed": seed}
    key = _key(model, params, prompt)
    log = call_log(experiment) if experiment else None
    if log:
        hit = log.get(key)
        if hit:
            return LLMResult(hit["response"], hit["status"], model, hit.get("latency_s", 0),
                             hit.get("input_tokens", 0), hit.get("output_tokens", 0), 0.0, True)
    provider, _, name = model.partition(":")
    if provider in ("anthropic", "gemini") and BUDGET.exceeded():
        return LLMResult("", "error", model, error="budget exceeded")
    t0 = time.time()
    try:
        res = {"claude-code": _claude_code, "anthropic": _anthropic, "gemini": _gemini,
               "ollama": _ollama, "openai": _openai, "fake": _fake}[provider](prompt, name, params)
    except subprocess.TimeoutExpired:
        res = LLMResult("", "timeout", model)
    except requests.Timeout:
        res = LLMResult("", "timeout", model)
    except Exception as e:  # network, auth, malformed answers
        res = LLMResult("", "error", model, error=_redact(f"{type(e).__name__}: {e}")[:300])
    res.model = model
    res.latency_s = round(time.time() - t0, 2)
    if res.status == "ok" and res.latency_s > timeout:
        res.status = "timeout"  # answered, but after the wall-clock budget
    BUDGET.add(res.cost_usd)
    if log:
        log.write({"key": key, "time": time.strftime("%Y-%m-%dT%H:%M:%S"), "experiment": experiment,
                   "model": model, "params": params, "meta": meta or {}, "prompt": prompt,
                   "response": res.text, "status": res.status, "error": res.error,
                   "latency_s": res.latency_s, "input_tokens": res.input_tokens,
                   "output_tokens": res.output_tokens, "cost_usd": res.cost_usd})
    return res


# ------------------------------------------------------------------ providers

def _price(name, i, o):
    p = PRICES.get(name)
    return (i * p[0] + o * p[1]) / 1e6 if p else 0.0


def _claude_code(prompt, name, params):
    exe = shutil.which("claude")
    if exe is None:
        raise RuntimeError("Claude Code CLI (claude) not found")
    cmd = [exe, "-p", "--tools", "", "--no-session-persistence", "--strict-mcp-config",
           "--output-format", "json", "--model", name, "--system-prompt", "You are a helpful assistant."]
    if "opus" in name or "sonnet" in name:
        cmd += ["--effort", "low"]
    with tempfile.TemporaryDirectory() as empty:
        p = subprocess.run(cmd, input=prompt, capture_output=True, text=True, encoding="utf-8",
                           timeout=params["timeout"], cwd=empty)
    j = json.loads(p.stdout)
    if j.get("is_error"):
        return LLMResult("", "error", name, error=str(j.get("result"))[:300])
    u = j.get("usage") or {}
    i = u.get("input_tokens", 0) + u.get("cache_read_input_tokens", 0) + u.get("cache_creation_input_tokens", 0)
    o = u.get("output_tokens", 0)
    status = "truncated" if j.get("stop_reason") == "max_tokens" else ("refusal" if j.get("stop_reason") == "refusal" else "ok")
    return LLMResult((j.get("result") or "").strip(), status, name, input_tokens=i, output_tokens=o,
                     cost_usd=0.0)  # subscription: no per-call charge (API-equivalent cost reported separately)


def _anthropic(prompt, name, params):
    import anthropic
    client = anthropic.Anthropic(timeout=params["timeout"])
    r = client.messages.create(model=name, max_tokens=params["max_tokens"],
                               messages=[{"role": "user", "content": prompt}])
    text = "".join(b.text for b in r.content if b.type == "text").strip()
    status = {"max_tokens": "truncated", "refusal": "refusal"}.get(r.stop_reason, "ok")
    i, o = r.usage.input_tokens, r.usage.output_tokens
    return LLMResult(text, status, name, input_tokens=i, output_tokens=o, cost_usd=_price(name, i, o))


def gemini_key() -> str | None:
    """GEMINI_API_KEY, preferring the user's persistent (registry) value on Windows so that a key
    saved with `setx` works without restarting the app. Never logged."""
    if os.name == "nt":
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
                v, _ = winreg.QueryValueEx(k, "GEMINI_API_KEY")
                if v:
                    return v
        except OSError:
            pass
    return os.environ.get("GEMINI_API_KEY")


def _gemini(prompt, name, params):
    key = gemini_key()
    if not key:
        raise RuntimeError("GEMINI_API_KEY not set")
    body = {"contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": params["temperature"], "seed": params["seed"]}}
    gc = body["generationConfig"]
    if "lite" in name:  # no thinking: answer budget only
        gc["maxOutputTokens"] = params["max_tokens"]
    elif "flash" in name:
        gc["maxOutputTokens"] = params["max_tokens"] + GEMINI_THINK_EXTRA
        gc["thinkingConfig"] = {"thinkingLevel": "low"}
    else:
        gc["maxOutputTokens"] = params["max_tokens"] + GEMINI_THINKING
        gc["thinkingConfig"] = {"thinkingBudget": GEMINI_THINKING}
    r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{name}:generateContent",
                      headers={"x-goog-api-key": key}, json=body, timeout=params["timeout"])  # header: never in URLs or error texts
    j = r.json()
    if "error" in j:
        return LLMResult("", "error", name, error=str(j["error"].get("message"))[:300])
    cand = (j.get("candidates") or [{}])[0]
    text = "".join(p.get("text", "") for p in cand.get("content", {}).get("parts", [])).strip()
    u = j.get("usageMetadata", {})
    i, o = u.get("promptTokenCount", 0), u.get("candidatesTokenCount", 0) + u.get("thoughtsTokenCount", 0)
    status = {"MAX_TOKENS": "truncated", "SAFETY": "refusal", "PROHIBITED_CONTENT": "refusal",
              "RECITATION": "refusal"}.get(cand.get("finishReason"), "ok")
    if not cand and j.get("promptFeedback", {}).get("blockReason"):
        status = "refusal"
    return LLMResult(text, status, name, input_tokens=i, output_tokens=o, cost_usd=_price(name, i, o))


def _ollama(prompt, name, params):
    r = requests.post(f"{OLLAMA_URL}/api/generate", timeout=params["timeout"], json={
        "model": name, "prompt": prompt, "stream": False, "keep_alive": "30m",
        "options": {"temperature": params["temperature"], "seed": params["seed"],
                    "num_predict": params["max_tokens"], "num_ctx": 4096}})
    j = r.json()
    if "error" in j:
        return LLMResult("", "error", name, error=str(j["error"])[:300])
    status = "truncated" if j.get("done_reason") == "length" else "ok"
    return LLMResult(j.get("response", "").strip(), status, name, input_tokens=j.get("prompt_eval_count", 0),
                     output_tokens=j.get("eval_count", 0))


def _openai(prompt, name, params):
    model, _, base = name.partition("@")
    r = requests.post(f"{base or 'http://127.0.0.1:8000'}/v1/chat/completions", timeout=params["timeout"], json={
        "model": model, "messages": [{"role": "user", "content": prompt}],
        "temperature": params["temperature"], "max_tokens": params["max_tokens"], "seed": params["seed"]})
    j = r.json()
    ch = j["choices"][0]
    u = j.get("usage", {})
    return LLMResult(ch["message"]["content"].strip(), "truncated" if ch.get("finish_reason") == "length" else "ok",
                     name, input_tokens=u.get("prompt_tokens", 0), output_tokens=u.get("completion_tokens", 0))


def _oracle(prompt: str) -> str:
    """Smoke-test model (reproduce.py --quick): echoes the longest upper-case letter run of the
    prompt, i.e. the breaker's own text - a 'no change' answer that exercises the whole loop."""
    import re
    runs = re.findall(r"[A-ZÇĞİÖŞÜ]{8,}", prompt)
    return max(runs, key=len) if runs else ""


if os.environ.get("LLM_QUICK_FAKE"):
    _FAKES.setdefault("oracle", _oracle)


def _fake(prompt, name, params):
    return LLMResult(_FAKES[name](prompt), "ok", name)


def available(model: str) -> tuple[bool, str]:
    """Quick connectivity check (one tiny prompt, not logged)."""
    r = complete("Sadece 'tamam' yaz.", model, experiment="", timeout=120)
    return r.status == "ok", r.error or r.text[:60]


def result_dict(r: LLMResult) -> dict:
    return asdict(r)

#!/usr/bin/env python3
"""Shared self-healing LLM provider chain for the Medium gates.

Every gate that needs an LLM calls `complete()` (single answer) or
`complete_many()` (consensus gates) instead of hard-wiring one vendor.

Behaviour
  * Providers are tried in order. Each gets one attempt plus ONE retry on a
    transient failure (timeout, 429, 5xx, network, unparseable answer).
    Auth failures (401/403), a missing key, or a missing CLI are NOT retried:
    the provider is marked dead (per process, and for LLM_CHAIN_DEAD_TTL
    seconds in a small state file) and the chain moves on.
  * The result records which provider/model answered plus every failed
    attempt, so gates can print it into their receipt.
  * If every provider fails, `AllProvidersFailed` is raised. Gates must turn
    that into BLOCKED (exit 1). Nothing here ever returns a guessed answer.

Default order (override with MEDIUM_LLM_CHAIN="deepseek,openai,..."):
  1. deepseek  cheap, fast, strong enough for judgment prompts, key works on mini
  2. xai       independent vendor (Grok); skipped until XAI_API_KEY exists
  3. openai    historically the primary; frequent key rotation breaks it
  4. gemini    independent vendor; used by the title consensus gate
  5. claude    `claude -p` on the subscription (apiKeySource must be none); slow,
               quota-bound, so it is the heavy fallback, not the first call
  6. gateway   local qwen3:8b via llm.maxpetrusenko.com: classification grade
               only, never used unless the caller passes grade="classification"
  If MEDIUM_LLM_BASE_URL + key + MEDIUM_LLM_MODEL are set they form a
  "custom" provider tried first (keeps the old operator override working).

No Anthropic API credits are ever used: ANTHROPIC_API_KEY / AUTH_TOKEN are
stripped from the `claude -p` environment and the run is rejected if the
init event reports an API-key source.

CLI:  python3 llm_chain.py --probe      # health of every provider (names + status only)
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field

DEFAULT_ORDER = ["deepseek", "xai", "openai", "gemini", "claude", "gateway"]
RETRY_DELAY = 1.0
DEAD_TTL = int(os.environ.get("LLM_CHAIN_DEAD_TTL", "600"))
DOPPLER_SOURCES = [("api_keys", "prd"), ("api_keys", "dev"), ("agent-stack", "prd")]
HERMES_ENV = os.path.expanduser("~/.hermes/.env")

_DEAD: dict[str, tuple[str, str]] = {}
_SECRET_CACHE: dict[str, str | None] = {}


# ---------------------------------------------------------------- errors ----
class ProviderError(Exception):
    """kind: auth | missing | timeout | rate | server | bad_response | unsupported | other"""

    RETRYABLE = {"timeout", "rate", "server", "bad_response"}

    def __init__(self, kind: str, detail: str = ""):
        super().__init__(f"{kind}: {detail}" if detail else kind)
        self.kind = kind
        self.detail = detail

    @property
    def retryable(self) -> bool:
        return self.kind in self.RETRYABLE

    @property
    def fatal_for_provider(self) -> bool:
        return self.kind in {"auth", "missing"}


class AllProvidersFailed(Exception):
    def __init__(self, attempts: list[dict]):
        self.attempts = attempts
        super().__init__("all LLM providers failed: " + "; ".join(
            f"{a['provider']}={a['error']}" for a in attempts) if attempts else "no LLM providers configured")


@dataclass
class ChainResult:
    text: str
    provider: str
    model: str
    elapsed: float
    parsed: object = None
    failed: list[dict] = field(default_factory=list)

    def receipt(self) -> str:
        skipped = ", ".join(f"{a['provider']}:{a['error']}" for a in self.failed) or "none"
        return f"provider={self.provider} model={self.model} elapsed={self.elapsed:.1f}s failed_before=[{skipped}]"


# --------------------------------------------------------------- secrets ----
def _hermes_env_value(name: str) -> str | None:
    try:
        with open(HERMES_ENV, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line.startswith("export "):
                    line = line[7:]
                if line.startswith(name + "="):
                    val = line.split("=", 1)[1].strip().strip("'\"")
                    return val or None
    except OSError:
        pass
    return None


def _doppler_value(name: str) -> str | None:
    env = {k: v for k, v in os.environ.items()
           if k.lower() not in {"https_proxy", "http_proxy", "all_proxy"}}
    for project, config in DOPPLER_SOURCES:
        try:
            out = subprocess.run(["doppler", "secrets", "get", name, "-p", project, "-c", config, "--plain"],
                                 capture_output=True, text=True, timeout=15, env=env)
        except Exception:
            return None  # doppler missing or hung: stop trying
        val = out.stdout.strip()
        if out.returncode == 0 and val:
            return val
    return None


def get_secret(*names: str) -> str | None:
    """env -> ~/.hermes/.env -> doppler. Returns the first non-empty value. Never logs it."""
    for name in names:
        if name in _SECRET_CACHE and _SECRET_CACHE[name]:
            return _SECRET_CACHE[name]
        val = os.environ.get(name) or _hermes_env_value(name) or _doppler_value(name)
        _SECRET_CACHE[name] = val
        if val:
            return val
    return None


# ------------------------------------------------------------ dead state ----
def _state_path() -> str:
    return os.environ.get("LLM_CHAIN_STATE", os.path.expanduser("~/.cache/medium-llm-chain/dead.json"))


def _load_state() -> dict:
    try:
        with open(_state_path(), encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {}


def _fp(p: "Provider") -> str:
    """Short hash of the credential in use, so a bad key in one process cannot poison the
    healthy key another process uses. The key itself is never stored."""
    try:
        v = p.credential() or ""
    except Exception:
        v = ""
    return hashlib.sha256(v.encode()).hexdigest()[:10] if v else ""


def _mark_dead(p: "Provider", reason: str) -> None:
    name, fp = p.name, _fp(p)
    _DEAD[name] = (fp, reason)
    try:
        state = {k: v for k, v in _load_state().items() if v.get("until", 0) > time.time()}
        state[name] = {"until": time.time() + DEAD_TTL, "reason": reason, "fp": fp}
        os.makedirs(os.path.dirname(_state_path()), exist_ok=True)
        with open(_state_path(), "w", encoding="utf-8") as fh:
            json.dump(state, fh)
    except OSError:
        pass


def _dead_reason(p: "Provider") -> str | None:
    name, fp = p.name, _fp(p)
    if name in _DEAD and _DEAD[name][0] == fp:
        return _DEAD[name][1]
    entry = _load_state().get(name)
    if entry and entry.get("until", 0) > time.time() and entry.get("fp", "") == fp:
        return entry.get("reason", "marked dead")
    return None


def reset_health() -> None:
    _DEAD.clear()
    try:
        os.remove(_state_path())
    except OSError:
        pass


# ------------------------------------------------------------- providers ----
@dataclass
class Request:
    prompt: str
    system: str | None = None
    image_path: str | None = None
    model: str | None = None
    timeout: float = 45.0
    temperature: float | None = None
    max_tokens: int | None = None


class Provider:
    name = "base"
    grade = "full"  # "full" or "classification"
    vision = False
    default_model = ""

    def model_for(self, req: Request) -> str:
        return req.model or self.default_model

    def credential(self) -> str | None:
        return None

    def available(self) -> tuple[bool, str]:
        return True, ""

    def call(self, req: Request) -> str:  # pragma: no cover - interface
        raise NotImplementedError


def _http_json(url: str, body: dict, headers: dict, timeout: float) -> dict:
    data = json.dumps(body).encode()
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json", "User-Agent": "medium-llm-chain/1.0", **headers})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        code = e.code
        detail = f"HTTP {code}"
        if code in (401, 403):
            raise ProviderError("auth", detail) from None
        if code == 404:  # unknown route or model not installed: this provider cannot serve us
            raise ProviderError("missing", detail) from None
        if code == 429:
            raise ProviderError("rate", detail) from None
        if code >= 500:
            raise ProviderError("server", detail) from None
        raise ProviderError("other", detail) from None
    except (TimeoutError, urllib.error.URLError, OSError) as e:
        reason = getattr(e, "reason", e)
        kind = "timeout" if isinstance(e, TimeoutError) or "timed out" in str(reason) else "server"
        raise ProviderError(kind, e.__class__.__name__) from None
    except ValueError:
        raise ProviderError("bad_response", "non-JSON HTTP body") from None


def _image_b64(path: str) -> tuple[str, str]:
    with open(path, "rb") as fh:
        b64 = base64.b64encode(fh.read()).decode()
    ext = os.path.splitext(path)[1].lstrip(".").lower()
    mime = {"png": "image/png", "webp": "image/webp", "gif": "image/gif"}.get(ext, "image/jpeg")
    return b64, mime


class OpenAICompat(Provider):
    def __init__(self, name, base_url, key_names, default_model, vision=False, grade="full",
                 base_env=None, model_env=None):
        self.name, self.base_url, self.key_names = name, base_url, key_names
        self.default_model, self.vision, self.grade = default_model, vision, grade
        self.base_env, self.model_env = base_env, model_env

    def _base(self):
        return (os.environ.get(self.base_env) if self.base_env else None) or self.base_url

    def model_for(self, req):
        return req.model or (os.environ.get(self.model_env) if self.model_env else None) or self.default_model

    def credential(self):
        return get_secret(*self.key_names)

    def available(self):
        return (True, "") if get_secret(*self.key_names) else (False, "missing")

    def call(self, req):
        key = get_secret(*self.key_names)
        if not key:
            raise ProviderError("missing", "no key")
        model = self.model_for(req)
        content: object = req.prompt
        if req.image_path:
            b64, mime = _image_b64(req.image_path)
            content = [{"type": "text", "text": req.prompt},
                       {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}}]
        msgs = ([{"role": "system", "content": req.system}] if req.system else []) + [{"role": "user", "content": content}]
        body: dict = {"model": model, "messages": msgs}
        if req.temperature is not None and not re.match(r"^(gpt-5|o\d)", model):
            body["temperature"] = req.temperature
        if req.max_tokens:
            body["max_tokens"] = req.max_tokens
        base = self._base().rstrip("/")
        url = base if base.endswith("/chat/completions") else base + "/chat/completions"
        obj = _http_json(url, body, {"Authorization": "Bearer " + key}, req.timeout)
        try:
            text = obj["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError):
            raise ProviderError("bad_response", "no choices") from None
        if not isinstance(text, str) or not text.strip():
            raise ProviderError("bad_response", "empty content")
        return text


class Gemini(Provider):
    name, vision, default_model = "gemini", True, "gemini-3.8-flash"

    def credential(self):
        return get_secret("GEMINI_API_KEY", "GOOGLE_API_KEY")

    def available(self):
        return (True, "") if get_secret("GEMINI_API_KEY", "GOOGLE_API_KEY") else (False, "missing")

    def call(self, req):
        key = get_secret("GEMINI_API_KEY", "GOOGLE_API_KEY")
        if not key:
            raise ProviderError("missing", "no key")
        model = self.model_for(req)
        parts: list = [{"text": (req.system + "\n\n" if req.system else "") + req.prompt}]
        if req.image_path:
            b64, mime = _image_b64(req.image_path)
            parts.append({"inline_data": {"mime_type": mime, "data": b64}})
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        obj = _http_json(url, {"contents": [{"parts": parts}]}, {"x-goog-api-key": key}, req.timeout)
        try:
            return obj["candidates"][0]["content"]["parts"][0]["text"]
        except (KeyError, IndexError, TypeError):
            raise ProviderError("bad_response", "no candidates") from None


class ClaudeCLI(Provider):
    """`claude -p` on the subscription. Never the API-key path."""
    name, vision, default_model = "claude", True, "sonnet"
    STRIP = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "CLAUDE_API_KEY", "ANTHROPIC_BASE_URL")
    OK_SOURCES = {"none", "oauth", ""}

    def _bin(self):
        for cand in (os.environ.get("CLAUDE_BIN"), os.path.expanduser("~/.local/bin/claude"), "/usr/local/bin/claude"):
            if cand and os.access(cand, os.X_OK):
                return cand
        return None

    def credential(self):
        return get_secret("CLAUDE_CODE_OAUTH_TOKEN")

    def available(self):
        return (True, "") if self._bin() else (False, "missing")

    def call(self, req):
        binary = self._bin()
        if not binary:
            raise ProviderError("missing", "claude CLI not found")
        env = {k: v for k, v in os.environ.items() if k not in self.STRIP}
        token = get_secret("CLAUDE_CODE_OAUTH_TOKEN")
        if token:
            env["CLAUDE_CODE_OAUTH_TOKEN"] = token
        cmd = [binary, "-p", "--output-format", "stream-json", "--verbose", "--no-session-persistence",
               "--model", self.model_for(req)]
        prompt = req.prompt
        if req.system:
            cmd += ["--append-system-prompt", req.system]
        if req.image_path:
            cmd += ["--tools", "Read"]
            prompt = f"First view the image file at {os.path.abspath(req.image_path)} with the Read tool.\n\n" + prompt
        else:
            cmd += ["--tools", ""]
        with tempfile.TemporaryDirectory() as cwd:
            try:
                p = subprocess.run(cmd, input=prompt, capture_output=True, text=True, timeout=req.timeout,
                                   env=env, cwd=cwd)
            except subprocess.TimeoutExpired:
                raise ProviderError("timeout", "claude -p timed out") from None
        source, result, is_error = None, None, False
        for line in p.stdout.splitlines():
            try:
                ev = json.loads(line)
            except ValueError:
                continue
            if ev.get("type") == "system" and "apiKeySource" in ev:
                source = ev.get("apiKeySource")
            if ev.get("type") == "result":
                result, is_error = ev.get("result"), bool(ev.get("is_error"))
        if source is not None and source not in self.OK_SOURCES:
            raise ProviderError("auth", f"apiKeySource={source} (API credits forbidden)")
        blob = (p.stdout + p.stderr).lower()
        if result is None or is_error:
            if "not logged in" in blob or ("invalid" in blob and "token" in blob) or "authentication" in blob:
                raise ProviderError("auth", "claude -p not logged in")
            raise ProviderError("other" if p.returncode else "bad_response", f"rc={p.returncode} no result")
        if source is None:
            raise ProviderError("auth", "apiKeySource not reported; cannot verify subscription use")
        return str(result)


def build_provider(name: str) -> Provider | None:
    if name == "custom":
        base, model = os.environ.get("MEDIUM_LLM_BASE_URL"), os.environ.get("MEDIUM_LLM_MODEL")
        if not (base and model and (os.environ.get("MEDIUM_LLM_KEY") or os.environ.get("MEDIUM_LLM_API_KEY"))):
            return None
        return OpenAICompat("custom", base, ["MEDIUM_LLM_KEY", "MEDIUM_LLM_API_KEY"], model, vision=True)
    table = {
        "deepseek": lambda: OpenAICompat("deepseek", "https://api.deepseek.com", ["DEEPSEEK_API_KEY"],
                                         "deepseek-chat", model_env="DEEPSEEK_MODEL"),
        "xai": lambda: OpenAICompat("xai", "https://api.x.ai/v1", ["XAI_API_KEY", "GROK_API_KEY"],
                                    "grok-4-fast", vision=True, model_env="XAI_MODEL"),
        "openai": lambda: OpenAICompat("openai", "https://api.openai.com/v1", ["OPENAI_API_KEY"],
                                       "gpt-4o", vision=True, model_env="OPENAI_CHAIN_MODEL"),
        "gemini": Gemini,
        "claude": ClaudeCLI,
        "gateway": lambda: OpenAICompat("gateway", "https://llm.maxpetrusenko.com/v1", ["LLM_GATEWAY_API_KEY"],
                                        "qwen3:8b", grade="classification", base_env="LLM_GATEWAY_BASE_URL",
                                        model_env="LLM_GATEWAY_MODEL"),
    }
    return table[name]() if name in table else None


def default_providers(order: list[str] | None = None) -> list[Provider]:
    names = order or [n.strip() for n in os.environ.get("MEDIUM_LLM_CHAIN", "").split(",") if n.strip()] or DEFAULT_ORDER
    if not order and "custom" not in names:
        names = ["custom"] + names
    out = []
    for n in names:
        p = build_provider(n)
        if p:
            out.append(p)
    return out


# ------------------------------------------------------------- JSON util ----
def extract_json(text: str):
    """Parse the first JSON object in a model answer (handles code fences and chatter)."""
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip())
    try:
        return json.loads(t)
    except ValueError:
        pass
    start = t.find("{")
    if start < 0:
        raise ValueError("no JSON object in answer")
    depth = 0
    for i in range(start, len(t)):
        depth += {"{": 1, "}": -1}.get(t[i], 0)
        if depth == 0:
            return json.loads(t[start:i + 1])
    raise ValueError("unterminated JSON object")


# ------------------------------------------------------------------ core ----
def _try_provider(p: Provider, req: Request, validate):
    """One attempt + one retry on transient failure. Returns (text, parsed, model, elapsed)."""
    last: ProviderError | None = None
    for attempt in (1, 2):
        t0 = time.time()
        try:
            text = p.call(req)
            parsed = None
            if validate:
                try:
                    parsed = validate(text)
                except Exception as e:  # noqa: BLE001 - any validator failure is a bad answer
                    raise ProviderError("bad_response", f"validator: {e.__class__.__name__}: {e}") from None
            return text, parsed, p.model_for(req), time.time() - t0
        except ProviderError as e:
            last = e
            if not e.retryable or attempt == 2:
                break
            time.sleep(RETRY_DELAY)
    assert last is not None
    raise last


def _iter_providers(providers, req, image_path, grade):
    """Yield (provider, None) to try, or (provider, skip_reason)."""
    for p in providers:
        if grade == "full" and p.grade != "full":
            yield p, "grade"
        elif image_path and not p.vision:
            yield p, "no-vision"
        else:
            reason = _dead_reason(p)
            if reason:
                yield p, f"dead({reason})"
                continue
            ok, why = p.available()
            yield p, None if ok else why


def _run(prompt, *, want, system, image_path, models, timeout, validate, providers, order, grade,
         temperature, max_tokens):
    provs = providers if providers is not None else default_providers(order)
    models = models or {}
    results: list[ChainResult] = []
    failed: list[dict] = []
    for p, skip in _iter_providers(provs, None, image_path, grade):
        if skip:
            if skip not in ("grade", "no-vision"):
                failed.append({"provider": p.name, "error": skip, "skipped": True})
            continue
        req = Request(prompt, system, image_path, models.get(p.name), timeout, temperature, max_tokens)
        try:
            text, parsed, model, elapsed = _try_provider(p, req, validate)
        except ProviderError as e:
            failed.append({"provider": p.name, "error": e.kind + (f" ({e.detail})" if e.detail else "")})
            if e.fatal_for_provider:
                _mark_dead(p, e.kind)
            continue
        results.append(ChainResult(text, p.name, model, elapsed, parsed, list(failed)))
        if len(results) >= want:
            break
    return results, failed


def complete(prompt: str, *, system: str | None = None, image_path: str | None = None,
             models: dict | None = None, timeout: float = 45.0, validate=None, providers=None,
             order: list[str] | None = None, grade: str = "full", temperature: float | None = None,
             max_tokens: int | None = None) -> ChainResult:
    """First provider that answers (and passes `validate`). Raises AllProvidersFailed."""
    results, failed = _run(prompt, want=1, system=system, image_path=image_path, models=models,
                           timeout=timeout, validate=validate, providers=providers, order=order,
                           grade=grade, temperature=temperature, max_tokens=max_tokens)
    if not results:
        raise AllProvidersFailed(failed)
    return results[0]


def complete_many(prompt: str, *, want: int = 3, system: str | None = None, image_path: str | None = None,
                  models: dict | None = None, timeout: float = 45.0, validate=None, providers=None,
                  order: list[str] | None = None, grade: str = "full", temperature: float | None = None,
                  max_tokens: int | None = None) -> tuple[list[ChainResult], list[dict]]:
    """Answers from up to `want` DISTINCT providers (for consensus gates). Never raises:
    the caller decides how many it needs and reports `failed` when it BLOCKs."""
    return _run(prompt, want=want, system=system, image_path=image_path, models=models, timeout=timeout,
                validate=validate, providers=providers, order=order, grade=grade,
                temperature=temperature, max_tokens=max_tokens)


def write_receipt(gate: str, article_path: str, results: list, failed: list[dict]) -> None:
    """Append one JSON line to <article_dir>/checks/llm-provider-receipt.jsonl (only if checks/ exists)."""
    try:
        checks = os.path.join(os.path.dirname(os.path.abspath(article_path)), "checks")
        if not os.path.isdir(checks):
            return
        rec = {"ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "gate": gate,
               "answered": [{"provider": r.provider, "model": r.model, "s": round(r.elapsed, 1)} for r in results],
               "failed": failed}
        with open(os.path.join(checks, "llm-provider-receipt.jsonl"), "a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec) + "\n")
    except OSError:
        pass


def format_failures(failed: list[dict]) -> str:
    return "; ".join(f"{a['provider']}={a['error']}" for a in failed) or "no providers configured"


# ----------------------------------------------------------------- probe ----
def probe() -> int:
    ok_any = False
    for p in default_providers():
        ok, why = p.available()
        if not ok:
            print(f"{p.name:9s} SKIP  ({why})")
            continue
        t0 = time.time()
        try:
            text = p.call(Request("Reply with exactly: OK", timeout=60, max_tokens=8 if p.name != "claude" else None))
            print(f"{p.name:9s} OK    model={p.model_for(Request(''))} {time.time() - t0:.1f}s grade={p.grade}")
            ok_any = ok_any or p.grade == "full"
        except ProviderError as e:
            print(f"{p.name:9s} FAIL  {e.kind} {e.detail}")
    return 0 if ok_any else 1


if __name__ == "__main__":
    if "--probe" in sys.argv:
        sys.exit(probe())
    print(__doc__)

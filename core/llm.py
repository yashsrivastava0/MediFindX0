"""Multi-provider LLM client.

Strategy (zero exhaustion):
  - Gemini (gemini-3.5-flash) is the PRIMARY workhorse: 15 RPM free tier, 1M context,
    multimodal (vision + text in one model), structured JSON.
  - OpenRouter free models are the FALLBACK chain: 4 models tried in sequence.
  - Circuit breaker per provider: 3 consecutive 429s → 60s blacklist.
  - Cached responses (TTL) avoid redundant calls.
  - All providers use the OpenAI-compatible chat/completions API shape.

Providers config: {"gemini": {url, key, model}, "openrouter": {url, key, models[...]}}
"""
import json
import re
import time
from typing import Dict, List, Optional

import requests
from cachetools import TTLCache

import config

_cache: TTLCache = TTLCache(maxsize=256, ttl=config.CACHE_TTL)

# ---- circuit breaker state ----
_failures: Dict[str, int] = {}
_blacklist_until: Dict[str, float] = {}


def _is_blacklisted(provider: str) -> bool:
    return _blacklist_until.get(provider, 0) > time.time()


def _record_failure(provider: str):
    _failures[provider] = _failures.get(provider, 0) + 1
    if _failures[provider] >= 3:
        _blacklist_until[provider] = time.time() + config.CIRCUIT_BREAKER_TIMEOUT


def _record_success(provider: str):
    _failures[provider] = 0


def _gemini_call(messages, model, temperature, max_tokens, json_mode, stream):
    url = f"{config.GEMINI_BASE_URL}/chat/completions"
    headers = {"Authorization": f"Bearer {config.GEMINI_API_KEY}", "Content-Type": "application/json"}
    body = {"model": model or config.GEMINI_MODEL, "messages": messages,
            "temperature": temperature, "max_tokens": max(max_tokens, 400)}
    # Gemini often truncates early with json_object mode — omit it; the prompt
    # handles schema adherence sufficiently.
    if stream:
        body["stream"] = True
    resp = requests.post(url, headers=headers, json=body, timeout=config.REQUEST_TIMEOUT, stream=stream)
    return _handle_response(resp, "gemini", stream)


def _openrouter_call(messages, model, temperature, max_tokens, json_mode, stream):
    """Call OpenRouter (multiple model fallback chain built-in)."""
    models = [model or config.OR_MODEL] + [m for m in config.OR_FALLBACKS if m != (model or config.OR_MODEL)]
    headers = {"Authorization": f"Bearer {config.OPENROUTER_API_KEY}", "Content-Type": "application/json",
               "HTTP-Referer": "https://huggingface.co/spaces/medifindx/medifindx", "X-Title": "MediFindX"}
    last_err = ""
    for m in models:
        if _is_blacklisted("openrouter"):
            break
        body = {"model": m, "messages": messages, "temperature": temperature, "max_tokens": max_tokens}
        if json_mode:
            body["response_format"] = {"type": "json_object"}
        if stream:
            body["stream"] = True
        try:
            resp = requests.post(config.OPENROUTER_BASE_URL, headers=headers, json=body,
                                 timeout=config.REQUEST_TIMEOUT, stream=stream)
            if resp.status_code != 200:
                if resp.status_code == 429:
                    last_err = f"OpenRouter 429 on {m}"
                    _record_failure("openrouter")
                    retry = _retry_after(resp)
                    if retry:
                        time.sleep(min(retry + 0.5, 15))
                    continue
                last_err = f"OpenRouter {resp.status_code} on {m}"
                continue
            _record_success("openrouter")
            content = _extract_content(resp, stream)
            if content:
                return content
            last_err = f"Empty response from {m}"
        except requests.exceptions.Timeout:
            last_err = f"Timeout on {m}"
        except Exception as e:
            last_err = f"{m}: {str(e)[:80]}"
    raise RuntimeError(f"OpenRouter failed: {last_err}")


def _handle_response(resp, provider: str, stream: bool) -> str:
    if resp.status_code == 200:
        _record_success(provider)
        content = _extract_content(resp, stream)
        if content:
            return content
        raise RuntimeError("Empty response")
    if resp.status_code == 429:
        _record_failure(provider)
        retry = _retry_after(resp)
        raise RuntimeError(f"{provider} rate-limited (retry after {retry or '?'}s)")
    raise RuntimeError(f"{provider} HTTP {resp.status_code}: {resp.text[:200]}")


def _extract_content(resp, stream: bool) -> Optional[str]:
    if stream:
        acc = []
        for line in resp.iter_lines():
            if not line:
                continue
            s = line.decode("utf-8", errors="ignore") if isinstance(line, bytes) else line
            if not s.startswith("data:"):
                continue
            payload = s[5:].strip()
            if payload == "[DONE]":
                break
            try:
                obj = json.loads(payload)
                delta = (obj.get("choices") or [{}])[0].get("delta", {}).get("content", "")
                if delta:
                    acc.append(delta)
            except Exception:
                continue
        return "".join(acc)
    else:
        data = resp.json()
        return (data.get("choices") or [{}])[0].get("message", {}).get("content", "")


def _retry_after(resp) -> Optional[float]:
    try:
        body = resp.json()
        raw = body.get("error", {}).get("metadata", {}).get("retry_after_seconds")
        if raw:
            return float(raw)
    except Exception:
        pass
    return None


# ---- public API ----
def chat(messages: List[Dict], model: Optional[str] = None,
         temperature: float = 0.2, max_tokens: int = 1800,
         json_mode: bool = False, use_cache: bool = True) -> str:
    """Single completion across providers with circuit breaker + retry.

    Order: Gemini → OpenRouter. Falls back automatically.
    Raises RuntimeError only if ALL providers fail.
    """
    if not config.has_any_llm():
        raise RuntimeError("No LLM API key configured.")

    ck = str(hash(json.dumps({"msg": messages, "t": temperature, "jm": json_mode}, sort_keys=True, default=str)))
    if use_cache and ck in _cache:
        return _cache[ck]

    if config.has_gemini() and not _is_blacklisted("gemini"):
        for attempt in range(config.MAX_RETRIES):
            try:
                out = _gemini_call(messages, model, temperature, max_tokens, json_mode, False)
                if use_cache:
                    _cache[ck] = out
                return out
            except RuntimeError as e:
                if "rate-limited" in str(e).lower() or "429" in str(e):
                    time.sleep(config.RETRY_BACKOFF ** (attempt + 1))
                    continue
                break

    if config.has_openrouter() and not _is_blacklisted("openrouter"):
        try:
            out = _openrouter_call(messages, model or config.OR_MODEL, temperature, max_tokens, json_mode, False)
            if use_cache:
                _cache[ck] = out
            return out
        except RuntimeError as e:
            raise RuntimeError(f"LLM call failed: {str(e)[:120]}")

    raise RuntimeError("All LLM providers are rate-limited or unavailable.")


def chat_json(messages: List[Dict], model: Optional[str] = None,
              temperature: float = 0.2, max_tokens: int = 2200,
              use_cache: bool = True):
    """Completion → parsed JSON dict. Returns (dict|None, raw_text)."""
    text = chat(messages, model=model, temperature=temperature,
                max_tokens=max_tokens, json_mode=True, use_cache=use_cache)
    parsed = _extract_json(text)
    if parsed is None:
        text2 = chat(messages, model=model, temperature=temperature,
                     max_tokens=max_tokens, json_mode=False, use_cache=use_cache)
        parsed = _extract_json(text2)
    return parsed, text


def chat_stream(messages: List[Dict], model: Optional[str] = None,
                temperature: float = 0.4, max_tokens: int = 800):
    """Streaming generator for chat UI. Tries Gemini first, then OpenRouter."""
    if not config.has_any_llm():
        yield "I need an API key to assist. Please check the setup."
        return
    if config.has_gemini() and not _is_blacklisted("gemini"):
        try:
            out = _gemini_call(messages, model, temperature, max_tokens, False, True)
            for chunk in re.split(r"(\s+)", out):
                yield chunk
            return
        except Exception:
            pass
    if config.has_openrouter() and not _is_blacklisted("openrouter"):
        try:
            out = _openrouter_call(messages, model or config.OR_MODEL, temperature, max_tokens, False, True)
            for chunk in re.split(r"(\s+)", out):
                yield chunk
            return
        except Exception:
            pass
    yield "All AI providers are currently unavailable. Please try again shortly."


def vision_describe(image_path: str, instruction: str, max_tokens: int = 300) -> str:
    """Read text from an image using Gemini's multimodal (native vision).

    Falls back to OpenRouter's VLM model if Gemini is unavailable.
    """
    import base64
    with open(image_path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode()
    ext = (image_path.rsplit(".", 1)[-1] or "jpg").lower()
    mime = {"jpg": "jpeg", "jpeg": "jpeg", "png": "png", "webp": "webp", "gif": "gif"}.get(ext, "jpeg")
    data_url = f"data:image/{mime};base64,{b64}"
    messages = [{"role": "user", "content": [
        {"type": "text", "text": instruction},
        {"type": "image_url", "image_url": {"url": data_url}},
    ]}]
    try:
        return chat(messages, temperature=0.1, max_tokens=max_tokens, json_mode=False, use_cache=False)
    except Exception:
        return ""


def _extract_json(text: str):
    if not text:
        return None
    t = text.strip()
    m = re.search(r"```(?:json)?\s*(.*?)```", t, re.S)
    if m:
        t = m.group(1).strip()
    try:
        return json.loads(t)
    except Exception:
        pass
    for (s, e) in [("{", "}"), ("[", "]")]:
        a, b = t.find(s), t.rfind(e)
        if a != -1 and b > a:
            try:
                return json.loads(t[a:b + 1])
            except Exception:
                pass
    return None

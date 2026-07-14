"""OpenRouter LLM client for MediFindX.

Features:
  - One thin wrapper over OpenRouter's OpenAI-compatible API.
  - Automatic retry w/ exponential backoff for 429/5xx.
  - Fallback to a secondary free model on failure.
  - In-memory TTL cache (cachetools) to respect free-tier rate limits.
  - Robust JSON extraction (handles code-fenced / partially-broken JSON).
  - Optional streaming generator for chat.
  - Vision (image) support via the free VLM model.
  - Graceful, descriptive errors so the UI can degrade without crashing.
"""
import base64
import json
import re
import time
from typing import Dict, List, Optional

import requests
from cachetools import TTLCache

import config

_cache: TTLCache = TTLCache(maxsize=128, ttl=config.CACHE_TTL)


def _headers() -> Dict:
    return {
        "Authorization": f"Bearer {config.OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://huggingface.co/spaces/medifindx/medifindx",
        "X-Title": "MediFindX",
    }


def _cache_key(model: str, messages, fmt) -> str:
    blob = json.dumps({"m": model, "msg": messages, "fmt": fmt}, sort_keys=True)
    return str(hash(blob))


def _extract_json(text: str):
    """Best-effort extraction of a JSON object/array from model text."""
    if not text:
        return None
    t = text.strip()
    # Strip markdown code fences
    m = re.search(r"```(?:json)?\s*(.*?)```", t, re.S)
    if m:
        t = m.group(1).strip()
    # Direct parse
    try:
        return json.loads(t)
    except Exception:
        pass
    # Find first { ... last }  (object)
    s, e = t.find("{"), t.rfind("}")
    if s != -1 and e > s:
        try:
            return json.loads(t[s:e + 1])
        except Exception:
            pass
    # Find first [ ... last ] (array)
    s, e = t.find("["), t.rfind("]")
    if s != -1 and e > s:
        try:
            return json.loads(t[s:e + 1])
        except Exception:
            pass
    return None


def chat(messages: List[Dict], model: Optional[str] = None,
         temperature: float = 0.2, max_tokens: int = 1800,
         json_mode: bool = False, use_cache: bool = True) -> str:
    """Non-streaming completion. Returns the assistant text.

    Falls back to config.LLM_FALLBACK and retries on transient errors.
    Raises RuntimeError only if everything fails (caller should handle).
    """
    if not config.has_openrouter():
        raise RuntimeError("OPENROUTER_API_KEY not set. Add it to .env / HF Space Secrets.")

    models = [model or config.LLM_MODEL]
    if config.LLM_FALLBACK and config.LLM_FALLBACK not in models:
        models.append(config.LLM_FALLBACK)
    # Extra free fallbacks for resilience against per-provider rate limits
    for extra in ("nvidia/nemotron-3-super-120b-a12b:free",
                  "nvidia/nemotron-3-ultra-550b-a55b:free"):
        if extra not in models:
            models.append(extra)

    body_base = {
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    if json_mode:
        body_base["response_format"] = {"type": "json_object"}

    key = _cache_key(models[0], messages, json_mode)
    if use_cache and key in _cache:
        return _cache[key]

    last_err = ""
    for mdl in models:
        body = dict(body_base)
        body["model"] = mdl
        for attempt in range(config.MAX_RETRIES):
            try:
                resp = requests.post(config.OPENROUTER_URL, headers=_headers(),
                                     json=body, timeout=config.REQUEST_TIMEOUT)
                if resp.status_code == 429 or resp.status_code >= 500:
                    last_err = f"HTTP {resp.status_code}"
                    # Respect the upstream retry-after hint when provided
                    try:
                        rj = resp.json()
                        retry_after = rj.get("error", {}).get("metadata", {}).get("retry_after_seconds")
                        wait = float(retry_after) + 0.5 if retry_after else config.RETRY_BACKOFF ** (attempt + 1)
                    except Exception:
                        wait = config.RETRY_BACKOFF ** (attempt + 1)
                    time.sleep(min(wait, 20))
                    continue
                if resp.status_code != 200:
                    last_err = f"HTTP {resp.status_code}: {resp.text[:200]}"
                    break
                data = resp.json()
                content = (data.get("choices") or [{}])[0].get("message", {}).get("content", "")
                if content:
                    if use_cache:
                        _cache[key] = content
                    return content
                last_err = "Empty response"
            except requests.exceptions.Timeout:
                last_err = "Request timed out"
                time.sleep(config.RETRY_BACKOFF ** (attempt + 1))
            except Exception as e:
                last_err = str(e)[:200]
                time.sleep(config.RETRY_BACKOFF ** (attempt + 1))
    raise RuntimeError(f"LLM call failed: {last_err}")


def chat_json(messages: List[Dict], model: Optional[str] = None,
              temperature: float = 0.2, max_tokens: int = 2200,
              use_cache: bool = True):
    """Completion that parses the response as JSON. Returns dict or None."""
    text = chat(messages, model=model, temperature=temperature,
                max_tokens=max_tokens, json_mode=True, use_cache=use_cache)
    parsed = _extract_json(text)
    if parsed is None:
        # One retry without json_mode (some free models obey prompts better than flags)
        text2 = chat(messages, model=model, temperature=temperature,
                     max_tokens=max_tokens, json_mode=False, use_cache=use_cache)
        parsed = _extract_json(text2)
    return parsed, text


def chat_stream(messages: List[Dict], model: Optional[str] = None,
                temperature: float = 0.4, max_tokens: int = 800):
    """Streaming generator yielding incremental text chunks for chat UI."""
    if not config.has_openrouter():
        yield "[Setup needed: OPENROUTER_API_KEY not set.]"
        return
    mdl = model or config.LLM_MODEL
    body = {"model": mdl, "messages": messages, "temperature": temperature,
            "max_tokens": max_tokens, "stream": True}
    try:
        with requests.post(config.OPENROUTER_URL, headers=_headers(),
                           json=body, timeout=config.REQUEST_TIMEOUT, stream=True) as resp:
            if resp.status_code != 200:
                # Fallback: non-streaming
                out = chat(messages, model=model, temperature=temperature,
                           max_tokens=max_tokens, use_cache=False)
                yield out
                return
            for line in resp.iter_lines():
                if not line:
                    continue
                s = line.decode("utf-8", errors="ignore")
                if not s.startswith("data:"):
                    continue
                payload = s[5:].strip()
                if payload == "[DONE]":
                    break
                try:
                    obj = json.loads(payload)
                    delta = (obj.get("choices") or [{}])[0].get("delta", {}).get("content", "")
                    if delta:
                        yield delta
                except Exception:
                    continue
    except Exception as e:
        try:
            out = chat(messages, model=model, temperature=temperature,
                       max_tokens=max_tokens, use_cache=False)
            yield out
        except Exception:
            yield f"[Streaming error: {str(e)[:120]}]"


def vision_describe(image_path: str, instruction: str,
                    max_tokens: int = 400) -> str:
    """Send an image to the free VLM and return its text description."""
    if not config.has_openrouter():
        raise RuntimeError("OPENROUTER_API_KEY not set for image analysis.")
    with open(image_path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode()
    ext = (image_path.rsplit(".", 1)[-1] or "jpg").lower()
    mime = {"jpg": "jpeg", "jpeg": "jpeg", "png": "png",
            "webp": "webp", "gif": "gif"}.get(ext, "jpeg")
    data_url = f"data:image/{mime};base64,{b64}"
    messages = [{
        "role": "user",
        "content": [
            {"type": "text", "text": instruction},
            {"type": "image_url", "image_url": {"url": data_url}},
        ],
    }]
    body = {"model": config.VLM_MODEL, "messages": messages,
            "temperature": 0.1, "max_tokens": max_tokens}
    try:
        resp = requests.post(config.OPENROUTER_URL, headers=_headers(),
                             json=body, timeout=config.REQUEST_TIMEOUT)
        if resp.status_code == 200:
            return (resp.json().get("choices") or [{}])[0].get("message", {}).get("content", "")
        return ""
    except Exception:
        return ""

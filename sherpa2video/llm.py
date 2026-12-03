"""Provider-agnostic LLM call. Standard library only.

Providers: anthropic | openai | gemini | openrouter (live API, key from env) and `replay` (reads a saved response from disk,
used for the checked-in samples and for tests). Model names are never hard-coded: pass --model or set S2V_MODEL.
"""
from __future__ import annotations
import json, os, re, urllib.request, urllib.error, pathlib, time


def _post(url, headers, payload):
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers={"content-type": "application/json", **headers})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            raw=e.read().decode(errors="replace")
            detail=raw[:400]
            # A hard free-tier quota cannot be solved by immediate retries.
            quota_exhausted=e.code==429 and ("generate_content_free_tier_requests" in raw or "requests_per_day" in raw.lower() or "per day" in raw.lower())
            if quota_exhausted or e.code not in (429, 500, 502, 503, 504) or attempt==2:
                raise RuntimeError(f"LLM HTTP {e.code}: {detail}") from None
            # Bound retries; never change model or provider silently.
            retry=e.headers.get("Retry-After","")
            try: delay=min(30,max(2,float(retry)))
            except (ValueError,TypeError): delay=2*(2**attempt)
            time.sleep(delay)
        except (TimeoutError, urllib.error.URLError):
            if attempt==2: raise RuntimeError("LLM network request failed after bounded retries") from None
            time.sleep(2*(2**attempt))


def extract_json(text: str) -> dict:
    text = text.strip()
    m = re.search(r"```(?:json)?\s*(.*?)```", text, re.S)
    if m:
        text = m.group(1)
    start, end = text.find("{"), text.rfind("}")
    return json.loads(text[start:end + 1])


def complete(provider: str, model: str | None, system: str, user: str, replay_path: str | None = None) -> dict:
    model = model or os.environ.get("S2V_MODEL")
    if provider == "replay":
        return json.loads(pathlib.Path(replay_path).read_text())
    if not model:
        raise SystemExit("Set --model or S2V_MODEL")
    if provider == "anthropic":
        r = _post("https://api.anthropic.com/v1/messages",
                  {"x-api-key": os.environ["ANTHROPIC_API_KEY"], "anthropic-version": "2023-06-01"},
                  {"model": model, "max_tokens": 16000, "system": system, "messages": [{"role": "user", "content": user}]})
        return extract_json("".join(b.get("text", "") for b in r["content"]))
    if provider == "openai":
        r = _post("https://api.openai.com/v1/chat/completions", {"authorization": "Bearer " + os.environ["OPENAI_API_KEY"]},
                  {"model": model, "response_format": {"type": "json_object"},
                   "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]})
        return extract_json(r["choices"][0]["message"]["content"])
    if provider == "openrouter":
        if not model.endswith(":free") or "/" not in model:
            raise ValueError("OpenRouter requires an explicit named :free model; no paid or random fallback")
        r = _post("https://openrouter.ai/api/v1/chat/completions",
                  {"authorization": "Bearer " + os.environ["OPENROUTER_API_KEY"]},
                  {"model": model, "response_format": {"type": "json_object"},
                   "provider": {"require_parameters": True},
                   "messages": [{"role":"system","content":system},{"role":"user","content":user}]})
        return extract_json(r["choices"][0]["message"]["content"])
    if provider == "gemini":
        from .contracts import split
        system, response_schema = split(system)
        config = {"responseMimeType": "application/json"}
        if response_schema is not None:
            config["responseJsonSchema"] = response_schema
        r = _post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent", {"x-goog-api-key": os.environ["GEMINI_API_KEY"]},
                  {"systemInstruction": {"parts": [{"text": system}]}, "contents": [{"role": "user", "parts": [{"text": user}]}],
                   "generationConfig": config})
        parts = r["candidates"][0]["content"]["parts"]
        return extract_json("".join(p.get("text", "") for p in parts if not p.get("thought", False)))
    raise SystemExit(f"unknown provider {provider}")

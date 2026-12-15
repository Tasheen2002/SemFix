"""LLM provider: Google Gemini via the official Google Gen AI SDK (`pip install google-genai`).

The key is read from the environment (GOOGLE_API_KEY or GEMINI_API_KEY). For convenience `load_env()` also reads
KEY=VALUE lines from the repository's `.env` file (git-ignored) without overwriting variables that are already set
and without ever printing a value. No key is stored in this repository or in any run record.

NO DEFAULT MODEL on purpose: the experiment model has not been chosen yet, so every run must name it with --model
(for example the exact ID printed by `--list`). Record the values used:
  model        exact model ID (pin a version; never an "auto"/router model or a moving alias for reported results)
  temperature  0.0 (as repeatable as the provider allows)
  thinking     None = the model's default; or a level (minimal|low|medium|high|xhigh); or a token budget (integer).
               Keep ONE setting for a whole study: it changes cost and results. Thinking tokens are billed as output.
The model that actually answered (response.model_version) and all token counts are returned for every call.

Rate limits: HTTP 429 / 5xx are retried with exponential backoff (max 5 tries). A daily quota that is used up still
fails after the retries; the run can then be resumed later with the same command.

CLI (no LLM cost for --list; --ping sends one tiny request):
  python -I llm_gemini.py <root> --list                    # models this key can use, with token limits
  python -I llm_gemini.py <root> --ping --model <model-id> # "Reply with OK"
"""
import os, sys, time

RETRY_CODES = {429, 500, 502, 503, 504}
LEVELS = ("minimal", "low", "medium", "high", "xhigh")


def load_env(root):
    """Read KEY=VALUE lines from <root>/.env into os.environ (existing variables win). Returns the keys set."""
    path = os.path.join(root, ".env")
    if not os.path.exists(path):
        return []
    done = []
    for line in open(path, encoding="utf-8-sig"):
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k, v = k.strip().removeprefix("export ").strip(), v.strip()
        if len(v) >= 2 and v[0] == v[-1] and v[0] in "'\"":
            v = v[1:-1]
        if k and k not in os.environ:
            os.environ[k] = v
            done.append(k)
    return done


def thinking_config(thinking):
    """None -> no thinking config (model default); 'low' etc. -> thinking_level; '2048' -> thinking_budget."""
    from google.genai import types
    if thinking is None or thinking == "":
        return None
    t = str(thinking).strip().lower()
    if t in LEVELS:
        return types.ThinkingConfig(thinking_level=t.upper())
    if t.lstrip("-").isdigit():
        return types.ThinkingConfig(thinking_budget=int(t))
    raise ValueError(f"thinking must be one of {LEVELS} or an integer token budget, got {thinking!r}")


def _client():
    from google import genai
    from google.genai import types
    if not (os.environ.get("GOOGLE_API_KEY") or os.environ.get("GEMINI_API_KEY")):
        raise RuntimeError("No Gemini key found: put GOOGLE_API_KEY=... in the git-ignored .env file (never in code or chat).")
    # One retry layer only (GeminiProvider._call). The SDK's own retries would multiply the waiting time.
    # Timeout 600 s (in milliseconds): long repair prompts with thinking can take minutes.
    return genai.Client(http_options=types.HttpOptions(timeout=600_000, retry_options=types.HttpRetryOptions(attempts=1)))


def _code(exc):
    return getattr(exc, "code", None) or getattr(exc, "status_code", None)


class GeminiProvider:
    name = "gemini"

    def __init__(self, model, thinking=None, temperature=0.0, max_tokens=65536,   # limit covers thinking + answer
                  seed=None, client=None,
                 max_tries=5, sleep=time.sleep):
        if not model:
            raise ValueError("GeminiProvider needs an explicit --model (no default: the experiment model is not chosen yet)")
        self.model, self.thinking, self.temperature, self.max_tokens, self.seed = model, thinking, temperature, max_tokens, seed
        self.client = client or _client()
        self.max_tries, self.sleep = max_tries, sleep
        self.tag = None

    def config(self, system):
        from google.genai import types
        return types.GenerateContentConfig(system_instruction=system, temperature=self.temperature,
                                           max_output_tokens=self.max_tokens, seed=self.seed,
                                           thinking_config=thinking_config(self.thinking))

    def _call(self, system, user):
        for attempt in range(1, self.max_tries + 1):
            try:
                return self.client.models.generate_content(model=self.model, contents=user, config=self.config(system))
            except Exception as exc:          # SDK errors carry an HTTP code; anything else is not retried
                if _code(exc) not in RETRY_CODES or attempt == self.max_tries:
                    raise
                self.sleep(min(60, 2 ** attempt))

    def complete(self, system, user):
        r = self._call(system, user)
        cand = (r.candidates or [None])[0]
        parts = (cand.content.parts if cand is not None and cand.content is not None else None) or []
        text = "".join(p.text for p in parts if getattr(p, "text", None) and not getattr(p, "thought", False))
        finish = getattr(getattr(cand, "finish_reason", None), "name", None) if cand is not None else None
        block = getattr(getattr(r, "prompt_feedback", None), "block_reason", None)
        u = r.usage_metadata
        g = lambda f: (getattr(u, f, None) or 0) if u is not None else 0
        return dict(
            text=text, stop_reason=finish or ("blocked" if block else None),
            block_reason=getattr(block, "name", block), model_requested=self.model,
            model_served=getattr(r, "model_version", None) or self.model, thinking=self.thinking,
            usage=dict(input_tokens=g("prompt_token_count"), output_tokens=g("candidates_token_count"),
                       thinking_tokens=g("thoughts_token_count"), cached_input_tokens=g("cached_content_token_count"),
                       total_tokens=g("total_token_count")),
            request_id=getattr(r, "response_id", None))


def list_models(client):
    """Models that support text generation, with their token limits (no cost)."""
    out = []
    for m in client.models.list():
        actions = getattr(m, "supported_actions", None) or []
        if "generateContent" in actions:
            out.append(dict(name=m.name, display=getattr(m, "display_name", None), version=getattr(m, "version", None),
                            input_limit=getattr(m, "input_token_limit", None), output_limit=getattr(m, "output_token_limit", None),
                            thinking=getattr(m, "thinking", None)))
    return out


def _main(a):
    import json
    if a.list:
        for m in list_models(_client()):
            print(f"{m['name']:<45} in={m['input_limit']} out={m['output_limit']} thinking={m['thinking']}  {m['display'] or ''}")
    elif a.ping:
        p = GeminiProvider(a.model, thinking=a.thinking, max_tokens=1024, max_tries=a.tries)
        res = p.complete("Answer with one word.", "Reply with OK")
        print(json.dumps({k: v for k, v in res.items() if k != "request_id"}, indent=1))
    else:
        sys.exit("use --list or --ping --model <id>")


if __name__ == "__main__":
    import argparse, json
    ap = argparse.ArgumentParser()
    ap.add_argument("root"); ap.add_argument("--list", action="store_true"); ap.add_argument("--ping", action="store_true")
    ap.add_argument("--model"); ap.add_argument("--thinking")
    ap.add_argument("--tries", type=int, default=5, help="attempts on 429/5xx (default 5)")
    a = ap.parse_args()
    load_env(a.root)
    try:
        _main(a)
    except Exception as exc:                          # short message, no traceback (the message never contains the key)
        sys.exit(f"{type(exc).__name__}: {str(exc)[:400]}")

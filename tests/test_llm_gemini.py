"""Unit tests for the Gemini provider with a FAKE client: no key, no network, no cost.
Run:  .venv/Scripts/python -m pytest tests/test_llm_gemini.py -q
"""
import os, sys
from types import SimpleNamespace as NS

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "pipeline", "scripts"))
import llm_gemini  # noqa: E402
from llm_gemini import GeminiProvider, load_env, thinking_config  # noqa: E402


def fake_response(parts, finish="STOP", model_version="gemini-x-001", usage=None, block=None):
    return NS(candidates=[NS(content=NS(parts=parts), finish_reason=NS(name=finish))],
              usage_metadata=NS(**(usage or dict(prompt_token_count=100, candidates_token_count=20, thoughts_token_count=7,
                                                 cached_content_token_count=0, total_token_count=127))),
              model_version=model_version, response_id="r1", prompt_feedback=NS(block_reason=block))


class FakeClient:
    """Records every request; answers from a script of responses or exceptions."""
    def __init__(self, script):
        self.script, self.calls = list(script), []
        self.models = self

    def generate_content(self, model, contents, config):
        self.calls.append(dict(model=model, contents=contents, config=config))
        item = self.script.pop(0)
        if isinstance(item, Exception):
            raise item
        return item


class ApiError(Exception):
    def __init__(self, code):
        super().__init__(f"HTTP {code}")
        self.code = code


def test_no_default_model():
    with pytest.raises(ValueError, match="explicit --model"):
        GeminiProvider(model=None, client=FakeClient([]))


def test_request_has_system_prompt_temperature_zero_and_user_prompt():
    c = FakeClient([fake_response([NS(text="hello", thought=False)])])
    GeminiProvider("gemini-x", client=c).complete("SYSTEM RULES", "USER PROMPT")
    call = c.calls[0]
    assert call["model"] == "gemini-x" and call["contents"] == "USER PROMPT"
    assert call["config"].system_instruction == "SYSTEM RULES" and call["config"].temperature == 0.0
    assert call["config"].thinking_config is None            # model default unless set


def test_thinking_text_is_not_part_of_the_answer_and_usage_is_mapped():
    c = FakeClient([fake_response([NS(text="(private reasoning)", thought=True), NS(text="Answer ```diff\n...```", thought=False)])])
    r = GeminiProvider("gemini-x", thinking="low", client=c).complete("s", "u")
    assert r["text"] == "Answer ```diff\n...```"
    assert r["model_requested"] == "gemini-x" and r["model_served"] == "gemini-x-001" and r["thinking"] == "low"
    assert r["usage"] == dict(input_tokens=100, output_tokens=20, thinking_tokens=7, cached_input_tokens=0, total_tokens=127)
    assert r["stop_reason"] == "STOP"


def test_thinking_level_and_budget():
    assert thinking_config(None) is None
    assert thinking_config("high").thinking_level.name == "HIGH"
    assert thinking_config("2048").thinking_budget == 2048
    with pytest.raises(ValueError):
        thinking_config("very-deep")


@pytest.mark.parametrize("code", [429, 503])
def test_rate_limit_and_server_errors_are_retried(code):
    waits = []
    c = FakeClient([ApiError(code), ApiError(code), fake_response([NS(text="ok", thought=False)])])
    r = GeminiProvider("gemini-x", client=c, sleep=waits.append).complete("s", "u")
    assert r["text"] == "ok" and len(c.calls) == 3 and waits == [2, 4]


def test_client_errors_are_not_retried():
    c = FakeClient([ApiError(400)])
    with pytest.raises(ApiError):
        GeminiProvider("gemini-x", client=c, sleep=lambda s: None).complete("s", "u")
    assert len(c.calls) == 1


def test_gives_up_after_max_tries():
    c = FakeClient([ApiError(429)] * 5)
    with pytest.raises(ApiError):
        GeminiProvider("gemini-x", client=c, sleep=lambda s: None, max_tries=5).complete("s", "u")
    assert len(c.calls) == 5


def test_blocked_prompt_is_reported_not_crashing():
    blocked = NS(candidates=[], usage_metadata=None, model_version=None, response_id=None,
                 prompt_feedback=NS(block_reason=NS(name="SAFETY")))
    r = GeminiProvider("gemini-x", client=FakeClient([blocked])).complete("s", "u")
    assert r["text"] == "" and r["stop_reason"] == "blocked" and r["block_reason"] == "SAFETY"


def test_load_env_reads_dotenv_without_overwriting(tmp_path, monkeypatch):
    (tmp_path / ".env").write_text("# comment\nGOOGLE_API_KEY='abc123'\nexport OTHER=x\nALREADY=new\n", encoding="utf-8")
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False); monkeypatch.delenv("OTHER", raising=False)
    monkeypatch.setenv("ALREADY", "old")
    assert sorted(load_env(str(tmp_path))) == ["GOOGLE_API_KEY", "OTHER"]
    assert os.environ["GOOGLE_API_KEY"] == "abc123" and os.environ["ALREADY"] == "old"


def test_missing_key_gives_a_clear_message(monkeypatch):
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False); monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match=".env"):
        llm_gemini._client()


def test_dotenv_is_git_ignored():
    import subprocess
    r = subprocess.run(["git", "-C", ROOT, "check-ignore", ".env"], capture_output=True, text=True)
    assert r.returncode == 0, ".env must be listed in .gitignore before any key is created"

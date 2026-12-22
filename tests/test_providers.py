from types import SimpleNamespace as NS
from unittest.mock import Mock

import pytest

from sqlstudy.providers import OpenAICompatible, Claude, Gemini, Mistral, api_key


MESSAGES = [{"role": "user", "content": "TASK"},
            {"role": "assistant", "content": "SELECT bad"},
            {"role": "user", "content": "RAW ERROR"}]


def test_openai_compatible_history_and_seed():
    create = Mock(return_value=NS(id="x", usage={"prompt_tokens": 12},
                    choices=[NS(message=NS(content="SELECT 1"), finish_reason="stop")]))
    client = NS(chat=NS(completions=NS(create=create)))
    config = {"model_id": "hf-model", "generation": {"seed": 42, "top_p": 0.9}}
    reply = OpenAICompatible(config, client).generate("SYSTEM", MESSAGES)
    args = create.call_args.kwargs
    assert args["messages"] == [{"role": "system", "content": "SYSTEM"}] + MESSAGES
    assert args["seed"] == 42
    assert reply.text == "SELECT 1"


def test_claude_cache_usage_and_history_are_preserved():
    create = Mock(return_value=NS(id="x", usage={"input_tokens": 2, "cache_read_input_tokens": 100},
                                 content=[{"type": "text", "text": "SELECT 1"}], stop_reason="end_turn"))
    client = NS(messages=NS(create=create))
    config = {"model_id": "claude", "cache": True, "generation": {"max_tokens": 4096}}
    reply = Claude(config, client).generate("SYSTEM", MESSAGES)
    args = create.call_args.kwargs
    assert args["system"][0]["cache_control"] == {"type": "ephemeral"}
    assert args["messages"][-1]["content"][0]["text"] == "RAW ERROR"
    assert MESSAGES[-1]["content"] == "RAW ERROR"  # no mutation of canonical history
    assert "temperature" not in args
    assert reply.usage["cache_read_input_tokens"] == 100


def test_gemini_roles_and_native_thought_signature_roundtrip():
    from google.genai import types
    content = types.Content(role="model", parts=[
        types.Part(text="Hidden rationale", thought=True),
        types.Part(text="SELECT 1", thought_signature=b"\xff\x01\x02"),
    ])
    generate = Mock(return_value=NS(candidates=[NS(content=content, finish_reason="STOP")],
                                   usage_metadata={"prompt_token_count": 10}, response_id="x"))
    adapter = Gemini({"model_id": "gemini", "generation": {"temperature": 0.05}},
                     NS(models=NS(generate_content=generate)))
    reply = adapter.generate("SYSTEM", MESSAGES)
    assert reply.text == "SELECT 1"
    args = generate.call_args.kwargs
    assert [c.role for c in args["contents"]] == ["user", "model", "user"]
    assert args["config"].system_instruction == "SYSTEM"
    followup = MESSAGES + [{"role": "assistant", "content": reply.text, "native": reply.native},
                           {"role": "user", "content": "fix"}]
    adapter.generate("SYSTEM", followup)
    native = generate.call_args.kwargs["contents"][-2]
    assert native.parts[-1].thought_signature == b"\xff\x01\x02"


def test_mistral_uses_full_local_history_and_random_seed():
    complete = Mock(return_value=NS(id="x", usage={"total_tokens": 10}, choices=[
        NS(message=NS(content="SELECT 1"), finish_reason="stop")]))
    adapter = Mistral({"model_id": "mistral", "generation": {"random_seed": 42}},
                      NS(chat=NS(complete=complete)))
    assert adapter.generate("SYSTEM", MESSAGES).text == "SELECT 1"
    args = complete.call_args.kwargs
    assert args["random_seed"] == 42
    assert args["messages"][1:] == MESSAGES
    assert args["retries"] is None


def test_hf_key_fallback(monkeypatch):
    monkeypatch.delenv("HF_API_KEY", raising=False)
    monkeypatch.setenv("HUGGINGFACE_API_KEY", "test-key")
    assert api_key({"api_key_env": "HF_API_KEY|HUGGINGFACE_API_KEY"}) == "test-key"


def test_claude_thinking_disabled_and_no_sampling():
    create = Mock(return_value=NS(id="x", usage={}, content=[{"type": "text", "text": "SELECT 1"}],
                                 stop_reason="end_turn"))
    config = {"model_id": "claude", "cache": False, "generation": {"max_tokens": 4096},
              "thinking_config": {"type": "disabled"}}
    Claude(config, NS(messages=NS(create=create))).generate("SYSTEM", MESSAGES)
    args = create.call_args.kwargs
    assert args["thinking"] == {"type": "disabled"}
    assert not {"temperature", "top_p", "seed"} & set(args)


@pytest.mark.parametrize("thinking", [{"thinking_budget": 0}, {"thinking_level": "low"}])
def test_gemini_thinking_config_and_seed(thinking):
    from google.genai import types
    content = types.Content(role="model", parts=[types.Part(text="SELECT 1")])
    generate = Mock(return_value=NS(candidates=[NS(content=content, finish_reason="STOP")],
                                   usage_metadata={}, response_id="x"))
    config = {"model_id": "gemini", "generation": {"temperature": 0.05, "top_p": 0.9, "seed": 7},
              "thinking_config": thinking}
    Gemini(config, NS(models=NS(generate_content=generate))).generate("SYSTEM", MESSAGES)
    sent = generate.call_args.kwargs["config"]
    assert sent.seed == 7
    assert sent.thinking_config.model_dump(exclude_none=True) == types.ThinkingConfig(**thinking).model_dump(exclude_none=True)


def test_claude_low_effort_without_disabling_thinking():
    create = Mock(return_value=NS(id="x", usage={}, content=[
        {"type": "thinking", "thinking": "", "signature": "sig"}, {"type": "text", "text": "SELECT 1"}],
        stop_reason="end_turn"))
    config = {"model_id": "claude-opus-5-5", "cache": False, "generation": {"max_tokens": 16000},
              "output_config": {"effort": "low"}}
    reply = Claude(config, NS(messages=NS(create=create))).generate("SYSTEM", MESSAGES)
    args = create.call_args.kwargs
    assert args["output_config"] == {"effort": "low"}
    assert "thinking" not in args
    assert reply.text == "SELECT 1"
    assert reply.native[0]["type"] == "thinking"  # replayed unchanged on the next turn

"""One interface, four API adapters. No DB result enters these adapters."""
from dataclasses import dataclass, field
import os
from typing import Protocol


@dataclass
class Reply:
    text: str
    usage: dict = field(default_factory=dict)
    response_id: str | None = None
    stop_reason: str | None = None
    # Native assistant blocks preserve signatures/thinking metadata across turns.
    native: object = None


class ModelAdapter(Protocol):
    def generate(self, system: str, messages: list[dict]) -> Reply: ...


def plain(value):
    if value is None:
        return None
    if hasattr(value, "model_dump"):
        return value.model_dump(mode="json", exclude_none=True)
    return value


def text_content(content) -> str:
    if isinstance(content, str):
        return content
    return "".join(
        (part.get("text", "") if isinstance(part, dict) else getattr(part, "text", "")) or ""
        for part in (content or [])
        if (part.get("type", "text") if isinstance(part, dict) else getattr(part, "type", "text")) == "text"
    )


def api_key(config):
    names = config.get("api_key_env", "").split("|")
    for name in names:
        if name and os.getenv(name):
            return os.environ[name]
    raise ValueError("Set the API key in one of these variables: " + ", ".join(names))


class OpenAICompatible:
    def __init__(self, config, client=None):
        self.config = config
        if client is None:
            from openai import OpenAI
            client = OpenAI(api_key=api_key(config), base_url=config["base_url"],
                            timeout=180, max_retries=0)
        self.client = client

    def generate(self, system, messages):
        response = self.client.chat.completions.create(
            model=self.config["model_id"],
            messages=[{"role": "system", "content": system}] + [
                {"role": m["role"], "content": m["content"]} for m in messages
            ], **self.config.get("generation", {}),
        )
        choice = response.choices[0]
        return Reply(text_content(choice.message.content), plain(response.usage) or {},
                     response.id, str(choice.finish_reason))


class Claude:
    def __init__(self, config, client=None):
        self.config = config
        if client is None:
            from anthropic import Anthropic
            client = Anthropic(api_key=api_key(config), timeout=180, max_retries=0)
        self.client = client

    def generate(self, system, messages):
        system_blocks = [{"type": "text", "text": system}]
        history = [
            {"role": m["role"], "content": m.get("native") or m["content"]}
            for m in messages
        ]
        if self.config.get("cache", True):
            system_blocks[0]["cache_control"] = {"type": "ephemeral"}
            # Cache the current user-prefix as in the original cached script.
            if history and history[-1]["role"] == "user":
                history[-1]["content"] = [{"type": "text", "text": messages[-1]["content"],
                                            "cache_control": {"type": "ephemeral"}}]
        extra = {}
        if self.config.get("thinking_config"):
            extra["thinking"] = self.config["thinking_config"]
        if self.config.get("output_config"):
            extra["output_config"] = self.config["output_config"]
        response = self.client.messages.create(
            model=self.config["model_id"], system=system_blocks, messages=history,
            **self.config.get("generation", {"max_tokens": 4096}), **extra,
        )
        return Reply(text_content(response.content), plain(response.usage) or {},
                     response.id, str(response.stop_reason), [plain(b) for b in response.content])


class Gemini:
    def __init__(self, config, client=None):
        self.config = config
        if client is None:
            from google import genai
            from google.genai import types
            client = genai.Client(api_key=api_key(config), http_options=types.HttpOptions(
                timeout=180000, retry_options=types.HttpRetryOptions(attempts=1)))
        self.client = client

    def generate(self, system, messages):
        from google.genai import types
        contents = [
            types.Content.model_validate(m["native"]) if m.get("native") else
            types.Content(role="model" if m["role"] == "assistant" else "user",
                          parts=[types.Part.from_text(text=m["content"])])
            for m in messages
        ]
        extra = {}
        if self.config.get("thinking_config"):
            extra["thinking_config"] = types.ThinkingConfig(**self.config["thinking_config"])
        response = self.client.models.generate_content(
            model=self.config["model_id"], contents=contents,
            config=types.GenerateContentConfig(system_instruction=system,
                                               **self.config.get("generation", {}), **extra),
        )
        candidate = response.candidates[0] if response.candidates else None
        content = candidate.content if candidate else None
        # Exclude thought text from SQL extraction, preserve native contents.
        text = "".join(p.text for p in (content.parts or []) if p.text and not p.thought) if content else ""
        return Reply(text, plain(response.usage_metadata) or {},
                     getattr(response, "response_id", None),
                     str(candidate.finish_reason) if candidate else "no_candidate", plain(content))


class Mistral:
    def __init__(self, config, client=None):
        self.config = config
        if client is None:
            from mistralai.client import Mistral as Client
            client = Client(api_key=api_key(config), timeout_ms=180000)
        self.client = client

    def generate(self, system, messages):
        response = self.client.chat.complete(
            model=self.config["model_id"], messages=[{"role": "system", "content": system}] + [
                {"role": m["role"], "content": m.get("native") or m["content"]} for m in messages
            ], retries=None, **self.config.get("generation", {}),
        )
        choice = response.choices[0]
        content = choice.message.content
        native = [plain(p) for p in content] if isinstance(content, list) else None
        return Reply(text_content(content), plain(response.usage) or {},
                     response.id, str(choice.finish_reason), native)


def build_adapter(config):
    adapters = {"openai_compatible": OpenAICompatible, "anthropic": Claude,
                "google": Gemini, "mistral": Mistral}
    return adapters[config["provider"]](config)

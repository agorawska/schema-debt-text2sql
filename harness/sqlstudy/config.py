import json
from pathlib import Path


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def load_task(path, name):
    path = Path(path).resolve()
    tasks = load_json(path)
    if name not in tasks:
        raise ValueError(f"Unknown task {name}. Available: {', '.join(tasks)}")
    task = tasks[name]
    def read(relative):
        text = (path.parent / relative).read_text(encoding="utf-8")
        if not text.strip():
            raise ValueError(f"Empty file: {relative}")
        return text
    prompt = read(task["prompt_file"]) if "prompt_file" in task else task["prompt"]
    if not prompt.strip() or "REPLACE_ME" in prompt:
        raise ValueError("Fill in the task prompt before running.")
    ddl = read(task["ddl_file"])
    template = read(task["system_prompt_file"])
    if "{ddl}" not in template:
        raise ValueError("The system prompt template must contain {ddl}.")
    dialect = task.get("dialect", "mysql")
    if dialect != "mysql":
        raise ValueError("Only the mysql dialect is supported.")
    result = {"prompt": prompt, "system_prompt": template.replace("{ddl}", ddl), "dialect": dialect}
    # Several acceptable gold results (e.g. extra zero rows from a different join order);
    # a single "expected_result_file" is still accepted.
    files = task.get("expected_result_files") or task.get("expected_result_file") or []
    if isinstance(files, str):
        files = [files]
    if files:
        from .compare import file_sha256, load_expected
        expected_results = []
        for relative in files:
            expected = (path.parent / relative).resolve()
            if not expected.is_file():
                raise ValueError(f"Missing expected result file: {relative}")
            load_expected(expected)  # fail before any API call if the CSV is malformed
            expected_results.append({"path": str(expected), "sha256": file_sha256(expected)})
        result["expected_results"] = expected_results
    return result


# Shared sampling parameters, identical for every model in a study.
DEFAULT_SAMPLING = {"temperature": 0.05, "top_p": 0.9}
SHARED_PARAMS = ("temperature", "top_p", "seed")
SEED_LIMIT = 2**31  # fits int32 (Gemini) and the HF/Mistral seed ranges

# provider -> {shared parameter: API argument name}; a missing key means unsupported.
PARAM_NAMES = {
    "openai_compatible": {"temperature": "temperature", "top_p": "top_p", "seed": "seed"},
    # Current Anthropic API rejects temperature/top_p and has no seed.
    "anthropic": {},
    "google": {"temperature": "temperature", "top_p": "top_p", "seed": "seed"},
    "mistral": {"temperature": "temperature", "top_p": "top_p", "seed": "random_seed"},
}
PROVIDER_LABELS = {"openai_compatible": "OpenAI-compatible endpoint", "anthropic": "Anthropic API",
                   "google": "Gemini API", "mistral": "Mistral API"}
# Provider-specific limits that stay per model (not shared).
MODEL_GENERATION_KEYS = {
    "openai_compatible": {"max_tokens"},
    "anthropic": {"max_tokens"},
    "google": {"max_output_tokens"},
    "mistral": {"max_tokens"},
}


# Claude models whose API rejects thinking={"type": "disabled"}; effort is the only control.
CLAUDE_ALWAYS_THINKING = ("claude-opus-5-5", "claude-sonnet-5-5", "claude-fable-", "claude-mythos-")
PLACEHOLDER = "REPLACE_ME"


def is_gemini_3(model):
    return model["provider"] == "google" and not model["model_id"].startswith("gemini-2.")


def thinking_setting(model):
    """Translate "thinking": "off" into a request setting. Returns ({config key: value}, warning)."""
    if model.get("thinking") != "off":
        return {}, None
    model_id = model["model_id"]
    if model["provider"] == "anthropic":
        if model_id.startswith(CLAUDE_ALWAYS_THINKING):
            return {"output_config": {"effort": "low"}}, (
                f"{model_id}: the Anthropic API does not allow disabling thinking for this model – "
                "the lowest level effort=low was used.")
        return {"thinking_config": {"type": "disabled"}}, None
    if model["provider"] == "google":
        if not is_gemini_3(model):
            return {"thinking_config": {"thinking_budget": 0}}, None
        return {"thinking_config": {"thinking_level": "low"}}, (
            f"{model_id}: Gemini 3.x does not allow disabling thinking – "
            "the lowest available level thinking_level=low was used.")
    raise ValueError(f"Provider {model['provider']} has no thinking setting.")


def param_names(model):
    names = dict(PARAM_NAMES[model["provider"]])
    if is_gemini_3(model):
        # Gemini 3.x ignores temperature/top_p (deprecated; future models return 400).
        names.pop("temperature"); names.pop("top_p")
    return names


def resolve_generation(model, sampling, seed):
    """Merge shared sampling + seed into the model config. Returns (config, warnings)."""
    provider = model["provider"]
    names = param_names(model)
    values = {**sampling, "seed": seed}
    generation = dict(model.get("generation", {}))
    unsupported = []
    for key in SHARED_PARAMS:
        if key in names:
            generation[names[key]] = values[key]
        else:
            unsupported.append(key)
    warnings = []
    if unsupported:
        label = "Gemini 3.x API (Google removed these parameters)" if is_gemini_3(model) else PROVIDER_LABELS[provider]
        warnings.append(f"{model['model_id']}: {label} does not support the parameters "
                        f"{', '.join(unsupported)} – omitted; the model runs with the provider's default values.")
    thinking, warning = thinking_setting(model)
    resolved = {**model, "generation": generation, **thinking}
    if warning:
        warnings.append(warning)
    return resolved, warnings


def validate_sampling(sampling):
    if not 0 <= sampling["temperature"] <= 2:
        raise ValueError("temperature must be in the range 0–2.")
    if not 0 < sampling["top_p"] <= 1:
        raise ValueError("top_p must be in the range (0, 1].")


def validate_model(model):
    provider = model["provider"]
    if provider not in MODEL_GENERATION_KEYS:
        raise ValueError(f"Unknown provider: {provider}")
    if not model.get("model_id") or not model.get("api_key_env"):
        raise ValueError("A model requires model_id and api_key_env.")
    keys = set(model.get("generation", {}))
    shared = keys & {"temperature", "top_p", "seed", "random_seed"}
    if shared:
        raise ValueError(f"{model['model_id']}: {', '.join(sorted(shared))} are set jointly for "
                         "all models (--temperature, --top-p, random seed) – remove them from models.json.")
    unexpected = keys - MODEL_GENERATION_KEYS[provider]
    if unexpected:
        raise ValueError(f"Unsupported generation parameters: {unexpected}")
    if model.get("thinking") not in (None, "off"):
        raise ValueError('The "thinking" field accepts only the value "off".')
    if model.get("thinking") and provider not in {"anthropic", "google"}:
        raise ValueError(f'The "thinking" field is not supported for provider {provider}.')
    if provider == "anthropic" and not model.get("generation", {}).get("max_tokens"):
        raise ValueError("Anthropic requires max_tokens.")
    if provider == "openai_compatible" and not model.get("base_url", "").startswith(("https://", "http://localhost", "http://127.0.0.1")):
        raise ValueError("Provide base_url of the OpenAI-compatible endpoint.")
    if PLACEHOLDER in model.get("base_url", ""):
        raise ValueError(f"{model['model_id']}: fill in base_url in models.json (the HF endpoint address) "
                         "or leave this model out of --models.")

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen


DEFAULT_PROVIDERS = Path("data/llm-providers.json")


def load_provider_config(path: Path = DEFAULT_PROVIDERS) -> dict[str, dict[str, Any]]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise ValueError(f"Could not load LLM provider configuration {path}: {error}") from error
    if not isinstance(value, dict):
        raise ValueError(f"LLM provider configuration must be an object: {path}")
    providers = value.get("providers")
    if not isinstance(providers, dict) or not providers:
        raise ValueError(f"LLM provider configuration has no providers: {path}")
    return providers


def split_model_spec(spec: str) -> tuple[str, str]:
    provider, separator, model = spec.strip().partition("/")
    if not separator or not provider or not model:
        raise ValueError(f"Model spec must use <provider>/<model-id>: {spec!r}")
    return provider, model


def _free_coding_models_key(provider_name: str) -> str | None:
    config_paths = (
        Path.home() / ".free-coding-models.json",
        Path.home() / ".free-coding-models" / "config.json",
    )
    config_path = next((path for path in config_paths if path.exists()), None)
    if config_path is None:
        return None
    try:
        config = json.loads(config_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise ValueError(f"Could not read free-coding-models credentials: {error}") from error
    api_keys = config.get("apiKeys") if isinstance(config, dict) else None
    if not isinstance(api_keys, dict):
        return None

    aliases = {
        "google ai studio": "google",
        "googleai": "google",
        "gemini": "google",
        "nvidia nim": "nvidia",
        "nim": "nvidia",
        "github models": "github",
        "cloudflare workers ai": "cloudflare",
        "mistral la plateforme": "mistral",
        "alibaba": "dashscope",
        "ovhcloud": "ovh",
        "ollama cloud": "ollama_cloud",
        "hf": "huggingface",
    }

    def normalize(name: str) -> str:
        normalized = name.lower().replace("_", " ").replace("-", " ").strip()
        normalized = aliases.get(normalized, normalized)
        return normalized.replace(" ", "_")

    for name, value in api_keys.items():
        if normalize(str(name)) != provider_name:
            continue
        if isinstance(value, str) and len(value) >= 8:
            return value
        if isinstance(value, dict):
            for key_name in ("apiKey", "api_key", "key", "token"):
                candidate = value.get(key_name)
                if isinstance(candidate, str) and len(candidate) >= 8:
                    return candidate
    return None


def chat_completion(
    spec: str,
    messages: list[dict[str, str]],
    *,
    providers_path: Path = DEFAULT_PROVIDERS,
    timeout: float = 180,
) -> tuple[str, str]:
    provider_name, model = split_model_spec(spec)
    providers = load_provider_config(providers_path)
    provider = providers.get(provider_name)
    if not isinstance(provider, dict):
        raise ValueError(f"LLM provider {provider_name!r} is not configured.")
    base_url = os.environ.get(provider.get("base_url_env", "")) or provider.get("base_url")
    if not isinstance(base_url, str):
        raise ValueError(f"LLM provider {provider_name!r} has an invalid base URL.")
    base_parts = urlsplit(base_url)
    local_http = (
        base_parts.scheme == "http"
        and provider.get("allow_http") is True
        and base_parts.hostname in {"localhost", "127.0.0.1", "::1"}
    )
    if (
        not base_parts.hostname
        or base_parts.username
        or base_parts.password
        or (base_parts.scheme != "https" and not local_http)
        or base_parts.query
        or base_parts.fragment
    ):
        raise ValueError(f"LLM provider {provider_name!r} has an invalid base URL.")
    api_key_envs = provider.get("api_key_env", [])
    if isinstance(api_key_envs, str):
        api_key_envs = [api_key_envs]
    if not isinstance(api_key_envs, list) or any(
        not isinstance(name, str) or not name for name in api_key_envs
    ):
        raise ValueError(f"LLM provider {provider_name!r} has invalid API key settings.")
    configured_key_env = next(
        (name for name in api_key_envs if os.environ.get(name)),
        None,
    )
    api_key = os.environ.get(configured_key_env) if configured_key_env else None
    api_key = api_key or provider.get("api_key") or _free_coding_models_key(provider_name)
    if not isinstance(api_key, str) or not api_key:
        env_names = " or ".join(api_key_envs)
        raise ValueError(
            f"Set {env_names} to use LLM provider {provider_name!r}."
            if env_names
            else f"LLM provider {provider_name!r} has no API key configured."
        )
    request_body = json.dumps(
        {
            "model": model,
            "messages": messages,
            "temperature": 0,
            "max_tokens": 4096,
            "stream": False,
        }
    ).encode("utf-8")
    request = Request(
        base_url.rstrip("/") + "/chat/completions",
        data=request_body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "OpenAI/Python",
        },
        method="POST",
    )
    try:
        with urlopen(request, timeout=timeout) as response:
            result = json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        raise RuntimeError(
            f"LLM provider {provider_name!r} returned HTTP {error.code}."
        ) from error
    except (URLError, TimeoutError) as error:
        raise RuntimeError(f"LLM provider {provider_name!r} request failed: {error}") from error
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise ValueError(f"LLM provider {provider_name!r} returned invalid JSON.") from error
    if not isinstance(result, dict):
        raise ValueError(f"LLM provider {provider_name!r} returned an invalid response.")
    choices = result.get("choices")
    if not isinstance(choices, list) or not choices or not isinstance(choices[0], dict):
        raise ValueError(f"LLM provider {provider_name!r} returned no completion choices.")
    message = choices[0].get("message")
    content = message.get("content") if isinstance(message, dict) else None
    if not isinstance(content, str) or not content:
        finish_reason = choices[0].get("finish_reason")
        detail = f" (finish reason: {finish_reason})" if finish_reason else ""
        raise ValueError(
            f"LLM provider {provider_name!r} returned no text completion{detail}."
        )
    returned_model = result.get("model")
    return content, returned_model if isinstance(returned_model, str) else model

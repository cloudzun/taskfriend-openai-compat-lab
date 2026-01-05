import os
from openai import OpenAI
from . import config as cfg


def _get_env(name: str, default: str = "") -> str:
    val = os.getenv(name)
    return val if val is not None and str(val).strip() != "" else default


def get_chat_client() -> OpenAI:
    """
    Create an OpenAI-compatible Chat client using env-driven settings.
    Falls back to DashScope-compatible base if not provided.
    """
    api_key = _get_env("OAI_COMPAT_CHAT_API_KEY", _get_env("DASHSCOPE_API_KEY", ""))
    base_url = _get_env("OAI_COMPAT_CHAT_BASE_URL", cfg.OAI_COMPAT_CHAT_BASE_URL)
    return OpenAI(api_key=api_key, base_url=base_url)


def get_embeddings_client() -> OpenAI:
    """
    Create an OpenAI-compatible Embeddings client using env-driven settings.
    If not configured, returns a client with empty key/base (calls will fail),
    allowing callers to decide fallback behavior.
    """
    api_key = _get_env("OAI_COMPAT_EMBED_API_KEY", "")
    base_url = _get_env("OAI_COMPAT_EMBED_BASE_URL", "")
    if not api_key or not base_url:
        # Provide a best-effort client; caller should handle missing config.
        return OpenAI()
    return OpenAI(api_key=api_key, base_url=base_url)


def get_chat_model_name(default: str = None) -> str:
    return _get_env("OAI_COMPAT_CHAT_MODEL", default or cfg.MODEL)


def get_embed_model_name(default: str = None) -> str:
    return _get_env("OAI_COMPAT_EMBED_MODEL", default or cfg.MODEL_EMBEDDING_NAME)

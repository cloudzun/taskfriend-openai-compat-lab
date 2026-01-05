# Configuration settings for TaskFriend
import os

# Core LLM settings
MODEL = "qwen-plus"
TEMPERATURE = 0.7
TOP_P = 0.8
CONTEXT_WINDOW = 2000  # Increased to better handle conversation history
TOKEN_FACTOR = 4  # Estimate: ~4 characters per token

# Context management settings
USE_CONTEXT_WINDOW = False
SHOW_TRUNCATED = False
SUMMARIZE_DROPPED = False
SHOW_CONTEXT_PREVIEW = False
SHOW_SOURCES = True

# RAG settings
MODEL_EMBEDDING_NAME = "text-embedding-v3"
PERSIST_PATH = "knowledge_base/taskfriend"
DOCUMENT_PATH = "./docs"
DASHSCOPE_API_BASE = "https://dashscope-intl.aliyuncs.com/compatible-mode/v1"

# Logging settings
LOGGING_LEVEL = "ERROR"

# --- OpenAI-compatible (generic) settings ---
# Chat (LLM) — generic OpenAI-compatible env vars
OAI_COMPAT_CHAT_BASE_URL = os.getenv("OAI_COMPAT_CHAT_BASE_URL", os.getenv("DASHSCOPE_API_BASE", DASHSCOPE_API_BASE))
OAI_COMPAT_CHAT_API_KEY = os.getenv("OAI_COMPAT_CHAT_API_KEY", os.getenv("DASHSCOPE_API_KEY", ""))
OAI_COMPAT_CHAT_MODEL = os.getenv("OAI_COMPAT_CHAT_MODEL", os.getenv("MODEL", MODEL))

# Embeddings — generic OpenAI-compatible env vars
OAI_COMPAT_EMBED_BASE_URL = os.getenv("OAI_COMPAT_EMBED_BASE_URL", "")
OAI_COMPAT_EMBED_API_KEY = os.getenv("OAI_COMPAT_EMBED_API_KEY", "")
OAI_COMPAT_EMBED_MODEL = os.getenv("OAI_COMPAT_EMBED_MODEL", MODEL_EMBEDDING_NAME)

# Generic controls
def _to_bool(val: str, default: bool) -> bool:
	if val is None:
		return default
	return str(val).strip().lower() in {"1", "true", "yes", "y"}

OAI_COMPAT_STREAMING = _to_bool(os.getenv("OAI_COMPAT_STREAMING", "true"), True)
try:
	OAI_COMPAT_TIMEOUT = int(os.getenv("OAI_COMPAT_TIMEOUT", "60"))
except ValueError:
	OAI_COMPAT_TIMEOUT = 60
try:
	OAI_COMPAT_MAX_RETRIES = int(os.getenv("OAI_COMPAT_MAX_RETRIES", "3"))
except ValueError:
	OAI_COMPAT_MAX_RETRIES = 3

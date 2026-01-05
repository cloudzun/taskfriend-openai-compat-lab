## Progress Update — 2025-12-18

**Scope:** Notebook 01 (The LLM Architecture) and OpenAI-compatible client usage.

- Updated client init in Notebook 01 to use OpenAI-compatible env vars:
  - `api_key` ← `OAI_COMPAT_CHAT_API_KEY`
  - `base_url` ← `OAI_COMPAT_CHAT_BASE_URL`
- Switched chat model selection in both non-stream and stream examples to env-driven:
  - `model` ← `OAI_COMPAT_CHAT_MODEL` (default `deepseek-chat`).
- Verified execution in the course kernel; init and chat cells run successfully.
- Clarified tokenizer/model separation:
  - Tokenization demo uses `Qwen/Qwen-7B` tokenizer for BPE illustration.
  - Attention/embedding visualization uses local `distilbert-base-uncased` (no provider calls).

### Notes
- No new cells added; changes were applied within existing cells to preserve narrative.
- This keeps notebooks provider-agnostic: switching keys and base URLs via `Key.json` or env vars is sufficient.

### Next
- Propagate the same env-driven model usage pattern to other core notebooks (02, 03, 05, 07) when updating their chat examples.
- Optional: run a short end-to-end smoke on 01 with current keys to capture example outputs.

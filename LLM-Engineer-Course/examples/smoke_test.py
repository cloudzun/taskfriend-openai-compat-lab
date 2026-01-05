import os
import time

# Ensure we can import course modules when running from LLM-Engineer-Course
try:
    from config.load_key import load_key
except Exception:
    # Import via file path to avoid package requirement
    import importlib.util
    cfg_path = os.path.join(os.getcwd(), "config", "load_key.py")
    spec = importlib.util.spec_from_file_location("load_key_mod", cfg_path)
    load_key_mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(load_key_mod)
    load_key = load_key_mod.load_key

print("[Init] Loading keys from Key.json (non-interactive)...")
load_key(confirmation=False)

# --- Chat: non-stream and stream ---
print("\n[Chat] Testing non-stream chat via OpenAI-compatible provider...")
import sys
sys.path.insert(0, os.getcwd())  # ensure local course package is preferred over root venv folder named 'taskfriend'
from taskfriend.oai_compat import get_chat_client, get_chat_model_name
client = get_chat_client()
model = get_chat_model_name("qwen-plus")

prompt = "用一句话说明 TaskFriend 的核心目标是什么？"
resp = client.chat.completions.create(
    model=model,
    messages=[{"role": "system", "content": "你是一名简明扼要的助手。"}, {"role": "user", "content": prompt}],
    temperature=0.5,
    top_p=0.9,
)
print("[Chat:non-stream]", resp.choices[0].message.content[:200], "...\n")

print("[Chat] Testing stream chat via helper (get_qwen_stream_response)...")
from functions.llm_utils import get_qwen_stream_response
_ = get_qwen_stream_response("请简要列出 3 条提升工作效率的建议。", system_prompt="你是一名效率教练。", temperature=0.5, top_p=0.9)

# --- RAG: single query ---
print("\n[RAG] Building/Loading index and issuing a query...")
from taskfriend import rag
index = rag.load_index()
engine = rag.query_engine(index, streaming=False)
answer = engine.query("TaskFriend 如何帮助缓解任务过载？")
print("[RAG]", str(answer)[:200], "...\n")

# --- Embeddings: quick similarity check ---
print("[Embeddings] Testing embeddings via OpenAI-compatible provider (fallback to DashScope if not set)...")
text_a = "TaskFriend 通过明确优先级与行动计划来减少任务过载。"
text_b = "该系统帮助你聚焦最重要任务并制定可执行步骤。"

try:
    from langchain_openai import OpenAIEmbeddings
    embed_key = os.getenv("OAI_COMPAT_EMBED_API_KEY", "").strip()
    embed_base = os.getenv("OAI_COMPAT_EMBED_BASE_URL", "").strip()
    embed_model = os.getenv("OAI_COMPAT_EMBED_MODEL", "BAAI/bge-m3").strip()
    if embed_key and embed_base:
        emb = OpenAIEmbeddings(model=embed_model, api_key=embed_key, base_url=embed_base)
        va, vb = emb.embed_query(text_a), emb.embed_query(text_b)
    else:
        from llama_index.embeddings.dashscope import DashScopeEmbedding
        emb = DashScopeEmbedding(model_name=os.getenv("MODEL_EMBEDDING_NAME", "text-embedding-v3"))
        va, vb = emb.get_text_embedding(text_a), emb.get_text_embedding(text_b)
    # cosine similarity
    from numpy import dot
    from numpy.linalg import norm
    sim = float(dot(va, vb) / (norm(va) * norm(vb)))
    print(f"[Embeddings] Cosine similarity: {sim:.4f}")
except Exception as e:
    print("[Embeddings] Failed:", e)

print("\n[Smoke] Completed.")

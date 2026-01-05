# LLM Provider Switch — DeepSeek (Chat) + SiliconFlow (Embeddings)

日期：2025-12-18

## 背景与目标
- 保留现有功能与笔记本教学结构，最小改动切换到 OpenAI 兼容接口：
  - Chat：DeepSeek（`https://api.deepseek.com/v1`，模型 `deepseek-chat`）。
  - Embeddings：硅基流动 SiliconFlow（`https://api.siliconflow.cn/v1`，模型 `BAAI/bge-m3`）。
- 统一用 OpenAI 兼容的环境变量进行配置，便于后续替换其他兼容厂商。

## 技术方案总览
- Chat 路径：
  - 代码统一通过 OpenAI 兼容客户端（`OpenAI(api_key, base_url)`）与 LlamaIndex `OpenAILike` 适配器。
  - 现有 `functions/llm_utils.py` 的流式输出工具保持接口不变，内部改为 OpenAI 兼容调用。
- Embeddings 路径：
  - 采用 LangChain 的 `OpenAIEmbeddings` 对接 SiliconFlow（OpenAI 兼容）。
  - 通过 LlamaIndex 的 `LangchainEmbedding` 桥接到索引与检索（RAG）流程。
  - Ragas 评估同样使用 `LangchainEmbeddingsWrapper(OpenAIEmbeddings(...))` 保持一致性。

## 环境变量（OpenAI 兼容）
- Chat：
  - `OAI_COMPAT_CHAT_BASE_URL`（示例：`https://api.deepseek.com/v1`）
  - `OAI_COMPAT_CHAT_API_KEY`
  - `OAI_COMPAT_CHAT_MODEL`（示例：`deepseek-chat`）
- Embeddings：
  - `OAI_COMPAT_EMBED_BASE_URL`（示例：`https://api.siliconflow.cn/v1`）
  - `OAI_COMPAT_EMBED_API_KEY`
  - `OAI_COMPAT_EMBED_MODEL`（示例：`BAAI/bge-m3`）
- 通用：
  - `OAI_COMPAT_STREAMING`（`true|false`）、`OAI_COMPAT_TIMEOUT`（秒）、`OAI_COMPAT_MAX_RETRIES`

> Key.json 通过 `config/load_key.py` 自动加载以上变量；支持注释与掩码输出，便于教学和本地调试。

## 依赖与版本
- `llama-index-embeddings-langchain==0.1.2`（与现有 `llama-index-core==0.10.x` 兼容）。
- RAG 路径移除 `DashScopeEmbedding` 兜底；嵌入统一使用 OpenAI 兼容（SiliconFlow）。

## 关键代码位置
- RAG：
  - `LLM-Engineer-Course/taskfriend/rag.py`
    - `get_embedding_model()` 优先使用 `OpenAIEmbeddings + LangchainEmbedding`；若未配置，抛出明确错误提示。
    - `get_llm()` 使用 `OpenAILike`，从 `OAI_COMPAT_CHAT_*` 读取 DeepSeek。
- 评估：
  - `LLM-Engineer-Course/taskfriend/evaluation.py`
    - 评估用 `LangchainEmbeddingsWrapper(OpenAIEmbeddings(...))`，统一到 SiliconFlow。
- 嵌入评测工具：
  - `LLM-Engineer-Course/functions/eval_embeddings.py`
    - 检索与 Ragas 评估均优先走 OpenAI 兼容路径，必要时仅在未配置情况下说明错误。

## 最小烟测（Smoke Test）
1. 激活虚拟环境并安装依赖：
   ```powershell
   D:\github\LMP-C01\taskfriend\Scripts\Activate.ps1
   pip install -r D:\github\LMP-C01\requirements.txt
   ```
2. 运行示例脚本：
   ```powershell
   python D:\github\LMP-C01\LLM-Engineer-Course\examples\smoke_test.py
   ```
3. 预期输出：
   - DeepSeek 非流式与流式对话均返回正常内容。
   - RAG 加载索引并返回答案片段。
  - Embeddings 打印余弦相似度（OpenAI 兼容 SiliconFlow）。

## 常见问题与故障排查
- 报错 “Embeddings not configured”：
  - 检查是否在 Key.json 中设置了 `OAI_COMPAT_EMBED_BASE_URL`、`OAI_COMPAT_EMBED_API_KEY`、`OAI_COMPAT_EMBED_MODEL`。
  - 确认 `requirements.txt` 中 `llama-index-embeddings-langchain==0.1.2` 已安装成功。
- 依赖冲突（Resolver/backtracking 很久或 `llama-index-core` 版本不匹配）：
  - 保持 `llama-index-core` 在 0.10.x 区间；将 embeddings-langchain 固定到 0.1.2。
- RAG 加载慢或回答为空：
  - 适当调小 `similarity_top_k`；确认 `knowledge_base/taskfriend` 下索引已构建；必要时运行重建：
    ```powershell
    python -c "from taskfriend.rag import reindex; reindex()"
    ```

## 变更摘要（Changelog 2025-12-18）
- Chat 切换到 DeepSeek（OpenAI 兼容）。
- Embeddings 切换到 SiliconFlow（OpenAI 兼容），RAG 与评估统一使用 LangChain/OpenAIEmbeddings 桥接方案。
- 移除 DashScope 兜底，避免混合依赖与 401 错误。
- 增强 Key.json 加载器，支持注释与屏蔽打印。

# LLM 提供方切换 — 一页总结

## 目标
- 不改动 Notebook 与 API 调用方式，切换至 OpenAI 兼容提供方。
- 默认配置：Chat = DeepSeek（`https://api.deepseek.com/v1`，模型 `deepseek-chat`），Embeddings = 硅基流动 SiliconFlow（`https://api.siliconflow.cn/v1`，模型 `BAAI/bge-m3`）。
- 仅通过环境变量（`OAI_COMPAT_*`）切换，必要时可回滚旧路径。

## 必需的环境变量（OpenAI 兼容）
- Chat：`OAI_COMPAT_CHAT_BASE_URL`、`OAI_COMPAT_CHAT_API_KEY`、`OAI_COMPAT_CHAT_MODEL`。
- Embeddings：`OAI_COMPAT_EMBED_BASE_URL`、`OAI_COMPAT_EMBED_API_KEY`、`OAI_COMPAT_EMBED_MODEL`。
- 可选：`OAI_COMPAT_STREAMING`（true|false）、`OAI_COMPAT_TIMEOUT`（秒）、`OAI_COMPAT_MAX_RETRIES`。
- 通过 `python config/load_key.py`（读取 Key.json 并导出环境变量）或在终端手动设置。

## 最小化配置示例（PowerShell）
```
# Chat（DeepSeek）
setx OAI_COMPAT_CHAT_BASE_URL https://api.deepseek.com/v1
setx OAI_COMPAT_CHAT_API_KEY <YOUR_DEEPSEEK_KEY>
setx OAI_COMPAT_CHAT_MODEL deepseek-chat

# Embeddings（SiliconFlow）
setx OAI_COMPAT_EMBED_BASE_URL https://api.siliconflow.cn/v1
setx OAI_COMPAT_EMBED_API_KEY <YOUR_SILICONFLOW_KEY>
setx OAI_COMPAT_EMBED_MODEL BAAI/bge-m3

# 可选
setx OAI_COMPAT_STREAMING true
setx OAI_COMPAT_TIMEOUT 60
setx OAI_COMPAT_MAX_RETRIES 3
```

## 代码触点
- `taskfriend/config.py`：读取 `OAI_COMPAT_*`，提供安全默认值。
- `taskfriend/oai_compat.py`：OpenAI 兼容客户端工厂（聊天、嵌入）。
- `functions/llm_utils.py`：流式助手改为调用 OpenAI 兼容客户端（函数名保持不变）。
- `taskfriend/rag.py` 与 `taskfriend/evaluation.py`：`OpenAILike` 读取 `OAI_COMPAT_CHAT_*`，嵌入走 `OAI_COMPAT_EMBED_*`。
- `functions/eval_embeddings.py`：嵌入统一为 OpenAI 兼容路径（SiliconFlow），通过 `LangchainEmbedding(OpenAIEmbeddings(...))`。

## Notebook 进度（01–07）
- 已全部适配到 OpenAI 兼容的 DeepSeek/SiliconFlow；此前文档中的错误和缺失点均已修复。
- 使用方式：第 1 格加载 Key.json（`load_key`），第 2 格打印掩码后的配置，第 3 格设置 `Settings.llm` 与 `Settings.embed_model` 为 OpenAI 兼容提供方。

## 冒烟测试（examples/smoke_test.py）
- Chat 非流式与流式均可通过 DeepSeek 正常返回。
- RAG 能加载 `knowledge_base/taskfriend` 并回答示例查询。
- SiliconFlow 嵌入可计算余弦相似度。
- 已验证核心依赖：`llama-index-core 0.10.68`、`llama-index-embeddings-langchain 0.1.2`、`langchain_openai 0.1.25`、`openai 1.105.0`。

## 切换/回滚指引
- 切换提供方仅需修改 `OAI_COMPAT_*`，无需改代码。
- 若未设置 `OAI_COMPAT_*`，聊天可能回退到仍存在的 DashScope 路径；嵌入已统一为 OpenAI 兼容路径。

## 故障排查
- 缺少嵌入配置：确保全部 `OAI_COMPAT_EMBED_*` 已设置，否则嵌入/RAG 会直接报错。
- 401/403：检查 API Key 与 Base URL 是否匹配。
- 404/405：确认使用 `/v1` 的 OpenAI 兼容端点。
- 429/限流：遵守 `retry-after`，降低并发，适当提高 `OAI_COMPAT_MAX_RETRIES`。
- 依赖冲突：保持 `llama-index-core` 在 0.10.x，`llama-index-embeddings-langchain` 在 0.1.2。

## 主要变更
- 增加 OpenAI 兼容配置与客户端工厂，保留原函数名以兼容旧调用。
- 流式/聊天助手重定向到 OpenAI 兼容客户端。
- 嵌入统一到 OpenAI 兼容的 SiliconFlow 路径，移除 DashScope 嵌入回退。
- 文档补充环境示例与快速上手，冒烟测试完成端到端验证。

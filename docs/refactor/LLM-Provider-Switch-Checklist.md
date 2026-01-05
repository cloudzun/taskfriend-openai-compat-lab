# LLM 提供方切换实施清单（最小改动版）

版本：v1.0  
日期：2025-12-18

## 指导原则
- 最小改动：不改变 Notebook 使用方式与外部接口；尽量复用现有函数与类名。
- OpenAI 兼容优先：统一以“兼容 OpenAI API”的命名与抽象，避免厂商耦合。
- 可回滚：保留原逻辑的安全回退路径（环境变量切换即可回退）。

## 改造总览
- Chat 使用 DeepSeek（OpenAI 兼容，流式/非流式）。
- Embedding 使用硅基流动（OpenAI 兼容）。
- 配置通过通用环境变量注入（OAI_COMPAT_*），Notebook 保持原样运行。

---

## 步骤 1：新增通用配置（不影响现有调用）
- 文件：`LLM-Engineer-Course/taskfriend/config.py`
- 动作：
  - 新增读取以下环境变量的辅助（仅新增，不破坏现有变量）：
    - `OAI_COMPAT_CHAT_BASE_URL`、`OAI_COMPAT_CHAT_API_KEY`、`OAI_COMPAT_CHAT_MODEL`
    - `OAI_COMPAT_EMBED_BASE_URL`、`OAI_COMPAT_EMBED_API_KEY`、`OAI_COMPAT_EMBED_MODEL`
    - `OAI_COMPAT_STREAMING`、`OAI_COMPAT_TIMEOUT`、`OAI_COMPAT_MAX_RETRIES`
  - 合理默认：若未设置则沿用现有默认（例如 Qwen/DashScope 配置），确保向后兼容。
- 验收：导入 `config.py` 不报错；读取未设置变量时返回默认值。

## 步骤 2：新增 OpenAI 兼容提供方工厂（仅新增文件）
- 新增文件：`LLM-Engineer-Course/taskfriend/oai_compat.py`
- 动作：
  - 提供两个工厂函数：
    - `get_chat_client()`：返回 OpenAI SDK `OpenAI(base_url=..., api_key=...)` 客户端。
    - `get_embeddings_client()`：返回同样配置的客户端，或直接返回一个调用封装。
  - 可选：提供 `chat_complete()` 与 `chat_stream()` 的轻薄封装以统一参数（model、messages、temperature、top_p）。
- 验收：在 REPL 中创建客户端成功，不依赖具体厂商命名。

## 步骤 3：复用并重定向流式工具函数（保持旧名）
- 文件：`LLM-Engineer-Course/functions/llm_utils.py`
- 动作：
  - 保留现有导出函数名（如 `get_qwen_stream_response`），内部改为调用 `oai_compat.get_chat_client()`；
  - 统一使用环境变量中的 `OAI_COMPAT_CHAT_MODEL`、`OAI_COMPAT_STREAMING`；
  - 仍然返回（文本增量、耗时）的相同结构，保证 Notebook 无需修改。
- 验收：Notebook 中 `wrap_streaming_for_chat(get_qwen_stream_response)` 仍可直接使用并正常流式输出。

## 步骤 4：RAG 与评估接入通用端点（小改动）
- 文件：
  - `LLM-Engineer-Course/taskfriend/rag.py`
  - `LLM-Engineer-Course/taskfriend/evaluation.py`
- 动作：
  - `OpenAILike(...)` 读取 `base_url`、`api_key`、`model` 来自 `config.py` 的 OAI 兼容配置；
  - 不改变对外函数名与返回值；保留现有提示词与查询逻辑。
- 验收：RAG 查询与评估流程在两家提供方下都可运行；指标计算不报错。

## 步骤 5：Embedding 改造为通用（强制 OpenAI 兼容）
- 文件：`LLM-Engineer-Course/functions/eval_embeddings.py`
- 动作：
  - 使用 `OAI_COMPAT_EMBED_*` 通过 `langchain_openai.OpenAIEmbeddings(base_url=..., api_key=..., model=...)`。
  - 通过 LlamaIndex `LangchainEmbedding` 接入检索与评估；不再提供 `DashScopeEmbeddings` 回退。
  - 对 `ragas` 的 `LangchainEmbeddingsWrapper` 保持不变。
- 验收：未设置 `OAI_COMPAT_EMBED_*` 时明确报错提示；设置 SiliconFlow 环境变量后正常完成嵌入评测。

## 步骤 6：文档与环境变量样例（无敏感信息）
- 文件：
  - `docs/refactor/OpenAI-Compat-Env.md`（已添加）
  - `README.md`（新增“切换到 OpenAI 兼容提供方”的简述与链接）
- 动作：
  - 仅提供占位示例，不提交真实 Key；强调基于 `OAI_COMPAT_*` 变量切换 DeepSeek/SiliconFlow。
- 验收：团队成员可按文档配置本机环境并跑通 Notebook。

## 步骤 7：最小冒烟测试（本地）
- 聊天：
  - 非流式：发送简单问答，确认完整响应。
  - 流式：确认增量输出与最终拼接文本一致。
- RAG：
  - 构建/使用已有索引，发起一次查询并生成答案。
- 评估：
  - 对一条/少量样例执行评分流程，输出分数表。
- Embeddings：
  - 计算两段文本的向量并比较相似度，确保 API 可用。

## 步骤 8：回滚策略（聊天可选）
- 聊天可通过环境变量切换回 DashScope/Qwen 配置；嵌入已统一到 OpenAI 兼容路径，不建议回退。

## 注意事项
- 秘钥不入库；使用系统环境或本地 `.env`（并将 `.env` 加入 `.gitignore`）。
- OpenAI 兼容端点的 `/v1` 与模型“版本”无关，保持统一路径；
- 处理 `429`（速率限制）：尊重 `retry-after` 值并进行指数退避；
- 流式事件按照 OpenAI 兼容格式处理增量，避免依赖厂商私有字段。
 - 嵌入（Embeddings）统一走 OpenAI 兼容提供方（例如 SiliconFlow），不再提供 DashScope 回退。

---

## 快速环境变量示例（占位，勿提交密钥）
- Chat（DeepSeek）
```
setx OAI_COMPAT_CHAT_BASE_URL https://api.deepseek.com/v1
setx OAI_COMPAT_CHAT_API_KEY <YOUR_DEEPSEEK_KEY>
setx OAI_COMPAT_CHAT_MODEL deepseek-chat
```
- Embeddings（硅基流动 SiliconFlow）
```
setx OAI_COMPAT_EMBED_BASE_URL https://api.siliconflow.cn/v1
setx OAI_COMPAT_EMBED_API_KEY <YOUR_SILICONFLOW_KEY>
setx OAI_COMPAT_EMBED_MODEL BAAI/bge-m3
```
- 可选：
```
setx OAI_COMPAT_STREAMING true
setx OAI_COMPAT_TIMEOUT 60
setx OAI_COMPAT_MAX_RETRIES 3
```

---

## 进展记录（滚动）
- 2025-12-18：
  - 已完成：步骤 1（通用配置）、步骤 2（OpenAI 兼容工厂）、步骤 3（流式函数重定向）、步骤 4（RAG/Evaluator LLM 接入），文档与环境变量样例完善。
  - 进行中：步骤 5（在 `functions/eval_embeddings.py` 优先使用 OAI_COMPAT_EMBED_* 以支持 SiliconFlow Embeddings）。
  - 待执行：步骤 6（README 简述补充）、步骤 7（冒烟测试脚本与运行）、步骤 8（回滚确认）。

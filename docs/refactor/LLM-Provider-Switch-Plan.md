# 项目重构方案：LLM 提供方切换至 DeepSeek 与硅基流动

版本：v1.0（草案）  
作者：Team TaskFriend  
日期：2025-12-18

## 1. 背景与目标
- 背景：项目当前通过 OpenAI 兼容接口（DashScope/Qwen）完成聊天、RAG 与评估工作流。现拟在保留全部功能前提下，支持将 LLM 后端切换为 DeepSeek 与硅基流动（SiliconFlow）。
- 目标：
  - 保持原有 UX 与能力：聊天循环、流式/非流式输出、RAG 查询、评估与可视化。
  - 通过配置切换提供方，无需改动业务调用代码（尽量零侵入）。
  - 统一错误处理、速率限制与诊断日志，降低后续维护成本。
- 非目标：
  - 不更改上层产品功能与交互逻辑。
  - 不在本次重构中新增全新业务模块。

## 2. 项目结构与 LLM 使用点梳理
- Chat 与上下文：
  - [LLM-Engineer-Course/taskfriend/chat.py](LLM-Engineer-Course/taskfriend/chat.py)
  - [LLM-Engineer-Course/taskfriend/context.py](LLM-Engineer-Course/taskfriend/context.py)
  - [LLM-Engineer-Course/taskfriend/utils.py](LLM-Engineer-Course/taskfriend/utils.py)
- RAG：
  - [LLM-Engineer-Course/taskfriend/rag.py](LLM-Engineer-Course/taskfriend/rag.py)（`OpenAILike`）
  - [LLM-Engineer-Course/taskfriend/rag_config.py](LLM-Engineer-Course/taskfriend/rag_config.py)
- 评估：
  - [LLM-Engineer-Course/taskfriend/evaluation.py](LLM-Engineer-Course/taskfriend/evaluation.py)（`OpenAILike`）
  - [LLM-Engineer-Course/functions/eval_embeddings.py](LLM-Engineer-Course/functions/eval_embeddings.py)（`DashScopeEmbeddings`/LangChain 包装）
- 通用流式客户端与示例：
  - [LLM-Engineer-Course/functions/llm_utils.py](LLM-Engineer-Course/functions/llm_utils.py)（`openai.OpenAI(base_url=...)` + `chat.completions` 流式）
- 依赖清单：
  - [requirements.txt](requirements.txt)：`openai`、`llama-index-llms-openai-like`、`langchain_openai`、`langchain_dashscope` 等

结论：所有 LLM 入口均以 OpenAI 兼容协议为核心（Chat Completions/Embeddings），可通过统一适配层完成提供方替换。

## 3. 重构总体思路（Standard Refactoring Design）
- 抽象层：引入统一的 Provider 接口与工厂（Factory）。
  - `LLMProvider`：提供 `create_client()`（OpenAI 兼容客户端）、`chat()`（必要时直接封装调用）与通用配置（`base_url`、`api_key`、`model`、`timeout`、`max_retries`、`stream`）。
  - `EmbeddingProvider`（如需）：提供 `create_embeddings()`，以兼容评估与向量化环节。
- 适配器实现：
  - `DeepSeekProvider`：使用 OpenAI Python SDK，设置 DeepSeek 的 `base_url` 与模型名（如 `deepseek-chat`/研发选定名）。
  - `SiliconFlowProvider`：使用 OpenAI Python SDK，设置硅基流动的 `base_url` 与模型名（由运营/研发确定）。
- 配置中心：统一在配置文件/环境变量声明提供方与参数。
  - 关键项：`LLM_PROVIDER`、`LLM_API_KEY`、`LLM_BASE_URL`、`MODEL_LLM_NAME`、`MODEL_EMBEDDING_NAME`、`TIMEOUT`、`MAX_RETRIES`、`STREAMING`。
  - 优先级：环境变量 > `taskfriend/config.py` 默认值 > `rag_config.py` 针对 RAG 的模型名。
- 调用方改造：
  - 将 `client` 创建逻辑统一走 Provider 工厂，`chat.py`、`utils.py`、`llm_utils.py` 的 `OpenAI(...)` 直接替换为注入式客户端。
  - `rag.py`/`evaluation.py` 使用 `OpenAILike` 时将 `base_url` 与 `api_key` 来自 Provider 配置，以保持兼容。
- 健壮性：
  - 错误码与异常统一：对 `429`（速率限制）与网络异常做重试与退避（`retry-after`）。
  - 诊断信息：开启 SDK 诊断日志（耗时、重试次数、最终状态），便于问题定位。
  - 流式细节差异：按 OpenAI 兼容协议输出处理增量块（delta），避免厂商差异导致渲染异常。

## 4. 配置与迁移策略
- 环境变量（建议）：
  - 为了体现“兼容 OpenAI API 的通用性”，建议使用通用、可扩展的命名：
    - `OAI_COMPAT_CHAT_BASE_URL`：聊天用 Base URL（例如 DeepSeek: `https://api.deepseek.com/v1`）
    - `OAI_COMPAT_CHAT_API_KEY`：聊天用 API Key（例如 DeepSeek 提供的 Key）
    - `OAI_COMPAT_CHAT_MODEL`：聊天模型名（例如 `deepseek-chat` 或 `deepseek-reasoner`）
    - `OAI_COMPAT_EMBED_BASE_URL`：嵌入用 Base URL（例如 硅基流动: `https://api.siliconflow.cn/v1`）
    - `OAI_COMPAT_EMBED_API_KEY`：嵌入用 API Key（例如 硅基流动提供的 Key）
    - `OAI_COMPAT_EMBED_MODEL`：嵌入模型名（例如 `BAAI/bge-m3`）
    - `OAI_COMPAT_TIMEOUT`、`OAI_COMPAT_MAX_RETRIES`：超时与最大重试次数（全局缺省）
    - `OAI_COMPAT_STREAMING`：`true|false`（默认开启流式）
  - 可选：若需要多提供方并存（例如不同环境/场景），可通过前缀策略或 profile（如 `DEV_`/`PROD_`）扩展。
- 代码位置：
  - [LLM-Engineer-Course/taskfriend/config.py](LLM-Engineer-Course/taskfriend/config.py) 增加读取与默认值。
  - [LLM-Engineer-Course/taskfriend/rag_config.py](LLM-Engineer-Course/taskfriend/rag_config.py) 对应模型名默认值与注释说明。
- 切换流程：
  1. 设置环境变量或配置文件中的提供方与端点。
  2. 重启开发环境或重新加载配置。
  3. 运行聊天与 RAG 烟测，确认输出与流式正常。

## 5. 实施步骤（Work Items）
1) 适配层设计与落地
- 定义 `LLMProvider`/`EmbeddingProvider` 接口与 `ProviderFactory`。
- 完成 `DeepSeekProvider` 与 `SiliconFlowProvider` 实现（封装 OpenAI SDK、统一错误与重试）。

2) 配置中心与依赖清单更新
- 在配置文件加入提供方相关键，读取环境变量优先。
- 评估 `requirements.txt`：保留 `openai` 与 `llama-index-llms-openai-like`；`langchain_dashscope` 可改为可选。

3) 调用方改造（无行为变化）
- [LLM-Engineer-Course/functions/llm_utils.py](LLM-Engineer-Course/functions/llm_utils.py) 注入 Provider 客户端，统一流式调用。
- [LLM-Engineer-Course/taskfriend/chat.py](LLM-Engineer-Course/taskfriend/chat.py) 使用注入式 `client`/`call_llm_fn`；默认分支仍走 `client.chat.completions.create`。
- [LLM-Engineer-Course/taskfriend/rag.py](LLM-Engineer-Course/taskfriend/rag.py) `OpenAILike` 读取 `base_url`/`api_key`/`model`；
- [LLM-Engineer-Course/taskfriend/evaluation.py](LLM-Engineer-Course/taskfriend/evaluation.py) 同上；
- [LLM-Engineer-Course/functions/eval_embeddings.py](LLM-Engineer-Course/functions/eval_embeddings.py) 若需统一嵌入提供方，封装 `EmbeddingProvider`。

特别说明（与本次需求对齐）：
- 聊天模型默认指向 DeepSeek：
  - `OAI_COMPAT_CHAT_BASE_URL = https://api.deepseek.com/v1`
  - `OAI_COMPAT_CHAT_MODEL = deepseek-chat`（DeepSeek-V3.2 非思考模式；如需思考模式可设为 `deepseek-reasoner`）
- 嵌入模型默认指向硅基流动（SiliconFlow）：
  - `OAI_COMPAT_EMBED_BASE_URL = https://api.siliconflow.cn/v1`
  - `OAI_COMPAT_EMBED_MODEL = BAAI/bge-m3`
  - 注意：两个提供方分别服务“聊天”与“嵌入”，但两者均通过 OpenAI 兼容协议接入，代码层使用通用接口，不绑定具体厂商命名。

4) 诊断与容错
- 对 `429`、网络错误、超时增加退避重试与观测。
- 输出诊断字符串（耗时、重试、状态码）到日志。

5) 文档与示例
- 在 README 添加“切换到 DeepSeek/硅基流动”的章节与示例环境变量。
- 提供最小示例脚本：聊天一次、流式一次、RAG 一次。

## 6. 测试计划（Testing Strategy）
- 单元测试：
  - Provider 工厂：根据 `LLM_PROVIDER` 返回正确适配器。
  - 流式处理：模拟增量块拼接正确。
  - 错误处理：`429`/网络异常的重试逻辑。
- 集成测试：
  - 聊天循环：非流式与流式路径输出稳定。
  - RAG：索引构建与查询返回合理段落，LLM 生成环节稳定。
  - 评估：与 `OpenAILike` 兼容，分数可计算。
- 冒烟测试：
  - 以两家提供方分别运行最小示例，确认端到端可用。

## 7. 风险与缓解
- 端点差异：不同提供方的 `base_url` 与模型名需正确配置；通过 README 与注释明确。
- Token/上下文限制：模型最大上下文不同；在 `config.py` 提供安全默认与校验。
- 流式事件格式差异：按 OpenAI 兼容协议处理增量，避免假定厂商定制字段。
- 费用与速率限制：在 README 标注速率与费用提示，遇 `429` 进行退避。

## 8. 回滚方案
- 保留现有 DashScope/Qwen 配置与代码路径。
- 若切换失败，可在 `LLM_PROVIDER` 置回原值并恢复 `base_url`，快速回滚。

## 9. 里程碑与验收
- M1（设计完成）：接口与工厂设计评审通过；
- M2（适配完成）：DeepSeek/SiliconFlow 适配器可用；
- M3（接入完成）：聊天、RAG、评估路径全部走统一适配层；
- M4（测试通过）：单元/集成/冒烟均通过；
- 验收标准：
  - 切换提供方不需要改动业务层代码；
  - 流式与非流式输出在两家提供方均正常；
  - RAG 与评估功能无回归。

---

附录 A：配置示例（开发环境）
```
# DeepSeek
setx LLM_PROVIDER deepseek
setx LLM_API_KEY <YOUR_DEEPSEEK_KEY>
setx LLM_BASE_URL https://api.deepseek.example/v1
setx MODEL_LLM_NAME deepseek-chat
setx MODEL_EMBEDDING_NAME deepseek-embed
setx LLM_STREAMING true

# SiliconFlow（硅基流动）
setx LLM_PROVIDER siliconflow
setx LLM_API_KEY <YOUR_SILICONFLOW_KEY>
setx LLM_BASE_URL https://api.siliconflow.example/v1
setx MODEL_LLM_NAME <MODEL_NAME>
setx MODEL_EMBEDDING_NAME <EMBED_MODEL>
setx LLM_STREAMING true
```

> 注：实际 `base_url` 与模型名请以官方文档为准；此处为占位示例。

---

## 实施进展（滚动更新）
- 2025-12-18：
  - 新增通用 OpenAI 兼容配置读取：`taskfriend/config.py`（OAI_COMPAT_* 变量）。
  - 新增 OpenAI 兼容客户端工厂：`taskfriend/oai_compat.py`（Chat/Embeddings 工厂与模型名获取）。
  - 重定向底层聊天流式函数：`functions/llm_utils.py` 的 `get_qwen_stream_response()` 现使用通用客户端；外部签名与返回保持不变。
  - RAG 与评估的 LLM 接入通用端点：`taskfriend/rag.py`、`taskfriend/evaluation.py` 优先读取 OAI_COMPAT_*。
  - 文档补充：`docs/refactor/OpenAI-Compat-Env.md` 与 `docs/refactor/LLM-Provider-Switch-Checklist.md`。
  - 下一步：在 `functions/eval_embeddings.py` 支持 SiliconFlow 的 OpenAI 兼容 Embeddings（优先使用 OAI_COMPAT_EMBED_*），若不可用则回退原路径。
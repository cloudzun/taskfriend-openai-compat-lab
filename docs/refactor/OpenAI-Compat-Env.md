# OpenAI 兼容 LLM/Embedding 环境变量约定（通用命名）

> 目标：保证 Notebook 与代码对“兼容 OpenAI API 的 LLM/Embedding”保持最大通用性，随配置即可切换 DeepSeek、硅基流动等提供方。

## 推荐环境变量命名
- 聊天（Chat Completions）：
  - `OAI_COMPAT_CHAT_BASE_URL`（示例：`https://api.deepseek.com/v1`）
  - `OAI_COMPAT_CHAT_API_KEY`（请勿提交至代码仓库）
  - `OAI_COMPAT_CHAT_MODEL`（示例：`deepseek-chat` 或 `deepseek-reasoner`）
- 嵌入（Embeddings）：
  - `OAI_COMPAT_EMBED_BASE_URL`（示例：`https://api.siliconflow.cn/v1`）
  - `OAI_COMPAT_EMBED_API_KEY`（请勿提交至代码仓库）
  - `OAI_COMPAT_EMBED_MODEL`（示例：`BAAI/bge-m3`）
- 通用缺省：
  - `OAI_COMPAT_TIMEOUT`（秒）
  - `OAI_COMPAT_MAX_RETRIES`
  - `OAI_COMPAT_STREAMING`（`true|false`，默认 `true`）

## 当前需求对应的示例（请在本机设置，不要提交密钥）
```
# Chat via DeepSeek
setx OAI_COMPAT_CHAT_BASE_URL https://api.deepseek.com/v1
setx OAI_COMPAT_CHAT_API_KEY <YOUR_DEEPSEEK_KEY>
setx OAI_COMPAT_CHAT_MODEL deepseek-chat

# Embeddings via SiliconFlow (硅基流动)
setx OAI_COMPAT_EMBED_BASE_URL https://api.siliconflow.cn/v1
setx OAI_COMPAT_EMBED_API_KEY <YOUR_SILICONFLOW_KEY>
setx OAI_COMPAT_EMBED_MODEL BAAI/bge-m3

# Optional defaults
setx OAI_COMPAT_STREAMING true
setx OAI_COMPAT_TIMEOUT 60
setx OAI_COMPAT_MAX_RETRIES 3
```

> 注：以上命名均不绑定具体厂商，体现“OpenAI 兼容通用性”。当切换到其他兼容提供方（如不同地区端点/私有网关）时，仅需修改 Base URL、Key 与 Model。

## 安全与合规
- 不要将真实 `API_KEY` 提交到仓库；建议使用 `.env` 或系统环境变量。
- 可在仓库中维护一个 `.env.example`（占位不含密钥），供团队成员参考。

## 调试建议
- 若遇到 `401/403`：确认 `API_KEY` 与 Base URL 是否匹配。
- 若遇到 `404/405`：确认路径为兼容 OpenAI 的 `v1` 端点（与模型版本无关）。
- 若遇到 `429`：调低并发、增加 `OAI_COMPAT_MAX_RETRIES`，并尊重返回的 `retry-after` 指示。
 - 嵌入（Embeddings）需设置 `OAI_COMPAT_EMBED_*` 方可运行，本项目不再提供 DashScope 嵌入回退。

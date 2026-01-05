# OpenAI 兼容配置快速上手（DeepSeek + SiliconFlow）

## Key.json 示例
```json
{
  // Chat（DeepSeek）
  "OAI_COMPAT_CHAT_BASE_URL": "https://api.deepseek.com/v1",
  "OAI_COMPAT_CHAT_API_KEY": "sk-...",
  "OAI_COMPAT_CHAT_MODEL": "deepseek-chat",

  // Embeddings（SiliconFlow）
  "OAI_COMPAT_EMBED_BASE_URL": "https://api.siliconflow.cn/v1",
  "OAI_COMPAT_EMBED_API_KEY": "sk-...",
  "OAI_COMPAT_EMBED_MODEL": "BAAI/bge-m3",

  // 通用（可选）
  "OAI_COMPAT_STREAMING": "true",
  "OAI_COMPAT_TIMEOUT": "60",
  "OAI_COMPAT_MAX_RETRIES": "3"
}
```

> `config/load_key.py` 会读取 Key.json 并设置上述环境变量；支持 `//` 与 `/* ... */` 注释。

## Notebook 初始化前两格（模板）
第一格：加载 Key.json 并设置环境变量。
```python
from config.load_key import load_key
load_key(confirmation=False)
```

第二格：可选打印关键配置，便于学员确认（避免泄露完整密钥）。
```python
import os
def mask(s):
    return s[:4] + "..." + s[-4:] if s and len(s) > 8 else s

print("CHAT_BASE_URL:", os.getenv("OAI_COMPAT_CHAT_BASE_URL"))
print("CHAT_MODEL:", os.getenv("OAI_COMPAT_CHAT_MODEL"))
print("CHAT_API_KEY:", mask(os.getenv("OAI_COMPAT_CHAT_API_KEY", "")))
print("EMBED_BASE_URL:", os.getenv("OAI_COMPAT_EMBED_BASE_URL"))
print("EMBED_MODEL:", os.getenv("OAI_COMPAT_EMBED_MODEL"))
print("EMBED_API_KEY:", mask(os.getenv("OAI_COMPAT_EMBED_API_KEY", "")))
```

### 第三格：全局设置（Chat + Embeddings，OpenAI 兼容，取消 DashScope 回退）
```python
# Set global settings (OpenAI-compatible only)
import os
import time
import logging
from pathlib import Path

from llama_index.core import Settings, VectorStoreIndex, SimpleDirectoryReader
from llama_index.llms.openai_like import OpenAILike
from llama_index.embeddings.langchain import LangchainEmbedding
from langchain_openai import OpenAIEmbeddings

logging.getLogger().setLevel(logging.ERROR)

# Configure LLM via OpenAI-compatible provider (e.g., DeepSeek)
Settings.llm = OpenAILike(
  model=os.getenv("OAI_COMPAT_CHAT_MODEL", "deepseek-chat"),
  api_base=os.getenv("OAI_COMPAT_CHAT_BASE_URL"),
  api_key=os.getenv("OAI_COMPAT_CHAT_API_KEY"),
  is_chat_model=True,
)

# Configure Embeddings via OpenAI-compatible provider (e.g., SiliconFlow)
embed_base = os.getenv("OAI_COMPAT_EMBED_BASE_URL")
embed_key = os.getenv("OAI_COMPAT_EMBED_API_KEY")
embed_model_name = os.getenv("OAI_COMPAT_EMBED_MODEL")

if not (embed_base and embed_key and embed_model_name):
  raise ValueError(
    "Missing OAI_COMPAT_EMBED_* env vars. Please set EMBED_BASE_URL, EMBED_API_KEY, EMBED_MODEL."
  )

Settings.embed_model = LangchainEmbedding(
  OpenAIEmbeddings(
    model=embed_model_name,
    api_key=embed_key,
    base_url=embed_base,
  )
)

print("✅ Global parameters set! Chat: OpenAI-compatible; Embeddings: OpenAI-compatible")
```

> 提示：本课程不再在 Notebook 中使用 DashScope 嵌入的回退逻辑，需设置好 `OAI_COMPAT_EMBED_*` 后再运行第三格。

## 依赖安装
```powershell
D:\github\LMP-C01\taskfriend\Scripts\Activate.ps1
pip install -r D:\github\LMP-C01\requirements.txt
```

> 需要的关键包：`llama-index`、`langchain-openai`。

## 快速验证（Smoke Test）
```powershell
python D:\github\LMP-C01\LLM-Engineer-Course\examples\smoke_test.py
```
预期：
- DeepSeek 对话返回简要回答与流式输出。
- RAG 加载索引并给出简短答案。
- 打印 SiliconFlow Embeddings 的余弦相似度。

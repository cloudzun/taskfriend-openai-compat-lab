# Smoke Test Results — DeepSeek Chat + SiliconFlow Embeddings

日期：2025-12-18（Windows, PowerShell）

## 环境与前置
- 虚拟环境：`D:\github\LMP-C01\taskfriend`（Python 3.12）
- 关键依赖：
  - `llama-index-embeddings-langchain==0.1.2`
  - `llama-index-core==0.10.68.post1`
  - `langchain_openai==0.1.25`
  - `openai==1.105.0`
- Key.json 已配置并由 `config/load_key.py` 加载：
  - Chat：DeepSeek — `OAI_COMPAT_CHAT_BASE_URL=https://api.deepseek.com/v1`，`OAI_COMPAT_CHAT_MODEL=deepseek-chat`
  - Embeddings：SiliconFlow — `OAI_COMPAT_EMBED_BASE_URL=https://api.siliconflow.cn/v1`，`OAI_COMPAT_EMBED_MODEL=BAAI/bge-m3`

## 运行命令
```powershell
D:\github\LMP-C01\taskfriend\Scripts\Activate.ps1
pip install -r D:\github\LMP-C01\requirements.txt
python D:\github\LMP-C01\LLM-Engineer-Course\examples\smoke_test.py
```

## 摘要结果
- Chat（非流式）：返回一句话目标说明（示例片段）
  - “TaskFriend 的核心目标是帮助用户高效管理任务，通过智能协作提升个人与团队生产力。”
- Chat（流式）：返回 3 条效率提升建议（要点）
  - 任务优先级管理（四象限/艾森豪威尔）
  - 时间块与休息节奏（番茄法/深度工作段）
  - 工具自动化与流程简化（模板化、Zapier 等）
- RAG：索引加载成功（`knowledge_base/taskfriend`），查询执行通过（`similarity_top_k=2`）
- Embeddings（SiliconFlow）：余弦相似度示例值 `0.2306`

> 注：RAG 的答案文本在部分终端输出中可能被截断；可使用下方“专用命令”获取完整答案与来源摘要。

## 专用命令（单独验证）
- 打印 RAG 答案与来源摘要：
```powershell
D:\github\LMP-C01\taskfriend\Scripts\Activate.ps1
Set-Location D:\github\LMP-C01\LLM-Engineer-Course
python -c "from config.load_key import load_key; load_key(confirmation=False); import os,sys; sys.path.insert(0, os.getcwd()); from taskfriend import rag; idx=rag.load_index(); eng=rag.query_engine(idx, streaming=False); ans=eng.query('TaskFriend 如何帮助缓解任务过载？'); print('[RAG Answer]\n', str(getattr(ans,'response',ans))[:600]); src=getattr(ans,'source_nodes',[]); print('\n[RAG Source Count]\n', len(src)); print('\n[RAG Sources Preview]\n', [n.get_content()[:180] for n in src])"
```
- 仅计算 SiliconFlow Embeddings 的相似度：
```powershell
D:\github\LMP-C01\taskfriend\Scripts\Activate.ps1
Set-Location D:\github\LMP-C01\LLM-Engineer-Course
python -c "from config.load_key import load_key; load_key(confirmation=False); import os; from langchain_openai import OpenAIEmbeddings; k=os.getenv('OAI_COMPAT_EMBED_API_KEY'); b=os.getenv('OAI_COMPAT_EMBED_BASE_URL'); m=os.getenv('OAI_COMPAT_EMBED_MODEL','BAAI/bge-m3'); emb=OpenAIEmbeddings(model=m, api_key=k, base_url=b); a='TaskFriend 通过明确优先级与行动计划来减少任务过载。'; c='该系统帮助你聚焦最重要任务并制定可执行步骤。'; import numpy as np; va=emb.embed_query(a); vb=emb.embed_query(c); print('Cosine:', float(np.dot(va,vb)/(np.linalg.norm(va)*np.linalg.norm(vb))))"
```

## 运行细节（样例片段）
- Chat（非流式）示例片段：
  - “TaskFriend 的核心目标是帮助用户高效管理任务，通过智能协作提升个人与团队生产力。 …”
- Chat（流式）示例片段：
  - “1. 任务优先级管理 … 2. 专注时间块与休息节奏 … 3. 工具自动化与流程简化 …”
- RAG：
  - 输出：`✅ Index loaded from knowledge_base/taskfriend`
  - 查询：`TaskFriend 如何帮助缓解任务过载？`
  - 说明：答案对象可通过 `str(response)` 与 `response.source_nodes` 获取文本与来源。
- Embeddings：
  - 余弦相似度：`0.2306`

## 故障排查
- “Embeddings not configured” 或 RAG 加载后查询报错：
  - 检查 Key.json 是否配置 `OAI_COMPAT_EMBED_BASE_URL`、`OAI_COMPAT_EMBED_API_KEY`、`OAI_COMPAT_EMBED_MODEL`。
  - 确认 `llama-index-embeddings-langchain==0.1.2` 已安装。
- 依赖冲突（pip backtracking 时间长或版本不匹配）：
  - 保持 `llama-index-core` 在 `0.10.x`，并将 `embeddings-langchain` 固定到 `0.1.2`。
- DeepSeek 或 SiliconFlow 鉴权失败：
  - 确认 `OAI_COMPAT_CHAT_API_KEY` 与 `OAI_COMPAT_EMBED_API_KEY` 正确；在 CI/终端中避免泄露完整密钥。

---
以上为最小冒烟测试的可复现结果与命令。课程 Notebook 建议在前两格加载 Key.json 并打印关键变量，确保学员一键切换到 OpenAI 兼容提供方。

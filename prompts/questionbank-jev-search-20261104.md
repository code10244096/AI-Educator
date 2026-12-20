# 题库搜索接入 Jev 语义分类（2026-11-04）

你是本仓库的资深后端/全栈工程师。请直接修改 `E:\AI-Educator`，不要改服务器，不要提交 git；实现完成后列出修改文件和本地验证结果。

## 已验证事实

- 现有模型代理 `settings.LLM.base_url` 已列出 `jev-latest` / `jev-1.13.0`。
- Jev 不能走 `/chat/completions`（已实测 404），必须 POST `{base_url}/systemone`。
- 已实测成功请求：Authorization 用现有 `settings.LLM.api_key`；body 为 `{model:"jev-latest", state, questions}`；响应含 `answers` 和 `usage.input_tokens/output_tokens`。
- 3 组真实题库实验（每次 50 个候选、每候选一个 `noul` 问题）证明排序有效，约 12k input tokens / 次。
- 项目根目录的 `jev.py` 只是历史 JSON 清洗脚本，和 Jev 模型无关；不要改它。

## 目标

把 `POST /api/questionbank/search` 从“关键词 LIKE 直接出结果”升级为：

1. 先用现有 SQL 召回一批候选（可以仍是 LIKE/同义词/二字组，只负责召回，不负责最终排序）；
2. 再调用 Jev 原生 systemone 接口，对候选逐题做语义相关度判断；
3. 按 Jev `noul` 概率重排并返回；
4. 每次成功/失败都写入现有 `api_calls.jsonl` 用量日志，feature 固定为 `questionbank_search`；
5. Jev 故障或低相关时无损降级到现有三级 LIKE 搜索。

## 具体实现要求

### 1. 新增后端模块

新增 `backend/jev_client.py`（或命名更贴切的模块），要求：

- 使用现有 `settings.LLM.api_key` 与 `settings.LLM.base_url`，请求 `{base_url.rstrip('/')}/systemone`。
- 默认模型从环境变量 `JEV_MODEL` 读取，缺省 `jev-latest`。
- 提供异步方法：输入搜索词、学科、学段、候选题列表；输出按相关度排序的候选及分数。
- 每个候选构造一个 `noul` 问题：
  - instructions 中包含候选 ID、题干预览（建议最多 220 字符）、知识点（最多 5 个）和搜索意图；
  - criteria.true：题目考查的知识点、方法或问题情境与搜索意图直接相关；
  - criteria.false：只是同学科或主题相近，但没有考查用户要搜索的内容。
- 单次候选数量默认 50，可用 `JEV_SEARCH_CANDIDATE_LIMIT` 覆盖，并做安全上限。
- 请求超时默认 60 秒，可用 `JEV_SEARCH_TIMEOUT` 覆盖。
- 成功响应中把每个候选的 `answers[q_<id>].noul` 作为 relevance，按降序排序。
- 代码结构要便于测试：允许注入 `httpx.AsyncClient` 或使用 transport 替换。

### 2. 每次调用都记录用量

复用 `llm.call_logger.CallLogger`，不要新建统计体系：

- `call_id`/`task_id` 使用 UUID，feature 固定 `questionbank_search`；
- 成功记录：实际返回模型（如 `jev-1.14.0`）、elapsed、usage 映射为：
  - `prompt_tokens = usage.input_tokens`
  - `completion_tokens = usage.output_tokens`
  - `total_tokens = input + output`
  - `reasoning_tokens = 0`
- 失败也要记录一行，usage 全 0，error 带 HTTP 状态/异常摘要；
- 调用前执行 `trial_quota.before_call(teacher_id)`，成功后执行 `trial_quota.add_tokens(teacher_id,total_tokens)`；
- task_meta 至少带 `teacher_id`、`subject`、`education_level`、`keyword`、`candidate_count`；
- 日志 request 不要写完整题干，只写查询、候选数量、候选 ID 列表等轻量信息，避免日志膨胀。

### 3. 题库搜索接口集成

修改 `backend/routers/questionbank.py`：

- 保留现有返回兼容字段 `results` 和 `fuzzy`，新增 `semantic`（布尔）和可选 `matched_count`。
- 非空 keyword 默认走语义搜索：
  1. 召回候选：沿用现有同义词/词间 OR/二字组思路收集最多 `JEV_SEARCH_CANDIDATE_LIMIT` 条，按 subject/education_level 限定；
  2. 调 Jev 重排；
  3. relevance 阈值建议 0.30；低于阈值可视为无高质量语义结果；
  4. 返回前端请求的 `limit`，并支持 `offset` 分页。
- 增加进程内 TTL 缓存（建议 10 分钟、LRU 上限约 256 项），key 至少包含规范化 keyword/subject/education_level；翻页和重复搜索不要重复消耗 Jev。
- Jev 抛错、未配置 key、响应格式异常、或候选无 >= 阈值结果时，完整回退到现有三级 LIKE 搜索，接口仍 200，并返回 `semantic:false`。
- 为记录 teacher_id，在 search handler 注入 `current_user`（路由外层已有认证，不会破坏权限）。
- 空 keyword 仍走原列表逻辑，不调用模型。
- 不要破坏现有 `SEARCH_MAX_LIMIT=50`、offset 上限、以及现有模糊搜索测试。

### 4. 用量统计归类

修改 `backend/usage_stats.py`：

- `MODULE_ORDER` 增加 `questionbank`（建议放在 grade/lessonplan 后）；
- `classify_module()` 把 feature `questionbank_search` / `questionbank` 归为 `questionbank`；
- 保持现有 notebook 逻辑不受影响。

修改 `frontend/src/pages/UsageStats.jsx`：

- `FEATURE_LABELS.questionbank_search = '题库搜索'`；
- `MODULES` 增加 `{ id:'questionbank', label:'题库搜索', always:true }`；
- 若页面存在模块筛选/汇总固定列表，一并适配，别让新模块落到“其他”。

### 5. 前端体验

修改 `frontend/src/pages/BankBrowse.jsx`（小幅即可）：

- 当响应 `semantic=true` 且结果非空，在结果区显示“已按语义理解排序”的轻提示；
- 当 `semantic=false` 且 fuzzy=true，保留现有模糊匹配提示；
- 搜索框 placeholder 可微调为支持自然语义，但不要大改 UI。

### 6. 测试要求

新增或更新 pytest（不要访问真实网络）：

1. Jev client 单元测试：用 `httpx.MockTransport` 模拟成功，验证 request URL 是 `/systemone`、feature 日志、`input/output→prompt/completion/total` 映射、结果排序。
2. Jev client 失败测试：非 2xx 会记录失败日志并抛出业务可识别异常。
3. 接口测试：插入若干题，mock Jev 返回固定分数，验证 `/api/questionbank/search` 返回 `semantic:true`、排序正确、响应兼容旧字段。
4. 降级测试：mock Jev 抛错，现有 LIKE 搜索仍返回结果且 `semantic:false`，并有一条失败日志。
5. 缓存测试：相同查询短时间重复请求只产生一次 Jev 调用（可通过 mock 调用计数验证）。
6. usage_stats 测试：`questionbank_search` 归入 `questionbank` 模块。
7. 运行相关测试并保证通过；至少运行：
   - `pytest backend/tests/test_questionbank_notebook.py`
   - `pytest backend/tests/test_questionbank_perf.py`
   - `pytest backend/tests/test_usage_stats.py`
   - 你新增的 Jev 测试文件

### 7. 代码与文档约束

- 遵循现有代码风格，不做无关重构。
- 不提交 git，不推送，不部署。
- 如涉及配置，补充到 `backend/AI_MODEL_CONFIG.md` 或合适 README，说明环境变量及默认值；不要写入真实 key。
- 最终回复：列出修改文件、测试结果、仍需人工验收的真实 Jev 调用点。

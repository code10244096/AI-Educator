# Cursor 任务书 task-11：修复 QA 走查发现的 6 个问题

> 背景：E:\AI-Educator「AI 教学助手」，backend/ FastAPI，frontend/ React。刚完成的 QA 走查（docs/cursor-tasks/task-10-qa-walkthrough.md 的完整报告在 cursor 会话日志里，下面已摘录所需信息）发现 6 个问题，按优先级修复。
> **约束**：不要 git commit；本次只有你一个 agent 在改代码，可动任何文件；测试用 `py -m pytest`（后端）、`npm run build`（前端）。

## 问题清单

### 1.【高】教案生成学科被档案锁死，非数学课题会被写成数学课
- 现象：教案页没有"本次学科"选择，跟设置里的任教学科走；`backend/ai_client.py` 约 389-414 行 prompt 写死"内容必须是{档案学科}或数学"。档案是数学时，课题填"秋天的雨"也会被写成数学课。
- 修法：教案页加"本次学科"下拉（默认取档案学科，可改选语文/英语/科学/数学），随请求传给后端；prompt 用所选学科，删掉"或数学"兜底话术。批改页已有"本次学科"下拉，参照它的交互。

### 2.【中】用量统计页"最近调用记录"不受自定义时间段过滤
- 现象：`frontend/src/pages/UsageStats.jsx` 约 306-308 行，`getCalls({ limit: 500 })` 不传 since/until，选时间段后表格仍混入区间外记录。
- 修法：传当前生效的时间段参数（注意区分草稿与已应用条件，参照同页 customFrom/appliedCustom 的现有逻辑）。

### 3.【中】待复核作业在班级看板显示为 0 分
- 现象：AI 没把握时全标 needs_review，入库 score=0；批改完成页显示"待复核"，但作业详情/预警名单按数字分展示成 0 分。
- 涉及：`backend/jobs.py` compute_score 与入库逻辑、`frontend/src/pages/HomeworkDetail.jsx` 的 isGraded 判断（只看 score != null，不看 score_pending 类标志）。
- 修法：找出作业/提交的状态字段（先读 models.py 相关列和批改链路），凡"待复核"状态在班级看板、作业详情、预警名单统一显示"待复核"而不是 0 分。不要改 score 数值语义，只改展示与判断。

### 4.【中】/bank 题库搜索后不能翻页
- 现象：`frontend/src/pages/BankBrowse.jsx` 的 goNext 在 appliedKeyword 存在时直接 return，只能看前 20 条。
- 修法：搜索场景支持翻页（后端搜索接口已支持 offset/limit；offset 超 10000 会截断，前端到顶要提示"结果过多，请细化筛选"）。

### 5.【低】App.jsx 注释自相矛盾
- "题库页面已下线（R1-004）"的注释 vs 新增的 /bank 题库浏览。清理注释与旧 /questionbank 重定向的说明。

### 6.【低】变式题 prompt 强制 LaTeX，不适合语文/英语
- `backend/ai_client.py` 变式相关 prompt 强制 LaTeX 格式。按"本次学科"区分：数学保留 LaTeX 要求，语文/英语/科学去掉或改为"格式自然"。

## 验证（必须贴输出）
1. `cd E:\AI-Educator\backend && py -m pytest tests --ignore=tests/acceptance -q` 不新增失败（基线 287 passed）
2. `cd E:\AI-Educator\frontend && npm run build` 通过
3. 新增/更新的测试：教案学科参数传递、用量页时间参数、待复核展示判断至少各 1 条

## 最终回复格式
6 个问题各自的修法（文件:行）、新增测试清单、两组验证输出、未修的原因（如有）。

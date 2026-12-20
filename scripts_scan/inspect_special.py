# -*- coding: utf-8 -*-
"""个案修复：
1) 8年级-tal q13: 选项/答案缺反斜杠与定界符的 frac
2) 未分年级-tal q120: \sqrt 1] 异常形态（先打印核对）
"""
import json, sys, io
from pathlib import Path
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

fp8 = Path(r"E:\AI-Educator\dataset\题库\初中\数学\8年级-tal.json")
data = json.load(open(fp8, encoding="utf-8"))
qs = data if isinstance(data, list) else data.get("questions", [])
q13 = qs[13]
print("=== q13 question_text 原文 ===")
print(q13["question_text"])
print("=== q13 answer 原文 ===")
print(q13["answer"])
print("=== q408 answer（同文件样式参考） ===")
print(qs[408]["answer"])

fp0 = Path(r"E:\AI-Educator\dataset\题库\小学\数学\未分年级-tal.json")
d0 = json.load(open(fp0, encoding="utf-8"))
q0 = (d0 if isinstance(d0, list) else d0.get("questions", []))[120]
print("=== 未分年级 q120 question_text ===")
print(q0["question_text"][:600])
print("=== q120 solution ===")
print(str(q0.get("solution"))[:300])

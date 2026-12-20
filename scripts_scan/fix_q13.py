# -*- coding: utf-8 -*-
"""个案修复：8年级-tal q13 选项/答案的 frac 缺反斜杠与定界符"""
import json, sys, io
from pathlib import Path
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

fp = Path(r"E:\AI-Educator\dataset\题库\初中\数学\8年级-tal.json")
data = json.load(open(fp, encoding="utf-8"))
qs = data if isinstance(data, list) else data.get("questions", [])
q13 = qs[13]

old_q = q13["question_text"]
new_q = old_q.replace("A. frac{1},{2}$$\nB. frac{1}{4}$$\nC. frac{1},{8}$$\nD. frac{1}{16}$$",
                      "A. $$\\frac{1}{2}$$\nB. $$\\frac{1}{4}$$\nC. $$\\frac{1}{8}$$\nD. $$\\frac{1}{16}$$")
assert new_q != old_q, "question_text 替换未命中"
q13["question_text"] = new_q

old_a = q13["answer"]
new_a = old_a.replace("C. frac{1},{8}$$", "C. \\frac{1}{8}$$")
assert new_a != old_a, "answer 替换未命中"
q13["answer"] = new_a

with open(fp, "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
print("q13 修复完成")
print("新 question_text 尾部:", new_q[-120:].replace(chr(10), ' | '))
print("新 answer:", new_a)

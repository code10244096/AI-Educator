# -*- coding: utf-8 -*-
"""统计 `},{` 在数学段内/外的分布，验证修复算法可行性"""
import json, re, sys, io
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

ROOTS = [
    Path(r"E:\AI-Educator\dataset\题库\小学\数学"),
    Path(r"E:\AI-Educator\dataset\题库\初中\数学"),
    Path(r"E:\AI-Educator\dataset\题库\高中\数学"),
]
TEXT_FIELDS = ["question_text", "answer", "solution", "options", "analysis", "解析", "题目", "答案"]

def iter_questions(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, list):
        return data
    for key in ("questions", "data", "items", "题目"):
        if isinstance(data, dict) and key in data and isinstance(data[key], list):
            return data[key]
    return [data] if isinstance(data, dict) else []

def get_texts(q):
    out = []
    if not isinstance(q, dict):
        return out
    for k in TEXT_FIELDS:
        v = q.get(k)
        if isinstance(v, str):
            out.append((k, v))
        elif isinstance(v, list):
            out.append((k, json.dumps(v, ensure_ascii=False)))
    return out

def balance_ok(s):
    depth = 0
    i = 0
    while i < len(s):
        ch = s[i]
        if ch == "\\":
            i += 2
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth < 0:
                return False
        i += 1
    return depth == 0

inside = outside = 0
outside_samples = []
odd_dollar_fields = 0
both_balance = only_a = only_b = neither = 0
for root in ROOTS:
    for fp in sorted(root.glob("*.json")):
        if fp.stat().st_size < 200:
            continue
        for q in iter_questions(fp):
            for field, t in get_texts(q):
                parts = t.split("$$")
                if len(parts) % 2 == 0 and t.count("$$") > 0:
                    odd_dollar_fields += 1
                # 数学段 = 奇数索引段
                for idx, seg in enumerate(parts):
                    n = seg.count("},{")
                    if idx % 2 == 1:
                        inside += n
                    elif n:
                        outside += n
                        if len(outside_samples) < 15:
                            p = seg.find("},{")
                            outside_samples.append((fp.name, field, seg[max(0,p-50):p+50]))
                # 验证算法
                for idx, seg in enumerate(parts):
                    if idx % 2 == 1 and "},{" in seg:
                        a = seg.replace("},{", "}{")
                        b = seg.replace("},{", "")
                        okA, okB = balance_ok(a), balance_ok(b)
                        if okA and okB: both_balance += 1
                        elif okA: only_a += 1
                        elif okB: only_b += 1
                        else: neither += 1

print(f"`}},{{` 出现在数学段内: {inside}")
print(f"`}},{{` 出现在数学段外: {outside}")
for s in outside_samples:
    print("  ", s[0], s[1], "|", s[2])
print(f"$$ 成对但有奇数问题的字段数: {odd_dollar_fields}")
print(f"算法验证: A&B平衡={both_balance} 仅A={only_a} 仅B={only_b} 都不平衡={neither}")

# -*- coding: utf-8 -*-
"""抽样：输出各类问题的完整上下文供人工核对"""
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
    with open(path, encoding='utf-8') as f:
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

def context(t, pos, w=90):
    s = max(0, pos - w); e = min(len(t), pos + w)
    return t[s:e].replace("\n", " ")

def main():
    which = sys.argv[1]
    for root in ROOTS:
        for fp in sorted(root.glob("*.json")):
            if fp.name == "未分年级-ape210k.json":
                continue
            try:
                qs = iter_questions(fp)
            except Exception:
                continue
            for qi, q in enumerate(qs):
                for field, t in get_texts(q):
                    if which == "frac":
                        for m in re.finditer(r"\\frac\{[^}]*\},\{", t):
                            print(f"== {fp.name} q{qi} {field} @{m.start()}")
                            print("   ", context(t, m.start()))
                    elif which == "sqrt":
                        for m in re.finditer(r"\\sqrt\{[^}]*\},\{[^}]*\}", t):
                            print(f"== {fp.name} q{qi} {field} @{m.start()}")
                            print("   ", context(t, m.start()))
                    elif which == "html":
                        for m in re.finditer(r"<(br|p|div|span|sup|sub|b|i|u|em|strong|table|tr|td|li|ul|ol)[\s>/]", t):
                            print(f"== {fp.name} q{qi} {field} @{m.start()}: <{m.group(1)}>")
                            print("   ", context(t, m.start()))
                    elif which == "dollar":
                        if len(re.findall(r"\$\$", t)) % 2 != 0:
                            print(f"== {fp.name} q{qi} {field}: $$ count={len(re.findall(chr(36)*2, t))}")
                            print("   ", t[:400].replace("\n", " "))
                    elif which == "leftright":
                        nl = len(re.findall(r"\\left", t)); nr = len(re.findall(r"\\right", t))
                        if nl != nr:
                            print(f"== {fp.name} q{qi} {field}: left={nl} right={nr}")
                            print("   ", t[:400].replace("\n", " "))
                    elif which == "sqroot":
                        for m in re.finditer(r"\\sqrt\b(?!\s*\{)", t):
                            seg = t[m.start():m.start()+12]
                            if seg.startswith("\\sqrt["):
                                continue
                            print(f"== {fp.name} q{qi} {field}: {seg!r}")

if __name__ == "__main__":
    main()

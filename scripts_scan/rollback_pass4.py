# -*- coding: utf-8 -*-
"""回滚第四遍：在当前数据所有 `}}{{X}^{` 形态的 junction 重新插入逗号，恢复为 `}},{{X}^{`"""
import json, re, sys, io
from pathlib import Path
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
APPLY = "--apply" in sys.argv
ROOTS = [Path(r"E:\AI-Educator\dataset\题库\小学\数学"), Path(r"E:\AI-Educator\dataset\题库\初中\数学"), Path(r"E:\AI-Educator\dataset\题库\高中\数学")]
TF = ["question_text","answer","solution","options"]
PAT = re.compile(r"(\}\{)\{(\\\?[a-zA-Z][^{}]*\}\^\{)")

def locate_qs(data):
    if isinstance(data, list): return data
    for k in ("questions","data","items","题目"):
        if isinstance(data, dict) and k in data and isinstance(data[k], list): return data[k]
    return [data]

def get_items(q):
    items = []
    if not isinstance(q, dict): return items
    for k in TF:
        if k not in q: continue
        v = q[k]
        if isinstance(v, str): items.append((q, k, v))
        elif isinstance(v, list):
            for i, e in enumerate(v):
                if isinstance(e, str): items.append((v, i, e))
    return items

def main():
    total = 0
    touched = []
    for root in ROOTS:
        for fp in sorted(root.glob("*.json")):
            if fp.stat().st_size < 200: continue
            data = json.load(open(fp, encoding="utf-8"))
            dirty = False
            for q in locate_qs(data):
                for container, key, val in get_items(q):
                    ms = list(PAT.finditer(val))
                    if not ms: continue
                    new = PAT.sub(lambda m: m.group(1) + ",{" + m.group(2), val)
                    container[key] = new
                    total += len(ms)
                    dirty = True
            if dirty:
                touched.append(fp.name)
                if APPLY:
                    with open(fp, "w", encoding="utf-8") as f:
                        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"模式: {'APPLY' if APPLY else 'DRY-RUN'}  回滚数: {total}  涉及文件: {len(touched)}")

if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""第四遍：右邻为幂因子 {{X}^{...}} 的 `},{` 删除逗号
覆盖：{{a}_{0}},{{x}^{10}} -> {{a}_{0}}{{x}^{10}} 等 系数×幂 / 因子×幂 乘积
不触碰：{{a}_{1}},{{a}_{2}} 列表（右邻无 ^{）
"""
import json, re, sys, io
from pathlib import Path
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
APPLY = "--apply" in sys.argv
ROOTS = [Path(r"E:\AI-Educator\dataset\题库\小学\数学"), Path(r"E:\AI-Educator\dataset\题库\初中\数学"), Path(r"E:\AI-Educator\dataset\题库\高中\数学")]
TF = ["question_text","answer","solution","options"]
PAT = re.compile(r"(\}\}),\{(\{\\?[a-zA-Z][^{}]*\}\^\{)")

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
    samples = []
    for root in ROOTS:
        for fp in sorted(root.glob("*.json")):
            if fp.stat().st_size < 200: continue
            data = json.load(open(fp, encoding="utf-8"))
            dirty = False
            for q in locate_qs(data):
                for container, key, val in get_items(q):
                    ms = list(PAT.finditer(val))
                    if not ms: continue
                    for m in ms[:3]:
                        if len(samples) < 12:
                            samples.append(f"{fp.name}: {val[max(0,m.start()-45):m.end()+20]}".replace(chr(10),' '))
                    new = PAT.sub(lambda m: m.group(1) + "{" + m.group(2), val)
                    container[key] = new
                    total += len(ms)
                    dirty = True
            if dirty and APPLY:
                json.dump(data, open(fp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"模式: {'APPLY' if APPLY else 'DRY-RUN'}  修复数: {total}")
    for s in samples:
        print("  ", s)

if __name__ == "__main__":
    main()

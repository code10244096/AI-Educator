# -*- coding: utf-8 -*-
"""按 junction 前导字符分类统计残留的 `},{`"""
import json, re, sys, io
from collections import Counter
from pathlib import Path
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOTS = [Path(r"E:\AI-Educator\dataset\题库\小学\数学"), Path(r"E:\AI-Educator\dataset\题库\初中\数学"), Path(r"E:\AI-Educator\dataset\题库\高中\数学")]
TF = ["question_text","answer","solution","options"]
def iterq(p):
    d = json.load(open(p, encoding="utf-8"))
    if isinstance(d, list): return d
    for k in ("questions","data","items","题目"):
        if isinstance(d, dict) and k in d and isinstance(d[k], list): return d[k]
    return [d] if isinstance(d, dict) else []
def texts(q):
    out=[]
    if not isinstance(q, dict): return out
    for k in TF:
        v=q.get(k)
        if isinstance(v,str): out.append((k,v))
        elif isinstance(v,list):
            for e in v:
                if isinstance(e,str): out.append((k,e))
    return out
def prechar(seg, p):
    depth = 0; i = p - 1
    while i >= 0:
        ch = seg[i]
        if ch == "}": depth += 1
        elif ch == "{":
            if depth == 0:
                return seg[i-1] if i >= 1 else ""
            depth -= 1
        i -= 1
    return None
cnt = Counter()
samples = {}
for root in ROOTS:
    for fp in sorted(root.glob("*.json")):
        if fp.stat().st_size < 200: continue
        for qi,q in enumerate(iterq(fp)):
            for k,t in texts(q):
                parts = t.split("$$")
                segs = [parts[i] for i in range(1, len(parts), 2)]
                segs += [m.group(0) for i in range(0, len(parts), 2) for m in re.finditer(r"\$[^$]+\$", parts[i])]
                for seg in segs:
                    for m in re.finditer(r"\},\{", seg):
                        pc = prechar(seg, m.start())
                        key = repr(pc)
                        cnt[key] += 1
                        if key not in samples:
                            s=max(0,m.start()-60)
                            samples[key] = f"{fp.name} q{qi} {k}: {seg[s:m.start()+40]}".replace(chr(10),' ')
print("前导字符分布:")
for k, v in cnt.most_common():
    print(f"  {k}: {v}")
    print("     ", samples[k][:150])

# -*- coding: utf-8 -*-
"""扫描当前数据中的 `}}{{` 连写（疑似误修的合法逗号）和残留 `},{`"""
import json, re, sys, io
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
n_dbl = n_comma = 0
dbl_samples = []
for root in ROOTS:
    for fp in sorted(root.glob("*.json")):
        if fp.stat().st_size < 200: continue
        for qi,q in enumerate(iterq(fp)):
            for k,t in texts(q):
                for m in re.finditer(r"\}\}\{\{", t):
                    n_dbl += 1
                    if len(dbl_samples) < 40:
                        s=max(0,m.start()-70)
                        dbl_samples.append(f"{fp.name} q{qi} {k}: {t[s:m.start()+50]}".replace(chr(10),' '))
                n_comma += t.count("},{")
print(f"`}}{{{{` 连写数: {n_dbl}   残留 `}},{{`: {n_comma}")
for s in dbl_samples:
    print("  ", s)

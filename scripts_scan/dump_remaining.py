# -*- coding: utf-8 -*-
"""导出当前所有残留的 `},{` 及其上下文"""
import json, sys, io, re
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
n=0
for root in ROOTS:
    for fp in sorted(root.glob("*.json")):
        if fp.stat().st_size < 200: continue
        for qi,q in enumerate(iterq(fp)):
            for k,t in texts(q):
                for m in re.finditer(r"\},\{", t):
                    n+=1
                    s=max(0,m.start()-80)
                    print(f"-- {fp.name} q{qi} {k} @{m.start()}: {t[s:m.start()+80]}".replace(chr(10),' '))
print("TOTAL:", n)

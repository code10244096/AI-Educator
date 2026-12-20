# -*- coding: utf-8 -*-
import json, re, sys, io
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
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
c_leftbrace=c_rightbrace=c_opt=0
samples=[]
for root in ROOTS:
    for fp in sorted(root.glob("*.json")):
        if fp.stat().st_size < 200: continue
        for q in iterq(fp):
            for k,t in texts(q):
                c_leftbrace += len(re.findall(r"\\left\s\{", t))
                c_rightbrace += len(re.findall(r"\\right\s\}", t))
                for m in re.finditer(r"frac\{[^}]*\},\{[^}]*\}\$\$", t):
                    pre = t[max(0,m.start()-12):m.start()]
                    if "\\" not in pre[-8:]:
                        c_opt += 1
                        if len(samples)<10: samples.append((fp.name, k, pre+m.group(0)))
print("left+brace:", c_leftbrace, " right+brace:", c_rightbrace, " mangled-frac-no-backslash:", c_opt)
for s in samples: print("  ", s[0], s[1], "|", s[2].replace(chr(10)," "))

# -*- coding: utf-8 -*-
import json, re, sys, io
from pathlib import Path
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
ROOTS = [Path(r"E:\AI-Educator\dataset\题库\小学\数学"), Path(r"E:\AI-Educator\dataset\题库\初中\数学"), Path(r"E:\AI-Educator\dataset\题库\高中\数学")]
TF = ["question_text","answer","solution","options"]
pat = re.compile(r"\^\{[^{}]{0,20}\},\{")
seen = 0
for root in ROOTS:
    for fp in sorted(root.glob("*.json")):
        if fp.stat().st_size < 200: continue
        d = json.load(open(fp, encoding="utf-8"))
        qs = d if isinstance(d, list) else d.get("questions", [d])
        for q in qs:
            if not isinstance(q, dict): continue
            for k in TF:
                v = q.get(k)
                if not isinstance(v, str): continue
                for m in pat.finditer(v):
                    seen += 1
                    if seen <= 15:
                        print(fp.name, "|", v[max(0,m.start()-40):m.end()+25].replace(chr(10),' '))
print("TOTAL ^...{X},{ :", seen)

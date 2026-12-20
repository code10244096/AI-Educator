# -*- coding: utf-8 -*-
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, r"E:\AI-Educator\scripts_scan")
import importlib.util
spec = importlib.util.spec_from_file_location("fb", r"E:\AI-Educator\scripts_scan\fix_braces.py")
fb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fb)

seg = "{{k}_{OA}},{{k}_{OB}}=\\sqrt{3}"
a = seg.replace("},{", "}{"); b = seg.replace("},{", "")
print("A:", repr(a), fb.balance_ok(a))
print("B:", repr(b), fb.balance_ok(b))

# 找真实数据中 B 决策的样本
import json, re
from pathlib import Path
ROOTS = fb.ROOTS
for root in ROOTS:
    for fp in sorted(root.glob("*.json")):
        if fp.stat().st_size < 200: continue
        for q in fb.iter_questions(fp):
            for container, key, val in fb.get_text_items(q):
                for idx, s in enumerate(val.split("$$")):
                    if idx % 2 == 1 and "},{" in s:
                        aa = s.replace("},{", "}{"); bb = s.replace("},{", "")
                        okA, okB = fb.balance_ok(aa), fb.balance_ok(bb)
                        if not okA and okB:
                            print("B-only:", fp.name, "|", s[:120])

# -*- coding: utf-8 -*-
import json, re, sys, io
from pathlib import Path
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
sys.path.insert(0, r"E:\AI-Educator\scripts_scan")
import importlib.util
spec = importlib.util.spec_from_file_location("fb", r"E:\AI-Educator\scripts_scan\fix_braces.py")
fb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fb)

cases = [
    r"A=\left { {{a}_{1}},{{a}_{2}},\cdots ,{{a}_{100}} \right }",
    r"\left { {{u}_{1}},{{u}_{2}},{{u}_{3}} \right }",
    r"\left { x\left\textbar{},{{x}^{2}}-ax-4\leqslant 0 \right. \right }",
    r"\left { \left( x,  y \right)\left\textbar{},{{\log }_{2}}\left( 1+{{x}^{2}}+{{y}^{2}} \right)\leqslant 1+{{\log }_{2}}\left( x+y \right) \right. \right }",
    r"\leq\log_{2014},{\frac{\left\lfloor x\right\rfloor+1}{\left\lfloor x\right\rfloor}}",
    r"\text{ } ! ! { ! !\text{ }\begin{array},{*{35},{l}} x+2,x\textless{} 0     0,x=0     x-2,x\textgreater0     \end{array}\text{ }",
    r"\left. \begin{matrix},{{S}_{m}}=\frac{m}{2}({{a}_{1}}+{{a}_{m}})\textgreater0\Leftrightarrow {{a}_{1}}+{{a}_{m}}\textgreater0    {{S}_{m+1}}=\frac{m+1}{2}({{a}_{1}}+{{a}_{m+1}})\textless{}0\Leftrightarrow {{a}_{1}}+{{a}_{m+1}}\textless{}0   \end{matrix} \right }",
]
for seg in cases:
    a = seg.replace("},{", "}{"); b = seg.replace("},{", "")
    print("=" * 100)
    print("SEG:", seg[:110])
    print("A ok:", fb.balance_ok(a), "| B ok:", fb.balance_ok(b))
    print("A:", a[:110])
    print("B:", b[:110])

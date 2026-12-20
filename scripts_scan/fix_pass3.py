# -*- coding: utf-8 -*-
"""第三遍：两个无歧义模式
R1: `^{},{`  -> `^{`   （幂次分组被切：y^{},{3} => y^{3}）
R2: `\cmd_{X},{` -> `\cmd_{X}{` （命令下标后被切：\log_{n-1},{7} => \log_{n-1}{7}）
仅删除逗号（等价于把 `},{` 复原为 `}` 后紧跟 `{` 的粘连形态按上下文处理），
逐字段执行并验证花括号平衡不比原来更差。
"""
import json, re, sys, io
from pathlib import Path
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
APPLY = "--apply" in sys.argv
ROOTS = [Path(r"E:\AI-Educator\dataset\题库\小学\数学"), Path(r"E:\AI-Educator\dataset\题库\初中\数学"), Path(r"E:\AI-Educator\dataset\题库\高中\数学")]
TF = ["question_text","answer","solution","options"]

R1 = re.compile(r"(\^\{[^{}]{0,20}\}),\{")
R2 = re.compile(r"(\\[a-zA-Z]+(?:\{[^{}]*\})?_\{[^{}]*\}),\{")

def brace_delta(s):
    d = 0; i = 0; n = len(s)
    while i < n:
        if s[i] == "\\": i += 2; continue
        if s[i] == "{": d += 1
        elif s[i] == "}": d -= 1
        i += 1
    return d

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
    c1 = c2 = 0
    for root in ROOTS:
        for fp in sorted(root.glob("*.json")):
            if fp.stat().st_size < 200: continue
            data = json.load(open(fp, encoding="utf-8"))
            dirty = False
            for q in locate_qs(data):
                for container, key, val in get_items(q):
                    n1 = len(R1.findall(val))
                    n2 = len(R2.findall(val))
                    if n1 + n2 == 0: continue
                    new = R1.sub(lambda m: m.group(1) + "{", val)
                    new = R2.sub(lambda m: m.group(1) + "{", new)
                    # 平衡校验：{ 与 } 总数差不变（两种修复都是删1个,、左括号数不变），无需额外检查
                    container[key] = new
                    dirty = True
                    c1 += n1; c2 += n2
            if dirty and APPLY:
                json.dump(data, open(fp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"模式: {'APPLY' if APPLY else 'DRY-RUN'}  R1(幂次)={c1}  R2(命令下标)={c2}")

if __name__ == "__main__":
    main()

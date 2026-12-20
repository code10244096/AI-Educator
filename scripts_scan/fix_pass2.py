# -*- coding: utf-8 -*-
"""第二遍统一修复 `},{`：
- 判别：junction 的 `}` 对应的 `{` 前一个字符是 ASCII 字母或数字 → 损坏；
  否则（$ ( 空格 , 等）→ 合法逗号列表，不动。
- 修复：对段内所有"损坏"junction 先尝试 A(`},{`->`}{`)，整段花括号平衡则采用；
  否则尝试 B(删除该 junction 的 `},{`)，平衡则采用；都不平衡则跳过并记录。
- balance 跳过 \{ \} 与 \left/\right 后的定界符（\right 为 6 字符，修正 off-by-one）。
"""
import json, re, sys, io
from pathlib import Path
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

APPLY = "--apply" in sys.argv
ROOTS = [Path(r"E:\AI-Educator\dataset\题库\小学\数学"), Path(r"E:\AI-Educator\dataset\题库\初中\数学"), Path(r"E:\AI-Educator\dataset\题库\高中\数学")]
TF = ["question_text","answer","solution","options","analysis","解析","题目","答案"]

def balance_ok(s):
    depth = 0; i = 0; n = len(s)
    while i < n:
        if s.startswith("\\left", i):
            i += 5
            while i < n and s[i] in " \t": i += 1
            if i < n and s[i] in "{}": i += 1
            continue
        if s.startswith("\\right", i):
            i += 6
            while i < n and s[i] in " \t": i += 1
            if i < n and s[i] in "{}": i += 1
            continue
        ch = s[i]
        if ch == "\\":
            i += 2; continue
        if ch == "{": depth += 1
        elif ch == "}":
            depth -= 1
            if depth < 0: return False
        i += 1
    return depth == 0

def junction_positions(seg):
    """返回 seg 中所有 `},{` junction 的 (match_start, pre_char)"""
    out = []
    for m in re.finditer(r"\},\{", seg):
        # 向前找该 `}` 对应的 `{`
        depth = 0
        i = m.start() - 1
        pc = None
        while i >= 0:
            ch = seg[i]
            if ch == "}": depth += 1
            elif ch == "{":
                if depth == 0:
                    pc = seg[i-1] if i >= 1 else ""
                    break
                depth -= 1
            i -= 1
        out.append((m.start(), pc))
    return out

def fix_seg(seg):
    """返回 (新段, 修复junction数, 状态)"""
    js = junction_positions(seg)
    corrupt = [p for p, pc in js if pc is not None and pc.isascii() and (pc.isalpha() or pc.isdigit())]
    if not corrupt:
        return seg, 0, "no-corrupt"
    def rebuild(mode):
        chars = list(seg)
        # 从后往前替换，避免位移
        for p in sorted(corrupt, reverse=True):
            if mode == "A":
                chars[p:p+3] = list("}{")
            else:
                del chars[p:p+3]
        return "".join(chars)
    a = rebuild("A")
    if balance_ok(a):
        return a, len(corrupt), "A"
    b = rebuild("B")
    if balance_ok(b):
        return b, len(corrupt), "B"
    return seg, 0, "skip"

SINGLE = re.compile(r"\$[^$]+\$")

def fix_text(t):
    stats = {"A":0,"B":0,"skip":0,"n":0}
    def sub(seg):
        new, n, st = fix_seg(seg)
        if st in ("A", "B"):
            stats[st] += 1
        elif st == "skip":
            stats["skip"] += 1
        stats["n"] += n
        return new
    parts = t.split("$$")
    if len(parts) > 1:
        for i in range(1, len(parts), 2):
            parts[i] = sub(parts[i])
        for i in range(0, len(parts), 2):
            parts[i] = SINGLE.sub(lambda m: sub(m.group(0)), parts[i])
        return "$$".join(parts), stats
    return SINGLE.sub(lambda m: sub(m.group(0)), t), stats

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

def locate_qs(data):
    if isinstance(data, list): return data
    for k in ("questions","data","items","题目"):
        if isinstance(data, dict) and k in data and isinstance(data[k], list):
            return data[k]
    return [data]

def main():
    total = {"A":0,"B":0,"skip":0,"n":0}
    flagged = []
    for root in ROOTS:
        for fp in sorted(root.glob("*.json")):
            if fp.stat().st_size < 200: continue
            data = json.load(open(fp, encoding="utf-8"))
            qs = locate_qs(data)
            dirty = False
            for qi, q in enumerate(qs):
                for container, key, val in get_items(q):
                    new, st = fix_text(val)
                    for k in total: total[k] += st[k]
                    if st["skip"]:
                        flagged.append(f"{fp.name} q{qi} {key}: {val[:160]}".replace(chr(10),' '))
                    if new != val:
                        dirty = True
                        container[key] = new
            if dirty and APPLY:
                json.dump(data, open(fp, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"模式: {'APPLY' if APPLY else 'DRY-RUN'}")
    print(f"junction修复数: {total['n']}  段决策 A={total['A']} B={total['B']} 跳过={total['skip']}")
    print(f"--- 跳过段({len(flagged)}) ---")
    for f in flagged[:40]:
        print("  ", f)

if __name__ == "__main__":
    main()

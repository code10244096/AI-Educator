# -*- coding: utf-8 -*-
"""`},{` 切错修复脚本（dry-run / apply 两用）
原理：损坏 = 数学式内的 `}{` 被切成 `},{`。
对每个数学段（$$...$$ 优先，其次 $...$）尝试两种恢复：
  A: `},{` -> `}{`   B: `},{` -> ``(删除)
按花括号平衡（不中途为负且总和为0）判定；两者都平衡时优先 A；
两者都不平衡则跳过并记录，供人工处理。
"""
import json, re, sys, io, html as htmlmod
from pathlib import Path

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOTS = [
    Path(r"E:\AI-Educator\dataset\题库\小学\数学"),
    Path(r"E:\AI-Educator\dataset\题库\初中\数学"),
    Path(r"E:\AI-Educator\dataset\题库\高中\数学"),
]
TEXT_FIELDS = ["question_text", "answer", "solution", "options", "analysis", "解析", "题目", "答案"]
APPLY = "--apply" in sys.argv

def iter_questions(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, list):
        return data
    for key in ("questions", "data", "items", "题目"):
        if isinstance(data, dict) and key in data and isinstance(data[key], list):
            return data[key]
    return [data] if isinstance(data, dict) else []

def get_text_items(q):
    """返回可原位写回的 (container, key, value) 列表，兼容字符串与字符串列表"""
    items = []
    if not isinstance(q, dict):
        return items
    for k in TEXT_FIELDS:
        if k not in q:
            continue
        v = q[k]
        if isinstance(v, str):
            items.append((q, k, v))
        elif isinstance(v, list):
            for i, e in enumerate(v):
                if isinstance(e, str):
                    items.append((v, i, e))
    return items

def balance_ok(s):
    depth = 0; i = 0; n = len(s)
    while i < n:
        # \left / \right 后的空白+一个花括号是定界符，不计入分组
        if s.startswith("\\left", i) or s.startswith("\\right", i):
            i += 5
            while i < n and s[i] in " \t":
                i += 1
            if i < n and s[i] in "{}":
                i += 1
            continue
        ch = s[i]
        if ch == "\\":
            i += 2
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth < 0:
                return False
        i += 1
    return depth == 0

SINGLE_DOLLAR = re.compile(r"\$[^$]+\$")

def fix_math_spans(t):
    """对文本内所有数学段做 `},{` 修复。返回 (新文本, 替换次数, 决策记录)"""
    stats = {"A": 0, "B": 0, "skip": 0}
    repl_count = 0

    def fix_seg(seg):
        nonlocal repl_count
        if "},{" not in seg:
            return seg
        a = seg.replace("},{", "}{")
        b = seg.replace("},{", "")
        okA, okB = balance_ok(a), balance_ok(b)
        if okA:
            stats["A"] += 1
            repl_count += seg.count("},{")
            return a
        if okB:
            stats["B"] += 1
            repl_count += seg.count("},{")
            return b
        stats["skip"] += 1
        return seg

    # 先按 $$ 切
    parts = t.split("$$")
    if len(parts) > 1:
        for i in range(1, len(parts), 2):  # 奇数索引 = 数学段
            parts[i] = fix_seg(parts[i])
        # 偶数索引段里再找 $...$
        for i in range(0, len(parts), 2):
            parts[i] = SINGLE_DOLLAR.sub(lambda m: fix_seg(m.group(0)), parts[i])
        return "$$".join(parts), repl_count, stats
    # 没有 $$，找 $...$
    return SINGLE_DOLLAR.sub(lambda m: fix_seg(m.group(0)), t), repl_count, stats

def main():
    total_repl = 0
    segA = segB = segSkip = 0
    skipped_samples = []
    leftover_outside = 0
    leftover_samples = []
    for root in ROOTS:
        for fp in sorted(root.glob("*.json")):
            if fp.stat().st_size < 200:
                continue
            data = json.load(open(fp, encoding="utf-8"))
            if isinstance(data, list):
                qs = data
            else:
                qs = None
                for key in ("questions", "data", "items", "题目"):
                    if isinstance(data, dict) and key in data and isinstance(data[key], list):
                        qs = data[key]
                        break
                if qs is None:
                    qs = [data]
            dirty = False
            for q in qs:
                for container, key, val in get_text_items(q):
                    new, n, st = fix_math_spans(val)
                    segA += st["A"]; segB += st["B"]; segSkip += st["skip"]
                    if n == 0 and st["skip"] == 0:
                        continue
                    dirty = True
                    total_repl += n
                    if st["skip"] and len(skipped_samples) < 30:
                        skipped_samples.append((fp.name, str(key), val[:200]))
                    container[key] = new
            if dirty and APPLY:
                # 保持 JSON 合法、UTF-8、ensure_ascii=False 与原文件风格一致
                with open(fp, "w", encoding="utf-8") as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"模式: {'APPLY' if APPLY else 'DRY-RUN'}")
    print(f"总替换 `}},{{` 处数: {total_repl}")
    print(f"数学段决策: A(->}}{{)={segA}  B(删除)={segB}  跳过={segSkip}")
    print("\n--- 跳过样本 ---")
    for s in skipped_samples[:20]:
        print("  ", s[0], s[1], "|", s[2].replace(chr(10), " "))

if __name__ == "__main__":
    main()

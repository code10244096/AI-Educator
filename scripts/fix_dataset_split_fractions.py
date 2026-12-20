# -*- coding: utf-8 -*-
r"""修复源数据集 JSON 里的分裂分式 \frac{分子},{分母} → \frac{分子}{分母}。

与前端 mathText.js fixSplitFractions / scripts/fix_db_split_fractions.py 同逻辑：
花括号平衡匹配定位分子组，只吃掉分子组闭合 } 后紧跟的 ",{" 中的逗号，
不触碰 \left({\frac{\pi}{3}},{\frac{5\pi}{6}}\right) 这类合法逗号。
保持原缩进格式（indent=2, ensure_ascii=False）。
"""
import glob
import io
import json
import re

FRAC_RE = re.compile(r"\\[dtc]?frac")


def fix_split_fractions(s):
    out = []
    i = 0
    n = len(s)
    while i < n:
        m = FRAC_RE.search(s, i)
        if not m:
            out.append(s[i:])
            break
        out.append(s[i:m.start()])
        j = m.end()
        while j < n and s[j] in " \t":
            j += 1
        k = -1
        if j < n and s[j] == "{":
            depth = 0
            k = j
            while k < n:
                if s[k] == "{":
                    depth += 1
                elif s[k] == "}":
                    depth -= 1
                    if depth == 0:
                        break
                k += 1
        if k != -1 and k < n and s[k + 1:k + 3] == ",{":
            out.append(s[m.start():k + 1])
            i = k + 2
            continue
        out.append(s[m.start():j])
        i = j
    return "".join(out)


files = glob.glob(r"E:\AI-Educator\dataset\题库\**\*.json", recursive=True)
FIELDS = ("question_text", "answer", "solution", "analysis", "explanation")

for p in files:
    txt = io.open(p, encoding="utf-8").read()
    if "},{" not in txt:
        continue
    data = json.loads(txt)
    changed = 0
    items = data if isinstance(data, list) else []
    for item in items:
        for f in FIELDS:
            v = item.get(f)
            if isinstance(v, str) and "\\" in v:
                nv = fix_split_fractions(v)
                if nv != v:
                    item[f] = nv
                    changed += 1
    if changed:
        with io.open(p, "w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False, indent=2)
        print("fixed", changed, "fields |", p)

print("done")

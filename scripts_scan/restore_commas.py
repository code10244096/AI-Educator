# -*- coding: utf-8 -*-
"""从修复前转储日志恢复被误修的合法逗号。
日志行格式: -- <file> q<n> <field> @<pos>: <context80>||<junction3>||<context80>
通过判别式分类：junction 的 `}` 对应的 `{` 若紧接 ASCII 字母（如 \frac 的 c）= 损坏(不动)；
否则 = 合法逗号列表，检查现状若为 `}{` 则恢复为 `},{`。
"""
import json, re, sys, io
from pathlib import Path
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

LOG = Path(r"E:\AI-Educator\scripts_scan\remaining_before_fix.txt")
ROOTS = {
    "小学": Path(r"E:\AI-Educator\dataset\题库\小学\数学"),
    "初中": Path(r"E:\AI-Educator\dataset\题库\初中\数学"),
    "高中": Path(r"E:\AI-Educator\dataset\题库\高中\数学"),
}
# 学段映射：从文件无法直接知道学段，遍历三个目录建索引
FILES = {}
for lvl, d in ROOTS.items():
    for fp in d.glob("*.json"):
        FILES[fp.name] = fp
TF = ["question_text","answer","solution","options"]

def find_opener_preChar(before):
    """在 before 字符串中找 junction 的 `}` 对应的 `{`，返回其前一个字符（跳过 \{ \} 和 \left/\right 定界符）"""
    depth = 0
    i = len(before) - 1
    while i >= 0:
        ch = before[i]
        if ch == "}":
            depth += 1
            i -= 1
        elif ch == "{":
            if depth == 0:
                # 检查是否是 \{ 或 \left { / \right { 定界符
                j = i - 1
                while j >= 0 and before[j] in " \t":
                    j -= 1
                if j >= 0 and before[j] == "\\":
                    i -= 1
                    continue
                return before[i-1] if i >= 1 else ""
            depth -= 1
            i -= 1
        else:
            i -= 1
    return None

def main():
    lines = LOG.read_text(encoding="utf-8").splitlines()
    records = []
    for ln in lines:
        m = re.match(r"^-- (\S+) q(\d+) (\S+) @(\d+): (.*)$", ln)
        if not m:
            continue
        fname, qi, field, pos, ctx = m.groups()
        records.append((fname, int(qi), field, int(pos), ctx))
    print(f"日志记录数: {len(records)}")

    legit = corrupt = uncertain = 0
    restore_plan = []  # (fname, qi, field, anchor, pos_in_current)
    for fname, qi, field, pos, ctx in records:
        # junction 在 ctx 中的位置：ctx = t[max(0,pos-80):pos+80]
        off = pos - max(0, pos - 80)
        before = ctx[:off]
        j = ctx[off:off+3]
        if j != "},{":
            # 日志行可能被截断或换行污染，跳过
            uncertain += 1
            continue
        after = ctx[off+3:]
        pc = find_opener_preChar(before)
        if pc is None:
            uncertain += 1
        elif pc.isascii() and pc.isalpha():
            corrupt += 1
        else:
            legit += 1
            restore_plan.append((fname, qi, field, before, after))
    print(f"判别: 损坏(corrupt)={corrupt} 合法(legit)={legit} 不确定={uncertain}")

    # 执行恢复（多轮迭代，缩短锚点）
    cache = {}
    def load(fp):
        if str(fp) not in cache:
            cache[str(fp)] = (fp, json.load(open(fp, encoding="utf-8")))
        return cache[str(fp)]
    def locate_qs(data):
        if isinstance(data, list):
            return data
        for k in ("questions","data","items","题目"):
            if isinstance(data, dict) and k in data and isinstance(data[k], list):
                return data[k]
        return [data]
    for rnd, anchor_len in enumerate([50, 30, 12]):
        applied = skipped = notfound = 0
        for fname, qi, field, before, after in restore_plan:
            fp = FILES.get(fname)
            if fp is None:
                continue
            fpobj, data = load(fp)
            qs = locate_qs(data)
            if qi >= len(qs):
                continue
            q = qs[qi]
            val = q.get(field) if isinstance(q, dict) else None
            if not isinstance(val, str):
                continue
            anchor = before[-anchor_len:] if len(before) >= anchor_len else before
            if not anchor:
                continue
            idx = val.find(anchor)
            if idx < 0:
                notfound += 1
                continue
            jpos = idx + len(anchor)
            cur = val[jpos:jpos+2]
            if cur == "},{":
                skipped += 1
            elif cur == "}{":
                q[field] = val[:jpos] + "},{" + val[jpos+2:]
                applied += 1
            else:
                notfound += 1
        print(f"第{rnd+1}轮(锚点{anchor_len}): 恢复={applied} 本就未修={skipped} 未定位={notfound}")
    # 写回
    for path_str, (fpobj, data) in cache.items():
        json.dump(data, open(fpobj, "w", encoding="utf-8"), ensure_ascii=False, indent=2)

if __name__ == "__main__":
    main()

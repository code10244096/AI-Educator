# -*- coding: utf-8 -*-
"""统计数据库各表中含 \frac{A},{B} 污染的行数（只读）。"""
import sqlite3

DB = r"E:\AI-Educator\backend\teaching_assistant.db"
con = sqlite3.connect(DB)
cur = con.cursor()

FRAC = chr(92) + "frac"

def frac_bad_count(text):
    """数 text 中 \frac{均衡组},{ 的出现次数。"""
    n = 0
    i = 0
    while True:
        i = text.find(FRAC, i)
        if i == -1:
            return n
        j = i + len(FRAC)
        while j < len(text) and text[j] in " \t":
            j += 1
        if j >= len(text) or text[j] != "{":
            i = j
            continue
        depth = 0
        k = j
        while k < len(text):
            if text[k] == "{":
                depth += 1
            elif text[k] == "}":
                depth -= 1
                if depth == 0:
                    break
            k += 1
        if k >= len(text):
            return n
        # k 指向分子组闭合的 }
        if text[k + 1:k + 3] == ",{":
            n += 1
        i = k + 1

# 找所有表和文本列
cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [r[0] for r in cur.fetchall()]
for t in tables:
    cur.execute(f"PRAGMA table_info({t})")
    cols = [r[1] for r in cur.fetchall()]
    textcols = []
    for c in cols:
        cur.execute(f"SELECT {c} FROM {t} WHERE {c} IS NOT NULL LIMIT 0")  # 存在性
    for c in cols:
        try:
            cur.execute(f"SELECT COUNT(*) FROM {t} WHERE CAST({c} AS TEXT) LIKE '%frac%'")
            cnt = cur.fetchone()[0]
        except Exception:
            continue
        if cnt:
            textcols.append((c, cnt))
    if not textcols:
        continue
    total_bad = 0
    for c, cnt in textcols:
        cur.execute(f"SELECT CAST({c} AS TEXT) FROM {t} WHERE CAST({c} AS TEXT) LIKE '%frac%'")
        bad = sum(1 for (v,) in cur.fetchall() if v and frac_bad_count(v) > 0)
        if bad:
            print(f"{t}.{c}: {bad} 行含 frac 污染 / {cnt} 行含 frac")
        total_bad += bad
print("done")

# -*- coding: utf-8 -*-
"""精确复查：源数据集与 DB 中残留的分裂分式数量（应为 0）。"""
import glob
import io
import json
import re
import sqlite3

FRAC_RE = re.compile(r"\\[dtc]?frac")


def count_split_frac(s):
    n = 0
    i = 0
    L = len(s)
    while True:
        m = FRAC_RE.search(s, i)
        if not m:
            return n
        j = m.end()
        while j < L and s[j] in " \t":
            j += 1
        if j >= L or s[j] != "{":
            i = j
            continue
        depth = 0
        k = j
        while k < L:
            if s[k] == "{":
                depth += 1
            elif s[k] == "}":
                depth -= 1
                if depth == 0:
                    break
            k += 1
        if k < L and s[k + 1:k + 3] == ",{":
            n += 1
        i = k + 1


total = 0
for p in glob.glob(r"E:\AI-Educator\dataset\题库\**\*.json", recursive=True):
    txt = io.open(p, encoding="utf-8").read()
    n = count_split_frac(txt)
    if n:
        print("残留", n, p)
    total += n
print("源数据残留总数:", total)

con = sqlite3.connect(r"E:\AI-Educator\backend\teaching_assistant.db")
cur = con.cursor()
db_total = 0
for col in ("question_text", "answer", "solution"):
    cur.execute("SELECT " + col + " FROM question_bank WHERE " + col + " LIKE '%frac%'")
    n = sum(count_split_frac(v or "") for (v,) in cur.fetchall())
    print("DB", col, "残留:", n)
    db_total += n
print("DB 残留总数:", db_total)

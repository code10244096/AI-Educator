# -*- coding: utf-8 -*-
"""清洗 question_bank 表里的分裂分式 \frac{分子},{分母} → \frac{分子}{分母}。

与前端 mathText.js 的 fixSplitFractions 同逻辑：花括号平衡匹配定位分子组，
只吃掉分子组闭合 } 之后紧跟的 ",{" 中的逗号，不触碰
\left({\frac{\pi}{3}},{\frac{5\pi}{6}}\right) 这类合法逗号。
兼容 \dfrac \tfrac \cfrac。
"""
import re
import sqlite3

DB = r"E:\AI-Educator\backend\teaching_assistant.db"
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
            i = k + 2  # 跳过逗号，{分母} 由正常流程拷贝
            continue
        out.append(s[m.start():j])
        i = j
    return "".join(out)


def count_bad(text):
    return sum(1 for _ in FRAC_RE.finditer(text or ""))


con = sqlite3.connect(DB)
cur = con.cursor()

updates = []
cur.execute("SELECT id, question_text, answer, solution FROM question_bank WHERE question_text LIKE '%frac%' OR answer LIKE '%frac%' OR solution LIKE '%frac%'")
for qid, q, a, sol in cur.fetchall():
    nq = fix_split_fractions(q) if q and "\\" in q else q
    na = fix_split_fractions(a) if a and "\\" in a else a
    ns = fix_split_fractions(sol) if sol and "\\" in sol else sol
    if nq != q or na != a or ns != sol:
        updates.append((qid, nq, na, ns))

print("待更新行数:", len(updates))
cur.executemany(
    "UPDATE question_bank SET question_text=?, answer=?, solution=?, updated_at=updated_at WHERE id=?",
    [(nq, na, ns, qid) for qid, nq, na, ns in updates],
)
con.commit()

# 验证
pat = "},{" + ""
cur.execute("SELECT COUNT(*) FROM question_bank WHERE question_text LIKE '%frac%,{%'")
print("剩余可疑 q_text:", cur.fetchone()[0])
con.close()
print("done")

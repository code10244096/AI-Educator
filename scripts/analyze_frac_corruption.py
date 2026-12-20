# -*- coding: utf-8 -*-
"""分析题库中 \frac{A},{B} 污染的形态与范围（只读，不写库）。"""
import re
import sqlite3
from collections import Counter

DB = r"E:\AI-Educator\backend\teaching_assistant.db"
con = sqlite3.connect(DB)
cur = con.cursor()

# 匹配 \frac{平衡括号组},{  —— 即分子组后直接跟逗号再接分母组
def find_balanced(s, start):
    """s[start] 应为 '{'，返回平衡组结束后的索引（不含），失败返回 None。"""
    depth = 0
    i = start
    while i < len(s):
        if s[i] == '{':
            depth += 1
        elif s[i] == '}':
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    return None

FRAC_RE = re.compile(r'\\frac\s*\{')

def scan(text):
    """返回 (frac_corrupt 处数, other_comma 处数)"""
    frac_bad = 0
    other = 0
    for m in FRAC_RE.finditer(text):
        end = find_balanced(text, m.end() - 1)
        if end is None:
            continue
        if text[end:end + 2] == '},{':
            frac_bad += 1
    # 其他 '},{'（排除上面已计数的）：看逗号前一个字符是不是 }
    i = 0
    while True:
        i = text.find('},{', i)
        if i == -1:
            break
        other += 1
        i += 1
    return frac_bad, other

stats = Counter()
samples_other = []
samples_frac = []
cur.execute("SELECT id, question_text, answer, solution FROM question_bank")
rows = 0
for qid, q, a, sol in cur.fetchall():
    rows += 1
    bad_any = False
    for label, t in (('q', q), ('a', a), ('s', sol)):
        if not t:
            continue
        fb, ot = scan(t)
        if fb:
            stats[label + '_frac_bad'] += 1
            bad_any = True
            if len(samples_frac) < 5:
                m = FRAC_RE.search(t)
                end = find_balanced(t, m.end() - 1)
                samples_frac.append((qid, label, t[max(0, m.start() - 20):end + 12]))
        if ot:
            stats[label + '_has_' + '},{'] += 1
            if ot != fb and len(samples_other) < 8:
                i = t.find('},{')
                samples_other.append((qid, label, t[max(0, i - 60):i + 40]))

print('total rows:', rows)
for k, v in stats.most_common():
    print(f'{k}: {v}')

print('\n=== frac-corrupt samples ===')
for s in samples_frac:
    print(s[0], s[1], repr(s[2]))
    print('---')

print('\n=== other },{ samples ===')
for s in samples_other:
    print(s[0], s[1], repr(s[2]))
    print('---')

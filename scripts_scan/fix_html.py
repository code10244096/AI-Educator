# -*- coding: utf-8 -*-
"""HTML 清理：成对剥离白名单标签 + 转义实体还原
只处理确证安全的标签：p/u/b/br/div/span/li/tr/td（成对或自闭合）；
然后 html.unescape 还原 &lt; &gt; &amp; &nbsp; &there4; 等实体。
绝不触碰不构成标签的 <（如数学式 a<b）。
"""
import json, re, sys, io, html as htmlmod
from pathlib import Path
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
APPLY = "--apply" in sys.argv
ROOTS = [Path(r"E:\AI-Educator\dataset\题库\小学\数学"), Path(r"E:\AI-Educator\dataset\题库\初中\数学"), Path(r"E:\AI-Educator\dataset\题库\高中\数学")]
TF = ["question_text","answer","solution","options","analysis","解析","题目","答案"]

TAG = re.compile(r"</?(p|u|b|div|span|li|ul|ol|table|tr|td|br)(\s[^<>]*)?/?>", re.IGNORECASE)

def clean(t):
    new = TAG.sub("", t)
    new = htmlmod.unescape(new)
    return new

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
    n_fields = n_tags = 0
    for root in ROOTS:
        for fp in sorted(root.glob("*.json")):
            if fp.stat().st_size < 200: continue
            data = json.load(open(fp, encoding="utf-8"))
            dirty = False
            for q in locate_qs(data):
                for container, key, val in get_items(q):
                    if "<" not in val and "&" not in val:
                        continue
                    nt = len(TAG.findall(val))
                    new = clean(val)
                    if new != val:
                        container[key] = new
                        dirty = True
                        n_fields += 1
                        n_tags += nt
            if dirty and APPLY:
                with open(fp, "w", encoding="utf-8") as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"模式: {'APPLY' if APPLY else 'DRY-RUN'}  涉及字段: {n_fields}  剥离标签数: {n_tags}")

if __name__ == "__main__":
    main()

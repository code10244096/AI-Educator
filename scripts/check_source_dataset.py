# -*- coding: utf-8 -*-
"""检查原始数据集文件里是否存在 \frac{A},{B} 污染。"""
import glob
import io
import json

files = glob.glob(r"E:\AI-Educator\dataset\题库\**\*.json", recursive=True)
bad_files = []
for p in files:
    txt = io.open(p, encoding="utf-8").read()
    n_frac = 0
    i = 0
    while True:
        i = txt.find("frac", i)
        if i == -1:
            break
        # 看 \frac{...} 后面是否紧跟 ,{
        j = txt.find("},{", i)
        if j != -1 and j - i < 200:
            n_frac += 1
        i += 4
    n = txt.count("},{")
    if n:
        bad_files.append((p, n, n_frac))

for p, n, nf in bad_files:
    print(n, "},{ |", nf, "near-frac |", p)
print("total files:", len(files), "| files with },{:", len(bad_files))

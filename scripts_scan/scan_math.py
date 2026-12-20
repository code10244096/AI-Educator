# -*- coding: utf-8 -*-
"""数学题库修复复核 + 扩展排查脚本（只读扫描版）"""
import json, re, sys, io
from pathlib import Path

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

ROOTS = [
    Path(r"E:\AI-Educator\dataset\题库\小学\数学"),
    Path(r"E:\AI-Educator\dataset\题库\初中\数学"),
    Path(r"E:\AI-Educator\dataset\题库\高中\数学"),
]

PAT_FRAC_BROKEN = re.compile(r"\\frac\{[^}]*\},\{")
PAT_NUM_COMMA_NUM = re.compile(r"\{(-?\d+(?:\.\d+)?)\},\{(-?\d+(?:\.\d+)?)\}")
PAT_NUM_COMMA_NUM_NOTFRAC = re.compile(r"(?<!\\frac)\{(-?\d+(?:\.\d+)?)\},\{(-?\d+(?:\.\d+)?)\}")
PAT_FF = re.compile(r"�")
PAT_LATIN1 = re.compile(r"(Ã.)|(â€.)")
PAT_HTML = re.compile(r"<(br|p|div|span|sup|sub|b|i|u|em|strong|table|tr|td|li|ul|ol)[\s>/]")
PAT_DOLLAR = re.compile(r"\$\$")

def check_latex_balance(text):
    """粗略检查 left/right 配对"""
    nl = len(re.findall(r"\\left", text))
    nr = len(re.findall(r"\\right", text))
    return nl, nr

def check_sqrt(text):
    """\\sqrt 后直接跟非 { 也非字母的情况，或 \\sqrt 后跟 {..},{..} 模式"""
    bad = re.findall(r"\\sqrt\b(?!\s*\{)", text)
    return len(bad)

def check_sqrt_split(text):
    """sqrt 参数被切错: \\sqrt{a},{b}"""
    return len(re.findall(r"\\sqrt\{[^}]*\},\{", text))

def check_frac_other_split(text):
    """frac 其他形态切错，如 \\frac{ab},{c} 已含；也查 \\frac{a}{b},{c} 或 \\dfrac / \\tfrac 前缀"""
    pats = {
        "dfrac/sqrt 切错": re.findall(r"\\[dts]?frac\{[^}]*\},\{|\\sqrt\{[^}]*\},\{", text),
        "frac 后多逗号": re.findall(r"\\frac\{[^}]*\}\{[^}]*\},\{", text),
    }
    return pats

def check_dollar_pair(text):
    n = len(PAT_DOLLAR.findall(text))
    return n % 2 != 0

def iter_questions(path):
    with open(path, encoding='utf-8') as f:
        data = json.load(f)
    if isinstance(data, list):
        return data
    for key in ("questions", "data", "items", "题目"):
        if isinstance(data, dict) and key in data and isinstance(data[key], list):
            return data[key]
    return [data] if isinstance(data, dict) else []

TEXT_FIELDS = ["question_text", "answer", "solution", "options", "analysis", "解析", "题目", "答案"]

def get_texts(q):
    out = []
    if not isinstance(q, dict):
        return out
    for k in TEXT_FIELDS:
        v = q.get(k)
        if isinstance(v, str):
            out.append((k, v))
        elif isinstance(v, list):
            out.append((k, json.dumps(v, ensure_ascii=False)))
    return out

def main():
    total_q = 0
    stats = {
        "frac_broken_residue": [],
        "num_comma_num_total": 0,
        "num_comma_num_notfrac": 0,
        "num_comma_num_samples": [],
        "ufffd": 0, "latin1": 0, "html": 0,
        "empty_fields": 0,
        "dollar_odd": 0, "dollar_odd_files": set(),
        "leftright_mismatch": 0,
        "sqrt_bad": 0,
        "sqrt_split": 0,
        "frac_other_split_samples": [],
    }
    for root in ROOTS:
        for fp in sorted(root.glob("*.json")):
            try:
                qs = iter_questions(fp)
            except Exception as e:
                print(f"[JSON解析失败] {fp}: {e}")
                continue
            total_q += len(qs)
            for q in qs:
                texts = get_texts(q)
                # 空字段检查
                if isinstance(q, dict):
                    for k in ("question_text", "answer"):
                        if k in q and (q[k] is None or (isinstance(q[k], str) and not q[k].strip())):
                            stats["empty_fields"] += 1
                for field, t in texts:
                    for m in PAT_FRAC_BROKEN.finditer(t):
                        stats["frac_broken_residue"].append((str(fp.name), field, m.group(0)))
                    ncn = PAT_NUM_COMMA_NUM.findall(t)
                    stats["num_comma_num_total"] += len(ncn)
                    for m in PAT_NUM_COMMA_NUM_NOTFRAC.finditer(t):
                        stats["num_comma_num_notfrac"] += 1
                        if len(stats["num_comma_num_samples"]) < 30:
                            s = max(0, m.start()-60)
                            stats["num_comma_num_notfrac"]
                            stats["num_comma_num_samples"].append((fp.name, field, t[s:m.end()+30]))
                    if PAT_FF.search(t): stats["ufffd"] += 1
                    if PAT_LATIN1.search(t): stats["latin1"] += 1
                    if PAT_HTML.search(t): stats["html"] += 1
                    if check_dollar_pair(t):
                        stats["dollar_odd"] += 1
                        stats["dollar_odd_files"].add(fp.name)
                    nl, nr = check_latex_balance(t)
                    if nl != nr:
                        stats["leftright_mismatch"] += 1
                    stats["sqrt_bad"] += check_sqrt(t)
                    stats["sqrt_split"] += check_sqrt_split(t)
                    fo = check_frac_other_split(t)
                    if fo["dfrac/sqrt 切错"]:
                        if len(stats["frac_other_split_samples"]) < 20:
                            stats["frac_other_split_samples"].append((fp.name, field, fo["dfrac/sqrt 切错"][:3]))
    print(f"总题量: {total_q}")
    print(f"frac 切错残留: {len(stats['frac_broken_residue'])}")
    for s in stats["frac_broken_residue"][:20]:
        print("   ", s)
    print(f"{{数字}},{{数字}} 总数(含frac正常相邻): {stats['num_comma_num_total']}")
    print(f"  其中非 \\frac 前缀: {stats['num_comma_num_notfrac']}")
    print("U+FFFD:", stats["ufffd"], "| Latin1乱码:", stats["latin1"], "| HTML残留:", stats["html"])
    print("空字段:", stats["empty_fields"])
    print("$$ 不成对条目数:", stats["dollar_odd"], "涉及文件:", sorted(stats["dollar_odd_files"])[:15])
    print("left/right 不配对的条目数:", stats["leftright_mismatch"])
    print("\\sqrt 后无参数形态出现次数:", stats["sqrt_bad"])
    print("sqrt 切错 \\sqrt{a},{b} 次数:", stats["sqrt_split"])
    print("frac/sqrt 切错样本:", stats["frac_other_split_samples"][:10])
    print("\n--- 非frac前缀 {数字},{数字} 样本 ---")
    for s in stats["num_comma_num_samples"][:15]:
        print(s[0], "|", s[1], "|", s[2].replace(chr(10), " ")[:160])

if __name__ == "__main__":
    main()

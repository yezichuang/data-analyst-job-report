import pandas as pd
import re
import os

# ========= 路径配置 =========
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INPUT_CSV = os.path.join(BASE_DIR, "handle_-2021-xiamen-positions.csv")
OUTPUT_CSV = os.path.join(BASE_DIR, "aggregated.csv")

print("读取：", INPUT_CSV)
df_all = pd.read_csv(INPUT_CSV)
print("原始总行数：", len(df_all))

# ========= 工具函数 =========
def parse_salary(v):
    s = re.sub(r'[\(（].*?[\)）]', '', str(v))
    m = re.search(r'(\d+(?:\.\d+)?)', s)
    if not m:
        return None
    val = float(m.group(1))
    return val if 1000 <= val <= 200000 else None

def parse_num(v):
    s = re.sub(r'[^\d.]', '', str(v))
    try:
        n = float(s)
        return n if n > 0 else None
    except:
        return None

def split_count(series, sep=r"[、,，\s/]+"):
    c = {}
    for v in series.dropna():
        items = [x.strip() for x in re.split(sep, str(v)) if x.strip()]
        for item in set(items):
            c[item] = c.get(item, 0) + 1
    return sorted(c.items(), key=lambda x: x[1], reverse=True)

df_all["salary_num"] = df_all["薪资"].apply(parse_salary)
df_sal = df_all[df_all["salary_num"].notna()].copy()

rows = []
def add(chart, label, value, extra="", n=""):
    rows.append({
        "chart": chart,
        "label": label,
        "value": value,
        "extra": extra,
        "n": n
    })

# ========= 1. KPI（全量 + 有效薪资混合）=========
headcounts = df_all["招聘人数"].apply(parse_num).dropna()
add("kpi", "岗位数", int(len(df_all)), "", int(len(df_all)))
add("kpi", "招聘企业数", int(df_all["公司"].nunique()), "", "")
add("kpi", "可解析招聘人数合计", int(headcounts.sum()), "", "")
add("kpi", "月薪中位数", float(df_sal["salary_num"].median()), "", int(len(df_sal)))
add("kpi", "月薪均值", float(df_sal["salary_num"].mean()), "", int(len(df_sal)))

# ========= 2. 行业岗位数 Top10（全量）=========
ind_count = df_all["行业"].fillna("未标注").value_counts().head(10)
top10_inds = list(ind_count.index)
for label, count in ind_count.items():
    add("industry_count", label, int(count), "", int(count))

# ========= 3. 行业薪资：只输出 Top10 行业（有效薪资）=========
ind_sal = df_sal[df_sal["行业"].fillna("未标注").isin(top10_inds)]
g = ind_sal.groupby(ind_sal["行业"].fillna("未标注"))["salary_num"].agg(["median", "count"])
for label, r in g.iterrows():
    add("industry_salary", label, float(r["median"]), "", int(r["count"]))

# ========= 4. 公司类型：全量计数 + 有效薪资中位数 =========
comp_cnt = df_all["公司类型"].fillna("未标注").value_counts()
comp_sal = df_sal.groupby(df_sal["公司类型"].fillna("未标注"))["salary_num"].median()
for label, cnt in comp_cnt[comp_cnt >= 5].head(10).items():
    add("company_type", label, int(cnt), float(comp_sal.get(label, 0)), int(cnt))

# ========= 5. 福利关键词 Top10（全量，按岗位去重）=========
for label, cnt in split_count(df_all["福利待遇"], sep=r"[、,，\s]+")[:10]:
    add("welfare_count", label, int(cnt), "", int(cnt))

# ========= 6. 性别分布（全量）=========
for label, cnt in df_all["性别"].fillna("未标注").value_counts().items():
    add("sex_count", label, int(cnt), "", int(cnt))

# ========= 7. 语言要求 Top8（全量）=========
for label, cnt in df_all["语言"].fillna("未标注").value_counts().head(8).items():
    add("lang_count", label, int(cnt), "", int(cnt))

# ========= 8. 工作年限薪资（有效薪资）=========
exp = df_sal.groupby(df_sal["工作年限"].fillna("未标注"))["salary_num"].agg(["median", "count"])
for label, r in exp[exp["count"] >= 5].iterrows():
    add("exp_salary", label, float(r["median"]), "", int(r["count"]))

# ========= 9. 学历薪资（有效薪资）=========
edu = df_sal.groupby(df_sal["学历"].fillna("未标注"))["salary_num"].agg(["median", "count"])
for label, r in edu[edu["count"] >= 5].iterrows():
    add("edu_salary", label, float(r["median"]), "", int(r["count"]))

# ========= 10. 最小年龄分布（全量，连续整数）=========
age_ser = pd.to_numeric(df_all["最小年龄"], errors="coerce").dropna()
age_ser = age_ser[(age_ser >= 16) & (age_ser <= 65)]
age_hist = age_ser.value_counts().sort_index()
for age, cnt in age_hist.items():
    add("age_min_dist", int(age), int(cnt), "", int(cnt))
add("age_min_stats", "median", float(age_ser.median()), "", int(len(age_ser)))

# ========= 11. 技能 Top15（全量，保持旧拆分规则）=========
skill_c = {}
for s in df_all["技能"].dropna():
    items = [x.strip() for x in re.split(r"[、,，/]+", str(s)) if x.strip()]
    for x in set(items):
        skill_c[x] = skill_c.get(x, 0) + 1
for label, cnt in sorted(skill_c.items(), key=lambda x: x[1], reverse=True)[:15]:
    add("skill_count", label, int(cnt), "", int(cnt))

# ========= 输出 =========
out = pd.DataFrame(rows)
out.to_csv(OUTPUT_CSV, index=False, encoding="utf-8-sig")
print("已生成：", OUTPUT_CSV)
print("聚合行数：", len(out))
print(out["chart"].value_counts())
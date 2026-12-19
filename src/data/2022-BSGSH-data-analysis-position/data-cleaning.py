# ========== 导入库 ==========
import pandas as pd                     # 数据处理库
import re                               # 正则表达式库

# ========== 读取数据 ==========
df = pd.read_csv('./上海市数据分析岗位招聘数据/上海市数据分析岗位招聘数据.csv')  # 读取原始 CSV

# ========== 显示设置 ==========

# pd.set_option()，pandas 的全局显示设置函数
# pandas.set_option(pat, value),pat 字符串格式 表示配置项，value 任意值 表示设置值
pd.set_option('display.max_columns', None)     # 显示所有列
pd.set_option('display.width', None)           # 根据终端宽度决定换行
pd.set_option('display.max_colwidth', None)    # 控制每列文本显示长度

print(df.head())                                # 输出前5行
print(df.isnull().sum())                        # 输出每列缺失值统计
# .isnull()检查对象是否为空，返回格式相同的布尔表格，为空赋值true
# .sum()对每列求和

# ========== 过滤无效数据（时薪/日薪/周薪/月薪） ==========
pattern = r'元/[天时周月]'                                      # 匹配"元/天、元/时、元/周、元/月"
# r取消\转义，[字符1字符2字符3...]匹配方括号内任一字符
df['不合格数据'] = df['工资'].str.contains(pattern, case=False, na=False)  # 标记异常薪资（加 na=False 防止空值报错）
print('异常薪资记录：', df[df['不合格数据']], '\n异常薪资记录行数：', len(df[df['不合格数据']]))  # 打印异常记录
df = df[~df['不合格数据']]                                       # 清洗：保留合格数据（取反）
df.drop(columns=['不合格数据'], inplace=True)                    # 删除标记列

# ========== 重置索引 + 新建序号 ==========
df = df.reset_index(drop=True)                                  # 重置索引（丢弃旧索引）
df.insert(0, '序号', range(1, len(df) + 1))                     # 在第0列插入"序号"，从1开始

print(df.head())                                                # 查看处理后前5行

# ========== 提取薪资（最低/最高/薪月数） ==========
pa = r'(\d+)-(\d+)K(?:·(\d+)薪)?'                               # 正则：匹配"20-40K·16薪"格式
resent = df['工资'].str.extract(pa)                             # 提取薪资三段
resent.columns = ['最低薪资', '最高薪资', '薪月数']                # 重命名列
resent['薪月数'] = resent['薪月数'].fillna(12)                    # 缺失薪月数默认12薪

resent['最低薪资'] = pd.to_numeric(resent['最低薪资'], errors='coerce')  # 转数字（错误转NaN）
resent['最高薪资'] = pd.to_numeric(resent['最高薪资'], errors='coerce')  # 转数字
resent['薪月数'] = pd.to_numeric(resent['薪月数'], errors='coerce')      # 转数字

resent['最低薪资'] = resent['最低薪资'] * 1000 * resent['薪月数']          # 计算最低年薪
resent['最高薪资'] = resent['最高薪资'] * 1000 * resent['薪月数']          # 计算最高年薪

df['最低薪资'] = resent['最低薪资']                                # 赋值回原表
df['最高薪资'] = resent['最高薪资']                                # 赋值回原表
df['薪月数'] = resent['薪月数']                                    # 赋值回原表
df['平均年薪'] = (df['最低薪资'] + df['最高薪资']) / 2               # 计算平均年薪

# ========== 按公司行业统计平均年薪 ==========
df1 = df.groupby('公司行业')['平均年薪'].mean().reset_index()      # 各行业平均年薪（记得加括号）

# ========== 拆分招聘要求（经验 + 学历） ==========
# 格式： "3-5年 | 本科" 或 "经验不限 | 本科" 或 "在校/应届 | 硕士"
req_split = df['招聘要求'].str.split('|', expand=True)           # 按 | 拆分成多列
req_split.columns = ['工作经验', '学历']                          # 重命名两列

# 去掉前后空格
req_split['工作经验'] = req_split['工作经验'].str.strip()          # 去空格
req_split['学历'] = req_split['学历'].str.strip()                  # 去空格

# 赋值回原表
df['工作经验'] = req_split['工作经验']                             # 新增"工作经验"列
df['学历'] = req_split['学历']                                     # 新增"学历"列

# ========== 拆分工作地点（提取城市） ==========
df['城市'] = df['工作地点'].str.split('·').str[0]                  # 提取"北京·海淀区·上地"中的"北京"

# ========== 拆分技能表 ==========
df_skill = df[['序号', '要求技能']].copy()                         # 只取序号和技能
df_skill['技能'] = df_skill['要求技能'].str.split('|')              # 按 | 拆分成列表
df_skill['技能'] = df_skill['技能'].apply(                         # 对每个元素去空格
    lambda x: [s.strip() for s in x] if isinstance(x, list) else []  # 是列表就去空格，否则空列表
)
df_skill = df_skill.explode('技能')                                # 爆炸成长表（每行一个技能）
df_skill = df_skill.dropna(subset=['技能'])                         # 删除空值
df_skill = df_skill[df_skill['技能'] != '']                         # 删除空字符串
df_skill = df_skill[['序号', '技能']]                               # 只保留序号和技能

# ========== 拆分公司行业表 ==========
df_industry = df[['序号', '公司行业']].copy()                       # 只取序号和公司行业
df_industry = df_industry.dropna(subset=['公司行业'])                # 删除空值
df_industry = df_industry[df_industry['公司行业'] != '']             # 删除空字符串

# ========== 拆分福利表 ==========
df_welfare = df[['序号', '福利']].copy()                            # 只取序号和福利
df_welfare['福利'] = df_welfare['福利'].str.split('|')               # 按 | 拆分成列表
df_welfare['福利'] = df_welfare['福利'].apply(                       # 对每个元素去空格
    lambda x: [s.strip() for s in x] if isinstance(x, list) else []  # 是列表就去空格，否则空列表
)
df_welfare = df_welfare.explode('福利')                              # 爆炸成长表
df_welfare = df_welfare.dropna(subset=['福利'])                      # 删除空值
df_welfare = df_welfare[df_welfare['福利'] != '']                    # 删除空字符串
df_welfare = df_welfare[['序号', '福利']]                            # 只保留序号和福利

# ========== 保存到 Excel 多 Sheet ==========
with pd.ExcelWriter('./上海市数据分析岗位招聘数据/数据分析结果.xlsx', engine='openpyxl') as writer:  # 创建写入器
    df.to_excel(writer, sheet_name='岗位明细', index=False)          # Sheet1：完整岗位数据
    df_skill.to_excel(writer, sheet_name='技能表', index=False)       # Sheet2：技能表
    df_industry.to_excel(writer, sheet_name='公司行业表', index=False)  # Sheet3：公司行业表
    df_welfare.to_excel(writer, sheet_name='福利表', index=False)      # Sheet4：福利表

# ========== 可视化完整代码 ==========
import pandas as pd
import matplotlib.pyplot as plt

plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

# 读取数据
df_main = pd.read_excel('./上海市数据分析岗位招聘数据/数据分析结果.xlsx', sheet_name='岗位明细')
df_skill = pd.read_excel('./上海市数据分析岗位招聘数据/数据分析结果.xlsx', sheet_name='技能表')
df_industry = pd.read_excel('./上海市数据分析岗位招聘数据/数据分析结果.xlsx', sheet_name='公司行业表')
df_welfare = pd.read_excel('./上海市数据分析岗位招聘数据/数据分析结果.xlsx', sheet_name='福利表')

# 通用画图函数
def plot(series, title, fname, kind='barh'):
    series.plot(kind=kind, figsize=(10, 6))
    plt.title(title)
    plt.tight_layout()
    plt.savefig(fname, dpi=100)
    plt.close()

# 逐图绘制
plot(df_main['平均年薪'].dropna(), '平均年薪分布', '01_薪资分布.png', 'hist')
plot(df_industry['公司行业'].value_counts().head(10), '行业岗位数 Top10', '02_行业岗位.png')
plot(df_skill['技能'].value_counts().head(20), '技能需求 Top20', '03_技能Top20.png')
plot(df_welfare['福利'].value_counts().head(15), '福利 Top15', '04_福利Top15.png')
plot(df_main['工作经验'].value_counts(), '工作经验分布', '05_经验分布.png', 'bar')
plot(df_main['学历'].value_counts(), '学历分布', '06_学历分布.png', 'bar')
plot(df_main['城市'].value_counts(), '城市分布', '07_城市分布.png', 'bar')

# 行业平均薪资
ind = df_industry.merge(df_main[['序号', '平均年薪']], on='序号')
plot(ind.groupby('公司行业')['平均年薪'].mean().sort_values().tail(10),
     '行业平均薪资 Top10', '08_行业薪资.png')

# 学历平均薪资
plot(df_main.groupby('学历')['平均年薪'].mean().sort_values(),
     '学历平均薪资', '09_学历薪资.png', 'bar')

# 经验平均薪资
plot(df_main.groupby('工作经验')['平均年薪'].mean().sort_values(),
     '经验平均薪资', '10_经验薪资.png', 'bar')

# 技能平均薪资
sk = df_skill.merge(df_main[['序号', '平均年薪']], on='序号')
sk_stat = sk.groupby('技能')['平均年薪'].agg(['mean', 'count'])
sk_stat = sk_stat[sk_stat['count'] >= 10]['mean'].sort_values().tail(10)
plot(sk_stat, '高薪技能 Top10', '11_高薪技能.png')

print("完成")
# 厦门岗位招聘数据分析报告

> **数据来源**：2021年厦门招聘数据  
> **数据规模**：原数据100077条，清洗后样本数据100,031条；其中可解析薪资的有效样本用于薪资中位数与均值计算。  
> **分析工具**：Python / Observable Plot  
> **核心指标定义**：薪资为招聘端月薪；中位数用于抵抗极端高薪影响。  
> **分析边界说明**：静态截面数据，结论仅反映样本期内特征；部分岗位含泉州/漳州等地点，且小样本分组不做强结论。



<style>
  body { background-color: #f8f9fa; color: #333; }
  body, main {
    text-align: center;
  }
  main { max-width: 1000px !important; margin: 0 auto; padding: 2rem !important; }

  /* 标题居中 */
  h1, h2, h3 { text-align: center; color: #1f2937; }
  h2 { margin-top: 3rem; border-bottom: 2px solid #e5e7eb; padding-bottom: 10px; }


  /* 正文每段首行缩进 */
  main p {
    text-indent: 2em;
    text-align: left;
    line-height: 1.8;
  }
  /* 图注、引用块内段落不缩进 */
  figure + p,
  blockquote p {
    text-align: left;
    text-indent: 0;
  }

  /* 列表左对齐 */
  main ul, main ol {
    text-align: left;
    padding-left: 2em;
  }

  /* 引用块整体居中、内部左对齐 */
  blockquote {
    text-align: left;
    margin: 2rem auto;
  }

  figure {
    display: flex;
    flex-direction: column;
    align-items: center;
    background: white;
    padding: 1.5rem;
    border-radius: 12px;
    box-shadow: 0 4px 6px rgba(0,0,0,0.05);
    margin: 1.5rem auto;
    max-width: 900px;
    overflow-x: auto;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
  }
  figure:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 16px rgba(0,0,0,0.08);
  }

  .kpi-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: 1rem; margin: 1.5rem 0; }
  .kpi-card { background: white; border-radius: 10px; padding: 1.2rem; text-align: center; box-shadow: 0 2px 8px rgba(0,0,0,0.05); }
  .kpi-value { font-size: 1.6rem; font-weight: 700; color: #2563eb; }
  .kpi-label { font-size: 0.85rem; color: #6b7280; margin-top: 0.3rem; }

  figure.zoomed {
    position: fixed;
    inset: 2rem;
    z-index: 9999;
    max-width: none;
    margin: 0;
    overflow: auto;
    background: white;
    box-shadow: 0 20px 60px rgba(0,0,0,0.35);
    cursor: zoom-out;
  }
  figure.zoomed svg {
    width: 100% !important;
    height: auto !important;
    max-width: none;
  }

  figure svg text { fill: #1f2937; }
  figure svg text[aria-label="x-axis label"],
  figure svg text[aria-label="y-axis label"] { fill: #374151; }
  figure svg .tick text { fill: #4b5563; }
  body.zoom-open { overflow: hidden; }
  svg { cursor: zoom-in; }
</style>

## 1. 数据加载与整体情况

整体情况：岗位数、去重企业数、招聘总人数、薪资中位数与均值

```js
// 读取清洗后的招聘数据
const all = await FileAttachment("data/2021-xiamen-positions/aggregated.csv").csv({typed: true});
import * as Plot from "npm:@observablehq/plot";

const chartStyle = {
  width: 680,
  height: 360,
  marginLeft: 110,
  marginRight: 120,
  marginTop: 40,
  marginBottom: 50,
  style: "font-size: 12px; color: #1f2937;"
};
const kpiMap = Object.fromEntries(
  all.filter(d => d.chart === "kpi").map(d => [d.label, Number(d.value)])
);

display(html`
<div class="kpi-grid">
  <div class="kpi-card"><div class="kpi-value">${(kpiMap["岗位数"] || 0).toLocaleString()}</div><div class="kpi-label">岗位数</div></div>
  <div class="kpi-card"><div class="kpi-value">${(kpiMap["招聘企业数"] || 0).toLocaleString()}</div><div class="kpi-label">招聘企业数（去重）</div></div>
  <div class="kpi-card"><div class="kpi-value">${(kpiMap["可解析招聘人数合计"] || 0).toLocaleString()}</div><div class="kpi-label">可解析招聘人数合计</div></div>
  <div class="kpi-card"><div class="kpi-value">${Math.round(kpiMap["月薪中位数"] || 0).toLocaleString()}元</div><div class="kpi-label">月薪中位数</div></div>
  <div class="kpi-card"><div class="kpi-value">${Math.round(kpiMap["月薪均值"] || 0).toLocaleString()}元</div><div class="kpi-label">月薪均值（参考）</div></div>
</div>
`);
```



## 2. 行业情况：需求与薪资一起看
IT互联网是绝对主力，岗位数约 2.17 万，占全量样本约 21.7%，规模远超第二名。这说明厦门数字经济及互联网相关企业招聘需求最为旺盛，是吸纳就业的核心基本盘。第二梯队包括“其他”、建筑和电子技术，岗位数在 7,500–10,300 之间，反映出厦门具备较强的建筑与电子制造产业基础，两类行业招聘需求较为稳定。住宿餐饮、机械设备重工、批发零售、教育培训、医疗保健和贸易进出口构成第三梯队，岗位数在 3,900–5,900 之间，需求相对均衡，主要起到区域性民生与制造支撑作用。对求职者而言，若以机会最多为首要目标，应优先关注 IT互联网；但厦门并非单一产业结构，建筑、电子、住宿餐饮、机械制造等行业同样具备一定吸纳能力，求职选择仍可多元化。
```js
// 按行业统计：岗位数 + 中位薪资
const industryData = all
  .filter(d => d.chart === "industry_count")
  .map(d => ({ industry: d.label, count: Number(d.value) }))
  .sort((a, b) => b.count - a.count)
  .slice(0, 10);

display(Plot.plot({
  title: "招聘岗位数量排名前 10 的行业",
  ...chartStyle,
  x: {label: "岗位数 (个)", grid: true},
  y: {label: "行业", domain: industryData.map(d => d.industry)},
  marks: [
    Plot.barX(industryData, {x: "count", y: "industry", fill: "#3b82f6", rx: 4}),
    Plot.text(industryData, {x: "count", y: "industry", text: "count", dx: 5, textAnchor: "start"}),
    Plot.ruleX([0])
  ]
}));
```
从图中可以看出，主要行业月薪中位数呈现明显的分层特征。IT互联网、建筑、电子技术、机械设备重工、教育培训、医疗保健、贸易进出口以及“其他”行业的中位薪资均集中在 5000 元，处于第一梯队；批发零售为 4500 元，住宿餐饮为 4000 元，处于相对低位。整体来看，厦门岗位薪资与行业属性存在一定关联，但头部梯队内部差异不明显，中位数对极端高薪不敏感，更适合反映一般岗位的真实水平。此外，各行业样本量均较大（N 均超过 3000），说明上述中位数对比具有较好的稳定性。对求职者而言，选择行业不仅要看招聘数量，也要结合薪资中位数与样本规模综合判断；住宿餐饮、批发零售等行业虽然岗位吸纳能力不弱，但薪资中位水平偏低，求职时需结合个人预期与职业发展路径权衡。
```js
// 行业薪资中位数对比（只展示有足够薪资样本的行业）
const top10Set = new Set(industryData.map(d => d.industry));
const industrySalary = all
  .filter(d => d.chart === "industry_salary" && top10Set.has(d.label))
  .map(d => ({
    industry: d.label,
    median: Number(d.value),
    salaryN: Number(d.n || 0)
  }))
  .filter(d => d.salaryN >= 5 && Number.isFinite(d.median))
  .sort((a, b) => b.median - a.median);

display(Plot.plot({
  title: "主要行业月薪中位数对比",
  ...chartStyle,
  width: 900,
  height: 380,
  marginLeft: 100,
  marginRight: 140,
  x: {label: "月薪中位数 (元)", grid: true},
  y: {label: "行业", domain: industrySalary.map(d => d.industry)},
  marks: [
    Plot.barX(industrySalary, {x: "median", y: "industry", fill: "#3b82f6", rx: 4}),
    Plot.text(industrySalary, {
      x: "median", y: "industry",
      text: d => `${Math.round(d.median)}元 (N=${d.salaryN})`,
      dx: 5, textAnchor: "start", fontSize: 11
    }),
    Plot.ruleX([0])
  ]
}));
```


## 3. 公司类型与雇主画像
从图中可以看出，民营/私营企业是招聘市场的绝对主体，岗位数约 7.57 万，远超其他公司类型，说明厦门招聘需求高度依赖民营经济。其月薪中位数为 5000 元，处于市场基准水平。上市公司岗位数约 4,978 个，中位薪资 6000 元，在主要类型中最高，显示出较强的薪资吸引力。台资/港资、外资、国企、合资等类型岗位数多在 3,200–4,500 之间，中位薪资多在 4,500–5,000 元波动；事业单位岗位较少（约 412 个），中位薪资 5000 元。整体来看，不同公司类型的岗位规模差异极大，民营是基本盘，上市公司在薪资端更突出；求职者若追求机会规模可关注民营，若更看重薪资与规范度，可重点关注上市公司及外资/合资企业，同时需结合具体岗位和福利综合判断。
```js
// 按公司类型聚合：岗位数、中位薪资、平均招聘人数
const companyData = all
  .filter(d => d.chart === "company_type")
  .map(d => ({
    type: d.label,
    count: Number(d.value),
    median: Number(d.extra || 0)
  }))
  .sort((a, b) => b.count - a.count)
  .slice(0, 10);

display(Plot.plot({
  title: "不同公司类型的岗位数与月薪中位数",
  ...chartStyle,
  width: 1000,
  height: 380,
  marginLeft: 90,
  marginRight: 190,
  marginTop: 40,
  marginBottom: 40,
  x: {label: "岗位数 (个)", grid: true},
  y: {label: "公司类型", domain: companyData.map(d => d.type)},
  marks: [
    Plot.barX(companyData, {x: "count", y: "type", fill: "#60a5fa", rx: 4}),
    Plot.text(companyData, {
      x: "count", y: "type",
      text: d => `${d.count}岗 | 中位${Math.round(d.median)}元`,
      dx: 6, textAnchor: "start", fontSize: 11, fill: "#1f2937"
    }),
    Plot.ruleX([0])
  ]
}));
```

图中展示了招聘信息中福利待遇关键词的 Top 10 分布（按岗位去重统计）。整体来看，“五险”提及岗位数高达 83,981 个，遥遥领先，说明社会保险仍是招聘市场的标配与底线保障；“带薪年假”（55,991）和“节日福利”（53,600）紧随其后，体现出假期与节庆关怀在岗位吸引力中的较高权重。现金与绩效激励方面，“绩效奖金”达 43,234、“年终双薪”达 26,713，反映企业普遍采用业绩挂钩的激励方式；而“住房公积金”仅 40,109，约为“五险”的一半，说明公积金覆盖面仍有提升空间。此外，全勤奖（31,241）、员工旅游（27,375）、专业培训（26,375）及餐饮补贴（22,031）等日常关怀与成长类福利也具备较高提及率。对求职者而言，除薪资中位数外，应重点核查五险一金是否齐全、年假及绩效兑现机制；对招聘方而言，在基础保障同质化的情况下，可通过公积金、培训与弹性福利形成差异化吸引力。同时需注意，福利字段为非结构化文本，存在表述不统一或“宣称未必兑现”的可能，应结合公司类型、工时与实际规模综合判断其真实含金量。
```js
// 福利关键词 Top 10（按岗位去重，拆分顿号/逗号/空格）
const topWelfare = all
  .filter(d => d.chart === "welfare_count")
  .map(d => ({ name: d.label, count: Number(d.value) }))
  .sort((a, b) => b.count - a.count)
  .slice(0, 10);

display(Plot.plot({
  title: "福利待遇关键词 Top 10（按岗位去重）",
  ...chartStyle,
  x: {label: "提及岗位数", grid: true},
  y: {label: "福利项", domain: topWelfare.map(d => d.name)},
  marks: [
    Plot.barX(topWelfare, {x: "count", y: "name", fill: "#3b82f6", rx: 4}),
    Plot.text(topWelfare, {x: "count", y: "name", text: "count", dx: 5, textAnchor: "start"}),
    Plot.ruleX([0])
  ]
}));
```


## 4. 岗位要求：经验、学历、语言、性别/年龄与技能
## 4.1 工作经验与薪资
图中展示的是不同工作年限对应的月薪中位数分布。整体来看，薪资随经验增长呈明显的阶梯式上升趋势：1年经验中位数为 4500 元，随后逐年递增至 5 年的 8000 元；6～10 年稳定在 10000 元，12 年达到峰值 16000 元，15 年回落至 10000 元。右侧非标准年限中，“不限”为 5000 元、“其它工作经验”4750 元、“应届生”4000 元，均处于较低水平。需要注意，12 年、15 年等长年限组样本量通常较小，极值和中位数波动较大，仅作描述性参考；同时，不同岗位构成差异也可能影响年限与薪资的对应关系，不能直接解读为“经验必然导致涨薪”。对求职者而言，3～6 年是从执行岗迈向中坚岗的关键区间，6 年后薪资进入平台期，突破更依赖技能深度、行业选择和管理能力，而非单纯熬年限。
```js
// 经验分组（尽量保留原始文本，避免过度合并造成信息损失）
const expData = all
  .filter(d => d.chart === "exp_salary")
  .map(d => ({
    exp: d.label,
    median: Number(d.value),
    count: Number(d.n || 0)
  }))
  .filter(d => d.count >= 5 && Number.isFinite(d.median))
  .sort((a, b) => {
    const numA = parseInt(a.exp, 10);
    const numB = parseInt(b.exp, 10);
    if (!isNaN(numA) && !isNaN(numB)) return numA - numB;
    if (!isNaN(numA)) return -1;
    if (!isNaN(numB)) return 1;
    return a.exp.localeCompare(b.exp);
  });

display(Plot.plot({
  title: "不同工作年限的月薪中位数",
  ...chartStyle,
  width: 980,
  height: 420,
  marginLeft: 70,
  marginRight: 40,
  marginBottom: 80,
  marginTop: 50,
  x: {label: "工作年限", domain: expData.map(d => d.exp), tickRotate: -30},
  y: {label: "月薪中位数 (元)", grid: true, nice: true},
  marks: [
    Plot.barY(expData, {x: "exp", y: "median", fill: "#3b82f6", rx: 4, insetLeft: 2, insetRight: 2}),
    Plot.text(expData, {
      x: "exp", y: "median",
      text: d => `${Math.round(d.median)}`,
      dy: -10, fontSize: 10, fontWeight: "bold", fill: "#1f2937", textAnchor: "middle"
    }),
    Plot.ruleY([0])
  ]
}));
```
## 4.2 学历与薪资
图中展示了不同学历要求对应的月薪中位数（样本量 N≥5）。整体来看，学历与薪资中位数呈明显的正相关阶梯：博士以 15000 元居首，硕士 8000 元，本科 6000 元，大专与“不限”均为 5000 元，中专、高中 4500 元，初中 4200 元，小学 4000 元。高学历在招聘端仍有明显溢价，尤其硕士及以上与本科、大专拉开差距；但“不限”学历的中位薪资与大专持平，说明部分实操型岗位更看重经验与技能而非文凭。需注意博士（N=29）、小学（N=459）等组样本量相对较小，中位数易受少数岗位影响，仅作参考，不能泛化为普遍规律。对求职者而言，学历提升对进入高薪门槛有帮助，但并非唯一路径；本科及以下人群可通过强化核心技能、积累经验进入高需求岗位，而企业设置学历门槛时也应结合岗位实际能力要求，避免过度筛选。
```js
const eduData = all
  .filter(d => d.chart === "edu_salary")
  .map(d => ({
    edu: d.label,
    median: Number(d.value),
    count: Number(d.n || 0)
  }))
  .filter(d => d.count >= 5)
  .sort((a, b) => b.median - a.median);

display(Plot.plot({
  title: "不同学历的月薪中位数（样本量 N ≥ 5）",
  ...chartStyle,
  x: {label: "月薪中位数 (元)", grid: true},
  y: {label: "学历", domain: eduData.map(d => d.edu)},
  marks: [
    Plot.barX(eduData, {x: "median", y: "edu", fill: "#3b82f6", rx: 4}),
    Plot.text(eduData, {
      x: "median", y: "edu",
      text: d => `${Math.round(d.median)}元 (N=${d.count})`,
      dx: 5, textAnchor: "start", fill: "#1f2937"
    }),
    Plot.ruleX([0])
  ]
}));
```

## 4.3 语言要求
图中展示的是招聘岗位的语言要求分布。整体呈高度集中态势：“不限”岗位高达 89,096 个，占据绝大多数，说明厦门绝大多数岗位并不把外语设为硬性门槛；在有明确语言要求的岗位中，英语一骑绝尘，达到 9,292 个，显著高于其他所有语种，主要集中在国际贸易、跨境电商、IT及外资/台资企业。其余语种需求极小众，“其他”754 个、汉语 340 个、日语 317 个，西班牙语、德语、闽南语均不足 50 个，统计意义有限。对求职者而言，英语是性价比最高的外语加分项，若非明确瞄准日资、德资或特定外贸市场，无需盲目投入小语种；同时需注意“不限”包含未明确填写的情况，不等于岗位完全不需要语言沟通能力，极小样本语种亦仅作样本内参考。
```js
const langData = all
  .filter(d => d.chart === "lang_count")
  .map(d => ({ lang: d.label, count: Number(d.value) }))
  .sort((a, b) => b.count - a.count)
  .slice(0, 8);

display(Plot.plot({
  title: "岗位语言要求分布",
  ...chartStyle,
  x: {label: "岗位数", grid: true},
  y: {label: "语言要求", domain: langData.map(d => d.lang)},
  marks: [
    Plot.barX(langData, {x: "count", y: "lang", fill: "#3b82f6", rx: 4}),
    Plot.text(langData, {x: "count", y: "lang", text: "count", dx: 5, textAnchor: "start"}),
    Plot.ruleX([0])
  ]
}));
```
## 4.4 性别与年龄
图中展示的是岗位的性别与年龄门槛分布。性别方面，“无”明确性别要求的岗位约 9.25 万个，占 92.5%，说明绝大多数招聘岗位不设性别门槛；在明确要求的岗位中，“女”约 6,974 个（7.0%），明显多于“男”的 575 个（0.6%），这通常与文员、行政、客服、服装等特定岗位结构有关，仅反映样本内招聘偏好，不代表能力差异。年龄方面，按最小年龄下限逐岁统计，岗位集中在 20–25 岁区间，30 岁以上要求迅速衰减；该指标仅反映“最小年龄下限”，不能代表岗位上限或行业整体偏好，且部分岗位可能未填写年龄要求。对求职者而言，绝大多数岗位并无硬性性别年龄限制，不必过度受个别门槛焦虑；对招聘方而言，除特殊岗位外，应尽量避免不必要的性别与年龄限定，减少合规风险与人才筛选偏差。
```js
// 1. 性别分布：数量 + 占比
const sexTotal = all.filter(d => d.chart === "sex_count").reduce((s, d) => s + Number(d.value), 0);
const sexData = all
  .filter(d => d.chart === "sex_count")
  .map(d => ({
    sex: d.label,
    count: Number(d.value),
    pct: Number(d.value) / sexTotal
  }))
  .sort((a, b) => b.count - a.count);

display(Plot.plot({
  title: "岗位性别要求分布（岗位数与占比）",
  ...chartStyle,
  width: 760,
  height: 260,
  marginLeft: 90,
  marginRight: 120,
  x: {label: "岗位数 (个)", grid: true},
  y: {label: "性别要求", domain: sexData.map(d => d.sex)},
  marks: [
    Plot.barX(sexData, {x: "count", y: "sex", fill: "#3b82f6", rx: 4}),
    Plot.text(sexData, {
      x: "count", y: "sex",
      text: d => `${d.count.toLocaleString()} (${(d.pct * 100).toFixed(1)}%)`,
      dx: 6, textAnchor: "start", fontSize: 11, fill: "#1f2937"
    }),
    Plot.ruleX([0])
  ]
}));
// 2. 最小年龄分布（过滤异常，按岁数分箱）+ 中位数参考线
const ageDist = all
  .filter(d => d.chart === "age_min_dist")
  .map(d => ({ age: String(d.label), count: Number(d.value) }));

display(Plot.plot({
  title: "岗位最小年龄要求分布",
  ...chartStyle,
  width: 760,
  height: 360,
  marginLeft: 60,
  marginRight: 40,
  marginBottom: 50,
  x: {label: "最小年龄要求 (岁)", domain: ageDist.map(d => d.age), tickRotate: -30},
  y: {label: "岗位数 (个)", grid: true},
  marks: [
    Plot.barY(ageDist, {x: "age", y: "count", fill: "#3b82f6", fillOpacity: 0.85, rx: 4}),
    Plot.ruleY([0])
  ]
}));
```
## 4.5 技能需求 Top 15
图中展示了招聘要求中出现频率最高的 15 项技能。整体来看，CAD 和 C 语言类岗位需求最为突出，说明厦门制造、建筑及电子工程类岗位对工程制图与 C 语言开发需求最集中；ERP、办公软件（office/Office/Excel/EXCEL）、PPT、PS/Photoshop 等构成第二梯队，多对应企业管理软件、通用办公与设计工具；R、Hive、SPSS 等相对靠后。需注意技能词存在别名与噪声问题，如 Excel/EXCEL、Office/office、PS/Photoshop 被重复拆分为多个条目，部分单字母或短词可能是分词/截断造成的噪声，不能直接视为独立技能；建议先做技能标准化合并，再结合实际岗位语义解读。对求职者而言，CAD、C 语言、ERP、Office/Excel、PS 等高频技能仍是可优先补强的方向；对教育机构而言，应聚焦高频工具与实战场景，同时避免被未清洗的短字母词误导。
```js
// 拆分技能并按岗位去重（同一岗位重复技能只算一次）
const topSkills = all
  .filter(d => d.chart === "skill_count")
  .map(d => ({ skill: d.label, count: Number(d.value) }))
  .sort((a, b) => b.count - a.count)
  .slice(0, 15);

display(Plot.plot({
  title: "招聘要求中出现频率 Top 15 的技能",
  ...chartStyle,
  x: {label: "提及该技能的岗位数", grid: true},
  y: {label: "技能", domain: topSkills.map(d => d.skill)},
  marks: [
    Plot.barX(topSkills, {x: "count", y: "skill", fill: "#3b82f6", rx: 4}),
    Plot.text(topSkills, {x: "count", y: "skill", text: "count", dx: 5, textAnchor: "start"}),
    Plot.ruleX([0])
  ]
}));
```



## 5. 核心发现、行动建议与局限

### 核心发现
- **行业分布集中**：IT互联网是绝对主力，建筑、电子技术、住宿餐饮、机械设备重工等构成第二、第三梯队；行业薪资中位数存在差异，需结合需求与薪资一起判断。
- **学历与经验影响薪资**：经验要求越高、学历要求越高，中位薪资总体越高；但不少岗位写“不限”，说明实操技能与经验仍是重要变量。
- **技能是最可行动的抓手**：高频技能集中在 CAD、C 语言、ERP、办公软件、PS 等工具/工程能力上，求职者可优先补齐高频技能，再扩展低频高薪技能。

### 行动建议
- **求职者**：优先补齐高频刚需技能，同时关注经验门槛；不要只看平均薪资，用中位数和分布判断自己的定位。
- **教育机构**：课程设计优先覆盖高频技能与真实业务场景，避免只讲基础理论。
- **招聘方**：薪资定位参考同行业中位数而非均值；关注福利、工作时间等对实际吸引力的影响。

### 局限
- 静态截面数据，不能推断长期趋势或因果。
- 地点字段可能包含周边城市岗位，需进一步区分“厦门本地岗位”与“厦门企业外地岗位”。
- 技能/福利为非结构化文本，存在别名与噪声；小样本分组不做强比较。
- 薪资为招聘端月薪，不代表实际到手或总包（期权、年终奖未完整反映）。
- 为控制网页体积与加载性能，线上仅读取聚合后的指标结果，原始明细不随网页公开。
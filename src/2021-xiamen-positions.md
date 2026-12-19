# 厦门岗位招聘数据分析报告

> **数据来源**：2021年厦门招聘数据  
> **数据规模**：100077条清洗后样本数据  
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
const data = await FileAttachment("data/2021-xiamen-positions/handle_-2021-xiamen-positions.csv").csv({typed: true});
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

// 通用中位数函数
const median = (arr) => {
  const a = arr.filter(x => Number.isFinite(x)).sort((x, y) => x - y);
  if (!a.length) return NaN;
  const m = Math.floor(a.length / 2);
  return a.length % 2 ? a[m] : (a[m - 1] + a[m]) / 2;
};

// 有效薪资过滤：排除空值、过低/过高异常值
const validSalary = (d) => {
  const s = Number(d["薪资"]);
  return Number.isFinite(s) && s >= 1000 && s <= 200000;
};

// 解析招聘人数：数字直接取；否则尝试提取数字；“若干”按缺失处理，不强行造数
const parseNum = (v) => {
  const n = Number(String(v ?? "").replace(/[^\d.]/g, ""));
  return Number.isFinite(n) && n > 0 ? n : null;
};

const salaries = data.filter(validSalary).map(d => Number(d["薪资"]));
const salaryMedian = median(salaries);
const salaryMean = salaries.length ? salaries.reduce((a, b) => a + b, 0) / salaries.length : NaN;
const companyCount = new Set(data.map(d => d["公司"]).filter(Boolean)).size;
const headcounts = data.map(d => parseNum(d["招聘人数"])).filter(x => x != null);
const totalHeadcount = headcounts.reduce((a, b) => a + b, 0);
display(html`
<div class="kpi-grid">
  <div class="kpi-card"><div class="kpi-value">${data.length.toLocaleString()}</div><div class="kpi-label">岗位数</div></div>
  <div class="kpi-card"><div class="kpi-value">${companyCount.toLocaleString()}</div><div class="kpi-label">招聘企业数（去重）</div></div>
  <div class="kpi-card"><div class="kpi-value">${totalHeadcount.toLocaleString()}</div><div class="kpi-label">可解析招聘人数合计</div></div>
  <div class="kpi-card"><div class="kpi-value">${Math.round(salaryMedian).toLocaleString()}元</div><div class="kpi-label">月薪中位数</div></div>
  <div class="kpi-card"><div class="kpi-value">${Math.round(salaryMean).toLocaleString()}元</div><div class="kpi-label">月薪均值（参考）</div></div>
</div>
`);
```


```js
document.addEventListener("click", (e) => {
  const fig = e.target.closest("figure");
  if (!fig) return;
  if (fig.classList.contains("zoomed")) {
    fig.classList.remove("zoomed");
    document.body.classList.remove("zoom-open");
  } else if (e.target.closest("svg")) {
    document.querySelectorAll("figure.zoomed").forEach(f => f.classList.remove("zoomed"));
    fig.classList.add("zoomed");
    document.body.classList.add("zoom-open");
  }
});
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") {
    document.querySelectorAll("figure.zoomed").forEach(f => f.classList.remove("zoomed"));
    document.body.classList.remove("zoom-open");
  }
});
```
## 2. 行业情况：需求与薪资一起看
IT互联网是绝对主力，占样本总岗位约 20%，规模远超第二名。这说明厦门数字经济及互联网相关企业招聘需求最为旺盛，是吸纳就业的核心基本盘。
第二梯队包括其他、建筑和电子技术，反映出厦门具备较强的建筑与电子制造产业基础，这两类行业招聘需求较为稳定。生活服务与制造业构成第三梯队，岗位需求相对均衡，主要起到区域性民生与制造支撑作用。对求职者而言，若以机会最多为首要目标，应优先关注 IT互联网；但厦门并非单一产业结构，建筑、电子、住宿餐饮、机械制造等行业同样具备一定吸纳能力，求职选择仍可多元化。
```js
// 按行业统计：岗位数 + 中位薪资
const industryMap = new Map();
data.forEach(d => {
  const ind = d["行业"] || "未标注";
  if (!industryMap.has(ind)) industryMap.set(ind, { count: 0, salaries: [] });
  const item = industryMap.get(ind);
  item.count += 1;
  if (validSalary(d)) item.salaries.push(Number(d["薪资"]));
});

const industryData = Array.from(industryMap.entries())
  .map(([industry, v]) => ({
    industry,
    count: v.count,
    median: median(v.salaries),
    salaryN: v.salaries.length
  }))
  .filter(d => d.count >= 5)
  .sort((a, b) => b.count - a.count)
  .slice(0, 10);
  // 行业岗位数 Top 10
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
const industrySalary = industryData.filter(d => d.salaryN >= 5 && Number.isFinite(d.median))
  .sort((a, b) => b.median - a.median);

display(Plot.plot({
  title: "主要行业月薪中位数对比",
  ...chartStyle,
  x: {label: "月薪中位数 (元)", grid: true},
  y: {label: "行业", domain: industrySalary.map(d => d.industry)},
  marks: [
    Plot.barX(industrySalary, {x: "median", y: "industry", fill: "#3b82f6", rx: 4}),
    Plot.text(industrySalary, {
      x: "median", y: "industry",
      text: d => `${Math.round(d.median)}元 (N=${d.salaryN})`,
      dx: 5, textAnchor: "start"
    }),
    Plot.ruleX([0])
  ]
}));
```


## 3. 公司类型与雇主画像
从图中可以看出，民营/私营企业是招聘市场的绝对主体，岗位数达 75,698 个，远超其他公司类型，说明厦门招聘需求高度依赖民营经济。其月薪中位数为 5000 元，处于市场基准水平。上市公司岗位数 4,978 个，中位薪资 6,000 元，在主要类型中最高，显示出较强的薪资吸引力。台资/港资、外资、国企、合资等类型岗位数在 3,000–4,500 之间，中位薪资多在 4,500–5,000 元波动；事业单位岗位较少（412 个），中位薪资 5,000 元；“未知”类型仅 55 个，参考意义有限。整体来看，不同公司类型的岗位规模差异极大，民营是基本盘，上市公司在薪资端更突出；求职者若追求机会规模可关注民营，若更看重薪资与规范度，可重点关注上市公司及外资/合资企业，同时需结合具体岗位和福利综合判断。
```js
// 按公司类型聚合：岗位数、中位薪资、平均招聘人数
const companyMap = new Map();
data.forEach(d => {
  const type = d["公司类型"] || "未标注";
  if (!companyMap.has(type)) companyMap.set(type, { count: 0, salaries: [], nums: [] });
  const item = companyMap.get(type);
  item.count += 1;
  if (validSalary(d)) item.salaries.push(Number(d["薪资"]));
  const n = parseNum(d["招聘人数"]);
  if (n != null) item.nums.push(n);
});

const companyData = Array.from(companyMap.entries())
  .map(([type, v]) => ({
    type,
    count: v.count,
    median: median(v.salaries),
    salaryN: v.salaries.length,
    avgNum: v.nums.length ? v.nums.reduce((a, b) => a + b, 0) / v.nums.length : NaN
  }))
  .filter(d => d.count >= 5)
  .sort((a, b) => b.count - a.count)
  .slice(0, 10);
display(Plot.plot({
  title: "不同公司类型的岗位数与月薪中位数",
  ...chartStyle,
  width: 1000,          // 👈 放宽画布
  height: 380,
  marginLeft: 90,       // 👈 左侧够放“公司类型”和标签即可，不要过大
  marginRight: 190,     // 👈 关键：给右侧长标签留足空间，防截断
  marginTop: 40,
  marginBottom: 40,
  x: {
    label: "岗位数 (个)",
    grid: true
  },
  y: {
    label: "公司类型",
    domain: companyData.map(d => d.type)
  },
  marks: [
    Plot.barX(companyData, {
      x: "count",
      y: "type",
      fill: "#60a5fa",
      rx: 4
    }),
    Plot.text(companyData, {
      x: "count",
      y: "type",
      text: d => `${d.count}岗 | 中位${Math.round(d.median)}元`,
      dx: 6,
      textAnchor: "start",
      fontSize: 11,
      fill: "#1f2937"
    }),
    Plot.ruleX([0])
  ]
}));
```

图中展示了招聘信息中福利待遇关键词的 Top 10 分布（按岗位去重统计）。整体来看，“五险”提及岗位数高达 83,981 个，遥遥领先，说明社会保险仍是招聘市场的标配与底线保障；“带薪年假”（55,991）和“节日福利”（53,600）紧随其后，体现出假期与节庆关怀在岗位吸引力中的较高权重。现金与绩效激励方面，“绩效奖金”达 43,234、“年终双薪”达 26,713，反映企业普遍采用业绩挂钩的激励方式；而“住房公积金”仅 40,109，约为“五险”的一半，说明公积金覆盖面仍有提升空间。此外，全勤奖（31,241）、员工旅游（27,375）、专业培训（26,375）及餐饮补贴（22,031）等日常关怀与成长类福利也具备较高提及率。对求职者而言，除薪资中位数外，应重点核查五险一金是否齐全、年假及绩效兑现机制；对招聘方而言，在基础保障同质化的情况下，可通过公积金、培训与弹性福利形成差异化吸引力。同时需注意，福利字段为非结构化文本，存在表述不统一或“宣称未必兑现”的可能，应结合公司类型、工时与实际规模综合判断其真实含金量。
```js
// 福利关键词 Top 10（按岗位去重，拆分顿号/逗号/空格）
const welfareCounts = {};
data.forEach((d, idx) => {
  const w = d["福利待遇"];
  if (!w) return;
  const items = String(w).split(/[、,，\s]+/).map(s => s.trim()).filter(Boolean);
  const seen = new Set();
  items.forEach(item => {
    if (seen.has(item)) return;
    seen.add(item);
    welfareCounts[item] = (welfareCounts[item] || 0) + 1;
  });
});

const topWelfare = Object.entries(welfareCounts)
  .map(([name, count]) => ({ name, count }))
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
const expMap = new Map();
data.forEach(d => {
  const exp = d["工作年限"] || "未标注";
  if (!expMap.has(exp)) expMap.set(exp, { count: 0, salaries: [] });
  const item = expMap.get(exp);
  item.count += 1;
  if (validSalary(d)) item.salaries.push(Number(d["薪资"]));
});

const expData = Array.from(expMap.entries())
  .map(([exp, v]) => ({ exp, count: v.count, median: median(v.salaries), salaryN: v.salaries.length }))
  .filter(d => d.count >= 5 && Number.isFinite(d.median))
  .sort((a, b) => {
    // 数字年限优先排序，“不限/应届/未标注”放后面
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
  width: 980,          // 👈 拉宽，减少拥挤和留白
  height: 420,
  marginLeft: 70,      // 👈 减小左侧留白
  marginRight: 40,     // 👈 减小右侧留白
  marginBottom: 80,
  marginTop: 50,
  x: {
    label: "工作年限",
    domain: expData.map(d => d.exp),
    tickRotate: -30
  },
  y: {
    label: "月薪中位数 (元)",
    grid: true,
    nice: true
  },
  marks: [
    Plot.barY(expData, {
      x: "exp",
      y: "median",
      fill: "#3b82f6",
      rx: 4,
      insetLeft: 2,
      insetRight: 2
    }),
    Plot.text(expData, {
      x: "exp",
      y: "median",
      text: d => `${Math.round(d.median)}`,
      dy: -10,          // 👈 保持正上方
      fontSize: 10,
      fontWeight: "bold",
      fill: "#1f2937",
      textAnchor: "middle"   // 👈 居中，不再左右错位
      // 👈 删掉 dx，避免人为偏移
    }),
    Plot.ruleY([0])
  ]
}));

```
## 4.2 学历与薪资
图中展示了不同学历要求对应的月薪中位数（样本量 N≥5）。整体来看，学历与薪资中位数呈明显的正相关阶梯：博士以 15000 元居首，硕士 8000 元，本科 6000 元，大专与“不限”均为 5000 元，中专、高中 4500 元，初中 4200 元，小学 4000 元。高学历在招聘端仍有明显溢价，尤其硕士及以上与本科、大专拉开差距；但“不限”学历的中位薪资与大专持平，说明部分实操型岗位更看重经验与技能而非文凭。需注意博士（N=29）、小学（N=459）等组样本量相对较小，中位数易受少数岗位影响，仅作参考，不能泛化为普遍规律。对求职者而言，学历提升对进入高薪门槛有帮助，但并非唯一路径；本科及以下人群可通过强化核心技能、积累经验进入高需求岗位，而企业设置学历门槛时也应结合岗位实际能力要求，避免过度筛选。
```js
const eduData = Array.from(
  data.filter(validSalary).reduce((map, d) => {
    const edu = d["学历"] || "未标注";
    if (!map.has(edu)) map.set(edu, []);
    map.get(edu).push(Number(d["薪资"]));
    return map;
  }, new Map())
).map(([edu, arr]) => ({ edu, median: median(arr), count: arr.length }))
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
const langData = Object.entries(
  data.reduce((acc, d) => {
    const lang = d["语言"] || "未标注";
    acc[lang] = (acc[lang] || 0) + 1;
    return acc;
  }, {})
).map(([lang, count]) => ({ lang, count }))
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
图中展示的是岗位的性别与年龄门槛分布。性别方面，“无”明确性别要求的岗位高达 92,482 个，占 92.5%，说明绝大多数招聘岗位不设性别门槛；在明确要求的岗位中，“女”为 6,974 个（7.0%），明显多于“男”的 575 个（0.6%），这通常与文员、行政、客服、服装等特定岗位结构有关，仅反映样本内招聘偏好，不代表能力差异。年龄方面，有明确最小年龄要求的岗位呈明显右偏分布，主要集中在 20–25 岁区间，峰值在 20–22 岁附近，中位数约 22 岁，30 岁以上要求迅速衰减；这说明基础岗位对年轻人有较强倾向，但也需注意该指标仅反映“最小年龄下限”，不能代表岗位上限或行业整体偏好，且部分岗位可能出于合规或表述习惯未填年龄要求。对求职者而言，绝大多数岗位并无硬性性别年龄限制，不必过度受个别门槛焦虑；对招聘方而言，除特殊岗位外，应尽量避免不必要的性别与年龄限定，减少合规风险与人才筛选偏差。
```js
// 1. 性别分布：数量 + 占比
const sexTotal = data.length;
const sexData = Object.entries(
  data.reduce((acc, d) => {
    const sex = d["性别"] || "未标注";
    acc[sex] = (acc[sex] || 0) + 1;
    return acc;
  }, {})
).map(([sex, count]) => ({
  sex,
  count,
  pct: count / sexTotal
})).sort((a, b) => b.count - a.count);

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
      x: "count",
      y: "sex",
      text: d => `${d.count.toLocaleString()} (${(d.pct * 100).toFixed(1)}%)`,
      dx: 6,
      textAnchor: "start",
      fontSize: 11,
      fill: "#1f2937"
    }),
    Plot.ruleX([0])
  ]
}));

// 2. 最小年龄分布（过滤异常，按岁数分箱）+ 中位数参考线
const ageMins = data
  .map(d => Number(d["最小年龄"]))
  .filter(n => Number.isFinite(n) && n >= 16 && n <= 65);

const ageMinMedian = median(ageMins);
const ageMinMean = ageMins.reduce((a, b) => a + b, 0) / ageMins.length;

display(Plot.plot({
  title: "岗位最小年龄要求分布",
  ...chartStyle,
  width: 760,
  height: 360,
  marginLeft: 60,
  marginRight: 40,
  marginBottom: 50,
  x: {label: "最小年龄要求 (岁)", grid: true},
  y: {label: "岗位数 (个)", grid: true},
  marks: [
    Plot.rectY(ageMins, Plot.binX(
      {y: "count"},
      {x: d => d, thresholds: 25, fill: "#3b82f6", fillOpacity: 0.85}
    )),
    Plot.ruleX([ageMinMedian], {
      stroke: "#ef4444",
      strokeWidth: 2,
      strokeDasharray: "6,4"
    }),
    Plot.text([ageMinMedian], {
      x: d => d,
      y: "max",
      text: d => `中位数 ${Math.round(d)} 岁`,
      dy: -10,
      fill: "#ef4444",
      fontWeight: "bold",
      fontSize: 11
    }),
    Plot.ruleY([0])
  ]
}));
```
## 4.5 技能需求 Top 15
图中展示了招聘要求中出现频率最高的 15 项技能。整体来看，CAD（4,019）和 C（3,845）断层领先，说明厦门制造、建筑及电子工程类岗位对工程制图与 C 语言开发需求最集中；ERP（2,135）、B（2,111）、S（1,943）、office（1,905）、D（1,875）、K（1,819）构成第二梯队，多对应企业管理软件、办公软件及特定技术缩写；PPT（1,792）、PS（1,768）、Excel（1,685）、EXCEL（1,480）、Photoshop（1,228）、Office（1,226）、A（1,212）集中在设计、办公与通用工具。需注意技能词存在明显别名与噪声问题，如 Excel/EXCEL、Office/office、PS/Photoshop 被重复拆分为多个条目，B、S、D、K、A 等单字母项大概率是分词或截断造成的噪声，不能直接视为独立技能；建议先做技能标准化合并，再结合实际岗位语义解读。对求职者而言，CAD、C 语言、ERP、Office/Excel、PS 等高频技能仍是可优先补强的方向；对教育机构而言，应聚焦高频工具与实战场景，同时避免被未清洗的短字母词误导。
```js
// 拆分技能并按岗位去重（同一岗位重复技能只算一次）
const skillCounts = {};
data.forEach(d => {
  const s = d["技能"];
  if (!s) return;
  const skills = String(s).split(/[、,，/]+/).map(x => x.trim()).filter(Boolean);
  const seen = new Set();
  skills.forEach(skill => {
    if (seen.has(skill)) return;
    seen.add(skill);
    skillCounts[skill] = (skillCounts[skill] || 0) + 1;
  });
});

const topSkills = Object.entries(skillCounts)
  .map(([skill, count]) => ({ skill, count }))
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

## 5. 简易预测模型：薪资特征估算与基线对比
说明：静态截面数据不适合预测“未来趋势”；这里做一个可解释的简易薪资估算模型，用于辅助判断“具备某些特征时薪资大致处于什么区间”，并明确对比基线，不夸大成因果结论。
```js
// 模型目标：基于工作年限、学历、公司类型估计月薪
// 方案：分组中位数预测（可解释、抗极端值），与全局中位数基线做 MAE 对比
const modelData = data.filter(validSalary).map(d => ({
  salary: Number(d["薪资"]),
  exp: d["工作年限"] || "未标注",
  edu: d["学历"] || "未标注",
  ctype: d["公司类型"] || "未标注"
}));

// 固定随机种子划分 80/20 训练/测试，保证可复现
let seed = 42;
const rand = () => {
  seed = (seed * 9301 + 49297) % 233280;
  return seed / 233280;
};
const shuffled = modelData.slice().sort(() => rand() - 0.5);
const split = Math.floor(shuffled.length * 0.8);
const train = shuffled.slice(0, split);
const test = shuffled.slice(split);

// 全局中位数基线
const globalBase = median(train.map(d => d.salary));

// 按“经验+学历”分组中位数；样本不足时回退到经验组或全局
const groupMedians = (rows, keyFn) => {
  const map = new Map();
  rows.forEach(r => {
    const k = keyFn(r);
    if (!map.has(k)) map.set(k, []);
    map.get(k).push(r.salary);
  });
  return new Map([...map.entries()].map(([k, arr]) => [k, median(arr)]));
};
const expMed = groupMedians(train, r => r.exp);
const eduMed = groupMedians(train, r => r.edu);
const expEduMed = groupMedians(train, r => `${r.exp}|${r.edu}`);

const predict = (r) => {
  const key = `${r.exp}|${r.edu}`;
  if (expEduMed.has(key)) return expEduMed.get(key);
  if (expMed.has(r.exp)) return expMed.get(r.exp);
  if (eduMed.has(r.edu)) return eduMed.get(r.edu);
  return globalBase;
};

const mae = (rows, fn) => rows.length
  ? rows.reduce((s, r) => s + Math.abs(r.salary - fn(r)), 0) / rows.length
  : NaN;

const baselineMAE = mae(test, () => globalBase);
const modelMAE = mae(test, predict);
display(html`
<p><strong>测试集评估</strong>：全局中位数基线 MAE = <strong>${Math.round(baselineMAE)} 元</strong>；
“经验+学历”分组中位数模型 MAE = <strong>${Math.round(modelMAE)} 元</strong>。</p>
<p>结论：该简易模型仅用于说明哪些特征对薪资估算有帮助；若误差仍较大，说明薪资还受行业、技能、企业规模、福利等未纳入因素影响。模型不能用于预测未来市场趋势，也不能解释因果。</p>
`);
```
## 6. 核心发现、行动建议与局限
核心发现
行业分布集中：IT互联网、机械设备重工、服装纺织皮革是招聘大头；但行业薪资中位数存在差异，需结合需求与薪资一起判断。
 
学历与经验影响薪资：经验要求越高、学历要求越高，中位薪资总体越高；但不少岗位写“不限”，说明实操技能与经验仍是重要变量。

技能是最可行动的抓手：高频技能集中在常见工具/工程能力上，求职者可优先补齐高频技能，再扩展低频高薪技能。

行动建议
求职者：优先补齐高频刚需技能，同时关注经验门槛；不要只看平均薪资，用中位数和分布判断自己的定位。

教育机构：课程设计优先覆盖高频技能与真实业务场景，避免只讲基础理论。

招聘方：薪资定位参考同行业中位数而非均值；关注福利、工作时间等对实际吸引力的影响。

局限
静态截面数据，不能推断长期趋势或因果。

地点字段可能包含周边城市岗位，需进一步区分“厦门本地岗位”与“厦门企业外地岗位”。

技能/福利为非结构化文本，存在别名与噪声；小样本分组不做强比较。

薪资为招聘端月薪，不代表实际到手或总包（期权、年终奖未完整反映）。


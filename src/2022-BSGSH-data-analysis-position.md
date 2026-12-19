# 招聘岗位数据分析报告

> **数据来源**：BOSS直聘（2022年数据分析岗位）  
> **数据规模**：原始数据 N=949 条，清洗后 N=894 条  
> **分析工具**：Power BI / Observable Plot  
> **核心指标定义**：招聘年薪中位数 = 薪资区间下限与上限的平均值 × 薪月数。代表企业愿意给出的预算中位水平，非实际员工薪酬。  
> **分析边界说明**：本报告基于静态截面数据，结论仅反映该样本期内的市场特征。

本报告旨在探究数据分析岗位的**市场需求、薪资水平与技能偏好**。通过对样本数据的多维拆解，我们得出以下三大核心结论：

- **市场需求**：北上广深杭机会均等，互联网与电商是基本盘。
- **薪资真相**：10-20万是主流，5年经验是薪资跃升关键点，学历非核心门槛。
- **技能方向**：SQL与Python是刚需敲门砖，游戏/互金/大厂提供更高溢价。

---
<!-- 全局样式设置：居中、背景色、卡片式图表 -->
<style>
  /* 整体网页最大宽度和背景 */
  body { background-color: #f8f9fa; color: #333; }
  main { max-width: 1000px !important; margin: 0 auto; padding: 2rem !important; }
  
  /* 让图表居中，并加个白底阴影卡片 */
  figure {
    display: flex;
    flex-direction: column;
    align-items: center;
    background: white;
    padding: 2rem;
    border-radius: 12px;
    box-shadow: 0 4px 6px rgba(0,0,0,0.05);
    margin: 2rem 0;
  }
  
  /* 图表内部字体设置 */
  svg { font-family: system-ui, -apple-system, sans-serif; }
  h1, h2 { text-align: center; color: #1f2937; }
  h2 { margin-top: 3rem; border-bottom: 2px solid #e5e7eb; padding-bottom: 10px; }
  /* 优化开头的引用块样式 */
  blockquote {
    background-color: #ffffff !important;
    border-left: 5px solid #3b82f6 !important;
    color: #4b5563 !important;
    padding: 1.5rem 2rem !important;
    border-radius: 8px;
    box-shadow: 0 4px 6px rgba(0,0,0,0.05);
    margin: 2rem 0;
  }
  blockquote p {
    margin-bottom: 0.8rem;
    line-height: 1.6;
  }
  blockquote strong {
    color: #1f2937;
  }
</style>

## 市场大盘：城市分布

从城市维度来看，北上广深杭的岗位数量差异不大，均在 160-184 个之间。这说明数据类岗位的地域分布较为均匀，求职者有较广的地域选择空间。

```js
const jobs = await FileAttachment("data/2022-BSGSH-data-analysis-position/2022-BSGSH-data-analysis-position.csv").csv({typed: true});
import * as Plot from "npm:@observablehq/plot";
const cityData = Object.entries(
  jobs.reduce((acc, d) => {
    acc[d["城市"]] = (acc[d["城市"]] || 0) + 1;
    return acc;
  }, {})
).map(([city, count]) => ({ city, count })).sort((a, b) => b.count - a.count);
display(Plot.plot({
  title: "样本岗位数按城市分布",
  width: 700,
  height: 400,
  marginTop: 40,
  x: {label: "城市", domain: cityData.map(d => d.city)},
  y: {label: "岗位数 (个)", grid: true},
  marks: [
    Plot.barY(cityData, {x: "city", y: "count", fill: "#3b82f6", rx: 4}),
    Plot.text(cityData, {x: "city", y: "count", text: "count", dy: -10, fontSize: 14, fontWeight: "bold"}),
    Plot.ruleY([0])
  ]
}));
```

## 薪资揭秘：经验与年薪
薪资随经验呈显著的阶梯式增长。值得注意的是，『在校/应届』的中位数（21.5万）甚至略高于『3-5年』（19.8万）。这反映了大厂校招的起薪溢价，也说明1-3年经验者若无核心竞争力易遭『倒挂』。经验跨越5年后（28万）薪资发生质变。
```js
const expGroups = ["1年以内", "1-3年", "3-5年", "5-10年", "10年以上", "在校/应届", "经验不限"];
const expData = expGroups.map(exp => {
  const groupJobs = jobs.filter(d => d["工作经验"] === exp && d["平均年薪"] > 0);
  const salaries = groupJobs.map(d => d["平均年薪"]).sort((a, b) => a - b);
  const median = salaries.length ? (salaries.length % 2 === 0 ? (salaries[salaries.length/2 - 1] + salaries[salaries.length/2]) / 2 : salaries[Math.floor(salaries.length/2)]) : 0;
  return { exp, median: median / 10000, count: groupJobs.length };
}).filter(d => d.count > 0);
display(Plot.plot({
  title: "不同经验组的招聘年薪中位数 (样本期)",
  width: 700,
  height: 400,
  marginBottom: 60,
  marginTop: 40,
  x: {label: "工作经验", domain: expGroups, tickRotate: -30},
  y: {label: "招聘年薪中位数 (万元)", grid: true},
  marks: [
    Plot.barY(expData, {x: "exp", y: "median", fill: "#3b82f6", rx: 4}),
    Plot.text(expData, {x: "exp", y: "median", text: d => `${d.median.toFixed(1)}万`, dy: -10, fontWeight: "bold"}),
    Plot.text(expData, {x: "exp", y: 0, text: d => `N=${d.count}`, dy: -5, fill: "white", fontSize: 12}),
    Plot.ruleY([0])
  ]
}));
```
## 薪资揭秘：学历与年薪
本科与硕士是行业的绝对主力。两者薪资差距极小（19.2万 vs 18.3万），说明该岗位属于“实操导向型”，学历溢价不明显，实战经验与技能往往比学历更重要。
```js
const eduData = Array.from(
  jobs.reduce((map, d) => {
    const edu = d["学历"];
    const salary = d["平均年薪"];
    if (edu && salary > 0) {
      if (!map.has(edu)) map.set(edu, []);
      map.get(edu).push(salary);
    }
    return map;
  }, new Map())
).map(([edu, salaries]) => {
  salaries.sort((a, b) => a - b);
  const mid = Math.floor(salaries.length / 2);
  const median = salaries.length % 2 !== 0 ? salaries[mid] : (salaries[mid - 1] + salaries[mid]) / 2;
  return { edu, median: median / 10000, count: salaries.length };
}).filter(d => d.count >= 5).sort((a, b) => b.median - a.median);
display(Plot.plot({
  title: "不同学历的招聘年薪中位数 (样本量 N ≥ 5)",
  width: 800,
  height: 300,
  marginLeft: 100,
  marginRight: 150,
  x: {label: "招聘年薪中位数 (万元)", grid: true},
  y: {label: "学历", domain: eduData.map(d => d.edu)},
  marks: [
    Plot.barX(eduData, {x: "median", y: "edu", fill: "#3b82f6", rx: 4}),
    Plot.text(eduData, {x: "median", y: "edu", text: d => `${d.median.toFixed(1)}万 (N=${d.count})`, dx: 5, textAnchor: "start", fill: "white", fontSize: 12}),
    Plot.ruleX([0])
  ]
}));
```
## 市场大盘：Top 10 行业
行业岗位薪资前三位分别是游戏（33.3万）、互联网（24.0万）、互联网金融（22.6万）。游戏与互金呈现“少而精”的高薪特征；而互联网不仅量大，薪资也高，是求职首选。
```js
const topIndustries = Array.from(
  jobs.reduce((map, d) => {
    const ind = d["公司行业"];
    const salary = d["平均年薪"];
    if (ind && salary > 0) {
      if (!map.has(ind)) map.set(ind, []);
      map.get(ind).push(salary);
    }
    return map;
  }, new Map())
).map(([ind, salaries]) => {
  salaries.sort((a, b) => a - b);
  const mid = Math.floor(salaries.length / 2);
  const median = salaries.length % 2 !== 0 ? salaries[mid] : (salaries[mid - 1] + salaries[mid]) / 2;
  return { ind, median: median / 10000, count: salaries.length };
})
.filter(d => d.count >= 10)
.sort((a, b) => b.count - a.count)
.slice(0, 10)
.sort((a, b) => b.median - a.median);
display(Plot.plot({
  title: "样本量前 10 行业的招聘年薪中位数",
  width: 800,
  height: 400,
  marginLeft: 100,
  marginRight: 150,
  x: {label: "招聘年薪中位数 (万元)", grid: true},
  y: {label: "公司行业", domain: topIndustries.map(d => d.ind)},
  marks: [
    Plot.barX(topIndustries, {x: "median", y: "ind", fill: "#3b82f6", rx: 4}),
    Plot.text(topIndustries, {x: "median", y: "ind", text: d => `${d.median.toFixed(1)}万 (N=${d.count})`, dx: 5, textAnchor: "start", fill: "white", fontSize: 12}),
    Plot.ruleX([0])
  ]
}));
```
## 薪资揭秘：薪资区间分布
10-20万年薪是数据分析师的绝对主流区间（占比超 50%），说明市场对具备一定经验的执行层人才需求最旺盛。10万以下初级岗位较少，意味着零基础低薪入职的窗口较窄。
```js
const salaryBins = [
  { label: "10万以下", min: 0, max: 100000 },
  { label: "10-15万", min: 100000, max: 150000 },
  { label: "15-20万", min: 150000, max: 200000 },
  { label: "20-30万", min: 200000, max: 300000 },
  { label: "30-50万", min: 300000, max: 500000 },
  { label: "50万以上", min: 500000, max: Infinity }
];

const salaryData = salaryBins.map(bin => {
  const count = jobs.filter(d => d["平均年薪"] >= bin.min && d["平均年薪"] < bin.max).length;
  return { label: bin.label, count };
});
display(Plot.plot({
  title: "招聘年薪区间分布",
  width: 700,
  height: 400,
  marginTop: 40,
  x: {label: "年薪区间", domain: salaryBins.map(b => b.label)},
  y: {label: "岗位数 (个)", grid: true},
  marks: [
    Plot.barY(salaryData, {x: "label", y: "count", fill: "#3b82f6", rx: 4}),
    Plot.text(salaryData, {x: "label", y: "count", text: "count", dy: -10, fontWeight: "bold"}),
    Plot.ruleY([0])
  ]
}));
```
## 技能红利：Top 15 技能需求
岗位要求掌握技能中，SQL（247次）、数学/统计（226次）、数据分析/挖掘经验（225次）、Python（199次）最为重要。这是进入该行业的敲门砖。
```js
const skillCounts = {};
const seenSkills = new Set();
jobs.forEach(d => {
  const skillsStr = d["要求技能"];
  if (skillsStr) {
    const skills = skillsStr.split("|").map(s => s.trim()).filter(Boolean);
    skills.forEach(skill => {
      const key = `${d["序号"]}_${skill}`;
      if (!seenSkills.has(key)) {
        seenSkills.add(key);
        skillCounts[skill] = (skillCounts[skill] || 0) + 1;
      }
    });
  }
});

const topSkills = Object.entries(skillCounts)
  .map(([skill, count]) => ({ skill, count }))
  .sort((a, b) => b.count - a.count)
  .slice(0, 15);
  display(Plot.plot({
  title: "技能需求 Top 15 (按岗位去重)",
  width: 800,
  height: 500,
  marginLeft: 220,
  marginRight: 60,
  x: {label: "包含该技能的岗位数", grid: true},
  y: {label: null, domain: topSkills.map(d => d.skill)},
  marks: [
    Plot.barX(topSkills, {x: "count", y: "skill", fill: "#3b82f6", rx: 4}),
    Plot.text(topSkills, {x: "count", y: "skill", text: "count", dx: 6, textAnchor: "start", fontWeight: "bold"}),
    Plot.ruleX([0])
  ]
}));
```
## 技能红利：高频技能与薪资四象限
从散点图可以看出，右下角的 SQL、Python 属于高频刚需技能，是就业的敲门砖；而位于左上角的 Hive、机器学习建模经验，属于低频高薪技能，适合作为进阶方向。
```js
const skillStats = {};
jobs.forEach(d => {
  const skillsStr = d["要求技能"];
  const salary = d["平均年薪"];
  if (skillsStr && salary > 0) {
    const skills = skillsStr.split("|").map(s => s.trim()).filter(Boolean);
    skills.forEach(skill => {
      if (!skillStats[skill]) skillStats[skill] = { count: 0, salaries: [] };
      skillStats[skill].count += 1;
      skillStats[skill].salaries.push(salary);
    });
  }
});

const scatterData = Object.entries(skillStats)
  .filter(([_, stats]) => stats.count >= 10)
  .map(([skill, stats]) => {
    stats.salaries.sort((a, b) => a - b);
    const mid = Math.floor(stats.salaries.length / 2);
    const median = stats.salaries.length % 2 !== 0 ? stats.salaries[mid] : (stats.salaries[mid - 1] + stats.salaries[mid]) / 2;
    return { skill, count: stats.count, median: median / 10000 };
  });

const allSalaries = jobs.map(d => d["平均年薪"]).filter(s => s > 0).sort((a, b) => a - b);
const globalMedian = allSalaries.length % 2 !== 0 ? allSalaries[Math.floor(allSalaries.length / 2)] / 10000 : (allSalaries[allSalaries.length / 2 - 1] + allSalaries[allSalaries.length / 2]) / 20000;
display(Plot.plot({
  title: "技能覆盖率与薪资四象限 (样本量 N ≥ 10)",
  width: 1000,          // 👈 画布放大，减少整体留白
  height: 520,
  marginLeft: 150,      // 👈 给左侧长技能名留足空间
  marginRight: 150,     // 👈 右侧长标签不截断
  marginTop: 50,
  marginBottom: 60,
  x: {label: "含该技能的岗位数", grid: true},
  y: {label: "含该技能的招聘年薪中位数 (万元)", grid: true},
  marks: [
    Plot.ruleX([20], {stroke: "#ccc", strokeDasharray: "4,4"}),
    Plot.ruleY([globalMedian], {stroke: "#ccc", strokeDasharray: "4,4"}),
    Plot.dot(scatterData, {
      x: "count", y: "median",
      r: 6, fill: "#3b82f6", fillOpacity: 0.8
    }),
    Plot.text(scatterData, {
      x: "count", y: "median",
      text: d => {
        // 缩短过长技能名，避免遮挡；不改变原始数据
        const s = d.skill;
        return s.length > 10 ? s.slice(0, 9) + "…" : s;
      },
      dy: -12,
      dx: d => d.count > 180 ? -8 : 0,  // 右侧大值标签略向左偏，避免被裁
      textAnchor: d => d.count > 180 ? "end" : "middle",
      fontSize: 10,
      fill: "#1f2937"
    })
  ]
}));
```

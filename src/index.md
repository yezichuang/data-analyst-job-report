# 📊 数据分析作品集

> 这里是叶子的数据分析作品集总站。点击下方卡片，即可进入对应的独立分析报告。
> 所有报告均基于真实招聘数据，使用 Python / Power BI / Observable Plot 完成清洗与可视化。
> 当前已收录 **2 个** 项目，持续更新中……

<style>
  /* 全局风格设置（与子页面保持一致） */
  body { background-color: #f8f9fa; color: #333; font-family: system-ui, -apple-system, sans-serif; }
  main { max-width: 1000px !important; margin: 0 auto; padding: 2rem !important; }

  /* 卡片容器网格 */
  .portfolio-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
    gap: 1.5rem;
    margin-top: 2rem;
  }

  /* 单个卡片样式 */
  .card {
    display: block;
    background: #ffffff;
    border-radius: 12px;
    padding: 1.8rem;
    text-decoration: none !important;
    color: #333 !important;
    box-shadow: 0 4px 12px rgba(0,0,0,0.06);
    transition: transform 0.2s ease, box-shadow 0.2s ease;
    border: 1px solid #e5e7eb;
  }
  .card:hover {
    transform: translateY(-4px);
    box-shadow: 0 10px 20px rgba(59, 130, 246, 0.15);
    border-color: #3b82f6;
  }

  /* 卡片内文字 */
  .card-tag {
    display: inline-block;
    background: #eff6ff;
    color: #2563eb;
    font-size: 0.75rem;
    font-weight: 600;
    padding: 0.25rem 0.75rem;
    border-radius: 999px;
    margin-bottom: 0.8rem;
  }
  .card-title {
    font-size: 1.25rem;
    font-weight: 700;
    color: #111827;
    margin-bottom: 0.6rem;
  }
  .card-desc {
    font-size: 0.9rem;
    color: #6b7280;
    line-height: 1.6;
  }
  .card-footer {
    margin-top: 1.2rem;
    font-size: 0.85rem;
    color: #3b82f6;
    font-weight: 600;
  }

  /* 未完成/预留卡片 */
  .card-placeholder {
    background: #f3f4f6;
    border: 2px dashed #d1d5db;
    box-shadow: none;
    cursor: default;
    pointer-events: none;
  }
  .card-placeholder .card-title { color: #9ca3af; }
  .card-placeholder .card-desc { color: #9ca3af; }
  .card-placeholder .card-tag { background: #e5e7eb; color: #9ca3af; }
</style>

<div class="portfolio-grid">

  <!-- 项目 1：招聘数据分析报告 -->
  <a class="card" href="/2022-BSGSH-data-analysis-position">
    <span class="card-tag">SQL · Python · Power BI</span>
    <div class="card-title">近千条数据分析岗位招聘分析（北上广深杭）</div>
    <div class="card-desc">
      基于 949 条清洗后的招聘数据，多维拆解城市、经验、学历、行业与技能需求，发现 5 年经验是薪资分水岭，SQL/Python 为高薪敲门砖。
    </div>
    <div class="card-footer">点击查看报告 →</div>
  </a>

  <!-- 项目 2：厦门岗位数据分析 -->
  <a class="card" href="/2021-xiamen-positions">
    <span class="card-tag">Python · Observable Plot</span>
    <div class="card-title">十万条厦门岗位招聘数据分析</div>
    <div class="card-desc">
      聚焦厦门本地招聘市场，分析行业分布、月薪区间、学历溢价及技能热词，为求职者和教育机构提供本地化参考。
    </div>
    <div class="card-footer">点击查看报告 →</div>
  </a>
<!--

  <div class="card card-placeholder">
    <span class="card-tag">待添加</span>
    <div class="card-title">未来新项目预留 1</div>
    <div class="card-desc">可将未来的淘宝分析、用户增长分析等新报告加入此处。只需复制上方的卡片代码，替换标题与链接即可。</div>
  </div>


  <div class="card card-placeholder">
    <span class="card-tag">待添加</span>
    <div class="card-title">未来新项目预留 2</div>
    <div class="card-desc">本首页已支持网格自动排版，新增卡片会自动排列，保持页面整洁。</div>
  </div>
-->
</div>
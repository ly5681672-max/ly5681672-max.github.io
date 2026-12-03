---
layout: page
permalink: /publications/
title: 论文成果
description: 李亚倩参与发表的催化科学、微观动力学及机器学习研究论文
nav: false
nav_order: 2
hide_missing_publication_previews: true
---

2026 年 10 月核验 ResearchGate 时，收录记录包含 **23 篇独立期刊论文和 2 份对应的预印本版本**。以下按 DOI 去重展示期刊论文。

本站现收录 **{{ site.data.publication_stats.journal_count }} 篇独立期刊论文**，新成果经 DOI、作者和出版信息核验后自动更新。

**学术主页：** [ORCID](https://orcid.org/0009-0004-7005-8512) · [Google Scholar](https://scholar.google.com/citations?user=ReMQrbIAAAAJ&hl=zh-CN) · [Web of Science ResearcherID](https://www.webofscience.com/wos/author/rid/GVT-4395-2022) · [ResearchGate](https://www.researchgate.net/profile/Yaqian-Li-10)。

<div class="academic-publication-list">
  {% include author_role_highlights.liquid %}
  {% include bib_search.liquid %}

  <div class="publications">
    {% bibliography %}
  </div>
</div>

{% assign patent_items = site.data.patents.patents %}
{% if patent_items.size > 0 %}
<section class="academic-patents-section" aria-labelledby="academic-patents-heading">
  <h2 id="academic-patents-heading">专利成果 · Patents</h2>
  <ol class="academic-patents-list">
    {% for patent in patent_items %}
      <li class="academic-patent-entry">
        <div class="academic-patent-date">
          <strong>{{ patent.year | escape }}</strong>
          {% if patent.status %}<span>{{ patent.status | escape }}</span>{% endif %}
        </div>
        <div class="academic-patent-main">
          <h3>{{ patent.title | escape }}</h3>
          {% if patent.inventors %}<p>{{ patent.inventors | escape }}</p>{% endif %}
          {% if patent.number %}<p>{{ patent.number | escape }}</p>{% endif %}
          {% if patent.url %}<a href="{{ patent.url | escape }}" rel="noopener noreferrer" target="_blank">专利详情 ↗</a>{% endif %}
        </div>
      </li>
    {% endfor %}
  </ol>
</section>
{% endif %}

## 早期预印本版本（2 条，不重复计入期刊论文数）

以下两条分别是上面期刊论文的早期版本，ResearchGate 同时记录了预印本与期刊论文。

1. **Rational Screening of Metal Single-Atom-Doped ZSM-5 to Promote Ring-Opening Cracking of Cycloalkanes to Light Olefins** — 2024 年 SSRN 预印本：[10.2139/ssrn.4924683](https://doi.org/10.2139/ssrn.4924683)；对应 2025 年 _Fuel_ 期刊论文：[10.1016/j.fuel.2024.133486](https://doi.org/10.1016/j.fuel.2024.133486)。
2. **Redox CeO2 substituted Na2WO4-Mn catalyst for high-throughput chemical looping oxidative coupling of methane** — 2024 年 SSRN 预印本：[10.2139/ssrn.5041418](https://doi.org/10.2139/ssrn.5041418)；对应 2025 年 _Applied Catalysis B: Environment and Energy_ 期刊论文：[10.1016/j.apcatb.2025.125108](https://doi.org/10.1016/j.apcatb.2025.125108)。

**统计口径：** 2026 年 10 月的 ResearchGate 历史记录为 23 篇独立期刊论文及 2 份预印本；本站实际论文数为 **{{ site.data.publication_stats.journal_count }} 篇**，自动更新后也会同步变化。

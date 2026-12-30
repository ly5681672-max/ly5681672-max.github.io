---
layout: about
title: 首页
permalink: /
subtitle: 热催化 · 烯烃环氧化 · 机理驱动的智能催化剂设计

profile:
  align: right
  image: yaqian-li-portrait.jpg
  image_circular: true
  more_info: >
    <p>博士研究生 · 中国石油大学（华东）</p>
selected_papers: false
social: true

announcements:
  enabled: false

latest_posts:
  enabled: false
---

我是**李亚倩（Yaqian Li）**，中国石油大学（华东）化学工程学院博士研究生，师从冯翔教授。博士阶段主要研究**烯烃环氧化非均相热催化剂设计与反应机理**，硕士阶段研究醇类催化氧化。

研究重点是利用第一性原理计算、微观动力学与机器学习，建立催化活性位电子结构、反应能量与动力学性能之间的关联，探索面向绿色选择性氧化的催化剂理性设计方法。

[ORCID](https://orcid.org/0009-0004-7005-8512) · [Google Scholar](https://scholar.google.com/citations?user=ReMQrbIAAAAJ&hl=zh-CN) · [Web of Science](https://www.webofscience.com/wos/author/rid/GVT-4395-2022) · [ResearchGate](https://www.researchgate.net/profile/Yaqian-Li-10)

[全部论文成果](/publications/) · [CatMAP 科研代码](https://github.com/ly5681672-max/catmap)

## 近期动态

{% assign home_updates = site.news | sort: "date" | reverse %}
<div class="academic-latest-posts">
{% for item in home_updates limit:5 %}
  <div class="academic-latest-post">
    <time datetime="{{ item.date | date: '%Y-%m-%d' }}">{{ item.date | date: '%Y.%m.%d' }}</time>
    <a href="{{ item.url | relative_url }}">{{ item.title | escape }}</a>
  </div>
{% else %}
  <p>暂无已核验的学术动态，科研学习笔记请见<a href="/blog/">学习笔记</a>。</p>
{% endfor %}
</div>

[查看全部科研动态 →](/news/)

## 代表性成果

现收录 **{{ site.data.publication_stats.journal_count }} 篇独立期刊论文**，新成果经 DOI、作者和出版信息核验后自动更新。详见[全部论文成果](/publications/)。

<div class="publications">
{% include author_role_highlights.liquid %}
{% bibliography --group_by none --query @*[selected=true]* %}
</div>

[查看全部论文成果 →](/publications/)

## 待投成果

<div class="pending-publications">
{% assign pending_papers = site.data.pending_publications | sort: "updated_on" | reverse %}
{% if pending_papers.size > 0 %}
  <div class="pp-count">共 {{ pending_papers.size }} 篇 · 最近一次有记录的投稿进度</div>
  {% for paper in pending_papers %}
    <div class="pp-line">
      <div class="pp-title">{{ paper.title | escape }}</div>
      <div class="pp-authors">
        {% if paper.separate_corresponding_author %}Co-authors: {% endif %}{% for author in paper.authors %}{% unless forloop.first %}{% if forloop.last %}{% if forloop.length > 2 %},{% endif %} and {% else %}, {% endif %}{% endunless %}{% if author == "Yaqian Li" %}<strong>{{ author | escape }}</strong>{% else %}{{ author | escape }}{% endif %}{% endfor %}
      </div>
      {% if paper.separate_corresponding_author %}
        <div class="pp-corresponding">Corresponding author: {{ paper.separate_corresponding_author | escape }}</div>
      {% endif %}
      <div class="pp-meta"><em>{{ paper.journal | escape }}</em><span class="pp-status pp-{{ paper.status | escape }}">
        {% case paper.status %}
          {% when "submitted" %}Submitted
          {% when "with_editor" %}With Editor
          {% when "under_review" %}Under Review
          {% when "required_reviews_completed" %}Required Reviews Completed
          {% when "decision_in_process" %}Decision in Process
          {% when "major_revision" %}Major Revision
          {% when "minor_revision" %}Minor Revision
          {% when "revision_submitted" %}Revision Submitted
          {% when "accepted" %}Accepted
          {% when "revision" %}Revision
          {% else %}Unverified
        {% endcase %}
      </span></div>
    </div>
  {% endfor %}
{% else %}
  <p>暂无经核验可展示的待投成果。</p>
{% endif %}
</div>

## 研究方向

**博士主线｜烯烃环氧化：** 含钛分子筛及异核活性位的构效关系、过氧中间体转化、催化反应机理与动力学。

**硕士方向｜醇类氧化：** 多元醇选择性催化氧化与催化剂设计。

**核心方法｜计算热催化与智能设计：** VASP（DFT）电子结构与反应能垒分析、CatMAP / MKMCXX 微观动力学、SISSO 与可解释催化描述符；具备一定分子动力学基础。

**研究特色：** 以热催化反应机理为基础，贯通活性位结构、反应能量、动力学性能与描述符建模，探索具有物理意义的催化剂智能筛选方法。

相关内容见[科研项目](/projects/)、[CatMAP 中文教程](/catmap/)及[文献笔记](/literature/)。

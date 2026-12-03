---
layout: page
title: 央国企岗位与研究院动态
permalink: /career-opportunities/
description: 每日追踪广州央国企、研究院的催化化工博士与研发岗位
nav: true
nav_order: 4.5
---

<link rel="stylesheet" href="{{ '/assets/css/career-opportunities.css' | relative_url }}">

本模块以本站[个人简介](/)、[科研项目](/projects/)和[论文成果](/publications/)为专业背景依据，持续发现广州央企、国企、研究院及技术中心的催化化工研发机会。重点关注工业催化、计算催化、石油化工、化工新材料和 AI 辅助化工研发。

<div class="career-jobs-summary">
  <p><strong>首选地点：</strong>广东省广州市</p>
  <p><strong>重点对象：</strong>央企总部及下属单位、国有企业、企业研究院、技术中心、博士后工作站</p>
  <p><strong>岗位优先级：</strong>在读博士优先关注应届生校园招聘（含春招、秋招、提前批、补录），同时跟踪博士后、研发社招和科研实习</p>
</div>

{% assign feed = site.data.career_job_updates %}
{% if feed.generated_at %}
<p class="career-jobs-meta">最近自动检索：{{ feed.generated_at | escape }} · 检索成功 {{ feed.queries_succeeded }}/{{ feed.queries_total }} 组查询 · 近 {{ feed.lookback_days }} 天回溯窗口（非招聘有效期）</p>
{% else %}
<p class="career-jobs-meta">自动检索数据尚未首次生成；首次定时任务运行后将在此显示结果。</p>
{% endif %}

## 重点跟踪的广州央企研究院与技术单位

<p class="career-jobs-note">以下单位依据公开官网资料建立观察名单，代表业务方向与个人背景存在值得研究的交集；不代表当前有招聘空缺，也不预设一定符合岗位硬性专业条件。</p>

{% for unit in site.data.career_target_units.units %}
<article class="career-job-card">
  <div class="career-job-meta"><span>{{ unit.ownership | escape }}</span><span>{{ unit.status | escape }}</span></div>
  <h3>{{ unit.name | escape }}</h3>
  <p><strong>工作地点：</strong>{{ unit.location | escape }}</p>
  <p><strong>重点研究方向：</strong>{% for tag in unit.focus %}<span class="career-job-tag">{{ tag | escape }}</span>{% endfor %}</p>
  <p><strong>建议关注岗位：</strong>{{ unit.watch_roles | join: "、" | escape }}</p>
  <p><strong>个人方向匹配：</strong>{{ unit.fit | escape }}</p>
  <p class="career-job-note">{{ unit.evidence_note | escape }}</p>
  <p>{% for source in unit.sources %}<a href="{{ source.url | escape }}" target="_blank" rel="noopener noreferrer">{{ source.label | escape }} ↗</a>{% unless forloop.last %} · {% endunless %}{% endfor %}</p>
</article>
{% endfor %}

## 每日发现的岗位与招聘线索

每日检索近一年（365 天）的公告，优先关注应届毕业生校招。近期校招及摘要明确显示截止日期尚未过去的校招置顶；历史公告保留供了解历年招聘批次、单位与专业要求。校招届别及个人毕业时间是否匹配须以原公告核实，不将历史公告当作当前可投递岗位。

<p class="career-jobs-note">自动检索结果分为两类：PROVISIONAL 表示发布来源属于白名单官方域名，但岗位细节仍需打开公告核实；UNVERIFIED 表示第三方平台线索，必须回溯用人单位官方公告。自动发现不等于招聘仍在有效期，也不等于已确认适合投递。</p>

{% assign groups = "campus,other,archive" | split: "," %}
{% for group in groups %}
  {% case group %}
  {% when "campus" %}
    <h3>优先关注 · 校园招聘</h3>
  {% when "other" %}
    <h3>其他近期招聘线索 · 研发、博士后及实习</h3>
  {% when "archive" %}
    <h3>近一年历史招聘参考 · 非当前有效岗位清单</h3>
  {% endcase %}
  {% assign jobs = feed.jobs | where: "display_group", group | sort: "publication_date" | reverse %}
  {% if jobs.size > 0 %}
  {% for job in jobs %}
  <article class="career-job-card">
    <div class="career-job-meta">
      <span>{{ job.publication_date | default: "发布日期待核实" | escape }}</span>
      <span class="career-job-status">{{ job.status | escape }}</span>
      <span>{{ job.recruitment_type | default: "招聘类型待核实" | escape }}</span>
      <span>匹配分 {{ job.match_score }}</span>
    </div>
    <h3>{{ job.title | escape }}</h3>
    <p><strong>发布来源：</strong>{{ job.publisher | escape }}（{{ job.publisher_domain | escape }}）</p>
    <p><strong>方向：</strong>{% for tag in job.industry_tags %}<span class="career-job-tag">{{ tag | escape }}</span>{% endfor %}</p>
    <p><strong>地点线索：</strong>{{ job.location | escape }}</p>
    {% if job.summary != "" %}<p>{{ job.summary | escape }}</p>{% endif %}
    <p><strong>报名时间：</strong>{{ job.application_deadline | default: "截止日期待核实" | escape }}（摘要线索）</p>
    <p class="career-job-note">{{ job.timing_note | escape }}</p>
    <p class="career-job-note">{{ job.status_note | escape }}</p>
    {% if job.official_notice_url != "" %}
      <p><a href="{{ job.official_notice_url | escape }}" target="_blank" rel="noopener noreferrer">打开原始招聘公告 ↗</a></p>
    {% elsif job.publisher_url != "" %}
      <p><a href="{{ job.publisher_url | escape }}" target="_blank" rel="noopener noreferrer">打开发布单位官网 ↗</a> · <a href="{{ job.discovery_url | escape }}" target="_blank" rel="noopener noreferrer">查看检索线索 ↗</a></p>
    {% else %}
      <p><a href="{{ job.discovery_url | escape }}" target="_blank" rel="noopener noreferrer">查看检索线索 ↗</a></p>
    {% endif %}
  </article>
  {% endfor %}
  {% else %}
  <p>本组暂无符合筛选条件的线索；不代表相关单位没有招聘计划。</p>
  {% endif %}
{% endfor %}

## 重点官方招聘入口

以下入口用于二次核验，岗位详情、报名条件及截止日期以用人单位原始公告为准。

- [中国石化招聘平台](https://job.sinopec.com/)
- [中国石油官网](https://www.cnpc.com.cn/)
- [中国中化官网](https://www.sinochem.com/)
- [中国海油官网](https://www.cnooc.com.cn/)
- [中石化（广东）高端材料研究院](https://gdgd.sinopec.com/gdgd/index.shtml)
- [中科院广州化学有限公司招聘信息](https://www.gic.cas.cn/zpxx/zpxx/)
- [国务院国资委](https://www.sasac.gov.cn/)
- [国聘网（招聘线索入口，需回溯官方公告）](https://www.iguopin.com/)

## 个人方向与岗位匹配标准

| 方向 | 重点匹配岗位 |
|---|---|
| 工业催化与催化剂研发 | 异相催化、催化反应机理、分子筛、选择性氧化 |
| 化学工程与炼化工艺 | 石油化工、精细化工、反应工程、工艺研发 |
| 计算催化与 AI 辅助化工研发 | DFT、CatMAP、微观动力学、机器学习辅助催化剂设计 |
| 化工新材料与低碳化学 | 材料模拟与研发、碳转化、绿色化工 |

仅有通用算法或人工智能关键词、但无化工科研证据的岗位不予推荐。检索分数仅是关键词排序，不代表满足学历、专业、毕业时间和招聘有效期等硬性要求。

## 信息核验规则

- `CONFIRMED`：官方招聘公告已核对岗位、条件、地点和有效期。
- `PROVISIONAL`：来自官方域名的自动发现结果，尚待人工核对完整公告。
- `UNVERIFIED`：第三方招聘线索，未回溯官方公告。
- `OUTDATED`：招聘已截止或信息过期。

自动检索每日运行；仅在发现可追溯来源的招聘线索时更新数据。没有新信息时保留已有有效记录，不生成虚构岗位。

## 企业深度背调

发现值得关注的单位后，为该企业单独建立 Markdown 调研档案，统一存放于 `career/央企调研/`。参见[央企与国企调研档案说明](../career/央企调研/README.md)。

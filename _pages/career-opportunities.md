---
layout: page
title: 央国企岗位与研究院动态
permalink: /career-opportunities/
description: 每日追踪广州及周边央企国企、研究院、博士与技术研发岗位
nav: true
nav_order: 4.5
---

<link rel="stylesheet" href="{{ '/assets/css/career-opportunities.css' | relative_url }}">

本模块根据你的职业方向，持续发现广东省广州市的央企、国企、研究院及技术中心招聘信息。重点覆盖能源电力、虚拟电厂、综合能源、石油化工、催化材料和人工智能科研应用。

<div class="career-jobs-summary">
  <p><strong>首选地点：</strong>广东省广州市</p>
  <p><strong>重点对象：</strong>央企总部及下属单位、国有企业、企业研究院、技术中心、博士后工作站</p>
  <p><strong>岗位优先级：</strong>博士/博士后、科研研发、技术研究、算法与能源数字化岗位</p>
</div>

{% assign feed = site.data.career_job_updates %}
{% if feed.generated_at %}
<p class="career-jobs-meta">最近自动检索：{{ feed.generated_at | escape }} · 检索成功 {{ feed.queries_succeeded }}/{{ feed.queries_total }} 组查询 · 近 {{ feed.lookback_days }} 天信息</p>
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

<p class="career-jobs-note">自动检索结果分为两类：PROVISIONAL 表示发布来源属于白名单官方域名，但岗位细节仍需打开公告核实；UNVERIFIED 表示第三方平台线索，必须回溯用人单位官方公告。自动发现不等于招聘仍在有效期，也不等于已确认适合投递。</p>

{% assign jobs = feed.jobs | sort: "match_score" | reverse %}
{% if jobs.size > 0 %}
  {% for job in jobs %}
  <article class="career-job-card">
    <div class="career-job-meta">
      <span>{{ job.publication_date | default: "发布日期待核实" | escape }}</span>
      <span class="career-job-status">{{ job.status | escape }}</span>
      <span>匹配分 {{ job.match_score }}</span>
    </div>
    <h3>{{ job.title | escape }}</h3>
    <p><strong>发布来源：</strong>{{ job.publisher | escape }}（{{ job.publisher_domain | escape }}）</p>
    <p><strong>方向：</strong>{% for tag in job.industry_tags %}<span class="career-job-tag">{{ tag | escape }}</span>{% endfor %}</p>
    <p><strong>地点线索：</strong>{{ job.location | escape }}</p>
    {% if job.summary != "" %}<p>{{ job.summary | escape }}</p>{% endif %}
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
<p>当前数据集中暂无符合筛选条件的岗位线索。系统不会为了填充页面而编造岗位；请同时查看下方官方招聘入口。</p>
{% endif %}

## 重点官方招聘入口

以下入口用于每日发现后的二次核验。岗位详情、报名条件及截止日期以招聘单位原始公告为准。

- [南方电网招聘平台](https://zhaopin.csg.cn/)
- [国家电网招聘平台](https://zhaopin.sgcc.com.cn/)
- [中国石化招聘平台](https://job.sinopec.com/)
- [国家能源集团招聘平台](https://zhaopin.chnenergy.com.cn/)
- [中国华能招聘平台](https://zhaopin.chng.com.cn/)
- [国务院国资委](https://www.sasac.gov.cn/)
- [中国公共招聘网](https://job.mohrss.gov.cn/)
- [国聘网（招聘线索入口，需回溯官方公告）](https://www.iguopin.com/)

## 个人方向与岗位匹配标准

| 方向 | 重点匹配岗位 |
|---|---|
| 能源电力与虚拟电厂 | 虚拟电厂、需求响应、综合能源、电力数字化、能源数据与平台研发 |
| AI 与科研数字化 | AI+能源、科学计算、机器学习、算法研发、科研平台 |
| 石油化工与催化材料 | 催化剂研发、工艺研发、计算催化、材料模拟、企业研究院 |

## 信息核验规则

- `CONFIRMED`：官方招聘公告已核对岗位、条件、地点和有效期。
- `PROVISIONAL`：来自官方域名的自动发现结果，尚待人工核对完整公告。
- `UNVERIFIED`：第三方招聘线索，未回溯官方公告。
- `OUTDATED`：招聘已截止或信息过期。

自动检索每日运行；仅在发现可追溯来源的招聘线索时更新数据。没有新信息时保留已有有效记录，不生成虚构岗位。

## 企业深度背调

发现值得关注的单位后，为该企业单独建立 Markdown 调研档案，统一存放于 `career/央企调研/`。参见[央企与国企调研档案说明](../career/央企调研/README.md)。

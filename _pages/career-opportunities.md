---
layout: page
title: 意向企业动态
permalink: /career-opportunities/
description: 广州、深圳及周边央国企研究院、设计院及博士后科研工作站的热催化与计算催化博士研发机会
nav: false
nav_order: 4.5
---

<link rel="stylesheet" href="{{ '/assets/css/career-opportunities.css' | relative_url }}?v=career-application-timeline-20261227-v1">

<link rel="stylesheet" href="{{ '/assets/css/career-workbench.css' | relative_url }}?v=20261227-v3">

<link rel="stylesheet" href="{{ '/assets/css/career-enterprise-library.css' | relative_url }}?v=20261227-v2">

<link rel="stylesheet" href="{{ '/assets/css/career-archive.css' | relative_url }}?v=20261227-v1">

<link rel="stylesheet" href="{{ '/assets/css/career-my-research.css' | relative_url }}?v=private-20261228-v2">

<div class="career-dashboard career-workbench" id="career-workbench">
{% assign feed = site.data.career_job_updates %}
<aside class="career-wb-sidebar" aria-label="职业规划导航">
  <h2>职业规划</h2>
  <nav class="career-wb-nav">
    <a href="#career-workbench-today" aria-current="location"><i class="fa-solid fa-calendar-check" aria-hidden="true"></i><span>今日决策</span></a>
    <a href="#career-workbench-jobs"><i class="fa-solid fa-layer-group" aria-hidden="true"></i><span>岗位决策中心</span></a>
    <a href="#career-my-research"><i class="fa-solid fa-lock" aria-hidden="true"></i><span>我的调研公司</span></a>
    <a href="#career-application-calendar"><i class="fa-solid fa-calendar-days" aria-hidden="true"></i><span>年度投递日历</span></a>
    <a href="#career-workbench-enterprises"><i class="fa-solid fa-building" aria-hidden="true"></i><span>意向企业库</span></a>
    <a href="#career-workbench-archive"><i class="fa-solid fa-folder-open" aria-hidden="true"></i><span>调研与证据档案</span></a>
  </nav>
  <p class="career-wb-profile"><i class="fa-solid fa-graduation-cap" aria-hidden="true"></i> 2029届博士 · 广州优先</p>
</aside>
<div class="career-wb-main">
{% include career-workbench.html feed=feed %}

<section class="career-employer-section" id="career-application-calendar">
<h2>年度招聘投递日历</h2>
<p class="career-jobs-meta">央国企正式就业优先 · 全年覆盖春招、秋招、补录、提前批和科研专项 · 按实际日期倒序排列；建议准备日不是未来官方报名日期。所有日期为北京时间，未公开的日期不推测。</p>
{% assign calendar = site.data.career_recruitment_plans.annual_application_calendar %}
{% assign calendar_soe = calendar.companies | where: "group", "soe" %}
{% assign calendar_other = calendar.companies | where_exp: "c", "c.group != 'soe'" %}
{% assign calendar_companies = calendar_soe | concat: calendar_other %}
{% assign timeline_groups = "soe,other" | split: "," %}
{% for timeline_group in timeline_groups %}
{% if timeline_group == "soe" %}
{% assign group_companies = calendar_soe %}
{% else %}
{% assign group_companies = calendar_other %}
{% endif %}
{% comment %}Sort by actual known start, publication, event or deadline; unknown dates are not invented. IDs are stable source keys.{% endcomment %}
{%- capture timeline_keys -%}
{%- for company in group_companies -%}
{%- for batch in company.history -%}
{%- assign sort_date = batch.application_start | default: batch.publication_date | default: batch.event_date | default: batch.application_deadline | default: "0000-00-00" -%}
{{ sort_date }}~{{ company.id }}~{{ batch.id }}|
{%- endfor -%}
{%- endfor -%}
{%- endcapture -%}
{% assign sorted_keys = timeline_keys | split: "|" | sort | reverse %}
<h3 class="career-timeline-heading">{% if timeline_group == "soe" %}央国企 · 历年招聘时间{% else %}其他企业与科研机构 · 历年招聘时间{% endif %}</h3>
{% assign seen_companies = "|" %}
{% assign pending_started = false %}
<div class="career-application-timeline">
{% for key in sorted_keys %}
{% assign parts = key | split: "~" %}
{% if parts.size == 3 %}
{% assign company = group_companies | where: "id", parts[1] | first %}
{% assign batch = company.history | where: "id", parts[2] | first %}
{% assign company_token = company.id | prepend: "|" | append: "|" %}
{% assign first_company = false %}
{% unless seen_companies contains company_token %}
{% assign first_company = true %}
{% assign seen_companies = seen_companies | append: company.id | append: "|" %}
{% endunless %}
{% if parts[0] == "0000-00-00" and pending_started == false %}
{% assign pending_started = true %}
<p class="career-timeline-pending-label">以下批次尚无可确认日期</p>
{% endif %}
<article class="career-timeline-entry{% if parts[0] == "0000-00-00" %} career-timeline-entry-pending{% endif %}" id="calendar-{{ batch.id | escape }}">
<div class="career-timeline-date">
{% if batch.application_start %}
<span class="career-timeline-date-kind">网申{% if batch.application_deadline %}起止{% else %}开始{% endif %}</span>
<time datetime="{{ batch.application_start | escape }}">{{ batch.application_start | escape }}</time>{% if batch.application_deadline %}<span class="career-timeline-date-separator">至</span><time datetime="{{ batch.application_deadline | escape }}">{{ batch.application_deadline | escape }}</time>{% endif %}
{% elsif batch.publication_date %}
<span class="career-timeline-date-kind">公告发布</span><time datetime="{{ batch.publication_date | escape }}">{{ batch.publication_date | escape }}</time>
{% elsif batch.event_date %}
<span class="career-timeline-date-kind">宣讲日期</span><time datetime="{{ batch.event_date | escape }}">{{ batch.event_date | escape }}</time>
{% elsif batch.application_deadline %}
<span class="career-timeline-date-kind">网申截止</span><time datetime="{{ batch.application_deadline | escape }}">{{ batch.application_deadline | escape }}</time>
{% else %}
<span class="career-timeline-date-kind">日期待核实</span>
{% endif %}
</div>
<div class="career-timeline-card">
<h4{% if first_company %} id="calendar-{{ company.id | escape }}"{% endif %}>{{ company.name | escape }}</h4>
<p class="career-timeline-batch">{% if batch.cohort %}{{ batch.cohort }}届 · {% endif %}{{ batch.batch | escape }}</p>
{% if batch.application_start or batch.application_deadline %}
<p class="career-timeline-window"><strong>网申：</strong>{{ batch.application_start | default: "待核实" | escape }} 至 <strong>{{ batch.application_deadline | default: "待核实" | escape }}{% if batch.deadline_time %} {{ batch.deadline_time | escape }}{% endif %}</strong></p>
{% else %}
<p class="career-jobs-meta">网申开始及截止：待核实</p>
{% endif %}
{% if batch.publication_date and batch.application_start %}<p class="career-jobs-meta">公告发布：{{ batch.publication_date | escape }}</p>{% endif %}
{% if batch.event_date %}<p class="career-jobs-meta">宣讲：{{ batch.event_date | escape }}（非网申日期）</p>{% endif %}
{% if company.prepare_mmdd.size > 0 and first_company %}
<p class="career-timeline-prepare"><strong>每年建议关注：</strong>{{ company.prepare_mmdd | join: "、" | escape }}</p>
{% endif %}
<details class="career-more career-timeline-evidence"><summary>日期依据</summary><p>{{ batch.note | escape }}</p><p><a href="{{ batch.source_url | escape }}">原始日期来源</a>{% if batch.publication_source_url %} · <a href="{{ batch.publication_source_url | escape }}">公告发布日期来源</a>{% endif %}{% if batch.deadline_time_source_url %} · <a href="{{ batch.deadline_time_source_url | escape }}">截止时刻来源</a>{% endif %}{% if batch.event_source_url %} · <a href="{{ batch.event_source_url | escape }}">宣讲日期来源</a>{% endif %}{% if batch.position_source_url %} · <a href="{{ batch.position_source_url | escape }}">岗位线索来源</a>{% endif %}</p></details>
{% if first_company %}
<p class="career-timeline-monitor"><a href="{{ company.monitor_url | escape }}">招聘查询或单位信息来源</a></p>
<p class="career-jobs-meta">{{ company.basis | escape }}</p>
{% endif %}
</div>
</article>
{% endif %}
{% else %}
<p class="career-jobs-meta">暂无已收录招聘时间。</p>
{% endfor %}
</div>
{% endfor %}
{% assign pending_count = 0 %}
{% for company in calendar_companies %}
{% if company.history.size == 0 %}{% assign pending_count = pending_count | plus: 1 %}{% endif %}
{% endfor %}
{% if pending_count > 0 %}
<details class="career-source-fold career-timeline-pending">
<summary>日期待核实的企业（{{ pending_count }} 家）</summary>
{% for company in calendar_companies %}
{% if company.history.size == 0 %}
<article class="career-timeline-unknown" id="calendar-{{ company.id | escape }}">
<h4>{{ company.name | escape }}</h4>
{% if company.prepare_mmdd.size > 0 %}<p><strong>每年建议关注：</strong>{{ company.prepare_mmdd | join: "、" | escape }}</p>{% endif %}
<p class="career-jobs-meta">历年网申开始及截止：待核实</p>
{% if company.parent_calendar_id %}<p><a href="#calendar-{{ company.parent_calendar_id | escape }}">参考集团历年时间</a>（非本单位报名期）</p>{% endif %}
<p><a href="{{ company.monitor_url | escape }}">招聘查询或单位信息来源</a></p>
<p class="career-jobs-meta">{{ company.basis | escape }}</p>
</article>
{% endif %}
{% endfor %}
</details>
{% endif %}
<details class="career-source-fold"><summary>其余已收录企业的时间待核实</summary>
{% assign calendar_plan_ids = calendar.companies | map: "plan_ids" | join: "," | split: "," %}
{% for plan in site.data.career_recruitment_plans.records %}
{% unless calendar_plan_ids contains plan.id %}
<p><a href="#plan-{{ plan.id | escape }}">{{ plan.name | escape }}</a> · {{ plan.cycle | escape }}</p>
{% endunless %}
{% endfor %}
</details>
<p class="career-jobs-meta">下一年度具体报名日以正式新公告为准；历史日期仅用于提前准备，不代表该企业当前有匹配岗位。</p>
</section>

<section class="career-wb-archive" id="career-workbench-enterprises">
<div class="career-archive-enterprise-heading"><h2 class="career-wb-panel-title">意向企业库</h2>{% if site.data.career_target_units.generated_at %}<span>企业库更新 {{ site.data.career_target_units.generated_at | date: "%Y-%m-%d" | escape }}</span>{% endif %}</div>
<p class="career-wb-boundary">{{ site.data.career_target_units.units.size }} 家目标单位 · 央国企研发优先，单位线索不等于在招岗位。</p>
{% include career-enterprise-library.html %}
{% assign weekly = site.data.career_recruitment_plans.weekly_review %}
<section class="career-archive-recent" id="career-enterprise-weekly-summary" aria-labelledby="career-enterprise-weekly-title">
  <div>
    <div class="career-archive-recent-heading">
      <h3 id="career-enterprise-weekly-title">最近调研</h3>
      {% if weekly and weekly.reviewed_on %}<time datetime="{{ weekly.reviewed_on | escape }}">{{ weekly.reviewed_on | escape }}</time>{% endif %}
    </div>
    {% if weekly and weekly.reviewed_on %}
    <p><strong>新增线索：</strong>{{ weekly.new_leads | default: weekly.summary | default: "暂无新增说明" | truncate: 155 | escape }}</p>
    {% if weekly.reclassified and weekly.reclassified != "" %}<p><strong>复评：</strong>{{ weekly.reclassified | truncate: 105 | escape }}</p>{% endif %}
    {% else %}
    <p>暂未登记已完成的周度深度调研，不推算新增或复评数量。</p>
    {% endif %}
  </div>
  <a href="#career-weekly-review">查看完整记录 →</a>
</section>
</section>

{% include career-archive.html feed=feed %}
</div>
</div>

<script src="{{ '/assets/js/career-classification.js' | relative_url }}?v=20261229-v1" defer></script>
<script src="{{ '/assets/js/career-enterprise-library.js' | relative_url }}?v=20261229-v1" defer></script>
<script src="{{ '/assets/js/career-workbench.js' | relative_url }}?v=20261229-v1" defer></script>
<script src="{{ '/assets/js/career-my-research.js' | relative_url }}?v=private-20261229-v1" defer></script>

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

<div class="career-dashboard career-workbench" id="career-workbench">
{% assign feed = site.data.career_job_updates %}
<aside class="career-wb-sidebar" aria-label="职业规划导航">
  <h2>职业规划</h2>
  <nav class="career-wb-nav">
    <a href="#career-workbench-today" aria-current="location"><i class="fa-solid fa-calendar-check" aria-hidden="true"></i><span>今日决策</span></a>
    <a href="#career-workbench-jobs"><i class="fa-solid fa-layer-group" aria-hidden="true"></i><span>岗位决策中心</span></a>
    <a href="#career-workbench-enterprises"><i class="fa-solid fa-building" aria-hidden="true"></i><span>意向企业库</span></a>
    <a href="#career-application-calendar"><i class="fa-solid fa-calendar-days" aria-hidden="true"></i><span>年度投递日历</span></a>
    <a href="#career-workbench-archive"><i class="fa-solid fa-folder-open" aria-hidden="true"></i><span>调研与证据档案</span></a>
  </nav>
  <p class="career-wb-profile"><i class="fa-solid fa-graduation-cap" aria-hidden="true"></i> 2029届博士 · 广州优先</p>
</aside>
<div class="career-wb-main">
{% include career-workbench.html feed=feed %}

<section class="career-employer-section" id="career-application-calendar">
<h2>年度招聘投递日历</h2>
<p class="career-jobs-meta">央国企正式就业优先 · 按实际日期倒序排列；建议准备日不是未来官方报名日期。所有日期为北京时间，未公开的日期不推测。</p>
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
<p class="career-timeline-batch">{{ batch.cohort }}届 · {{ batch.batch | escape }}</p>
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
<details class="career-more career-timeline-evidence"><summary>日期依据</summary><p>{{ batch.note | escape }}</p><p><a href="{{ batch.source_url | escape }}">原始日期来源</a>{% if batch.publication_source_url %} · <a href="{{ batch.publication_source_url | escape }}">公告发布日期来源</a>{% endif %}{% if batch.deadline_time_source_url %} · <a href="{{ batch.deadline_time_source_url | escape }}">截止时刻来源</a>{% endif %}</p></details>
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
<h2 class="career-wb-panel-title">意向企业库</h2>
<p class="career-wb-boundary">{{ site.data.career_target_units.units.size }} 家目标单位 · 央国企研发优先，单位线索不等于在招岗位。</p>
{% include career-enterprise-library.html %}
<h3 class="career-el-archive-title">完整企业研究与招聘档案</h3>
<details class="career-source-fold career-wb-archive-fold"><summary>央国企研究院与设计院专项</summary>
<section class="career-employer-section" id="career-institutes">
<h2>首选 · 央国企研究院与设计院</h2>
{% assign institute_units = site.data.career_target_units.units | where: "group", "soe" | sort: "watch_rank" %}
<p class="career-jobs-meta">以具体岗位为推荐对象；单位档案仅供后台监测。先核实目标城市博士研发职责、热催化方向、院校资格、待遇福利及长期地点；工程设计须另查现场工作比例。以下单位及招聘线索均不等同当前在招。</p>
{% assign institute_roles = site.data.career_recruitment_plans.position_evidence | where: "group", "soe" | sort: "priority" | reverse %}
{% assign enterprise_postdocs = site.data.career_recruitment_plans.position_evidence | where: "group", "postdoc" | where: "id", "lpec-postdoc-kinetics" %}
<h3>重点联系 · 有具体研究任务依据</h3>
<p class="career-jobs-meta">仅列有明确科研课题或技术任务依据的首选单位线索；目前尚无目标城市已核实直接需要烯烃环氧化、DFT或AI热催化设计的央国企岗位。下列课题仍须确认实际任务和资格。</p>
{% assign institute_roles = institute_roles | concat: enterprise_postdocs | sort: "priority" | reverse %}
{% assign priority_institutes = institute_roles | where: "review_track", "investigate" | where: "professional_fit_verified", true %}
{% for role in priority_institutes %}
<article class="career-job-card career-readable-role" id="priority-{{ role.id | escape }}">
<h4 class="career-role-unit">{{ role.unit | escape }}</h4>
<p class="career-role-position">{{ role.position | escape }}</p>
<p class="career-role-verdict"><strong>{{ role.review_class | escape }}</strong></p>
<p>{{ role.fit_summary | escape }}</p>
<p><strong>薪酬：</strong>{{ role.salary | escape }}</p>
<p><a href="#position-{{ role.id | escape }}">查看岗位详情、资格与申请路径 →</a></p>
</article>
{% else %}
<p>暂无达到高匹配推荐门槛的具体岗位；不以普通工艺设计岗或未核实课题填充。</p>
{% endfor %}
<details class="career-source-fold">
<summary>待核实科研线索、备选及低匹配岗位（不推荐）</summary>
{% for role in institute_roles %}
{% unless role.review_track == "investigate" and role.professional_fit_verified == true %}
<article class="career-job-card">
<h4><a href="#position-{{ role.id | escape }}">{{ role.unit | escape }} · {{ role.position | escape }}</a></h4>
<p><strong>{{ role.review_class | default: "待逐岗深度核实" | escape }}</strong> · {{ role.fit_summary | escape }}</p>
<p>{{ role.demand | escape }}</p>
<p>资格：{{ role.degree | escape }}；{{ role.location | escape }}</p>
<p>薪资：{{ role.salary | escape }} · {{ role.status | escape }}</p>
<p><a href="{{ role.source_url | escape }}">原始招聘资料（非已核验在招）</a></p>
</article>
{% endunless %}
{% endfor %}
</details>
<details class="career-source-fold">
<summary>相关央国企 · 潜在正式就业目标（非在招证明）</summary>
<p>以下单位有相关技术业务或可迁移方向，供定向关注正式就业机会；不能把企业业务或渠道当作具体在招岗位。</p>
{% for unit in institute_units %}
<article class="career-job-card" id="institute-{{ unit.id | escape }}">
<h4><strong class="career-unit-name">{{ unit.name | escape }}</strong></h4>
<p class="career-job-meta">{{ unit.institute_type | escape }} · {{ unit.ownership | escape }}</p>
<p><strong>地点：</strong>{{ unit.location | escape }}</p>
<p><strong>跟踪岗位：</strong>{{ unit.watch_roles | join: "、" | escape }}</p>
<p><strong>个人适配：</strong>{{ unit.fit | escape }}</p>
<details class="career-more">
<summary>证据与关注渠道</summary>
<p>{{ unit.evidence_note | escape }}</p>
<p>{% for source in unit.sources %}<a href="{{ source.url | escape }}" target="_blank" rel="noopener noreferrer">{{ source.label | escape }} ↗</a>{% unless forloop.last %} · {% endunless %}{% endfor %}</p>
</details>
</article>
{% endfor %}
</details>
</section>

</details>

<details class="career-source-fold career-wb-archive-fold"><summary>企业分类、招聘渠道与当前公告</summary>
{% for employer_group in site.data.career_job_sources.employer_groups %}
<section class="career-employer-section" data-career-section>
<h2 id="career-{{ employer_group.id | escape }}">{{ employer_group.title | escape }}</h2>
{% assign groups = "campus,other" | split: "," %}
{% for group in groups %}
<div class="career-active-group" hidden>
{% case group %}
{% when "campus" %}
<h3>优先关注 · 在招校园招聘</h3>
{% when "other" %}
<h3>其他在招岗位 · 研发及实习</h3>
{% endcase %}
{% assign jobs = feed.jobs | where: "recruitment_status", "ANNOUNCED_OPEN" | where: "professional_fit_verified", true | where: "employer_group", employer_group.id | where: "display_group", group | sort: "research_priority" | reverse %}
{% for job in jobs %}
<article class="career-job-card" id="job-{{ job.id | escape }}" hidden data-active-deadline="{{ job.application_deadline | escape }}" data-active-start="{{ job.application_start | escape }}" data-verified-at="{{ job.verified_at | escape }}">
  <h4>{{ job.matched_position | default: job.title | escape }}</h4>
  <p class="career-job-meta"><strong class="career-live-label">专业方向已核验 · 公告报名期内</strong> · {{ job.recruitment_type | escape }}{% case job.research_priority %}{% when 4 %} · 环氧化关键词{% when 3 %} · 氧化催化关键词{% when 2 %} · 催化研发关键词{% else %} · 拓展方向{% endcase %}</p>
  <p><strong class="career-unit-name">{{ job.employer_name | default: job.publisher | escape }}</strong> · {{ job.industry_tags | join: "、" | escape }}</p>
  <p><strong>公告原文线索：</strong>{{ job.fit_evidence_quote | escape }}</p>
  <p><strong>个人科研竞争优势：</strong>{{ job.personal_advantage | escape }}</p>
  <p class="career-jobs-meta">已核实科研方向与实际地点；个人资格、待遇及最终投递决定仍须复核。</p>
  <p>{{ job.location | escape }} · 截止 {{ job.application_deadline | escape }}</p>
  <p><a href="{{ job.official_notice_url | escape }}" target="_blank" rel="noopener noreferrer">在招官方公告 ↗</a></p>
  <details class="career-more">
  <summary>核验详情</summary>
  <p>发布来源：{{ job.publisher | escape }}（{{ job.publisher_domain | escape }}）</p>
  {% if job.stock_code != "" and job.stock_code %}<p>{{ job.exchange | escape }} {{ job.stock_code | escape }}；实际招聘主体以公告为准。</p>{% endif %}
  <p>发布日期：{{ job.publication_date | default: "待核实" | escape }} · 报名期：{{ job.application_start | escape }} 至 {{ job.application_deadline | escape }}</p>
  <p>最近核验：{{ job.verified_at | escape }}；{{ job.timing_note | escape }}</p>
  </details>
</article>
{% endfor %}
</div>
{% endfor %}
<p class="career-no-active">当前暂无已核验在招公告。</p>

<details class="career-source-fold"><summary>历史岗位与待核实线索（不代表推荐）</summary>
{% assign position_rows = site.data.career_recruitment_plans.position_evidence | where: "group", employer_group.id | sort: "priority" | reverse %}
{% for role in position_rows %}
{% include career-role-readable.html role=role feed=feed %}
{% else %}
<p class="career-jobs-meta">尚未取得能同时说明具体岗位、目标城市地点与专业要求的匹配招聘证据；以下观察名单不等于岗位需求。</p>
{% endfor %}

</details>
<details class="career-source-fold"><summary>企业观察名单与招聘计划（不代表专业匹配）</summary>
{% assign targets = site.data.career_target_units.units | where: "group", employer_group.id | where_exp: "u", "u.research_priority > 1" | sort: "research_priority" | reverse %}
{% if targets.size > 0 %}
<h3>后台观察单位（不推荐）</h3>
{% for target in targets %}
<p><strong class="career-unit-name">{{ target.name | escape }}</strong> · {{ target.watch_roles | join: "、" | escape }}<br><small>{{ target.location | escape }}</small></p>
{% endfor %}
{% endif %}
<h3>招聘计划与校招时间跟踪</h3>
{% assign plans = site.data.career_recruitment_plans.records | where: "group", employer_group.id %}
{% assign priority_groups = "primary,adjacent" | split: "," %}
{% for priority_group in priority_groups %}
{% if priority_group == "primary" %}
{% assign selected_plans = plans | where_exp: "p", "p.research_priority > 1" | sort: "research_priority" | reverse %}
{% else %}
{% assign selected_plans = plans | where: "research_priority", 1 %}
{% if selected_plans.size > 0 %}
<details class="career-source-fold">
<summary>拓展观察：其他化工与材料方向（{{ selected_plans.size }} 条）</summary>
{% endif %}
{% endif %}
{% for plan in selected_plans %}
{% assign check = feed.plan_channel_checks[plan.id] %}
<article class="career-job-card career-plan" id="plan-{{ plan.id | escape }}">
  <h4><strong class="career-unit-name">{{ plan.name | escape }}</strong> <small>· {{ plan.kind | escape }}</small></h4>
  <p class="career-plan-status">{{ plan.status | escape }}</p>
  <p>{{ plan.scope | escape }}</p>
  <p class="career-plan-roles">{{ plan.roles | escape }}</p>
  <p class="career-jobs-meta">时间：{{ plan.cycle | escape }}</p>
  <details class="career-more">
    <summary>匹配分析与招聘渠道</summary>
    <p><strong>匹配分析：</strong>{{ plan.fit | escape }}</p>
    <p><strong>后续关注：</strong>{{ plan.next_action | escape }}</p>
    <p class="career-job-note">计划依据：{{ plan.source_label | escape }} · 资料核查：{{ site.data.career_recruitment_plans.reviewed_on | escape }}</p>
    <p class="career-job-note">每日渠道检查：{% case check.state %}{% when "SOURCE_VISIBLE" %}可读取（不代表在招）{% when "MANUAL_REVIEW_REQUIRED" %}需人工核查{% when "SOURCE_UNREADABLE" %}自动读取受限{% else %}待检查{% endcase %}{% if check.checked_at %} · {{ check.checked_at | escape }}{% endif %}{% if check.changed %} · 内容有变化，待复核{% endif %}</p>
    <p><a href="{{ plan.monitor_url | escape }}" target="_blank" rel="noopener noreferrer">招聘监测渠道（非投递链接） ↗</a></p>
  </details>
</article>
{% else %}
{% if priority_group == "primary" %}<p>暂无已收录的核心方向招聘计划。</p>{% endif %}
{% endfor %}
{% if priority_group == "adjacent" and selected_plans.size > 0 %}</details>{% endif %}
{% endfor %}
<details class="career-source-fold">
<summary>官方微信公众号与补充招聘渠道</summary>
{% assign channels = site.data.career_recruitment_plans.public_source_channels | where: "group", employer_group.id %}
{% for channel in channels %}
{% assign channel_check = feed.public_source_checks[channel.id] %}
<p><strong class="career-unit-name">{{ channel.account | escape }}</strong> · 微信搜索名称关注。{% if channel.discover_wechat %} <a href="{{ channel.url | escape }}" target="_blank" rel="noopener noreferrer">官网招聘动态（公众号文章索引） ↗</a>{% elsif channel.id == "wechat-basf" %} <a href="{{ channel.url | escape }}" target="_blank" rel="noopener noreferrer">官网微信账号目录 ↗</a>{% endif %}<br>
<small>{{ channel.kind | escape }} · {% case channel_check.state %}{% when "SOURCE_VISIBLE" %}来源可读取{% when "MANUAL_REVIEW_REQUIRED" %}需人工核实{% when "SOURCE_UNREADABLE" %}自动读取受限{% else %}待首次检查{% endcase %}{% if channel_check.article_count %} · 官网发现 {{ channel_check.article_count }} 篇招聘公众号文章（不代表在招）{% endif %}{% if channel_check.new_article_count and channel_check.new_article_count > 0 %} · 新发现 {{ channel_check.new_article_count }} 篇，待核验{% endif %}</small></p>
{% else %}
<p>暂无已核实身份的公众号渠道。</p>
{% endfor %}
<p class="career-jobs-note">每日检索公开可索引的公众号招聘信息，并检查对应官网或高校来源。公众号历史文章不作为在招投递链接；未公开索引或仅微信内可读的内容仍需人工核验。</p>
{% if employer_group.companies %}
<details>
  <summary>查看首批监测企业及身份依据（不是在招岗位链接）</summary>
  <ul>
  {% for company in employer_group.companies %}
  <li><strong class="career-unit-name">{{ company.name | escape }}</strong>{% if company.stock_code %}（{{ company.exchange | escape }} {{ company.stock_code | escape }}）{% endif %} · <a href="{{ company.evidence | escape }}" target="_blank" rel="noopener noreferrer">身份依据</a> · <a href="{{ company.careers | escape }}" target="_blank" rel="noopener noreferrer">企业官网入口</a></li>
  {% endfor %}
  </ul>
</details>
{% endif %}
</details>
</details>
</section>
{% endfor %}

</details>

<details class="career-source-fold">
<summary>全部目标单位、产业依据与关注渠道</summary>
<p class="career-job-note">观察名单，不代表当前招聘空缺；集团技术与实际岗位地点须分别核实。</p>
{% assign units = site.data.career_target_units.units | sort: "research_priority" | reverse %}
{% for unit in units %}
<article class="career-job-card">
  <div class="career-job-meta"><span>{{ unit.ownership | escape }}</span><span>{{ unit.status | escape }}</span></div>
  <h3><strong class="career-unit-name">{{ unit.name | escape }}</strong></h3>
  <p><strong>工作地点：</strong>{{ unit.location | escape }}</p>
  <p><strong>重点研究方向：</strong>{% for tag in unit.focus %}<span class="career-job-tag">{{ tag | escape }}</span>{% endfor %}</p>
  <p><strong>建议关注岗位：</strong>{{ unit.watch_roles | join: "、" | escape }}</p>
  <p><strong>个人方向匹配：</strong>{{ unit.fit | escape }}</p>
  <p class="career-job-note">{{ unit.evidence_note | escape }}</p>
  <p>{% for source in unit.sources %}<a href="{{ source.url | escape }}" target="_blank" rel="noopener noreferrer">{{ source.label | escape }} ↗</a>{% unless forloop.last %} · {% endunless %}{% endfor %}</p>
</article>
{% endfor %}
</details>

</section>

<section class="career-wb-archive" id="career-workbench-archive">
<h2 class="career-wb-panel-title">调研与证据档案</h2>
<section class="career-employer-section" id="career-weekly-review">
<h2>每周深度调研 · 网站更新记录</h2>
<details class="career-source-fold"><summary>展开调研记录</summary>
{% assign weekly = site.data.career_recruitment_plans.weekly_review %}
{% if weekly and weekly.reviewed_on %}
<p class="career-jobs-meta">实际完成日期：{{ weekly.reviewed_on | escape }}</p>
<p>{{ weekly.summary | escape }}</p>
<p><strong>新增机会：</strong>{{ weekly.new_leads | escape }}</p>
<p><strong>复评与调整：</strong>{{ weekly.reclassified | escape }}</p>
<p><strong>仍待核实：</strong>{{ weekly.unresolved | escape }}</p>
{% else %}
<p>尚未完成按本版最高标准执行的首次周度深度调研；已有岗位与原始资料继续保留，不虚构调研日期或成果。</p>
{% endif %}
<p class="career-jobs-meta">每周一深度更新：实际岗位需求、个人能力与缺口、资格及资源渠道、薪资福利和发展证据；完成后才登记记录，变化同步至站内通知。</p>
</details>
</section>

<details class="career-source-fold career-wb-archive-fold"><summary>岗位决策依据、校友去向与高价值岗位完整档案</summary>
<section class="career-employer-section" id="career-alumni-destinations">
<h2>校友就业去向反向拓展 · 化学化工学院</h2>
<p>依据学院公开的2021年就业工作总结建立企业目标线索。人数为集团/企业层级统计，不代表具体子公司、研究院或岗位；用于发现值得跟踪的雇主，不代表当前存在可投空缺。</p>
{% assign alumni = site.data.career_alumni_employers.entries %}
<div class="career-decision-summary">
{% for item in alumni %}
  <div><strong>{{ item.count }}</strong><span>{{ item.employer | escape }}</span><small>{{ item.priority }}级 · 学院2021届就业去向</small></div>
{% endfor %}
</div>
{% for item in alumni %}
{% assign unit = site.data.career_target_units.units | where: "id", item.unit_id | first %}
<article class="career-job-card" id="alumni-{{ item.id | escape }}">
<h4>{{ item.priority }}级 · {{ item.employer | escape }}</h4>
<p><strong>对应目标单位：</strong>{{ unit.name | default: "集团下属目标单位待进一步核实" | escape }} · {{ unit.location | escape }}</p>
<p><strong>建议跟踪岗位：</strong>{{ item.role_watch | escape }}</p>
<p>{{ item.fit | escape }}</p>
<p><strong>当前招聘判断：</strong>{{ item.job_status | escape }}</p>
<p><a href="{{ item.source_url | escape }}">学院就业来源 →</a> · <a href="{{ item.monitor_url | escape }}">招聘监测入口 →</a></p>
</article>
{% endfor %}
<p class="career-jobs-meta">数据来源：<a href="{{ site.data.career_alumni_employers.source_url | escape }}">中国石油大学（华东）化学化工学院官方招生专栏（含《化学化工学院2021年就业工作总结》）</a>。集团级统计不可直接归因至所列二级单位。</p>
</section>

<section class="career-employer-section" id="career-featured-watch">
<h2>重点关注 · 高价值岗位</h2>
<p>按研究方向和方法能力分组。专业匹配不等于当前在招；报名状态、学历资格及用工性质以招聘原文复核为准。未核实岗位不计入“已核验在招”。</p>
{% assign featured = site.data.career_featured_watch.entries %}
<h3>一、催化与反应工程｜研究方向直接匹配</h3>
<p>优先关注热催化、催化剂开发、聚合机理及反应工程岗位。</p>
{% for item in featured %}{% if item.match_type == "catalysis_direct" %}
{% assign unit = site.data.career_target_units.units | where: "id", item.unit_id | first %}
<article class="career-job-card" id="featured-{{ item.unit_id | escape }}">
<h4>{{ item.priority }}级 · {{ unit.name | default: item.unit_id | escape }}</h4>
<p><strong>{{ item.position | escape }}</strong> · {{ unit.location | escape }}</p><p>{{ item.fit | escape }}</p>
<p><strong>核验状态：</strong>{{ item.verification | escape }}</p><p><a href="{{ item.source_url | escape }}">招聘来源 →</a> · 核查日期 {{ item.reviewed_on }}</p>
</article>
{% endif %}{% endfor %}
<h3>二、计算材料与AI模拟｜核心方法直接匹配</h3>
<p>研究对象可能不同于催化，但DFT、VASP、Python、高通量计算、机器学习或多尺度模拟具有迁移价值。</p>
{% for item in featured %}{% if item.match_type == "computation_direct" %}
{% assign unit = site.data.career_target_units.units | where: "id", item.unit_id | first %}
<article class="career-job-card" id="featured-{{ item.unit_id | escape }}">
<h4>{{ item.priority }}级 · {{ unit.name | default: item.unit_id | escape }}</h4>
<p><strong>{{ item.position | escape }}</strong> · {{ unit.location | escape }}</p><p>{{ item.fit | escape }}</p>
<p><strong>核验状态：</strong>{{ item.verification | escape }}</p><p><a href="{{ item.source_url | escape }}">招聘来源 →</a> · 核查日期 {{ item.reviewed_on }}</p>
</article>
{% endif %}{% endfor %}
<h3>三、能力可迁移｜条件性关注</h3>
<p>仅在具体岗位职责、博士资格和研发自主性核实后考虑，不与直接匹配岗位混排。</p>
</section>

<div class="career-jobs-summary">
  <p id="career-policy"><strong>最高招聘筛选标准 {{ site.data.career_job_sources.selection_standard.version | escape }}</strong> · <a href="/career-planning/#career-selection-standard">已确认七项核心诉求</a> · <a href="#career-weekly-review">周度调研结果</a></p>
  <details class="career-more"><summary>公告核验与个人匹配的区别</summary><p>{{ site.data.career_job_sources.selection_standard.daily_scope | escape }}</p></details>
  <p><a data-career-notification-link href="{{ '/career-notifications/' | relative_url }}"><strong>招聘通知中心</strong></a> · 新增、变化与报名截止记录</p>
  <p class="career-focus"><strong>广州、深圳及周边 · 热催化与智能催化剂设计 · 博士校招优先</strong></p>
  <p><strong>首选：央国企研究院、设计院、技术中心</strong> · 正式就业优先；博士后仅备选，外企及上市企业相关研发作为补充。</p>
  <p><a href="#career-institutes"><strong>央国企研究院与设计院专项 →</strong></a></p>
  <details class="career-more"><summary>完整岗位定位与推荐依据</summary>
  <p><strong>首选岗位画像：</strong>催化剂计算设计与智能建模研究员（热催化） · 以机理、DFT、微观动力学和可解释描述符为技术组合。</p>
  <p><strong>已核验高匹配推荐门槛：</strong>具体博士科研岗位、独立热催化或非电催化计算任务、实际地点及招聘主体均有原文依据；不因国企身份、化工专业可报或公告关键词入选。未达到严格推荐条件、但具有实质专业交集的具体岗位，单独列入下方考虑清单。</p>
  </details>
  <p class="career-overview"><strong id="career-total-active">—</strong> 已核实专业匹配且报名期内的公告</p>
  <details class="career-more"><summary>匹配标杆与排除规则</summary><p><strong>匹配标杆：</strong>上海石化院 AI 多相催化博士后——明确分子筛反应数据库、AI4S、催化模拟。无具体任务或实际招聘为业务经理，不推荐；通用企业渠道仅在折叠档案留存。</p></details>
  <p class="career-jobs-meta">{% if feed.generated_at %}最近检索：{{ feed.generated_at | date: "%Y-%m-%d %H:%M" }} UTC · 每日更新{% else %}等待首次检索{% endif %}</p>
  <nav class="career-quick-nav" aria-label="企业分类">
  {% for employer_group in site.data.career_job_sources.employer_groups %}
  {% assign plans = site.data.career_recruitment_plans.records | where: "group", employer_group.id %}
  <a href="#career-{{ employer_group.id | escape }}">{% case employer_group.id %}{% when "soe" %}央国企{% when "foreign" %}外企{% when "listed" %}上市企业{% when "research" %}科研机构{% endcase %}</a>
  {% endfor %}
  <a href="#career-match">重点岗位</a>
  <a href="#career-postdoc">博士后备选</a>
  <a href="#career-application-calendar">年度投递日历</a>
  <a href="#career-consideration">相关岗位</a>
  </nav>
  <p><a href="#career-parttime"><strong>计算模拟与科研技术服务兼职 →</strong></a> · 独立监测</p>
  <p><a href="#career-ai-catalysis"><strong>AI for Catalysis · 智能催化剂设计专项 →</strong></a></p>
  {% assign confirmed_roles = site.data.career_recruitment_plans.position_evidence | where: "review_track", "investigate" | where: "professional_fit_verified", true %}
  <p class="career-jobs-meta"><strong>{{ confirmed_roles.size }}</strong> 条通过专业匹配核验的岗位线索（报名状态另行核实）。</p>
  <p><strong>专业边界：明确排除电催化。</strong></p><details class="career-more"><summary>完整专业筛选范围</summary><p class="career-jobs-meta">专业边界：热催化，明确排除电催化。首选：烯烃环氧化、钛硅分子筛、HPPO；次选：醇类氧化、选择性氧化；核心可迁移能力：VASP/DFT、CatMAP/MKMCXX 微观动力学、分子动力学基础与智能催化剂设计。在招公告与已公布岗位需求线索严格区分；岗位匹配依据具体职责，不以集团业务代替。</p></details>
</div>

<section class="career-employer-section career-decision-board" id="career-consideration">
<h2>岗位决策清单 · 先判断是否值得投</h2>
<p class="career-jobs-meta">先区分“当前可投”与“有专业交集的招聘线索”。只有公告报名期、具体岗位、招聘主体及专业资格均核验通过的岗位才计入已核实在招；其他岗位明确显示待核实，不把历史招聘计划当作当前投递机会。</p>
<div class="career-decision-summary">
  <div><strong>{{ feed.jobs.size }}</strong><span>已核实在招</span><small>报名期及专业匹配已核验</small></div>
  <div><strong>{{ site.data.career_recruitment_plans.position_evidence.size }}</strong><span>岗位证据档案</span><small>包含待核实、备选及历史线索</small></div>
  <div><strong>{{ site.data.career_recruitment_plans.reviewed_on | escape }}</strong><span>最近逐岗复核</span><small>以单条岗位核查日期为准</small></div>
</div>

{% assign all_candidates = site.data.career_recruitment_plans.position_evidence | where: "consideration_eligible", true %}
{% assign soe_candidates = all_candidates | where: "group", "soe" | sort: "overlap_level" %}
{% assign other_candidates = all_candidates | where_exp: "r", "r.group != 'soe'" | where_exp: "r", "r.group != 'postdoc'" | where_exp: "r", "r.group != 'parttime'" | sort: "overlap_level" %}
{% assign parttime_candidates = all_candidates | where: "group", "parttime" | sort: "overlap_level" %}
{% assign postdoc_candidates = all_candidates | where: "group", "postdoc" | sort: "overlap_level" %}

<h3>一、央国企正式就业 · 优先检查</h3>
<p class="career-jobs-meta">不因央国企身份自动判定高匹配；重点看具体研发任务、博士资格、实际工作地点及是否有计算/催化研究职责。</p>
{% for role in soe_candidates %}
<article class="career-job-card career-readable-role career-decision-card" id="consider-{{ role.id | escape }}">
  <div class="career-decision-card-heading">
    <div><h4 class="career-role-unit">{{ role.unit | escape }}</h4><p class="career-role-position">{{ role.position | escape }}</p></div>
    <span class="career-decision-level">{{ role.overlap_level | default: "待评" | escape }} · {{ role.review_class | default: "待逐岗核实" | escape }}</span>
  </div>
  <div class="career-decision-facts">
    <div><b>工作地点</b><span>{{ role.location | default: "待核实" | escape }}</span></div>
    <div><b>学历与资格</b><span>{{ role.degree | default: "待核实" | escape }}</span></div>
    <div><b>招聘状态</b><span>{{ role.status | default: "待核实" | escape }}</span></div>
    <div><b>投递起止</b><span>{% if role.application_start or role.application_deadline %}{{ role.application_start | default: "开始日期待核实" | escape }} 至 {{ role.application_deadline | default: "截止日期待核实" | escape }}{% else %}公告未提供可确认的网申起止日期；当前受理状态待核实{% endif %}</span></div>
  </div>
  <div class="career-decision-reason"><b>为什么与你相关</b><p>{{ role.fit_summary | default: role.match | default: "岗位与个人能力的对应关系待核实" | escape }}</p><p>{{ role.personal_advantage | default: "个人优势映射待逐岗核实" | escape }}</p></div>
  <div class="career-decision-next"><b>投前必须确认</b><span>{{ role.next_question | default: role.gap | default: "核实具体研发任务、资格和招聘有效性" | escape }}</span></div>
  <details class="career-more"><summary>展开科研任务、能力缺口与待遇证据</summary>
    <p><strong>公告/岗位需求：</strong>{{ role.demand | default: "具体任务未披露" | escape }}</p>
    <p><strong>反应方向：</strong>{{ role.reaction_fit | default: "未披露" | escape }}</p>
    <p><strong>计算与催化方法：</strong>{{ role.method_fit | default: "未披露" | escape }}</p>
    <p><strong>资格核查：</strong>{{ role.eligibility | default: role.education_requirement | default: "待核实" | escape }}</p>
    <p><strong>主要缺口：</strong>{{ role.gap | default: "待核实" | escape }}</p>
    <p><strong>薪酬：</strong>{{ role.salary | default: "未披露" | escape }}</p>
    <p class="career-jobs-meta">证据核查日期：{{ role.reviewed_on | default: "待核实" | escape }} · {{ role.source_kind | default: "来源类型待核实" | escape }}</p>
  </details>
  <p class="career-decision-links">{% if role.source_url %}<a href="{{ role.source_url | escape }}" target="_blank" rel="noopener noreferrer">查看岗位来源 ↗</a>{% endif %} · <a href="#position-{{ role.id | escape }}">查看完整证据档案</a></p>
</article>
{% else %}
<p>当前没有通过条件性考虑门槛的央国企正式岗位线索。继续保留单位监测，不以企业业务代替具体岗位。</p>
{% endfor %}

<h3>二、其他企业研发 · 作为补充</h3>
{% for role in other_candidates %}
<article class="career-job-card career-readable-role career-decision-card" id="consider-{{ role.id | escape }}">
  <div class="career-decision-card-heading">
    <div><h4 class="career-role-unit">{{ role.unit | escape }}</h4><p class="career-role-position">{{ role.position | escape }}</p></div>
    <span class="career-decision-level">{{ role.overlap_level | default: "待评" | escape }} · {{ role.review_class | default: "待逐岗核实" | escape }}</span>
  </div>
  <div class="career-decision-facts">
    <div><b>工作地点</b><span>{{ role.location | default: "待核实" | escape }}</span></div>
    <div><b>学历与资格</b><span>{{ role.degree | default: "待核实" | escape }}</span></div>
    <div><b>招聘状态</b><span>{{ role.status | default: "待核实" | escape }}</span></div>
    <div><b>投递起止</b><span>{% if role.application_start or role.application_deadline %}{{ role.application_start | default: "开始日期待核实" | escape }} 至 {{ role.application_deadline | default: "截止日期待核实" | escape }}{% else %}公告未提供可确认的网申起止日期；当前受理状态待核实{% endif %}</span></div>
  </div>
  <div class="career-decision-reason"><b>为什么与你相关</b><p>{{ role.fit_summary | default: role.match | default: "岗位与个人能力的对应关系待核实" | escape }}</p><p>{{ role.personal_advantage | default: "个人优势映射待逐岗核实" | escape }}</p></div>
  <div class="career-decision-next"><b>投前必须确认</b><span>{{ role.next_question | default: role.gap | default: "核实具体研发任务、资格和招聘有效性" | escape }}</span></div>
  <details class="career-more"><summary>展开科研任务、能力缺口与待遇证据</summary>
    <p><strong>公告/岗位需求：</strong>{{ role.demand | default: "具体任务未披露" | escape }}</p>
    <p><strong>反应方向：</strong>{{ role.reaction_fit | default: "未披露" | escape }}</p>
    <p><strong>计算与催化方法：</strong>{{ role.method_fit | default: "未披露" | escape }}</p>
    <p><strong>资格核查：</strong>{{ role.eligibility | default: role.education_requirement | default: "待核实" | escape }}</p>
    <p><strong>主要缺口：</strong>{{ role.gap | default: "待核实" | escape }}</p>
    <p><strong>薪酬：</strong>{{ role.salary | default: "未披露" | escape }}</p>
    <p class="career-jobs-meta">证据核查日期：{{ role.reviewed_on | default: "待核实" | escape }} · {{ role.source_kind | default: "来源类型待核实" | escape }}</p>
  </details>
  <p class="career-decision-links">{% if role.source_url %}<a href="{{ role.source_url | escape }}" target="_blank" rel="noopener noreferrer">查看岗位来源 ↗</a>{% endif %} · <a href="#position-{{ role.id | escape }}">查看完整证据档案</a></p>
</article>
{% else %}
<p>暂无其他企业正式研发岗位线索。</p>
{% endfor %}

<details class="career-source-fold career-decision-secondary"><summary>计算模拟兼职（{{ parttime_candidates.size }} 条，单独评估，不计入全职岗位）</summary>
{% for role in parttime_candidates %}
<article class="career-job-card career-decision-card" id="consider-{{ role.id | escape }}">
  <h4 class="career-role-unit">{{ role.unit | escape }} · {{ role.position | escape }}</h4>
  <p><strong>{{ role.review_class | default: role.grade | escape }}</strong> · {{ role.location | escape }}</p>
  <p><strong>匹配：</strong>{{ role.fit_summary | escape }}</p>
  <p><strong>当前状态：</strong>{{ role.status | escape }}</p>
  <p><strong>投递时间：</strong>{% if role.application_deadline %}截止 {{ role.application_deadline | escape }}{% else %}未公布明确截止日，当前项目/兼职需求待确认{% endif %}</p>
  <p><strong>需确认：</strong>{{ role.gap | escape }}</p>
  <p><a href="{{ role.source_url | escape }}" target="_blank" rel="noopener noreferrer">查看岗位来源 ↗</a> · <a href="#position-{{ role.id | escape }}">完整分析</a></p>
</article>
{% endfor %}
</details>

<details class="career-source-fold career-decision-secondary"><summary>博士后备选（{{ postdoc_candidates.size }} 条，独立于正式就业主线）</summary>
{% for role in postdoc_candidates %}
<article class="career-job-card career-decision-card" id="consider-{{ role.id | escape }}">
  <h4 class="career-role-unit">{{ role.unit | escape }}</h4>
  <p class="career-role-position">{{ role.position | escape }}</p>
  <p><strong>{{ role.review_class | default: role.grade | escape }}</strong> · {{ role.overlap_level | escape }} · {{ role.location | escape }}</p>
  <p><strong>为什么与你相关：</strong>{{ role.fit_summary | escape }}</p>
  <p><strong>个人优势：</strong>{{ role.personal_advantage | escape }}</p>
  <p><strong>招聘状态：</strong>{{ role.status | escape }}</p>
  <p><strong>投递时间：</strong>{% if role.application_start or role.application_deadline %}{{ role.application_start | default: "开始日期待核实" | escape }} 至 {{ role.application_deadline | default: "截止日期待核实" | escape }}{% else %}未提供可确认的网申起止日期；剩余名额/当前受理待核实{% endif %}</p>
  <details class="career-more"><summary>资格与关键缺口</summary><p>{{ role.eligibility | default: role.education_requirement | escape }}</p><p>{{ role.gap | escape }}</p><p>{{ role.salary | escape }}</p></details>
  <p><a href="{{ role.source_url | escape }}" target="_blank" rel="noopener noreferrer">查看岗位来源 ↗</a> · <a href="#position-{{ role.id | escape }}">完整证据档案</a></p>
</article>
{% else %}
<p>暂无博士后备选线索。</p>
{% endfor %}
</details>
</section>

</details>

<details class="career-source-fold career-wb-archive-fold"><summary>专业匹配优先与 AI for Catalysis 专项</summary>
<section class="career-employer-section" id="career-match">
<h2>专业匹配优先看</h2>
<p><strong>核心机会：</strong>工业热催化剂计算设计、热催化反应动力学、AI 辅助催化剂筛选。具体岗位需能发挥上述科研能力，而不只是符合化工专业。下列排序是已收录招聘线索的研究相关性排序，不是录用概率或正式投递推荐。</p>
<details class="career-more"><summary>匹配分级与筛选依据</summary><p class="career-jobs-meta">结合学校就业渠道、导师公开科研合作及校友网络寻找线索，推荐与引荐需实际确认。央国企重点比较用工、综合待遇、技术晋升；博士后重点比较科研平台、聘期待遇与出站去向。先核查本科院校限制、博士毕业届别与目标城市实际地点，再比较反应方向、核心方法、薪酬和发展。公告未写院校限制不等于一定通过筛选。仅评价具体岗位证据，不以企业名气、集团业务或专业名称代替反应需求。A=博士直接匹配；B=硕士及相邻反应；C=核心方法或工业催化专业相关；D=一般化工拓展。分级不是录用概率。</p></details>
{% assign direct = site.data.career_recruitment_plans.position_evidence | where: "priority", 4 %}
{% if direct.size == 0 %}<p><strong>A · 烯烃环氧化：</strong>尚未取得目标城市具体岗位直接需求证据。</p>{% endif %}
{% assign tracks = "enterprise,postdoc" | split: "," %}
{% for track in tracks %}
{% if track == "enterprise" %}
<h3>企业研发 · 匹配度排序</h3>
<p class="career-jobs-meta">仅列有明确相关科研任务依据的重点联系线索；专业可报、课题不明及低匹配岗位在各分组详情保留，不在此推荐。</p>
{% assign soe_roles = site.data.career_recruitment_plans.position_evidence | where: "group", "soe" %}
{% if soe_roles.size == 0 %}<p class="career-jobs-meta"><strong>央国企主线：</strong>尚无已收录的具体岗位匹配证据；优先补充研究院与技术中心需求，不以一般企业介绍代替。</p>{% endif %}
{% assign shortlist = site.data.career_recruitment_plans.position_evidence | where_exp: "r", "r.group != 'postdoc'" | where_exp: "r", "r.group != 'parttime'" | where_exp: "r", "r.review_track != 'backup'" | where_exp: "r", "r.review_track != 'low'" | where: "review_track", "investigate" | where: "professional_fit_verified", true | sort: "priority" | reverse %}
{% else %}
<details class="career-source-fold"><summary>博士后备选 · 匹配度排序</summary>
<h3>博士后 · 匹配度排序</h3>
<p class="career-jobs-meta">独立热催化尚未确认的混合团队，仅列条件性观察，不进入本排序。</p>
{% assign shortlist = site.data.career_recruitment_plans.position_evidence | where: "group", "postdoc" | where: "review_track", "investigate" | where: "professional_fit_verified", true | sort: "priority" | reverse %}
{% endif %}
{% for role in shortlist %}
<article class="career-fit-overview">
<h4><a href="#position-{{ role.id | escape }}">{{ role.unit | escape }}</a></h4>
<p>{{ role.position | escape }}</p>
<p>{{ role.fit_summary | escape }}</p>
<p><strong>薪酬：</strong>{{ role.salary | default: "未披露" | escape }}</p>
</article>
{% else %}
<p>暂无岗位级证据。</p>
{% endfor %}
{% if track == "postdoc" %}</details>{% endif %}
{% endfor %}
</section>

<section class="career-employer-section" id="career-ai-catalysis">

<h2>AI for Catalysis · 智能催化剂设计专项</h2>
<p class="career-jobs-meta">重点寻找需要催化专业知识与计算、机器学习交叉能力的岗位；与反应体系匹配并行评价。不限于环氧化，但必须属于热催化或非电催化通用计算；明确排除电催化及电化学反应岗位。混合团队须确认独立热催化课题。全职与博士后覆盖广州、深圳、佛山、东莞、惠州、中山、珠海；实际地点及资格须核实。下列为招聘需求线索，非已核验在招。</p>
{% assign ai_roles = site.data.career_recruitment_plans.position_evidence | where: "ai_catalysis_focus", true | where: "professional_fit_verified", true | sort: "priority" | reverse %}
{% for role in ai_roles %}
<p class="career-fit-overview"><strong class="career-unit-name">{{ role.unit | escape }}</strong> · <a href="#position-{{ role.id | escape }}">{{ role.position | escape }}</a><br>{{ role.ai_fit | escape }}<br><small>{{ role.location | escape }} · {{ role.status | escape }}<br>薪酬：{{ role.salary | escape }}</small></p>
{% else %}
<p>暂无已明确热催化课题的 AI 催化岗位证据；不以电催化岗位填充。</p>
{% endfor %}
<details class="career-source-fold"><summary>条件性计算催化线索（独立热催化课题待核实，不推荐）</summary>
{% assign conditional_ai = site.data.career_recruitment_plans.position_evidence | where: "id", "sustech-li-ai-catalysis-2026" %}
{% for role in conditional_ai %}
<article class="career-job-card career-readable-role">
<h4 class="career-role-unit"><a href="#position-{{ role.id | escape }}">{{ role.unit | escape }}</a></h4>
<p class="career-role-position">{{ role.position | escape }}</p>
<p>{{ role.fit_summary | escape }}</p>
<p><strong>薪酬：</strong>{{ role.salary | escape }}</p>
<p><a href="#position-{{ role.id | escape }}">查看科研职责、条件与招聘证据 →</a></p>
</article>
{% endfor %}
</details>
<h3>真实岗位能力对标（目标区域外）</h3>
{% for item in site.data.career_recruitment_plans.role_benchmarks %}
<article class="career-job-card" id="benchmark-{{ item.id | escape }}">
<h4>{{ item.title | escape }}</h4>
<p class="career-job-meta">{{ item.date | escape }} · {{ item.location | escape }}</p>
<p><strong>实际任务：</strong>{{ item.demand | escape }}</p>
<p><strong>个人技术对应：</strong>{{ item.fit | escape }}</p>
<p><strong>待遇参考：</strong>{{ item.salary | escape }}</p>
<p><a href="{{ item.source | escape }}">招聘资料原文（非目标区域投递入口）</a></p>
</article>
{% endfor %}
<p class="career-jobs-meta">关注关键词：AI for Science、AI for Catalysis、催化剂高通量筛选、构效关系与性能预测、符号回归、主动学习、机器学习势、DFT 与微观动力学数据融合。岗位所需的新技能须独立核实，不将学习目标当作已掌握能力。</p>
</section>

</details>

<details class="career-source-fold career-wb-archive-fold"><summary>博士后备选与兼职线索</summary>
<section class="career-employer-section" data-career-section>
<h2 id="career-postdoc">每日博士后招聘</h2>
<p class="career-jobs-meta">广州、深圳及周边 · 高校流动站、科研院所及企业工作站 · 催化化工与计算研究</p>
<div class="career-active-group" hidden>
<h3>已核验在招博士后</h3>
{% assign jobs = feed.jobs | where: "recruitment_status", "ANNOUNCED_OPEN" | where: "professional_fit_verified", true | where: "display_group", "postdoc" | sort: "research_priority" | reverse %}
{% for job in jobs %}
<article class="career-job-card" id="job-{{ job.id | escape }}" hidden data-active-deadline="{{ job.application_deadline | escape }}" data-active-start="{{ job.application_start | escape }}" data-verified-at="{{ job.verified_at | escape }}">
  <h4>{{ job.matched_position | default: job.title | escape }}</h4>
  <p class="career-job-meta"><strong class="career-live-label">专业方向已核验 · 公告报名期内</strong> · {{ job.recruitment_type | escape }}{% case job.research_priority %}{% when 4 %} · 环氧化关键词{% when 3 %} · 氧化催化关键词{% when 2 %} · 催化研发关键词{% else %} · 拓展方向{% endcase %}</p>
  <p><strong class="career-unit-name">{{ job.employer_name | default: job.publisher | escape }}</strong> · {{ job.industry_tags | join: "、" | escape }}</p>
  <p><strong>公告原文线索：</strong>{{ job.fit_evidence_quote | escape }}</p>
  <p><strong>个人科研竞争优势：</strong>{{ job.personal_advantage | escape }}</p>
  <p class="career-jobs-meta">已核实科研方向与实际地点；个人资格、待遇及最终投递决定仍须复核。</p>
  <p>{{ job.location | escape }} · 截止 {{ job.application_deadline | escape }}</p>
  <p><a href="{{ job.official_notice_url | escape }}" target="_blank" rel="noopener noreferrer">在招官方公告 ↗</a></p>
  <details class="career-more">
  <summary>核验详情</summary>
  <p>发布来源：{{ job.publisher | escape }}（{{ job.publisher_domain | escape }}）</p>
  {% if job.stock_code != "" and job.stock_code %}<p>{{ job.exchange | escape }} {{ job.stock_code | escape }}；实际招聘主体以公告为准。</p>{% endif %}
  <p>发布日期：{{ job.publication_date | default: "待核实" | escape }} · 报名期：{{ job.application_start | escape }} 至 {{ job.application_deadline | escape }}</p>
  <p>最近核验：{{ job.verified_at | escape }}；{{ job.timing_note | escape }}</p>
  </details>
</article>
{% endfor %}
</div>
<p class="career-no-active">当前暂无通过在招核验的博士后公告。</p>

<details class="career-source-fold"><summary>历史岗位与待核实线索（不代表推荐）</summary>
{% assign position_rows = site.data.career_recruitment_plans.position_evidence | where: "group", "postdoc" | sort: "priority" | reverse %}
{% for role in position_rows %}
{% include career-role-readable.html role=role feed=feed %}
{% else %}
<p class="career-jobs-meta">尚未取得能同时说明具体岗位、目标城市地点与专业要求的匹配招聘证据；以下观察名单不等于岗位需求。</p>
{% endfor %}

</details>
<details class="career-source-fold"><summary>博士后站及团队观察渠道（未证实具体课题，不推荐）</summary>
{% assign postdoc_sources = site.data.career_job_sources.postdoc_sources | sort: "research_priority" | reverse %}
{% for source in postdoc_sources %}
{% assign check = feed.postdoc_source_checks[source.id] %}
<article class="career-job-card career-postdoc-source" id="source-{{ source.id | escape }}">
<h4><strong class="career-unit-name">{{ source.name | escape }}</strong></h4>
<p>{{ source.direction | escape }}</p>
<p class="career-jobs-meta">{% case source.research_priority %}{% when 4 %}首选环氧化{% when 3 %}次选氧化催化{% when 2 %}相关研究方向{% else %}拓展观察{% endcase %}</p>
<p class="career-plan-status">{{ source.status | escape }}</p>
<details class="career-more">
<summary>地点与官方关注渠道</summary>
<p>{{ source.location | escape }}</p>
<p>每日渠道检查：{% case check.state %}{% when "SOURCE_VISIBLE" %}可读取（不代表在招）{% when "MANUAL_REVIEW_REQUIRED" %}需人工核查{% when "SOURCE_UNREADABLE" %}自动读取受限{% else %}待检查{% endcase %}{% if check.checked_at %} · {{ check.checked_at | escape }}{% endif %}</p>
<p><a href="{{ source.monitor_url | escape }}" target="_blank" rel="noopener noreferrer">官方关注渠道（非已核验投递链接） ↗</a></p>
</details>
</article>
{% endfor %}
</details>
</section>

<section class="career-employer-section" id="career-parttime">
<h2>计算模拟与科研技术服务兼职</h2>
<p class="career-jobs-meta">方法驱动的补充路线：VASP/DFT、CatMAP、MKMCXX、分子动力学及科学计算技术支持。与目标城市全职、博士后主线分开统计；外地公司仅在兼职可异地交付或明确待核实时列为观察线索。未核实受理状态，不计入在招数量。</p>
<h3>计算技能匹配 · 岗位线索</h3>
{% assign position_rows = site.data.career_recruitment_plans.position_evidence | where: "group", "parttime" | sort: "priority" | reverse %}
{% for role in position_rows %}
{% include career-role-readable.html role=role feed=feed %}
{% else %}
<p class="career-jobs-meta">暂无可追溯的计算模拟兼职岗位线索。</p>
{% endfor %}

<p class="career-jobs-note">兼职前核实学校及课题组规定、软件商业授权、数据保密、项目验收和报酬结算。遵守科研诚信，不承接代写、伪造数据或未经授权使用课题组资源的任务。</p>
</section>

</details>

<details class="career-source-fold">
<summary>筛选规则、官方招聘入口与背调档案</summary>
<p>依据本站 <a href="/">个人简介</a>、<a href="/projects/">科研项目</a>及<a href="/publications/">论文成果</a>。广州、深圳优先，佛山、东莞、惠州、中山、珠海补充；催化化工、计算催化、AI 辅助化工研发，应届博士校招优先。365天检索窗口不等于招聘有效期。只展示官方公告明确报名期内且24小时内核验的链接；计划另列，不推断未公布的日期或人数。岗位资格与实际地点以原公告为准；跨类别企业仅归入一个主栏目。公众号仅监测公开可访问来源。</p>
<p class="career-jobs-meta">检索：{{ feed.queries_succeeded }}/{{ feed.queries_total }} 组 · 计划资料核查：{{ site.data.career_recruitment_plans.reviewed_on | escape }}</p>
<p>常设招聘入口（非在招链接）：<a href="https://job.sinopec.com/">中国石化</a> · <a href="https://zhaopin.cnpc.com.cn/">中国石油校招</a> · <a href="https://www.sinochem.com/">中国中化</a> · <a href="https://www.cnooc.com.cn/">中国海油</a> · <a href="https://gdgd.sinopec.com/gdgd/index.shtml">中石化广东高端材料研究院</a> · <a href="https://www.gic.cas.cn/zpxx/zpxx/">广州化学</a> · <a href="https://www.sasac.gov.cn/">国资委</a> · <a href="https://www.iguopin.com/">国聘网</a></p>
<p>企业深度背调：现有央国企档案存放于 <code>career/央企调研/</code>。</p>
</details>
</section>
</div>
</div>

<script src="{{ '/assets/js/career-enterprise-library.js' | relative_url }}?v=20261227-v2" defer></script>
<script src="{{ '/assets/js/career-workbench.js' | relative_url }}?v=20261227-v4" defer></script>

---
layout: page
permalink: /career-planning/
title: 职业规划
description: 热催化与智能催化剂设计 · 优质岗位筛选与职业发展
nav: false
nav_order: 3.5
---

<link rel="stylesheet" href="{{ '/assets/css/career-opportunities.css' | relative_url }}?v=career-hierarchy-20261204-v1">

<style>
#career-dashboard.career-overview-v2{background:#f7f9fc;color:#172033;padding:24px;border:1px solid #e5eaf2;border-radius:16px;max-width:100%;box-sizing:border-box;scroll-margin-top:90px}
#career-dashboard .co-heading{display:flex;justify-content:space-between;align-items:flex-start;gap:20px;margin-bottom:24px}
#career-dashboard .co-heading h2{font-size:30px;line-height:1.35;margin:4px 0 8px;color:#172033}
#career-dashboard .co-heading p{margin:0;color:#5b6472;line-height:1.6}
#career-dashboard .co-kicker{font-size:11px;font-weight:700;letter-spacing:.09em;color:#1f5f8b!important}
#career-dashboard .co-updated{font-size:13px;max-width:220px;text-align:right;overflow-wrap:anywhere}
#career-dashboard .co-freshness{flex:0 1 270px;min-width:0;padding:10px 13px;border:1px solid #e5eaf2;border-radius:9px;background:#fff;display:grid;gap:7px;color:#465568;font-size:12px;line-height:1.5}
#career-dashboard .co-freshness>div{display:flex;gap:5px 10px;justify-content:space-between;flex-wrap:wrap}
#career-dashboard .co-freshness span{color:#5b6472}
#career-dashboard .co-freshness b,#career-dashboard .co-freshness time{font-weight:600;color:#172033}
#career-dashboard .co-freshness p{font-size:12px;border-top:1px solid #edf1f5;padding-top:6px;margin:0}
#career-dashboard .co-stale{font-size:12px;color:#92400e;font-weight:600}
#career-dashboard .co-accounting{padding:10px 2px 0;font-size:13px;color:#5b6472;line-height:1.65}
#career-dashboard .co-accounting p{margin:4px 0}
#career-dashboard .co-task-tags{display:flex;flex-wrap:wrap;gap:6px 10px;align-items:center;min-width:0}
#career-dashboard .co-task-tags small,#career-dashboard .co-task .co-task-date{color:#5b6472;font-size:12px;line-height:1.6;margin:0;flex:0}
#career-dashboard .co-task .co-completion{font-size:13px;line-height:1.6;flex:0}
#career-dashboard .co-action-more{margin-top:12px}
#career-dashboard .co-actions{grid-template-columns:repeat(2,minmax(0,1fr))}
#career-dashboard .co-stats,#career-dashboard .co-paths,#career-dashboard .co-actions,#career-dashboard .co-nav{display:grid;gap:16px;min-width:0}
#career-dashboard .co-stats{grid-template-columns:repeat(4,minmax(0,1fr))}
#career-dashboard .co-paths{grid-template-columns:repeat(2,minmax(0,1fr))}
#career-dashboard .co-nav{grid-template-columns:repeat(3,minmax(0,1fr))}
#career-dashboard .co-card{background:#fff;border:1px solid #e5eaf2;border-radius:12px;padding:20px;min-width:0;box-sizing:border-box;box-shadow:0 4px 16px rgba(15,23,42,.035);overflow-wrap:anywhere}
#career-dashboard a{color:#1f5f8b;text-decoration:none}
#career-dashboard a:hover{text-decoration:underline}
#career-dashboard a:focus-visible,#career-dashboard summary:focus-visible{outline:2px solid #2563eb;outline-offset:3px}
#career-dashboard .co-stat{display:flex;flex-direction:column;gap:7px;text-decoration:none;color:#172033}
#career-dashboard .co-stat:hover{border-color:#94b5ce;text-decoration:none}
#career-dashboard .co-stat span{font-size:14px;font-weight:650}
#career-dashboard .co-stat strong{font-size:33px;line-height:1.25;color:#1f5f8b}
#career-dashboard .co-stat.co-amber strong{color:#a65b0a}
#career-dashboard .co-count-green{color:#15803d!important}
#career-dashboard .co-stat small{font-size:13px;line-height:1.55;color:#5b6472;flex:1}
#career-dashboard .co-stat b{font-size:13px;color:#1f5f8b;font-weight:600;margin-top:5px}
#career-dashboard .co-status{display:flex;align-items:center;justify-content:space-between;gap:16px;margin:20px 0 28px;background:#eef5fa;border:1px solid #dbe9f2;border-radius:10px;padding:16px 20px}
#career-dashboard .co-status strong{font-size:16px;color:#172033}
#career-dashboard .co-status p{margin:5px 0 0;color:#465568;font-size:14px;line-height:1.7}
#career-dashboard .co-section{margin:28px 0 0}
#career-dashboard .co-section-title{display:flex;align-items:baseline;justify-content:space-between;flex-wrap:wrap;gap:8px;margin-bottom:12px}
#career-dashboard .co-section-title h3{font-size:21px;line-height:1.4;margin:0;color:#172033;font-weight:700}
#career-dashboard .co-section-title span,#career-dashboard .co-section-title>a{font-size:13px;color:#5b6472}
#career-dashboard .co-path-heading{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-bottom:12px}
#career-dashboard .co-index{font-size:19px;font-weight:700;color:#1f5f8b}
#career-dashboard .co-badge{display:inline-block;padding:3px 9px;background:#eef1f5;color:#475569;border-radius:999px;font-size:12px;line-height:1.5;font-weight:600}
#career-dashboard .co-badge-amber{background:#fef3c7;color:#92400e}
#career-dashboard .co-badge-green{background:#dcfce7;color:#166534}
#career-dashboard .co-card h4{font-size:17px;line-height:1.5;color:#172033;font-weight:650;margin:0 0 9px}
#career-dashboard .co-card p{font-size:15px;line-height:1.7;margin:0 0 9px;color:#465568}
#career-dashboard .co-links{display:flex;flex-wrap:wrap;gap:8px;min-width:0}
#career-dashboard .co-links a{display:inline-flex;align-items:center;justify-content:center;padding:7px 11px;border:1px solid #dbe6ef;border-radius:7px;background:white;min-height:36px;line-height:1.35;font-size:13px;font-weight:600;text-align:center}
#career-dashboard .co-path .co-links{border-top:1px solid #edf1f5;padding-top:12px;margin-top:13px}
#career-dashboard .co-task{display:flex;flex-direction:column;align-items:flex-start}
#career-dashboard .co-task h4{margin-top:12px;font-size:17px}
#career-dashboard .co-task .co-role{font-size:14px;font-weight:600;line-height:1.55;flex:0;color:#334155}
#career-dashboard .cu-accounting summary{cursor:pointer;color:#1f5f8b;font-weight:600}
#career-dashboard .co-status{margin:12px 0 18px}
#career-dashboard .co-heading{margin-bottom:12px}
#career-dashboard .co-task p{flex:1}
#career-dashboard .co-task>a{margin-top:9px;font-size:14px;font-weight:600}
#career-dashboard .co-empty,#career-dashboard .co-more{font-size:14px;color:#5b6472;line-height:1.7;margin:0}
#career-dashboard .co-more{margin-top:8px}
#career-dashboard .co-nav a{display:block;padding:8px 0;border-bottom:1px solid #edf1f5;font-size:14px;line-height:1.5;font-weight:600}
#career-dashboard .co-nav a:last-child{border-bottom:0}
#career-dashboard .co-nav a small{display:block;font-size:12px;color:#5b6472;font-weight:400}
#career-dashboard .co-position{margin-top:28px}
#career-dashboard .co-position summary{cursor:pointer;color:#172033}
#career-dashboard .co-position summary span{display:inline-block;max-width:calc(100% - 22px);vertical-align:top}
#career-dashboard .co-position summary strong{display:block;font-size:17px}
#career-dashboard .co-position summary small{display:block;font-size:14px;color:#5b6472;line-height:1.6;margin-top:5px}
#career-dashboard .co-position[open] summary{margin-bottom:14px}
#career-dashboard .co-update{display:grid;grid-template-columns:90px auto minmax(0,1fr) auto;align-items:start;gap:10px;border-bottom:1px solid #edf1f5;padding:12px 0}
#career-dashboard .co-update:first-child{padding-top:0}
#career-dashboard .co-update:last-child{border-bottom:0;padding-bottom:0}
#career-dashboard .co-update time,#career-dashboard .co-update a{font-size:13px;line-height:1.7;white-space:nowrap}
#career-dashboard .co-update p{font-size:14px;margin:0}
@media(max-width:1040px){#career-dashboard .co-stats{grid-template-columns:repeat(2,minmax(0,1fr))}#career-dashboard .co-actions,#career-dashboard .co-nav{grid-template-columns:repeat(2,minmax(0,1fr))}#career-dashboard .co-update{grid-template-columns:90px auto minmax(0,1fr)}#career-dashboard .co-update a{grid-column:3}}
@media(max-width:680px){#career-dashboard.career-overview-v2{padding:14px}#career-dashboard .co-heading,#career-dashboard .co-status{display:grid;gap:10px}#career-dashboard .co-heading h2{font-size:27px}#career-dashboard .co-updated{text-align:left;max-width:none}#career-dashboard .co-stats,#career-dashboard .co-paths,#career-dashboard .co-actions,#career-dashboard .co-nav{grid-template-columns:minmax(0,1fr)}#career-dashboard .co-card{padding:16px}#career-dashboard .co-stat strong{font-size:29px}#career-dashboard .co-links a{flex:1 1 100%;min-height:44px}#career-dashboard .co-update{grid-template-columns:auto 1fr;gap:6px 10px}#career-dashboard .co-update p,#career-dashboard .co-update a{grid-column:1/-1}#career-dashboard .co-section-title h3{font-size:20px}}
</style>

<div class="clearfix academic-knowledge career-planning" id="career-unified-planning" markdown="1">

{% include career-unified-navigation.html scope="planning" %}

{% assign standard = site.data.career_job_sources.selection_standard %}
{% assign leads = site.data.career_recruitment_plans.position_evidence %}
{% assign priority_leads = leads | where: "review_track", "investigate" | where: "professional_fit_verified", true | where_exp: "r", "r.group != 'postdoc'" | where_exp: "r", "r.group != 'parttime'" %}
{% assign pending_leads = leads | where: "review_track", "pending_scope" %}
{% assign consideration_leads = leads | where: "consideration_eligible", true %}
{% assign feed = site.data.career_job_updates %}
{% assign evidence = site.data.career_recruitment_plans.position_evidence %}
{% assign units = site.data.career_target_units.units %}
{% assign counselor = site.data.career_counselor_jobs %}
{% assign overview_counselor = counselor.jobs | where_exp: "j", "j.status == 'OPEN_UNTIL_FILLED' or j.status == 'DEADLINE_UNCONFIRMED'" %}
{% assign overview_updates = site.data.career_recruitment_plans.weekly_review %}
{% assign overview_history = site.data.career_recruitment_plans.weekly_review_history | sort: "reviewed_on" | reverse %}
{% assign overview_active = feed.jobs | where: "recruitment_status", "ANNOUNCED_OPEN" | where: "professional_fit_verified", true %}
{% assign overview_postdoc = consideration_leads | where: "group", "postdoc" %}
{% assign overview_parttime = consideration_leads | where: "group", "parttime" %}
{% assign overview_other = consideration_leads | where_exp: "r", "r.group != 'postdoc'" | where_exp: "r", "r.group != 'parttime'" %}
{% assign overview_soe = overview_other | where: "group", "soe" %}
{% assign overview_scope_pending = consideration_leads | where: "review_track", "pending_scope" %}
{% assign overview_outside = evidence.size | minus: consideration_leads.size %}
{% assign overview_role_review = evidence | map: "reviewed_on" | compact | sort | last %}
{% assign overview_counselor_review = overview_counselor | map: "reviewed_at" | compact | sort | first %}
{% assign overview_action_roles = overview_other | where: "review_track", "investigate" %}
{% assign overview_action_soe = overview_action_roles | where: "group", "soe" | sort: "priority" | reverse %}
{% assign overview_action_other = overview_action_roles | where_exp: "r", "r.group != 'soe'" | sort: "priority" | reverse %}
{% assign overview_action_candidates = overview_action_soe | concat: overview_action_other %}
{% assign overview_today = site.time | date: "%Y-%m-%d" %}
{% assign overview_target_cohort = standard.graduation_year | default: 2029 | plus: 0 %}
<section class="career-home-dashboard career-overview-v2" id="career-dashboard" aria-labelledby="career-dashboard-title">
  <header class="co-heading">
    <div>
      <p class="co-kicker">职业工作台 · 2029 届准备</p>
      <h2 id="career-dashboard-title">职业总览</h2>
      <p>先看招聘状态，再处理需要核验的机会。其他功能从左侧进入。</p>
    </div>
    <div class="co-freshness" aria-label="数据更新时间">
      <div><span>自动检索</span>{% if feed.generated_at %}<time datetime="{{ feed.generated_at | escape }}" data-co-feed-time>{{ feed.generated_at | date: "%Y-%m-%d %H:%M" }} UTC</time>{% else %}<b>等待更新</b>{% endif %}</div>
      <div><span>最新单条岗位核查</span><b>{{ overview_role_review | default: "待核实" | escape }}</b></div>
      <div data-co-review-date="{{ overview_counselor_review | escape }}"><span>高校待确认最早核查</span><b>{{ overview_counselor_review | default: "待核实" | escape }}</b><small data-co-age></small></div>
      <p>检索时间不代表每个岗位均已完成核查。</p>
    </div>
  </header>

  <aside class="co-status" aria-label="当前招聘状态">
    <div><strong>今天的重点</strong><p><span data-co-status role="status">{% if feed.jobs and overview_active.size == 0 %}目前暂无已核验在招的匹配岗位。{% else %}正在核验在招公告状态；请查看岗位清单。{% endif %}</span> 先核验下方待办，确认资格后再决定是否投递。</p></div>
    <div class="co-links"><a href="/career-opportunities/#career-consideration">核验岗位 →</a><a href="#career-counselor">高校机会 →</a></div>
  </aside>

  <section class="co-section" aria-labelledby="co-actions">
    <div class="co-section-title"><h3 id="co-actions">本周先做</h3><span>待核验，不是投递推荐</span></div>
    <div class="co-actions">
      {% assign overview_action_count = 0 %}
      {% for role in overview_action_candidates %}
      {% assign overview_eligible_action = true %}
      {% assign overview_role_cohort = role.recruitment_cohort | default: 0 | plus: 0 %}
      {% if overview_role_cohort > 0 and overview_role_cohort < overview_target_cohort %}{% assign overview_eligible_action = false %}{% endif %}
      {% if role.application_deadline and role.application_deadline != empty and role.application_deadline < overview_today %}{% assign overview_eligible_action = false %}{% endif %}
      {% if overview_eligible_action and overview_action_count < 2 %}
      <article class="co-card co-task" data-co-review-date="{{ role.reviewed_on | escape }}">
        <div class="co-task-tags"><span class="co-badge co-badge-amber">研发线索 · 待核验</span><small>最近核查：{{ role.reviewed_on | default: "待核实" | escape }} <span data-co-age></span></small></div>
        <h4>{{ role.unit | split: "（" | first | escape }}</h4>
        <p class="co-role">{{ role.position | escape }}</p>
        <p><b>要核实：</b>{{ role.next_question | default: "核实具体科研任务、资格、实际地点和招聘有效性。" | escape }}</p>
        <p class="co-completion"><b>完成标准：</b>确认岗位原文与个人资格。</p>
        <p class="co-task-date">{% if role.application_deadline %}公告截止：{{ role.application_deadline | escape }}{% else %}截止日期待核；本周建议核验（不是官方截止）。{% endif %}</p>
        <a href="/career-opportunities/#consider-{{ role.id | escape }}">查看岗位证据 →</a>
      </article>
      {% assign overview_action_count = overview_action_count | plus: 1 %}
      {% endif %}
      {% endfor %}
      {% if overview_action_count == 0 and overview_other.size > 0 %}
      <article class="co-card co-task"><span class="co-badge">研发线索 · 待筛选</span><h4>核验 {{ overview_other.size }} 条非博士后/兼职线索</h4><p>当前未发现可优先跟进的独立研发机会；核实专业任务和公告有效性，不把历史批次当成当前可投。</p><a href="/career-opportunities/#career-consideration">相关岗位清单 →</a></article>
      {% endif %}
      {% for job in overview_counselor limit: 2 %}
      <article class="co-card co-task" data-co-review-date="{{ job.reviewed_at | escape }}">
        <div class="co-task-tags"><span class="co-badge co-badge-amber">高校方向 · 待联系</span><small>最近核查：{{ job.reviewed_at | default: "待核实" | escape }} <span data-co-age></span></small></div>
        <h4>{{ job.employer | escape }}</h4>
        <p class="co-role">{{ job.position | escape }}</p>
        <p><b>要核实：</b>{{ job.next_action | default: "核实招聘状态及本人资格后再决定。" | escape }}</p>
        <p class="co-completion"><b>完成标准：</b>确认名额、在读资格、到岗和聘用条件。</p>
        <p class="co-task-date">{% if job.application_deadline %}公告截止：{{ job.application_deadline | escape }}{% else %}截止日期待核；本周建议确认（不是官方截止）。{% endif %}</p>
        <a href="#counselor-{{ job.id | escape }}">查看岗位详情 →</a>
      </article>
      {% endfor %}
      {% if overview_other.size == 0 and overview_counselor.size == 0 %}<p class="co-empty">当前没有需优先处理的正式研发或高校核验事项；继续监测。</p>{% endif %}
    </div>
    <div class="co-links co-action-more">
      <a href="/career-opportunities/#career-consideration">全部 {{ consideration_leads.size | default: 0 }} 条专业相关线索（含备选） →</a>
      <a href="#career-counselor">全部 {{ overview_counselor.size | default: 0 }} 条高校待确认事项 →</a>
    </div>
  </section>

  <section class="co-section" aria-label="机会统计"><div class="co-section-title"><h3>机会概览</h3><span>动态数据</span></div>
  <div class="co-stats" aria-label="职业规划关键数据">
    <a class="co-card co-stat" href="/career-opportunities/#career-match">
      <span>已核验在招岗位</span><strong data-co-active>{% if feed.jobs and overview_active.size == 0 %}0{% else %}—{% endif %}</strong>
      <small>专业匹配及有效公告；个人资格仍需投前复核。</small><b>查看岗位核验 →</b>
    </a>
    <a class="co-card co-stat co-amber" href="/career-opportunities/#career-consideration">
      <span>专业相关线索</span><strong>{{ consideration_leads.size | default: 0 }}</strong>
      <small>其他研发/专业线索 {{ overview_other.size | default: 0 }} · 博士后 {{ overview_postdoc.size | default: 0 }} · 兼职 {{ overview_parttime.size | default: 0 }}；均非在招统计。</small><b>查看相关线索 →</b>
    </a>
    <a class="co-card co-stat co-amber" href="#career-counselor">
      <span>高校方向待确认</span><strong>{{ overview_counselor.size | default: 0 }}</strong>
      <small>报名状态和个人资格须逐岗确认。</small><b>查看高校机会 →</b>
    </a>
    <a class="co-card co-stat" href="/career-opportunities/#career-institutes">
      <span>目标单位</span><strong>{{ units.size | default: 0 }}</strong>
      <small>长期跟踪，不代表当前有空缺；与高校名单可能重叠。</small><b>查看单位详情 →</b>
    </a>
  </div>

  <details class="co-accounting cu-accounting" aria-label="统计口径"><summary>查看数字口径（避免重复统计）</summary>
    <p><b>{{ evidence.size | default: 0 }} 条岗位证据档案</b> = {{ consideration_leads.size | default: 0 }} 条专业相关线索 + {{ overview_outside }} 条其他线索；其中 {{ overview_scope_pending.size | default: 0 }} 条方向待核实<b>已包含</b>在专业相关线索中，不重复相加。</p>
    <p>其他研发/专业线索中：央国企类 {{ overview_soe.size | default: 0 }} 条（非在招结论）。{{ units.size | default: 0 }} 家目标单位与 {{ counselor.target_institutions.size | default: 0 }} 所高校为两个跟踪范围，不能直接相加。<a href="/career-opportunities/#career-archive-evidence">查看完整证据档案 →</a></p>
  </details>

  </section>

  <section class="co-section" aria-labelledby="co-paths">
    <div class="co-section-title"><h3 id="co-paths">就业方向</h3><span>分开核验</span></div>
    <div class="co-paths">
      <article class="co-card co-path">
        <div class="co-path-heading"><span class="co-index">01</span><span class="co-badge" data-co-main-badge>{% if feed.jobs and overview_active.size == 0 %}暂无严格匹配{% else %}核验中{% endif %}</span></div>
        <h4>工业热催化与智能计算研发</h4>
        <p>DFT、微观动力学和催化剂智能设计。</p>
        <p><b>优先：</b>央国企研发正式岗；博士后备选。</p>
        <p><b>目标地区：</b>{{ standard.primary_cities | join: "、" | escape }}优先，{{ standard.additional_cities | join: "、" | escape }}补充。</p>
        <div class="co-links"><a href="/career-opportunities/#career-match">精准岗位</a><a href="/career-opportunities/#career-workbench-enterprises">意向企业库</a><a href="/career-opportunities/#career-application-calendar">投递日历</a></div>
      </article>
      <article class="co-card co-path">
        <div class="co-path-heading"><span class="co-index">02</span><span class="co-badge{% if overview_counselor.size > 0 %} co-badge-amber{% endif %}">{% if overview_counselor.size > 0 %}{{ overview_counselor.size }} 个待确认{% else %}长期跟踪{% endif %}</span></div>
        <h4>高校辅导员与学生工作</h4>
        <p>专职辅导员、研究生辅导员、书院辅导师、学生事务管理岗。</p>
        <p><b>目标地区：</b>广州、深圳优先，珠三角其他目标城市补充。</p>
        <p><b>本线重点：</b>跟踪 {{ counselor.target_institutions.size | default: 0 }} 所高校；须确认在读资格和到岗条件。</p>
        <div class="co-links"><a href="#career-counselor">高校岗位与跟踪名单</a><a href="#career-interview">面试准备</a></div>
      </article>
    </div>
  </section>

  <section class="co-section" aria-labelledby="co-updates">
    <div class="co-section-title"><h3 id="co-updates">最近更新</h3><a href="/career-opportunities/#career-weekly-review">完整调研记录 →</a></div>
    <div class="co-card co-recent">
      {% if overview_updates.reviewed_on %}
      <div class="co-update"><time datetime="{{ overview_updates.reviewed_on | escape }}">{{ overview_updates.reviewed_on | escape }}</time><span class="co-badge">周度调研</span><p>{{ overview_updates.new_leads | default: overview_updates.summary | truncate: 140 | escape }}</p><a href="/career-opportunities/#career-weekly-review">详情 →</a></div>
      {% endif %}
      {% assign overview_history_count = 0 %}
      {% for review in overview_history %}
      {% if review.reviewed_on and review.reviewed_on != overview_updates.reviewed_on and overview_history_count < 4 %}
      <div class="co-update"><time datetime="{{ review.reviewed_on | escape }}">{{ review.reviewed_on | escape }}</time><span class="co-badge">历史调研</span><p>{{ review.new_leads | default: review.summary | truncate: 140 | escape }}</p><a href="/career-opportunities/#career-weekly-history-{{ forloop.index }}">详情 →</a></div>
      {% assign overview_history_count = overview_history_count | plus: 1 %}
      {% endif %}
      {% endfor %}
      {% unless overview_updates.reviewed_on or overview_history_count > 0 %}<p class="co-empty">暂未登记已完成的调研变化，请查看招聘调研记录。</p>{% endunless %}
    </div>
  </section>

  <details class="co-position co-card">
    <summary><span><strong>我的定位摘要</strong><small>工业热催化方向的机理驱动型催化剂计算设计与智能研发</small></span></summary>
    <p><b>核心能力：</b>VASP / DFT、CatMAP / MKMCXX、SISSO、可解释描述符、科研自动化。</p>
    <p><b>目标区域：</b>{{ standard.primary_cities | join: "、" | escape }}优先，{{ standard.additional_cities | join: "、" | escape }}补充。</p>
    <p><b>专业硬边界：</b>排除电催化；常规检测、制图、长期驻场及非相关岗位不优先。</p>
    <p><a href="#career-selection-standard">查看完整职业定位与筛选标准 →</a></p>
  </details>

  <details class="co-position co-card" id="co-nav">
    <summary>更多快捷入口</summary>
    <nav class="co-nav" aria-label="职业发展功能导航">
      <div class="co-card"><h4>找机会</h4><a href="/career-opportunities/#career-workbench-jobs">精准招聘岗位<small>岗位决策与筛选</small></a><a href="/career-opportunities/#career-consideration">专业相关线索<small>核实具体岗位证据</small></a><a href="/career-opportunities/#career-workbench-enterprises">意向企业动态<small>目标单位与企业库</small></a><a href="/career-opportunities/#career-application-calendar">年度投递日历<small>历年批次与报名日期</small></a></div>
      <div class="co-card"><h4>做准备</h4><a href="#career-selection-standard">职业定位与筛选标准<small>查看完整个人求职规则</small></a><a href="#career-interview">面试知识库<small>真实面经与专项准备</small></a><a href="#career-tracking-notes">岗位追踪记录<small>个人跟进注意事项</small></a><a href="/projects/">科研项目</a><a href="/publications/">论文成果</a></div>
      <div class="co-card"><h4>看进展</h4><a href="/career-opportunities/#career-weekly-review">招聘调研与每周更新<small>查看实际新增、复评及未核项</small></a><a href="/career-opportunities/#career-workbench-archive">历史公告与政策参考<small>用于判断政策，不视作在招</small></a><a href="#career-counselor">高校方向<small>招聘及跟踪记录</small></a></div>
    </nav>
  </details>

  <div hidden aria-hidden="true" data-co-eligible>
    {% for group in site.data.career_job_sources.employer_groups %}
    {% assign overview_groups = "campus,other" | split: "," %}
    {% for display_group in overview_groups %}
    {% assign overview_group_jobs = overview_active | where: "employer_group", group.id | where: "display_group", display_group %}
    {% for job in overview_group_jobs %}
    <span data-co-id="{{ job.id | escape }}" data-co-verified="{{ job.verified_at | escape }}" data-co-start="{{ job.application_start | escape }}" data-co-deadline="{{ job.application_deadline | escape }}"></span>
    {% endfor %}
    {% endfor %}
    {% endfor %}
  </div>
</section>
<script>
(function () {
  var dashboard = document.getElementById('career-dashboard');
  if (!dashboard) return;
  var count = dashboard.querySelector('[data-co-active]');
  var status = dashboard.querySelector('[data-co-status]');
  var badge = dashboard.querySelector('[data-co-main-badge]');
  function refresh() {
    var now = Date.now();
    var chinaDate = new Date(now + 8 * 3600000).toISOString().slice(0, 10);
    var todayStart = Date.parse(chinaDate + 'T00:00:00+08:00');
    dashboard.querySelectorAll('[data-co-review-date]').forEach(function (item) {
      var label = item.querySelector('[data-co-age]');
      var date = item.dataset.coReviewDate;
      if (!label) return;
      var checked = /^\d{4}-\d{2}-\d{2}$/.test(date) ? Date.parse(date + 'T00:00:00+08:00') : NaN;
      var age = Math.floor((todayStart - checked) / 86400000);
      var stale = Number.isFinite(age) && age >= 14;
      label.textContent = stale ? ' · ' + age + ' 天，建议重核' : (!Number.isFinite(age) || age < 0 ? ' · 日期待核' : '');
      label.classList.toggle('co-stale', stale);
    });
    var feedTime = dashboard.querySelector('[data-co-feed-time]');
    if (feedTime) {
      var feedDate = new Date(feedTime.getAttribute('datetime'));
      if (Number.isFinite(feedDate.getTime())) {
        feedTime.textContent = new Intl.DateTimeFormat('zh-CN', {timeZone: 'Asia/Shanghai', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', hour12: false}).format(feedDate) + ' 北京时间';
      }
    }
    var ids = new Set();
    dashboard.querySelectorAll('[data-co-id]').forEach(function (item) {
      var checked = Date.parse(item.dataset.coVerified);
      var start = item.dataset.coStart;
      var deadline = item.dataset.coDeadline;
      if (Number.isFinite(checked) && now >= checked && now - checked < 24 * 3600000 &&
          /^\d{4}-\d{2}-\d{2}$/.test(start) && /^\d{4}-\d{2}-\d{2}$/.test(deadline) &&
          start < chinaDate && chinaDate < deadline && item.dataset.coId) ids.add(item.dataset.coId);
    });
    count.textContent = String(ids.size);
    status.textContent = ids.size ? '已核验在招 ' + ids.size + ' 条；投前仍须复核个人资格。' : '目前暂无已核验在招的匹配岗位。';
    badge.textContent = ids.size ? '有已核验在招岗位' : '暂无严格匹配';
    badge.classList.toggle('co-badge-green', ids.size > 0);
    count.classList.toggle('co-count-green', ids.size > 0);
  }
  refresh();
  window.setInterval(refresh, 60000);
})();
</script>

<section class="career-decision" id="career-selection-standard" aria-labelledby="career-decision-title">
  <p class="career-decision-kicker">择业定位</p>
  <h2 id="career-decision-title">工业热催化 · 催化剂计算设计与智能研发</h2>
  <p class="career-decision-subtitle">首选岗位画像：AI for Catalysis / Mechanism-driven Computational Catalysis</p>
  <dl class="career-decision-facts">
    <div><dt>首选单位</dt><dd><strong>央国企研究院、设计院、技术中心</strong><br>正式科研与技术开发岗位；博士后仅备选</dd></div>
    <div><dt>工作地点</dt><dd><strong>{{ standard.primary_cities | join: "、" | escape }}</strong><br>{{ standard.additional_cities | join: "、" | escape }}</dd></div>
    <div><dt>个人技术优势</dt><dd>VASP/DFT · CatMAP/MKMCXX · SISSO<br>烯烃环氧化、醇类热催化氧化</dd></div>
    <div><dt>择业价值</dt><dd>核心研发 · 高薪优质福利<br>技术成长 · 长期发展</dd></div>
  </dl>
  <p><strong>严格推荐标准：</strong>以具体科研岗位找企业；必须有明确岗位原文、个人科研优势与真实地点依据。上海石化院 AI 多相催化为标杆；企业业务相关但岗位不匹配（如业务经理）不推荐。</p>
  <p class="career-decision-boundary"><strong>专业硬边界：</strong>明确排除电催化；常规制图、检测及长期驻场不优先。核实学历资格与实际地点。</p>
  <nav class="career-decision-links" aria-label="职业规划快捷入口">
    <a href="/career-opportunities/#career-match">精准招聘岗位 →</a>
    <a href="/career-opportunities/">意向企业动态 →</a>
    <a href="/career-opportunities/#career-application-calendar">年度投递日历 →</a>
    <a href="#career-counselor">高校辅导员岗位 →</a>
    <a href="#career-interview">面试知识库 →</a>
  </nav>
</section>

<section class="career-decision-section career-counselor-module" id="career-counselor" aria-labelledby="career-counselor-title">
  {% assign counselor = site.data.career_counselor_jobs %}
  {% assign counselor_current = counselor.jobs | where_exp: "j", "j.status == 'OPEN_UNTIL_FILLED' or j.status == 'DEADLINE_UNCONFIRMED'" %}
  <p class="career-decision-kicker">第二就业方向 · 高校学生工作</p>
  <h2 id="career-counselor-title">高校辅导员与学生工作岗位</h2>
  <p class="career-decision-note">与热催化科研岗位分开筛选。当前重点关注广州、深圳，佛山、东莞、惠州、中山、珠海作为补充；以2029届博士毕业时间为基准逐岗核对资格。</p>

  <h3>个人条件与岗位定位</h3>
  <dl class="career-decision-facts career-counselor-profile">
    <div><dt>学历状态</dt><dd><strong>博士在读，预计2029年毕业</strong><br>已取得硕士研究生学历及学位</dd></div>
    <div><dt>政治面貌</dt><dd><strong>中共党员</strong></dd></div>
    <div><dt>学生干部经历</dt><dd>本科生活部部长；硕士连续三年担任团支书</dd></div>
    <div><dt>证明材料</dt><dd>学生干部任职证明、优秀学生及优秀学生干部获奖证明</dd></div>
  </dl>
  <p class="career-counselor-target"><strong>目标岗位：</strong>专职辅导员、研究生辅导员、书院辅导师、学生事务及学生工作管理岗。</p>

  <div class="career-decision-heading">
    <h3>待确认高校岗位（{{ counselor_current.size }} 条）</h3>
    <span class="career-decision-note">状态以最近一次核查为准；不等于当前可投，请先确认在读与到岗资格</span>
  </div>
  {% for job in counselor_current %}
  <article class="career-decision-lead career-counselor-job" id="counselor-{{ job.id | escape }}">
    <h4>{{ job.employer | escape }} · {{ job.position | escape }}</h4>
    <p class="career-counselor-meta"><strong>工作地点：</strong>{{ job.location_detail | escape }}</p>
    <dl class="career-counselor-facts">
      <div><dt>招聘状态</dt><dd>{% if job.status == "OPEN_UNTIL_FILLED" %}<strong>公告标注长期招聘、招满为止</strong>{% else %}<strong>截止日期未注明，须先确认是否仍接收</strong>{% endif %}</dd></div>
      <div><dt>学历与专业</dt><dd>{{ job.education | escape }}；{{ job.major | escape }}</dd></div>
      <div><dt>政治与年龄</dt><dd>{{ job.political_requirement | escape }}；{{ job.age_requirement | escape }}</dd></div>
      <div><dt>学生干部要求</dt><dd>{{ job.student_leadership_requirement | escape }}</dd></div>
      <div><dt>聘用性质</dt><dd>{{ job.employment_type | escape }}</dd></div>
    </dl>
    <p class="career-counselor-fit"><strong>个人匹配：</strong>{{ job.profile_fit | escape }}</p>
    <p class="career-counselor-action"><strong>下一步：</strong>{{ job.next_action | escape }}</p>
    <details class="career-decision-fold">
      <summary>查看投递方式</summary>
      {% if job.application_email %}
      <p>投递邮箱：<a href="mailto:{{ job.application_email | escape }}">{{ job.application_email | escape }}</a></p>
      {% endif %}
      {% if job.email_subject %}<p>邮件主题：<code>{{ job.email_subject | escape }}</code></p>{% endif %}
      <p>{{ job.application_instruction | default: job.application_method | escape }}</p>
    </details>
    <p class="career-counselor-source"><a href="{{ job.source_url | escape }}" target="_blank" rel="noopener">学校官方招聘公告 →</a> · 最近核查：{{ job.reviewed_at | escape }}</p>
  </article>
  {% else %}
  <p class="career-decision-note">目前没有已收录的可跟进岗位；继续监测目标高校官方招聘渠道。</p>
  {% endfor %}

  <details class="career-decision-fold">
    <summary>历年招聘参考（仅用于判断政策，不代表当前可投）</summary>
    {% assign counselor_history = counselor.jobs | where: "status", "CLOSED_HISTORICAL_REFERENCE" %}
    {% for job in counselor_history %}
    <article class="career-decision-lead">
      <h4>{{ job.employer | escape }} · {{ job.position | escape }}</h4>
      <p>{{ job.location_detail | escape }} · 发布：{{ job.published_date | escape }} · 截止：{{ job.application_deadline | escape }}</p>
      <p>{{ job.profile_fit | escape }}</p>
      <p><a href="{{ job.source_url | escape }}" target="_blank" rel="noopener">官方历史公告 →</a></p>
    </article>
    {% endfor %}
  </details>
  <details class="career-decision-fold">
    <summary>重点跟踪高校及官方招聘渠道（{{ counselor.target_institutions.size }} 所）</summary>
    {% for school in counselor.target_institutions %}
    <p><strong>{{ school.name | escape }}</strong> · {{ school.city | escape }} · {{ school.priority | escape }}<br>{{ school.reason | escape }}<br><a href="{{ school.official_source | escape }}" target="_blank" rel="noopener">官方招聘入口 →</a></p>
    {% endfor %}
  </details>
  <p class="career-decision-note"><strong>2029届准备节奏：</strong>2026—2027年积累招聘规则和证明材料；2028年重点跟踪2029届提前批及校招；2029年按公告复核年龄、应届身份、学位取得时间和学生干部任职年限。博士在读能否报名、到岗时间及合同性质须逐岗确认。</p>
</section>

<section class="career-decision-section" aria-labelledby="career-decision-leads-title">
  <div class="career-decision-heading"><h2 id="career-decision-leads-title">当前值得跟进（正式就业优先）</h2><a href="/career-opportunities/#career-match">完整岗位分析 →</a></div>
  <details class="career-decision-fold"><summary>展开岗位摘要与对标信息</summary>
  <p class="career-decision-note">仅列通过专业硬门槛、具体科研任务及个人优势均有证据的岗位；报名状态、资格及待遇独立核查。</p>
  <p><strong>{{ priority_leads.size }} 条正式就业重点线索</strong> · <a href="/career-opportunities/#career-match">查看完整岗位清单</a></p>
  <details class="career-decision-fold"><summary>展开重点岗位摘要</summary>
  {% for role in priority_leads %}
  <article class="career-decision-lead">
    <h3><a href="/career-opportunities/#position-{{ role.id | escape }}">{{ role.unit | escape }}</a></h3>
    <p class="career-decision-position">{{ role.position | escape }}</p>
    <p>{{ role.fit_summary | escape }}</p>
  </article>
  {% else %}
  <p>当前暂无通过全部严格推荐条件的岗位。</p>
  {% endfor %}
  </details>
  <p><strong>{{ consideration_leads.size }} 条专业相关岗位可考虑</strong>：具有明确研究方向或方法交集，不要求完全匹配；招聘状态及资格独立核实。<a href="/career-opportunities/#career-consideration">查看相关岗位 →</a></p>
  {% if pending_leads.size > 0 %}
  <details class="career-decision-fold">
    <summary>{{ pending_leads.size }} 条方向待核实线索（可能包含在专业相关线索内，不重复计数）</summary>
    {% for role in pending_leads %}
    <p><a href="/career-opportunities/#position-{{ role.id | escape }}">{{ role.unit | escape }} · {{ role.position | escape }}</a><br>{{ role.fit_summary | escape }}</p>
    {% endfor %}
  </details>
  {% endif %}
  <p class="career-decision-note"><strong>真实岗位对标：</strong><a href="/career-opportunities/#benchmark-sshy-ai-catalysis-2026">中石化上海院 AI for Catalysis</a> · 分子筛反应数据库、AI4S、多相催化模拟；仅作能力对标，非目标区域招聘推荐。</p>
  </details>
</section>

<section class="career-decision-section" aria-labelledby="career-decision-priority-title">
  <h2 id="career-decision-priority-title">择业优先级</h2>
  <details class="career-decision-fold"><summary>展开 S/A/B 路径与兼职优先级</summary>
  <dl class="career-decision-ranks">
    <div><dt>S · 首选</dt><dd><strong>央国企正式核心研发</strong><br>催化剂计算设计、AI for Catalysis、反应动力学与核心工艺技术开发</dd></div>
    <div><dt>A · 重点</dt><dd><strong>其他央国企相关技术研发 / 工业催化研发</strong><br>分子筛、环氧化、选择性氧化与热催化研究</dd></div>
    <div><dt>B · 补充</dt><dd>优质外企、上市企业计算化学研发</dd></div>
    <div><dt>兼职</dt><dd><a href="/career-opportunities/#career-parttime">计算模拟与科研技术服务</a>（独立跟踪）</dd></div>
  </dl>
  <p class="career-decision-note">路径优先级不等于岗位专业匹配等级或录用概率。</p>
  </details>
</section>

<section class="career-decision-section" aria-labelledby="career-decision-strengths-title">
  <h2 id="career-decision-strengths-title">个人技术优势与岗位需求</h2>
  <details class="career-decision-fold"><summary>展开技术优势与岗位需求</summary>
  <dl class="career-decision-ranks">
    <div><dt>反应体系</dt><dd>烯烃环氧化、醇类氧化 → 活性位设计、反应路径与选择性研究</dd></div>
    <div><dt>物理建模</dt><dd>VASP/DFT + CatMAP/MKMCXX → 电子结构、反应能垒、覆盖度、TOF 与速率控制</dd></div>
    <div><dt>智能设计</dt><dd>SISSO / 可解释描述符 → 构效关系与候选催化剂筛选；分子动力学为基础能力</dd></div>
    <div><dt>资源利用</dt><dd>学校就业渠道、导师公开科研合作、师门与校友资源；推荐机会需实际确认</dd></div>
  </dl>
  <p class="career-decision-note"><a href="/projects/">科研项目</a> · <a href="/publications/">论文成果</a> · <a href="/career-opportunities/#career-weekly-review">每周深度调研记录</a></p>
  </details>
</section>

<details class="career-decision-fold" id="career-standard-full">
  <summary><strong>{{ standard.title | escape }}</strong><span class="career-decision-version">{{ standard.version | escape }}</span></summary>
  <p class="career-decision-note">确认日期：{{ standard.approved_on | escape }} · 以下为完整执行标准，内容与自动化数据一致。</p>
  {% for item in standard.sections %}
  <h3>{{ item.title | escape }}</h3>
  <p>{{ item.body | escape }}</p>
  {% endfor %}
</details>

<details class="career-decision-fold" id="career-strategy-full" markdown="1">
<summary><strong>详细职业定位、能力证明与资源策略</strong></summary>

## 一、求职定位

> **首选岗位画像：工业热催化领域的催化剂计算设计与智能建模研究员（Mechanism-driven Computational Catalysis / AI for Catalysis）。** 不以普通化工研发或通用算法岗位作为主攻方向。

### 1.1 个人技术优势与岗位需求

| 技术能力                        | 能为研发团队解决的问题                         | 证明材料                                                             |
| ------------------------------- | ---------------------------------------------- | -------------------------------------------------------------------- |
| 烯烃环氧化、醇类热催化氧化      | 识别关键活性位、中间体与选择性控制机制         | [科研项目](/projects/)、[论文成果](/publications/)                   |
| VASP / DFT                      | 分析结构、电子性质、吸附及反应能垒             | 已有催化计算研究                                                     |
| CatMAP / MKMCXX                 | 建立微观动力学模型，分析覆盖度、活性及速率控制 | [CatMAP 科研代码](https://github.com/ly5681672-max/catmap)及已有研究 |
| SISSO / 可解释描述符            | 探索结构—能量—性能关联，辅助候选催化剂筛选     | 已有描述符研究与学习实践                                             |
| 分子动力学、Python 与科研自动化 | 拓展动态模拟及可重复的计算流程                 | 分子动力学为基础能力；按实际项目证明熟练程度                         |

**差异化优势：** 从热催化反应机理出发，结合电子结构计算、微观动力学和可解释模型，提供能够核验的催化剂设计依据。不是单纯运行软件，也不是脱离催化物理问题的通用AI建模。

### 1.2 目标岗位与发展路径

| 路径            | 目标岗位                                         | 选择理由                                                           |
| --------------- | ------------------------------------------------ | ------------------------------------------------------------------ |
| 主线一 · 央国企 | 催化剂计算设计与智能建模研究员、计算热催化研究员 | 将反应机理与计算方法用于工业催化研发；优先研究院与技术中心         |
| 备选 · 博士后   | 热催化机理、智能催化剂设计及计算—实验协同课题    | 延续科研专长，优先能主导计算课题、获得验证资源且出站路径清晰的团队 |
| 优质企业补充    | 工业催化剂研发、热催化反应动力学、绿色氧化工艺   | 发挥化工专业与计算能力；以目标城市实际研发职责、待遇及成长性判断   |
| 在读阶段补充    | 科研计算服务、DFT 技术工程师及合规远程兼职       | 积累计算交付经验；不代替全职主线                                   |

**专业硬边界：** 排除电催化及电化学反应相关岗位，不因DFT、AI或醇类反应关键词而放宽。热催化与非电催化的通用计算技能可跨反应体系迁移；岗位级证据不足时只作待核实线索。

### 1.3 首选单位：央国企研究院、设计院与技术中心

[**广州、深圳及周边央国企研究院与设计院专项**](/career-opportunities/#career-institutes) 优先展示具体博士研发及工艺设计岗位、企业博士后与目标单位清单。

研究院优先催化剂计算设计、反应动力学与智能研发；设计院优先技术开发、工艺模拟、反应工程及科研转化，常规制图、长期现场施工或仅要求普通化工学历的岗位不因央国企身份提高专业匹配等级。

重点跟踪中石化广州工程（博士炼化工艺设计及反应动力学博士后）、中石化广东高端材料研究院、中科院广州化学、广东寰球广业工程、中国轻工业广州工程及地方化工研究设计院。单位观察、已公布招聘计划和有效在招严格区分。目标城市实际工作地点、热催化边界、学历资格、综合福利与职业成长规则不变。

### 1.4 基本求职条件

- **首选城市：广州、深圳；补充：佛山、东莞、惠州、中山、珠海**（实际工作地点）。
- **博士主线：烯烃环氧化与计算热催化。** 硕士方向醇类氧化作为第二选择；重点发挥 DFT、微观动力学、催化剂设计与 AI 辅助研发能力，普通材料岗位仅作拓展。
- **目标单位：央国企研究院、设计院、技术中心的核心研发与技术开发岗位优先，博士后仅作备选；** 外企及上市企业中待遇与成长性突出、科研方向匹配的岗位作为补充。
- **博士校招优先**，兼顾科研实习、博士后及研发社招。

| 求职路径           | 优先准备岗位                                                                        |
| ------------------ | ----------------------------------------------------------------------------------- |
| A · 博士直接匹配   | 烯烃环氧化催化剂、HPPO、钛硅分子筛研发                                              |
| B · 硕士及相邻方向 | 醇类氧化、选择性氧化、过氧化氢活化与精细化工                                        |
| C · 核心方法迁移   | VASP/DFT 计算工程师、CatMAP/MKMCXX 微观动力学、AI辅助催化剂设计、分子动力学相关研发 |
| D · 工业应用拓展   | 催化工艺开发、反应工程；一般材料与检测岗位不优先                                    |

**目标单位先看具体技术团队，再核实目标城市实际岗位。** 赢创的HPPO技术与博士方向直接相关，但集团技术不等于广州研发岗位；中石化广州工程、广州石化及金发科技仅跟踪符合专业方向的具体研发职位。高校博士后重点跟踪分子筛、选择性氧化与计算催化团队。没有合格岗位时不以普通材料岗位填充。

### 1.5 资源驱动的择业策略

**目标：最大化已有科研积累和学校、导师团队、学术合作网络的价值，寻找专业匹配、综合待遇优厚且具有长期成长空间的岗位。**

| 资源渠道               | 重点获取的信息                                                                   |
| ---------------------- | -------------------------------------------------------------------------------- |
| 学校与学院就业平台     | 定向博士招聘、研究院专场、校友单位及正式校招资格                                 |
| 导师团队与学术合作网络 | 公开产业合作项目、相关催化技术团队、博士后合作方向；经本人联系确认推荐或引荐机会 |
| 师门及校友             | 真实研发职责、用工性质、薪酬福利、培养机制、技术晋升与去向                       |
| 自身科研成果与技术能力 | 用环氧化、醇类氧化、DFT、微观动力学、AI辅助催化剂设计的实际成果证明岗位胜任力    |

资源线索用于发现机会、了解岗位和准备申请，不等同已获得推荐、内推资格或录用承诺；不公开私人联系方式、未公开合作关系及内部招聘资料。

**正式研发与博士后备选分别比较：**

- 央国企：优先研究院、技术中心和核心研发团队，核查实际劳动合同主体、固定与浮动年薪、五险一金、企业年金（如有）、住房福利、工作强度、技术晋升与研发资源。
- 博士后：优先课题高度匹配、具备优质科研平台及产业合作潜力的团队，同时核查聘期、可兑现个人收入、补贴条件、住房、科研支持、出站就业与留用要求；博士后不等同正式长期岗位。

外企与上市企业不排除，但以具体岗位综合价值作为比较依据，不因企业性质直接判定待遇或前景。目标城市地点与招聘资格仍为独立硬性条件。

### 1.6 计算技能与科研技术服务补充路线

以 VASP 第一性原理计算（DFT）、CatMAP/MKMCXX 微观动力学作为核心可迁移技能，分子动力学作为已有基础和进一步提升方向。除反应体系直接匹配的研发岗位外，关注计算化学工程师、理论计算技术支持、催化反应动力学建模及合规科研计算服务。

[计算模拟与科研技术服务兼职](/career-opportunities/#career-parttime) 单独追踪华算科技及同类企业的技术兼职。全职和博士后覆盖上述七个目标城市；外地兼职须核实能否异地交付、在读资格、计酬、知识产权、学校规定及商业软件授权，未核实不计入在招。

### 1.7 AI for Catalysis：热催化智能研发

**以催化科学问题为核心，结合 VASP/DFT、CatMAP/MKMCXX 微观动力学、催化描述符和机器学习，面向智能催化剂设计与筛选。**

优先关注计算催化科学家、AI催化研发工程师、催化剂智能建模、高通量计算与构效关系研究等岗位。仅面向热催化与非电催化的通用计算研究；电催化、电化学氧化还原、析氢、析氧及氧还原等岗位明确排除，即使使用DFT或机器学习亦不推荐。普通互联网算法岗不作为主要目标。主动学习、机器学习势、深度学习与自动化实验闭环属于按岗位需求进一步补足的能力，不能将其认定为已完成项目经验。

[查看 AI for Catalysis 专项岗位](/career-opportunities/#career-ai-catalysis)。反应方向与计算方法适配独立评价；央国企与高质量博士后主线、目标城市地点、招聘资格及综合待遇规则不变。

### 1.8 岗位适合度与长期价值

先核查完整教育经历对应的招聘资格：区分本科院校硬性要求、院校优先条件、最高学历要求及毕业届别。明确不满足硬性条件的岗位不优先推荐；公告未披露条件的标记待核实，不推断通过筛选。

专业匹配以博士烯烃环氧化为主，硕士醇类氧化为辅，重视 DFT、微观动力学和 AI 辅助催化设计的实际工作需求。薪酬和成长性作为独立评价维度：优先有证据支持的高薪核心研发、技术晋升通道、项目主导权和持续研发投入。比较固定年薪、绩效、股权、住房福利及工作强度，不把科研经费、一次性补贴或条件性最高待遇计入固定年薪。博士后另行核查聘期、出站路径及留用条件。

按2029届开展准备，实际届别资格逐岗核实；薪资最低门槛尚未确定，不设置推测门槛。

**毕业前代表性成果建设：** 以已有环氧化研究为基础，整理一套可追溯的催化剂结构与能量数据、DFT—微观动力学流程、描述符模型和独立验证记录，形成可公开且经授权的科研作品。高通量计算、主动学习、机器学习势与实验闭环仅按岗位实际需求补足，不擅自改变博士研究主线。

其他地区、异地调动、轮岗及长期驻场等偏好待确认。

## 二、每日意向企业动态

[招聘通知中心](/career-notifications/)：查看本站新增岗位线索、状态变化和报名截止提醒；支持浏览器本地已读状态，不依赖 ChatGPT 提醒。

<nav class="career-quick-nav" aria-label="每日意向企业动态">
  <a href="/career-opportunities/#career-soe"><strong>央国企岗位</strong></a>
  <a href="/career-opportunities/#career-postdoc"><strong>博士后招聘</strong></a>
  <a href="/career-opportunities/#career-foreign"><strong>外企岗位</strong></a>
  <a href="/career-opportunities/#career-listed"><strong>上市企业岗位</strong></a>
</nav>

近一年公告检索 · **仅推荐当前在招** · 24小时内核验 · 不重复推荐。

[**专业匹配优先看**](/career-opportunities/#career-match)：企业研发与博士后分别比较；以具体岗位的烯烃环氧化需求为首选，醇类氧化及相邻反应为次选，DFT、微观动力学、AI辅助催化与工业催化专业为可迁移能力。未披露具体反应或计算职责时明确标注，不以专业资格代替研究方向匹配。

</details>

## 三、择业知识库

### 3.1 岗位选择与发展判断

- **选岗位：看是否需要博士能力，而不只是博士学历。** 优先核心技术研发，警惕长期重复执行。
- **选行业与企业：看真实发展前景，而不只是企业名气。** 核查核心业务、研发投入及成果转化。
- **选领导：看是否培养人才、提供资源和授权。** 重点了解历届博士的实际发展。
- **选成长：看能力能否带走，而不只是短期薪酬。** 优先独立解决技术问题、承担项目、积累可迁移能力。
- **先背调，再决定。** 通过官方资料、在职人员和面试交叉核实，证据不足不下结论。

<details markdown="1">
<summary><strong>查看择业原则来源与完整说明</strong></summary>

- **专业适配看真实职责：** 优先选择能发挥催化化工、计算催化及 AI 辅助研发优势、参与核心技术研发的岗位，而非仅要求博士学历的重复执行型岗位。
- **成长性看能力积累：** 优先选择能独立解决技术问题、承担研发项目并积累可迁移能力的岗位，不以企业名气或短期薪酬单独判断。
- **发展前景看业务与团队：** 核查核心业务前景、持续研发投入、成果转化、直属领导的培养与授权机制，以及既往博士员工的实际发展路径。
- **择业先做背调：** 通过官方资料、面试及师兄师姐或在职人员交叉核实真实职责和成长机会；企业规模、增长与稳定性均不能直接等同于个人成长，证据不足标记为 `UNVERIFIED`。

来源：[选择＞努力！好的工作先从“筛”老板开始！](https://v.douyin.com/svsWPtST9Oo/)（2026-12-03 整理；基于视频转写提炼的经验性决策规则，非经过统计验证的普遍规律）。后续企业及岗位背调应参考以上规则，不替代已有专业、地点及招聘资格等筛选条件。

</details>

### 3.2 面试能力与案例准备

**面试的核心不是自我评价，而是用真实的过去行为证明未来胜任能力。**

**八项能力：** 目标达成 · 领导力 · 分析能力 · 沟通影响力 · 团队协作 · 创新能力 · 优先级判断 · 学习能力。

**STAR 回答法：** 情境 → 任务 → 行动 → 结果；突出真实的个人贡献与可核验成果。

<details markdown="1">
<summary><strong>行为面试八问：八项能力与回答要点</strong></summary>

| 能力           | 回答必须体现                                   |
| -------------- | ---------------------------------------------- |
| **目标达成**   | 高目标、量化标准、克服阻碍、实际结果           |
| **领导力**     | 定方向、分工、激励、解决团队冲突；不是包揽任务 |
| **分析能力**   | 定义问题、收集证据、排除干扰、定位根因         |
| **沟通影响力** | 理解分歧、针对性证据、推动共识                 |
| **团队协作**   | 主动补位、协调配合、实现共同目标               |
| **创新能力**   | 原方案局限、新思路、落地及效果对比             |
| **优先级判断** | 明确评价标准、主动取舍、集中资源               |
| **学习能力**   | 从不会到会，再到实际应用并取得结果             |

**统一表达：STAR（情境 Situation → 任务 Task → 行动 Action → 结果 Result）。** 重点讲清个人贡献、关键判断、行动依据及可核验结果；有真实数据则量化，无数据不编造。

**博士研发岗位准备方向：** 从科研难题攻关、计算与实验方法学习、跨学科创新、团队合作和工程项目实践中建立真实案例库；案例应与岗位要求对应，公开笔记不记录未授权的项目细节。

来源：2026-12-03 用户分享的“宝洁八大问面试回答思路”视频摘要（原视频链接未提供）；[宝洁官方招聘流程](https://www.pgcareers.com/global/en/hiring-process)、[招聘 FAQ](https://www.pgcareers.com/global/en/hiring-faq)。官方确认采用行为面试、鼓励真实案例，但未确认固定八题为所有岗位通用的官方题库；该框架不代表高薪、双休或录用保证。仅用于面试前准备，正式面试独立作答。

</details>

<section id="career-interview">
<h3 class="career-numbered-subsection">3.3 面试知识库</h3>
{% assign kb = site.data.career_interview %}
<p class="career-jobs-meta">最近更新：{{ kb.updated_on | escape }} · {{ kb.items.size }} 条 · 真实面经、岗位职责推演和专业资料推演分开标注。</p>
<p>{{ kb.review_note | escape }}</p>
{% assign ordered = kb.items | sort: "updated_on" | reverse %}
{% assign sections = "真实面经,企业专项准备,专业知识" | split: "," %}
{% for section in sections %}
<h4 class="career-numbered-category">3.3.{{ forloop.index }} {{ section | escape }}</h4>
{% assign rows = ordered | where: "category", section %}
{% for item in rows %}
<article class="career-job-card" id="interview-{{ item.id | escape }}">
<h4>{{ item.question | escape }}</h4>
<p class="career-job-meta">{{ item.employer | escape }} · {{ item.role | escape }} · {{ item.location | escape }}</p>
<p class="career-job-meta">{{ item.topic | escape }} · {{ item.kind | escape }} · {{ item.updated_on | escape }}</p>
<p><strong>考察重点：</strong>{{ item.intent | escape }}</p>
<details class="career-more"><summary>回答要点</summary>
<ul>{% for point in item.answer %}<li>{{ point | escape }}</li>{% endfor %}</ul>
</details>
<details class="career-more">
<summary>深入追问、科研结合与证据来源</summary>
<ul>{% for question in item.followups %}<li>{{ question | escape }}</li>{% endfor %}</ul>
<p><strong>个人科研结合：</strong>{{ item.personal | escape }}</p>
<p><strong>证据边界：</strong>{{ item.boundary | escape }}</p>
<p>{% for source in item.sources %}<a href="{{ source.url | escape }}" target="_blank" rel="noopener noreferrer">{{ source.title | escape }}</a>（{% if source.published_on %}发布 {{ source.published_on | escape }}；{% endif %}核查 {{ source.checked_on | escape }}）{% unless forloop.last %} · {% endunless %}{% endfor %}</p>
</details>
</article>
{% else %}
<p class="career-jobs-meta">暂无符合证据要求的条目。</p>
{% endfor %}
{% endfor %}
</section>

## 四、企业与岗位调研

**先判断能否入职，再判断是否值得入职。**

资格与地点 → 专业匹配 → 岗位价值 → 团队与发展 → **投递优先级**。

一企一档、一岗一评；未核实信息不作为确定结论。

[查看央企与国企调研档案说明](https://github.com/ly5681672-max/ly5681672-max.github.io/tree/main/career/央企调研)

## 五、详细规则与调研模板

以下内容用于执行和复核，默认折叠。

<details markdown="1">
<summary><strong>招聘检索与发布规则</strong></summary>

新增独立栏目：[每日博士后招聘](/career-opportunities/#career-postdoc)。关注广州、深圳及周边目标城市高校、科研院所与企业博士后流动站/工作站的催化化工、计算催化及相关科研方向。作为备选独立监测，不占正式企业就业主线；长期招收信息归入关注渠道，未核实当前报名状态不列入在招清单。

### 5.1 招聘时间与在校生优先策略

- **回溯窗口：365 天。** 每日检索近一年公告，内部分析各类目标企业校招周期和研究院岗位信息；公开推荐仅限当前明确处于报名期内的岗位。
- **校招优先。** 当前为在读博士，重点追踪校园招聘、应届生招聘、秋招、春招、提前批及补录，同时关注科研实习、博士后与研发社会招聘。
- **在招链接硬性门槛。** 公开推荐前必须访问官方原公告，核实公告身份、报名起止日期及关闭或取消信号；仅展示明确处于报名期内且24小时内重新核验的招聘链接。历史、已截止、无法访问和状态不明公告不进入在招清单。校招届别、毕业时间及应届资格另行核实。

### 5.2 招聘计划跟踪（与在招岗位独立）

三类企业分别维护已公布的年度招聘批次、校招周期、常设人才项目及专业要求，注明是否已截止、下一批是否公布及广州博士岗位匹配情况。计划不等同在招；不提供过期公告投递链接，也不推断未来批次日期或人数。每日检查对应招聘渠道，页面变化作为复核线索，正式计划依据原公告更新。

</details>

<details markdown="1">
<summary><strong>行业方向、工作地点及筛选边界</strong></summary>

## 一、未来就业行业方向

**职业定位：面向绿色选择性催化氧化，以烯烃环氧化为博士主线、醇类氧化为硕士方向补充，以计算催化和催化剂设计为可迁移能力。**

依据本站[个人简介](/)、[科研项目](/projects/)和[论文成果](/publications/)及本人明确确认的博士、硕士方向。博士项目为 Ti–M 异核催化剂上的1-己烯环氧化；第一作者综述涉及低碳多元醇选择性氧化。合作论文不等同独立研究专长。热催化为求职边界，电催化明确排除；热催化加氢及其他热催化体系可按方法适配评估。冯翔教授的[学校官方科研简介](https://cce.upc.edu.cn/2022/0323/c19254a365304/pagem.htm)亦明确列出烯烃环氧化非均相催化剂设计及相关工业合作项目。

| 优先级 | 行业方向                     | 重点岗位                                                   |
| ------ | ---------------------------- | ---------------------------------------------------------- |
| 首选   | 烯烃环氧化与环氧化物产业     | 环氧化催化剂、钛硅分子筛、HPPO、环氧丙烷及相关催化工艺研发 |
| 首选   | 工业催化剂与过氧化氢耦合氧化 | 活性位设计、分子筛催化剂、过氧化氢活化及选择性环氧化研究   |
| 次选   | 精细化工与选择性氧化         | 醇类/多元醇氧化、甘油氧化、醛酮及羧酸制备的催化研发        |
| 相关   | 计算催化与 AI 辅助研发       | DFT、电子结构、微观动力学、反应机理、机器学习催化剂筛选    |
| 相关   | 石油化工与反应工程           | 工业催化剂开发、反应动力学、催化工艺放大；优先与氧化相关   |
| 拓展   | 其他热催化与化工研发         | 热催化加氢、热催化还原及通用计算化学；具体职责须有技术交集 |

产业映射示例：[赢创 HPPO 官方技术说明](https://www.evonik.com/en/company/businesslines/ao/highlights/hp-plus-technologies/hppo-technology.html)明确采用过氧化氢与 TS-1 催化剂生产环氧丙烷；这是技术匹配依据，并非广州在招岗位。匹配等级为方向相关性判断，不是招聘资格或录用概率。保留原有招聘计划及证据，目标城市范围、博士校招优先与在招核验规则不变。

## 二、未来工作地点

工作地点是岗位筛选的独立条件，当前首选城市确定为**广州、深圳**，补充佛山、东莞、惠州、中山、珠海。优先筛选实际工作地点在目标城市的岗位，不以企业总部所在地代替实际工作地点。每个岗位均需核实招聘单位、劳动合同主体、实际工作城市及是否需要长期驻项目现场。

### 5.3 地区偏好

- **首选工作城市：广州、深圳；补充城市：佛山、东莞、惠州、中山、珠海。**
- 后续优先筛选实际工作地点位于目标城市的央企、国企、外资化工企业及上市化工企业、研究院和下属单位。
- 上述七市之外暂不作为默认目标；外地高匹配案例仅作能力对标。
- 是否接受异地调动、长期驻场、基层一线或项目现场：待进一步确认。

### 5.4 工作地点核验要求

1. 区分集团总部、二级单位、三级子公司和项目现场所在地。
2. 核实岗位公告中的工作地点是否为实际长期工作地点。
3. 核实是否存在入职后统一分配、跨地区轮岗、基层锻炼或驻场要求。
4. 对地点描述不清的岗位标记为 `UNVERIFIED`，不得仅凭招聘单位注册地址判断。

</details>

<details markdown="1">
<summary><strong>企业背调要求与档案存放位置</strong></summary>

## 调研文件存放位置

每次研究一家央企、国企或其下属单位，单独建立一个 Markdown 文件，统一放在仓库根目录下的：

`career/央企调研/`

例如：`career/央企调研/中国石化-企业与岗位调研.md`。文件命名、调研结构和新建模板见 [央企与国企调研档案说明](https://github.com/ly5681672-max/ly5681672-max.github.io/blob/main/career/央企调研/README.md)。

## 三、央企、国企及下属单位调研

本栏目用于建立目标企业清单，逐步研究哪些集团、研究院、专业公司、区域公司及下属单位值得重点关注。

每家单位至少调查：

- **企业基本情况：** 所属集团、实际控制关系、单位层级、成立背景及主营业务。
- **业务与发展方向：** 核心业务板块、重点投资方向、技术布局及所在行业发展情况。
- **组织与用人单位：** 招聘主体、实际用工单位、部门/研究院、岗位所在团队。
- **经营与发展情况：** 以公开年报、企业公告和权威信息为依据，分析经营状况及业务稳定性。
- **工作与发展环境：** 实际工作地点、岗位职责、培养机制、晋升通道、轮岗和驻场要求。
- **招聘信息：** 招聘批次、岗位名称、专业要求、学历要求、资格条件、报名时间及官方招聘入口。

## 五、企业与岗位背调报告

对进入重点关注名单的央企及下属单位，形成一企一档、一岗一评的调研报告。

报告至少回答：

1. **这家单位是什么性质？** 属于哪个集团、处于什么层级，实际招聘主体是谁？
2. **这家单位主要做什么？** 核心业务、重点项目和未来发展方向是什么？
3. **为什么招聘这个岗位？** 岗位所在部门、业务需求和实际职责是什么？
4. **这个岗位在哪里工作？** 总部、区域公司、研究院还是基层项目现场？
5. **是否符合个人条件？** 专业、学历、研究方向和项目经历是否满足硬性要求？
6. **岗位是否值得投递？** 综合工作内容、发展空间、地点和已公开的薪酬福利信息进行判断。
7. **还需要核实什么？** 对公告未说明的用工性质、工作地点、薪酬结构和轮岗要求明确列为待核实问题。

### 5.5 信息来源与证据等级

- **优先来源：** 国资委及相关主管部门、集团和下属单位官网、官方招聘平台、正式招聘公告、企业年报和正式公告。
- **辅助来源：** 权威媒体、行业报告、公开学术与技术资料。
- **线索来源：** 招聘平台、员工分享及网络讨论。只能作为调查线索，不能单独作为确定性结论。

所有调研结论标记为：

- `CONFIRMED`：有官方文件或可复核证据支持。
- `PROVISIONAL`：有一定依据，但仍有关键条件未核实。
- `UNVERIFIED`：目前只有线索，缺少可靠证据。
- `OUTDATED`：招聘或企业信息已过有效期，需要重新核验。

</details>

<details markdown="1">
<summary><strong>岗位评价、台账模板与阶段性决策</strong></summary>

## 四、适合岗位筛选与匹配分析

每个岗位建立独立记录，不能只看岗位名称是否相关，必须核对真实职责和招聘条件。

| 评估维度   | 核查内容                                                                               |
| ---------- | -------------------------------------------------------------------------------------- |
| 专业匹配   | 烯烃环氧化、醇类氧化、工业催化、计算化学及 AI 辅助催化剂设计；材料岗位须有明确技术交集 |
| 学历与资格 | 学历、学位、毕业时间、应届生身份、资格证书及其他硬性条件                               |
| 技术匹配   | VASP/DFT、CatMAP/MKMCXX 微观动力学、分子动力学基础、催化剂设计、机器学习及化工过程建模 |
| 工作内容   | 研发、工程技术、平台建设、算法、项目管理或经营管理等实际职责                           |
| 地点匹配   | 实际工作城市、调动范围、驻场和出差要求                                                 |
| 发展空间   | 技术成长路径、团队平台、培养机制及岗位后续发展方向                                     |

### 5.6 岗位调研台账

后续每发现一个值得关注的岗位，按以下字段记录：

| 字段       | 记录内容                                   |
| ---------- | ------------------------------------------ |
| 企业/集团  | 集团及实际招聘单位全称                     |
| 所属层级   | 总部、二级单位、三级子公司、研究院等       |
| 岗位名称   | 招聘公告原始名称                           |
| 工作地点   | 公告地点及核实后的实际工作地点             |
| 岗位职责   | 原始职责摘要及实际工作内容判断             |
| 招聘条件   | 专业、学历、毕业时间、资格等硬性条件       |
| 匹配分析   | 与个人科研、工程和项目经历的对应关系       |
| 差距与补足 | 不满足条件、需要补充的技能或经历           |
| 招聘时间   | 公告日期、截止日期及招聘批次               |
| 官方来源   | 招聘公告、企业官网及原始链接               |
| 跟进状态   | 待研究、条件匹配、重点关注、已投递、已结束 |

## 六、阶段性求职决策

持续汇总行业方向、目标地区、企业和岗位研究结果，形成可比较的岗位清单。最终目标不是简单收集招聘信息，而是回答：

- 哪些行业值得长期投入？
- 哪些央企及下属单位与个人专业背景最匹配？
- 哪些岗位能够发挥科研与工程实践优势？
- 哪些城市和工作环境符合个人选择？
- 当前最值得优先准备和投递的岗位是什么？

每轮调研保留公告原文链接、检索日期、判断依据和待核实事项，确保岗位推荐可追溯、可比较、可更新。

</details>

<section class="career-decision-section career-tracking-module" data-career-tracking id="career-tracking-notes" aria-labelledby="career-tracking-title">
  <p class="career-decision-kicker">PERSONAL TRACKING WORKSPACE</p>
  <h2 id="career-tracking-title">岗位追踪注意事项</h2>
  <p class="career-decision-note">仅展示本人手动维护的 Markdown 文件。网站负责同步与呈现，不会自动新增、修改或删除追踪内容。</p>
  {% capture career_tracking_raw %}{% include career-tracking-notes.md %}{% endcapture %}
  {% assign career_tracking_parts = career_tracking_raw | split: "---" %}
  {% if career_tracking_parts.size > 2 %}
    {% assign career_tracking_body = career_tracking_parts | slice: 2, 100 | join: "---" %}
  {% else %}
    {% assign career_tracking_body = career_tracking_raw %}
  {% endif %}
  <div class="career-tracking-toolbar" role="group" aria-label="岗位追踪内容操作">
    <span class="career-tracking-status" data-tracking-status role="status" aria-live="polite">正在读取 Markdown…</span>
    <div class="career-tracking-actions">
      <button type="button" data-action="expand">全部展开</button>
      <button type="button" data-action="collapse">全部折叠</button>
      <button type="button" data-action="copy-md">复制 Markdown</button>
      <button type="button" data-action="copy-text">复制纯文本</button>
      <button type="button" data-action="download-md">导出 .md</button>
      <button type="button" data-action="download-txt">导出 .txt</button>
      <button type="button" data-action="print">打印 / PDF</button>
      <button type="button" data-action="email">邮件分享</button>
    </div>
  </div>
  <div class="career-tracking-metadata" data-tracking-metadata aria-label="Markdown 元数据"></div>
  <div class="career-tracking-tags" data-tracking-tags aria-label="自定义标签"></div>
  <div class="career-tracking-scroll">
    <div class="career-tracking-rendered" id="career-tracking-rendered" markdown="0">
      {{ career_tracking_body | markdownify }}
    </div>
    <p class="career-tracking-empty" data-tracking-empty hidden>当前 Markdown 文件尚无追踪内容。请直接编辑 <code>_includes/career-tracking-notes.md</code>，提交后网站将自动同步。</p>
  </div>
  <textarea id="career-tracking-raw" class="career-tracking-raw" aria-hidden="true" tabindex="-1">{{ career_tracking_raw | escape }}</textarea>
  <p class="career-tracking-footnote">内容源：<code>_includes/career-tracking-notes.md</code> · 更新时间以最近一次成功部署的版本为准。</p>
</section>
<script src="{{ '/assets/js/career-tracking-notes.js' | relative_url }}?v=20261207-1" defer></script>

{% include career-alumni-watch.html %}

</div>

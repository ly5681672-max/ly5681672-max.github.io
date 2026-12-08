---
layout: page
title: 招聘通知
permalink: /career-notifications/
description: 个人网站招聘监测的新增线索、状态变化、报名截止及历史通知
nav: false
nav_order: 4.6
---

<link rel="stylesheet" href="{{ '/assets/css/career-opportunities.css' | relative_url }}">

<div class="career-dashboard" id="career-notification-center">
{% assign notifications = site.data.career_notifications %}
<p><a href="{{ '/career-opportunities/' | relative_url }}">返回意向企业动态</a> · <a href="{{ '/career-opportunities/#career-institutes' | relative_url }}">央国企研究院与设计院</a> · <a href="{{ '/career-opportunities/#career-ai-catalysis' | relative_url }}">AI 热催化专项</a></p>
<p>仅站内通知。仅推送经过具体科研任务和个人竞争优势核验的岗位及筛选/周度总结；普通企业渠道变化不再通知。历史事件不代表当前在招。不开启浏览器推送，不需要 ChatGPT 通知或第三方服务。</p>
<p><a href="/career-planning/#career-selection-standard">最高筛选标准 {{ site.data.career_job_sources.selection_standard.version | escape }}</a> · <a href="/career-opportunities/#career-weekly-review">周度深度调研记录</a>。新增招聘线索与已核验报名期公告分别标识；复评不等于新增招聘。</p>
<p class="career-jobs-meta">监测更新：{{ notifications.updated_at | date: "%Y-%m-%d %H:%M" }} UTC · 每日监测，周度深度更新资料后随监测同步。已读状态仅保存在当前浏览器。</p>
{% assign api = site.data.career_api_usage %}
{% if api %}
<p class="career-jobs-meta"><strong>DeepSeek 用量（{{ api.day }}，北京时间，最近监测快照）</strong>：当日 {{ api.day_total | default: "未知" }}/{{ api.daily_limit }} 次；本月 {{ api.month_total | default: "未知" }}/{{ api.monthly_limit }} 次；本次缓存命中 {{ api.cache_hits }} 次；新入库岗位 {{ api.new_jobs_added | default: 0 }}；状态：{{ api.status | escape }}。<a href="https://github.com/ly5681672-max/ly5681672-max.github.io/blob/career-api-usage/usage.json">实时额度账本</a></p>
{% endif %}
<div class="career-notification-toolbar" aria-label="通知筛选">
  <button type="button" id="career-notifications-all" aria-pressed="true">全部</button>
  <button type="button" id="career-notifications-unread" aria-pressed="false">仅未读</button>
  <button type="button" id="career-notifications-read-all">全部标为已读</button>
  <span id="career-notifications-count" role="status" aria-live="polite"></span>
</div>
<p id="career-notifications-empty" hidden>暂无未读通知。</p>
{% assign recommended_events = notifications.events | where: "recommendation", true | sort: "at" | reverse %}
{% for event in recommended_events %}
{% assign current = notifications.snapshot[event.key] %}
{% assign target = event.fallback | default: "career-match" %}
{% if current %}{% assign target = current.anchor %}{% endif %}
<article class="career-job-card career-notification-item" id="notification-{{ event.id | escape }}" data-notice-id="{{ event.id | escape }}">
  <p class="career-job-meta"><time datetime="{{ event.at | escape }}">{{ event.at | date: "%Y-%m-%d %H:%M" }}</time> · {{ event.label | escape }} <span class="career-notification-state"></span></p>
  <h3>{{ event.title | escape }}</h3>
  <details class="career-more"><summary>通知详情</summary><p>{{ event.detail | escape }}</p></details>
  <p><a data-notice-open href="{{ '/career-opportunities/' | relative_url }}#{{ target | escape }}">查看当前详情</a> · <button type="button" data-notice-read>标为已读</button></p>
</article>
{% else %}
<p>暂无通过新标准的通知；无高匹配岗位不填充。</p>
{% endfor %}
<noscript><p>已读状态与筛选需要启用 JavaScript；通知正文仍可阅读。</p></noscript>
</div>

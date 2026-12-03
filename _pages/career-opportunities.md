---
layout: page
title: 意向企业动态
permalink: /career-opportunities/
description: 每日追踪广州央国企、外企及上市企业的催化化工博士与研发岗位
nav: true
nav_order: 4.5
---

<link rel="stylesheet" href="{{ '/assets/css/career-opportunities.css' | relative_url }}">

本模块以本站[个人简介](/)、[科研项目](/projects/)和[论文成果](/publications/)为专业背景依据，持续发现广州央企、国企、外企、上市企业及其研究院、技术中心的催化化工研发机会。重点关注工业催化、计算催化、石油化工、化工新材料和 AI 辅助化工研发。

<div class="career-jobs-summary">
  <p><strong>首选地点：</strong>广东省广州市</p>
  <p><strong>快速入口：</strong><a href="#career-soe">央国企</a> · <a href="#career-foreign">外企</a> · <a href="#career-listed">上市企业</a></p>
  <p><strong>招聘计划：</strong>{{ site.data.career_recruitment_plans.records.size }} 家单位/项目 · <strong>公众号渠道：</strong>{{ site.data.career_recruitment_plans.public_source_channels.size }} 个</p>
  <p><strong>重点对象：</strong>央国企、外资化工企业、上市化工及新材料企业、企业研究院、技术中心、博士后工作站</p>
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

## 每日招聘动态与招聘计划

近一年（365 天）是检索窗口，不是岗位有效期。仅发布已打开官方原公告、核对报名起止日期且当前明确处于报名期内的招聘链接。历史公告、报名状态不明、无法访问及已截止的公告均不进入在招岗位清单；有可靠依据的招聘计划另行展示。校招优先；毕业届别及个人资格以公告为准。三个栏目共用同一套每日核验规则；外资与上市属性可能重叠，按预先核验的企业来源归入一个主栏目，避免重复推荐。

{% for employer_group in site.data.career_job_sources.employer_groups %}
<section class="career-employer-section">
<h2 id="career-{{ employer_group.id | escape }}">{{ employer_group.title | escape }}</h2>
<p class="career-jobs-note">{{ employer_group.note | escape }}</p>
{% if employer_group.companies %}
<details>
  <summary>查看首批监测企业及身份依据（不是在招岗位链接）</summary>
  <ul>
  {% for company in employer_group.companies %}
  <li>{{ company.name | escape }}{% if company.stock_code %}（{{ company.exchange | escape }} {{ company.stock_code | escape }}）{% endif %} · <a href="{{ company.evidence | escape }}" target="_blank" rel="noopener noreferrer">身份依据</a> · <a href="{{ company.careers | escape }}" target="_blank" rel="noopener noreferrer">企业官网入口</a></li>
  {% endfor %}
  </ul>
</details>
{% endif %}
<h3>官方微信公众号与补充招聘渠道</h3>
{% assign channels = site.data.career_recruitment_plans.public_source_channels | where: "group", employer_group.id %}
{% for channel in channels %}
{% assign channel_check = feed.public_source_checks[channel.id] %}
<p><strong>{{ channel.account | escape }}</strong> · 微信搜索名称关注。{% if channel.discover_wechat %} <a href="{{ channel.url | escape }}" target="_blank" rel="noopener noreferrer">官网招聘动态（公众号文章索引） ↗</a>{% elsif channel.id == "wechat-basf" %} <a href="{{ channel.url | escape }}" target="_blank" rel="noopener noreferrer">官网微信账号目录 ↗</a>{% endif %}<br>
<small>{{ channel.kind | escape }} · {% case channel_check.state %}{% when "SOURCE_VISIBLE" %}来源可读取{% when "MANUAL_REVIEW_REQUIRED" %}需人工核实{% when "SOURCE_UNREADABLE" %}自动读取受限{% else %}待首次检查{% endcase %}{% if channel_check.article_count %} · 官网发现 {{ channel_check.article_count }} 篇招聘公众号文章（不代表在招）{% endif %}{% if channel_check.new_article_count and channel_check.new_article_count > 0 %} · 新发现 {{ channel_check.new_article_count }} 篇，待核验{% endif %}</small></p>
{% else %}
<p>暂无已核实身份的公众号渠道。</p>
{% endfor %}
<p class="career-jobs-note">每日检索公开可索引的公众号招聘信息，并检查对应官网或高校来源。公众号历史文章不作为在招投递链接；未公开索引或仅微信内可读的内容仍需人工核验。</p>

<h3>招聘计划与校招时间跟踪</h3>
<p class="career-jobs-note">以下为已公布招聘批次及常设人才项目，供提前准备，不代表现在可以报名。没有公开的下一批日期时不作预测；不提供过期公告的投递链接。计划资料核查日期：{{ site.data.career_recruitment_plans.reviewed_on | escape }}。</p>

{% assign plans = site.data.career_recruitment_plans.records | where: "group", employer_group.id %}
{% for plan in plans %}
{% assign check = feed.plan_channel_checks[plan.id] %}
<article class="career-job-card">
  <div class="career-job-meta"><span>招聘计划跟踪</span><span>{{ plan.status | escape }}</span></div>
  <h4>{{ plan.name | escape }} · {{ plan.kind | escape }}</h4>
  <p><strong>招聘周期：</strong>{{ plan.cycle | escape }}</p>
  <p><strong>地点与招聘对象：</strong>{{ plan.scope | escape }}</p>
  <p><strong>岗位/专业方向：</strong>{{ plan.roles | escape }}</p>
  <p><strong>匹配分析：</strong>{{ plan.fit | escape }}</p>
  <p><strong>后续关注：</strong>{{ plan.next_action | escape }}</p>
  <p class="career-job-note"><strong>计划依据：</strong>{{ plan.source_label | escape }}</p>
  <p class="career-job-note"><strong>每日渠道检查：</strong>
    {% case check.state %}
      {% when "SOURCE_VISIBLE" %}来源页面可读取；不代表岗位在招
      {% when "MANUAL_REVIEW_REQUIRED" %}页面内容需人工核查
      {% when "SOURCE_UNREADABLE" %}渠道暂未能自动读取
      {% else %}尚未生成检查记录
    {% endcase %}
    {% if check.checked_at %} · {{ check.checked_at | escape }}{% endif %}
    {% if check.changed %} · 来源内容发生变化，需人工复核招聘计划{% endif %}
  </p>
  <p><a href="{{ plan.monitor_url | escape }}" target="_blank" rel="noopener noreferrer">招聘监测渠道（非在招岗位链接） ↗</a></p>
</article>
{% else %}
<p>尚未收录有可靠来源的招聘计划。</p>
{% endfor %}

{% assign groups = "campus,other" | split: "," %}
{% for group in groups %}
  {% case group %}
  {% when "campus" %}
<h3>优先关注 · 在招校园招聘</h3>
  {% when "other" %}
<h3>其他在招岗位 · 研发、博士后及实习</h3>
  {% endcase %}
  {% assign jobs = feed.jobs | where: "recruitment_status", "ANNOUNCED_OPEN" | where: "employer_group", employer_group.id | where: "display_group", group | sort: "publication_date" | reverse %}
  <div class="career-active-group">
  {% for job in jobs %}
  <article class="career-job-card" hidden data-active-deadline="{{ job.application_deadline | escape }}" data-active-start="{{ job.application_start | escape }}" data-verified-at="{{ job.verified_at | escape }}">
    <div class="career-job-meta">
      <span>{{ job.publication_date | default: "发布日期待核实" | escape }}</span>
      <span class="career-job-status">公告报名期内</span>
      <span>{{ job.recruitment_type | escape }}</span>
    </div>
    <h3>{{ job.title | escape }}</h3>
    {% if job.employer_name != "" %}<p><strong>监测企业：</strong>{{ job.employer_name | escape }}{% if job.stock_code != "" %}（{{ job.exchange | escape }} {{ job.stock_code | escape }}）{% endif %}；实际招聘主体以公告为准。</p>{% endif %}
    <p><strong>发布来源：</strong>{{ job.publisher | escape }}（{{ job.publisher_domain | escape }}）</p>
    <p><strong>方向：</strong>{% for tag in job.industry_tags %}<span class="career-job-tag">{{ tag | escape }}</span>{% endfor %}</p>
    <p><strong>地点线索：</strong>{{ job.location | escape }}</p>
    <p><strong>报名期：</strong>{{ job.application_start | escape }} 至 {{ job.application_deadline | escape }}</p>
    <p><strong>最近核验：</strong>{{ job.verified_at | escape }}</p>
    <p class="career-job-note">{{ job.timing_note | escape }}</p>
    <p><a href="{{ job.official_notice_url | escape }}" target="_blank" rel="noopener noreferrer">打开在招官方公告 ↗</a></p>
  </article>
  {% endfor %}
  <p class="career-no-active">暂无通过在招核验的岗位。请查看上方招聘计划与公众号渠道。</p>
  </div>
{% endfor %}

</section>
{% endfor %}

<script>
(function () {
  function refreshActiveNotices() {
    const now = Date.now();
    const chinaDate = new Date(now + 8 * 3600000).toISOString().slice(0, 10);
    document.querySelectorAll(".career-active-group").forEach(function (group) {
      let count = 0;
      group.querySelectorAll("[data-active-deadline]").forEach(function (card) {
        const checked = Date.parse(card.dataset.verifiedAt);
        const fresh = Number.isFinite(checked) && now >= checked && now - checked < 24 * 3600000;
        const valid = fresh && card.dataset.activeStart < chinaDate && chinaDate < card.dataset.activeDeadline;
        card.hidden = !valid;
        if (valid) count++;
      });
      group.querySelector(".career-no-active").hidden = count > 0;
    });
  }
  refreshActiveNotices();
  window.setInterval(refreshActiveNotices, 60000);
})();
</script>

## 重点官方招聘入口

以下为常设官网入口，并非在招岗位链接；仅用于了解企业及核验招聘信息。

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

自动检索每日运行。每次重新核验现有岗位；核验失败、超过24小时未核验或不再处于明确报名期内的岗位不展示。招聘计划单独记录已公布批次及常设项目，原始证据保存在仓库；不发布历史公告的投递链接。每日检查计划监测渠道的可读取性与内容变化，新增或变化内容须经核实后才更新正式计划。

## 企业深度背调

发现值得关注的单位后，可按企业类型单独建立 Markdown 调研档案。现有央国企档案仍存放于 `career/央企调研/`，不迁移历史资料。

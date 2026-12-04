---
layout: page
title: 高校辅导员岗位
permalink: /career-counselor/
description: 面向2029届博士毕业生的粤港澳大湾区高校辅导员、书院辅导师及学生工作岗位监测
nav: false
---

<link rel="stylesheet" href="{{ '/assets/css/career-opportunities.css' | relative_url }}?v=counselor-20261204">

{% assign data = site.data.career_counselor_jobs %}
<div class="career-dashboard">
  <section class="career-employer-section">
    <h2>高校辅导员及学生工作岗位</h2>
    <p>独立于央国企科研研发招聘主线。目标工作地点：广州、深圳优先，佛山、东莞、惠州、中山、珠海补充。最近整理：{{ data.updated_at }}。</p>
    <p><strong>求职届别：</strong>2029届博士 · 博士二年级在读 · 预计2029年毕业</p>
    <p><strong>个人条件：</strong>中共党员；本科生活部部长；硕士连续三年团支书；多次获优秀学生、优秀学生干部；有任职证明和获奖证书。</p>
    <p><strong>筛选边界：</strong>已取得硕士学历学位，博士学位预计2029年取得。逐岗核验招聘对象、学位取得时间、年龄、学生干部经历、工作地点及聘用性质。未确认报名仍开放的岗位不标记为可投。</p>
  </section>

  <section class="career-employer-section" id="counselor-current">
    <h2>一、当前可跟进岗位</h2>
    <p>下列岗位有学校官方招聘来源。状态区分“明确长期招聘”和“报名状态待确认”，不将待确认岗位当作确定可投。</p>
    {% assign current_jobs = data.jobs | where_exp: "j", "j.status == 'OPEN_UNTIL_FILLED' or j.status == 'DEADLINE_UNCONFIRMED'" %}
    {% for job in current_jobs %}
    <article class="career-job-card" id="counselor-{{ job.id | escape }}">
      <h3>{{ job.employer | escape }} · {{ job.position | escape }}</h3>
      <p><strong>工作地点：</strong>{{ job.location_detail | escape }}（{{ job.city | escape }}）</p>
      <p><strong>招聘状态：</strong>{% if job.status == "OPEN_UNTIL_FILLED" %}公告注明长期有效、招满为止{% else %}公告未注明截止日期，需联系学校确认是否仍接收{% endif %}</p>
      <p><strong>学历及专业：</strong>{{ job.education | escape }}；{{ job.major | escape }}</p>
      <p><strong>政治面貌：</strong>{{ job.political_requirement | escape }}；<strong>年龄：</strong>{{ job.age_requirement | escape }}</p>
      <p><strong>学生干部条件：</strong>{{ job.student_leadership_requirement | escape }}</p>
      <p><strong>个人条件对照：</strong>{{ job.profile_fit | escape }}</p>
      <p><strong>聘用性质：</strong>{{ job.employment_type | escape }}</p>
      <details class="career-more"><summary>投递方式与下一步核实</summary>
        <p>{{ job.application_method | escape }}</p>
        <p>{{ job.next_action | escape }}</p>
      </details>
      <p><a href="{{ job.source_url | escape }}" target="_blank" rel="noopener">学校官方招聘公告 →</a> · 核查日期 {{ job.reviewed_at }}</p>
    </article>
    {% endfor %}
  </section>

  <section class="career-employer-section" id="counselor-history">
    <h2>二、历年招聘参考</h2>
    <p>以下公告已过报名期，仅用于判断高校辅导员招聘条件、材料要求、年龄政策和招聘周期，不作为当前岗位推荐。</p>
    {% assign archived_jobs = data.jobs | where: "status", "CLOSED_HISTORICAL_REFERENCE" %}
    {% for job in archived_jobs %}
    <article class="career-job-card">
      <h3>{{ job.employer | escape }} · {{ job.position | escape }}</h3>
      <p><strong>地点：</strong>{{ job.location_detail | escape }}</p>
      <p><strong>发布时间：</strong>{{ job.published_date | escape }} · <strong>截止：</strong>{{ job.application_deadline | escape }}</p>
      <p><strong>聘用性质：</strong>{{ job.employment_type | escape }}</p>
      <p><strong>资格特点：</strong>{{ job.education | escape }}；{{ job.major | escape }}；{{ job.political_requirement | escape }}；{{ job.age_requirement | escape }}</p>
      <p><strong>对2029届的参考：</strong>{{ job.profile_fit | escape }}</p>
      <p><a href="{{ job.source_url | escape }}" target="_blank" rel="noopener">官方历史公告 →</a></p>
    </article>
    {% endfor %}
  </section>

  <section class="career-employer-section" id="counselor-schools">
    <h2>三、目标高校官方招聘渠道</h2>
    <p>按广州、深圳优先及周边城市补充建立学校清单。此处为长期监测单位，不代表目前存在空缺。</p>
    {% for school in data.target_institutions %}
    <article class="career-job-card">
      <h3>{{ school.name | escape }} · {{ school.city | escape }}</h3>
      <p><strong>跟踪级别：</strong>{{ school.priority | escape }}</p>
      <p>{{ school.reason | escape }}</p>
      <p><a href="{{ school.official_source | escape }}" target="_blank" rel="noopener">学校官方招聘入口 →</a></p>
    </article>
    {% endfor %}
  </section>

  <section class="career-employer-section" id="counselor-calendar">
    <h2>四、2029届求职时间安排</h2>
    <article class="career-job-card">
      <h3>2026—2027年：招聘规则和历史批次积累</h3>
      <p>跟踪各高校年龄限制、博士毕业时间口径、学生干部任职年限、合同性质和报名时间；准备党员证明、学生干部任职证明及获奖证书。</p>
    </article>
    <article class="career-job-card">
      <h3>2028年：2029届招聘信息重点跟踪</h3>
      <p>重点搜索明确接受2029届博士毕业生的提前批、校园招聘和专职辅导员岗位。对“毕业前须取得学位”的条款逐岗核验。</p>
    </article>
    <article class="career-job-card">
      <h3>2029年：正式投递</h3>
      <p>按当年公告核对年龄计算日、应届身份、博士学位取得时间、学生干部经历年限及实际入职日期。</p>
    </article>
  </section>
</div>

# 职业岗位数据统一入库规则（ChatGPT / 豆包 / 每日自动监测共用）

目标：各调研来源独立提交，统一校验、长期证据存储、严格官方公告复核和现有页面展示。禁止跨来源覆盖、编造日期或削弱既有专业匹配条件。

## 一、数据职责

| 文件 / 字段                                                                 | 职责                                                         |
| --------------------------------------------------------------------------- | ------------------------------------------------------------ |
| `_data/career_target_units.json` → `units`                                  | 持久目标单位；先核实单位、去重并增量写入，使用稳定 ID        |
| `_data/career_weekly_ingest_queues/*.json`                                  | 各调研来源独立、不可覆盖的提交批次                           |
| `_data/career_recruitment_plans.json` → `position_evidence`                 | 持久岗位证据，包括待核实、过期和历史线索；仅由入库脚本合并   |
| `career_recruitment_plans.json` → `weekly_review` / `weekly_review_history` | 最新实际调研摘要及历史报告（同日不同报告也保留）             |
| `_data/career_job_updates.json` → `jobs`                                    | 官方核验产生的当前在招公告派生数据；周度调研代理禁止直接写入 |

## 二、独立提交

1. 先读取本文件和 AGENTS.md；核实并增量更新目标单位，已有单位复用 ID。
2. ChatGPT 使用 `_data/career_weekly_ingest_queues/chatgpt-weekly-research-YYYY-MM-DD-r1.json`，豆包使用 `_data/career_weekly_ingest_queues/doubao-weekly-research-YYYY-MM-DD-r1.json`。日期使用实际调研批次日期。同一来源同一周可提交 r2、r3；已经入库的文件不覆盖或删除。不再使用共同的旧队列文件；旧文件仅兼容历史数据。
3. 按下方结构填入完整证据，新增走 `position_evidence`，修订走 `position_evidence_update`。允许多个来源同周同版本，唯一批次键为 `source + week_of + revision`。内容哈希验证已处理批次；重复运行直接跳过，改动已处理批次需另建新版本。队列校验错误会明确失败；修正未成功入库的错误文件后再重跑。
4. 提交 main 后，`career-weekly-ingest.yml` 自动测试、合并、复核、同步日历/通知并部署。每日监测也检查尚未处理的队列；两类工作流共享串行并发组，禁止冲突时强制覆盖。若提交或复核失败，查看 Actions 日志后重试，不能宣称成功。
5. 通过部署验收后验证新增记录的岗位卡、企业关联、日历条目及证据锚点。历史调研在「调研与证据档案 → 每周调研与更新记录 → 历史调研记录」中按需展开。

### 队列结构（字段示意，不是真实岗位）

```json
{
  "source": "chatgpt-weekly-research",
  "week_of": "YYYY-MM-DD",
  "revision": 1,
  "backfill_unit_id": true,
  "position_evidence": [],
  "position_evidence_update": [],
  "weekly_review": {
    "reviewed_on": "YYYY-MM-DD",
    "summary": "",
    "new_leads": "",
    "reclassified": "",
    "unresolved": ""
  }
}
```

新增岗位以现有 `position_evidence` 的完整记录为模板。硬性必填 id、unit、unit_id、position、location、degree、source_url、reviewed_on、demand、match、gap、status、grade、source_kind、reaction_fit、method_fit、fit_summary、eligibility、education_requirement、salary、growth。未披露的信息如实写「未公开」或「待核实」；不能虚构。可选 `official_notice_url` 是确切的官方招聘公告，不能用官网首页代替；`publication_date`、`application_start`、`application_deadline`、`recruitment_batch` 只记录有证据的真实日期/批次。更新必须通过与新增相同的完整校验（合并后检查），且不修改其他岗位 ID 或错误关联企业。

## 三、身份与状态

- `unit_id` 必须存在且与单位名称一致。明确的机构父名称可以匹配其课题组；歧义拒绝入库，不进行模糊匹配。岗位 ID 必须唯一且不得与已排除岗位冲突。
- 以单位 ID、规范化岗位名称、真实招聘批次识别重叠岗位。相同岗位、不同渠道、无法证明不同批次时不重复新增；入库日志记录 incoming/existing ID 和来源，原始独立队列保留，明确补充信息用已有 ID 更新。已核实不同批次可以分别入库。不得将同一公告不同岗位直接合并。
- `review_track` ∈ {investigate, backup, low, pending_scope, parttime}；`group` ∈ {soe, foreign, listed, research, postdoc, parttime}，与网页可渲染分组一致。专业匹配与公告状态、个人投递资格独立。
- `professional_fit_verified: true` 仅允许 investigate，且必须同时提供 fit_evidence_quote、notice_title、personal_advantage。最终在招仍要经过官方公告原文（角色引文、公告身份、报名期、关闭信号、官方来源、地域和专业）复核，缺失任何证据均不升格。
- 每日搜索和补充搜索后，`career_evidence_recheck.py` 主动访问已入库岗位的明确公告，沿用原核验门槛。严格通过且专业匹配才生成稳定的 `ev-<岗位ID>` 活跃岗位；匹配岗位旧记录被替换，关闭/过期/不可读/不再通过时移除派生在招记录（保留长期证据）。不同来源的同一岗位合并，重新计算分组/博后统计。公告可读不是在招证明。24 小时核验时效与北京时间边界不变。

## 四、验收

- `python scripts/career_weekly_ingest.py --dry-run`：检查 added / updated / duplicates / errors，不写数据。
- `python -m unittest discover -s tests -p 'test_career_weekly_ingest.py' -v`。
- `python -m unittest discover -s tests -p 'test_career_evidence_recheck.py' -v`。
- 每日与周度工作流均自动运行回归测试；模拟数据仅供隔离测试，不能写入生产数据。
- 检查 Actions 入库、官方复核与部署实际结果，再检查线上卡片、锚点与历史摘要。人工调研发现的待核实岗位不得因网站需要显示数量而标注在招。

既有 Jekyll 框架、统计/卡片、筛选、年度日历及专属 CSS、DeepSeek 调用预算和专业筛选标准保持不变。

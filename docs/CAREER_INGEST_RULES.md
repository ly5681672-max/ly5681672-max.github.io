# 职业岗位数据统一入库规则（ChatGPT / 豆包 / 每日自动监测共用）

目的：让三套调研成果进入同一套数据资产：周更不覆盖每日核验结果，每日重生不丢掉调研成果。

## 一、四个数据文件的职责（不得越界）

| 文件 / 字段                                                                       | 职责                                                           | 谁写                                                          |
| --------------------------------------------------------------------------------- | -------------------------------------------------------------- | ------------------------------------------------------------- |
| `_data/career_target_units.json` → `units`                                        | 意向企业库，单位级长期档案                                     | 周度调研（`scripts/units_sync.py` 或等价写入）                |
| `_data/career_recruitment_plans.json` → `position_evidence`                       | 岗位证据库，长期保存岗位调研成果（含已截止、待核实、历史线索） | 周度调研（`scripts/career_weekly_ingest.py`）                 |
| `_data/career_recruitment_plans.json` → `weekly_review` / `weekly_review_history` | 本周调研摘要，滚动保留历史                                     | 周度调研（同上，自动轮转）                                    |
| `_data/career_job_updates.json` → `jobs`                                          | 当前「已核实在招」，每日官方公告核验后生成                     | 每日监测（`scripts/update_career_jobs.py`），禁止周更直接写入 |

**结论：周度调研绝不直接写 `career_job_updates.json`。** 该文件每天被重新生成，写进去也会被覆盖；它要求 24 小时内的核验，周更无法满足。

## 二、周度写入流程

1. 把本周成果写成 `_data/career_weekly_ingest_queue.json`；
2. 提交推送后 `career-weekly-ingest.yml` 自动执行 `career_weekly_ingest.py --apply`，合并进 `position_evidence`、轮转 `weekly_review`；
3. 同一工作流紧接着跑 `career_evidence_recheck.py --apply`，对新入库公告做一次即时复核；
4. 提交数据后触发 `deploy.yml` 重建页面；新增单位若缺日历条目，由 `sync_career_calendar.py` 在每日工作流补建。

### 队列文件结构

```json
{
  "week_of": "YYYY-MM-DD",
  "source": "doubao-weekly-research | chatgpt-weekly-research",
  "backfill_unit_id": true,
  "position_evidence": [{ "...": "一条完整岗位证据" }],
  "position_evidence_update": [{ "id": "既有 id", "字段": "新值" }],
  "weekly_review": { "reviewed_on": "", "summary": "", "new_leads": "", "reclassified": "", "unresolved": "" }
}
```

同一 `week_of` 重复推送是幂等的（`ingest_log` 去重，`--force` 仅供调试）。

## 三、硬性校验（脚本拒绝写入的情形）

- `id` 必须全局唯一（含 `excluded_position_evidence`）；新增只能走 `position_evidence`，更新走 `position_evidence_update`；
- 必填：`id`、`unit`、`unit_id`、`position`、`location`、`degree`、`source_url`、`reviewed_on`；
- 所有 URL 必须是 `https://` 绕对链接，且真实可溯；
- `unit_id` 必须存在于 `career_target_units.json`；未给 `unit_id` 时按单位名唯一匹配，匹配不到或多个匹配则拒写；
- 同一 `(source_url, position)` 视为重复；
- `professional_fit_verified: true` 必须同时提供 `fit_evidence_quote`、`notice_title`、`personal_advantage`，且 `review_track: investigate`；否则拒绝——专业匹配不得凭空声明；
- `review_track` ∈ {investigate, backup, low, pending_scope, parttime}；`group` ∈ {soe, listed, joint, enterprise, research, university, postdoc, parttime, foreign}。

## 四、状态判定与展示（专业匹配、在招状态、个人资格三者独立）

| 判定结果     | 展示位置                                             |
| ------------ | ---------------------------------------------------- |
| 已核实在招   | 今日决策、岗位决策中心、企业卡片（仅由每日核验写入） |
| 待核实       | 岗位决策中心、企业卡片、证据档案                     |
| 正式研发线索 | 企业卡片、岗位证据                                   |
| 博士后备选   | 对应筛选视图、企业卡片                               |
| 已截止       | 历史岗位档案、投递日历                               |
| 低匹配       | 观察档案，不作优先推荐                               |

## 五、每日复核（不依赖搜索引擎重新发现）

`scripts/update_career_jobs.py` 继续用搜索引擎发现新公告；`scripts/career_evidence_recheck.py` 每天按 `position_evidence[*].source_url` 主动抓取全部已入库公告，复用同一套失败即关闭的核验门槛（`verify_active_notice`）：

- 页面不可读 / 出现截止或拟录用公示字样 / 不在报名期内 / 公告身份不符 → 不发布为在招，仅在 `evidence_notice_checks` 记录判定与时间；
- 严格门槛全部通过 → 才向 `career_job_updates.json` 追加 `ANNOUNCED_OPEN` 记录；
- 已有调研成果因此不会因公告下架或搜索不再命中而消失，仍以证据身份保留。

### 复核记录字段（`_data/career_job_updates.json` → `evidence_notice_checks`）

```json
{
  "<岗位证据 id>": {
    "verdict": "READABLE | UNREADABLE | CLOSED_MARKER",
    "gate": "announced_open | <失败原因，如 official_notice_unreadable、application_period_unverified>",
    "reason": "不可读或关闭的具象原因",
    "checked_on": "北京时间日期",
    "checked_at": "UTC 时间戳",
    "url": "被复核的公告链接",
    "promoted_job_id": "若升级为在招，对应 job id"
  }
}
```

`verdict` 只描述页面本身能不能读、有没有截止或拟录用字样；`gate` 才是「能否发布为在招」的严格判定结果，两者不得混用。

## 六、验收

1. `python scripts/career_weekly_ingest.py --dry-run` 输出 added / updated / errors；
2. 写入后检查 `ingest_log` 与 `weekly_review_history` 长度；
3. 提交后确认 `deploy.yml` 已重建，并核对 `career-opportunities` 页实际渲染（拉 `gh-pages` 快照 grep 计数，不用带缓存的线上 URL 判断）。

## 七、不变的部分

卡片、筛选器、状态颜色、年度日历模板及专属 CSS 不因入库方式改变；新增内容自动继承现有视觉规范。

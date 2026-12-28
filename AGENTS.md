# Agent Guidelines for al-folio (v1.x)

**This file is the authoritative entry point for coding agents working in this repo.** Read it before making any change. It is intentionally short and tool-neutral; it links to the one place each longer-form fact lives.

`al-folio` v1.x is a **thin Jekyll starter, not a theme**. This repo owns starter wiring, example content, docs, and cross-plugin tests. All runtime — layouts, includes, Sass, Liquid tags, filters, feature JS — lives in versioned gems published under [`al-org-dev`](https://github.com/al-org-dev).

## Personal-site visual contract / 个人网站长期视觉规范

This site is a customized personal academic site, not the upstream starter. Its reference is [Yingjing Huang's academic homepage](https://yingjinghuang.github.io/). Apply the following contract to every page change, video-note import and automated content update. The visual style must not override research facts, recruitment filters or existing functionality.

- **整体风格：极简学术风。** 保留 Jekyll / al-folio 原生框架、930px 页面宽度、浅色模式深蓝主色 `#00369f` 及可读的深色模式。不得擅自更换主题、增加装饰性渐变、重阴影、大卡片或多色标签。
- **信息层级：结论优先。** 页面核心信息默认可见，标题清楚，关键判断、单位名称及重要术语加粗；详细依据、参考资料和执行规则可用原生 details 折叠，不能把唯一核心结论藏起来。
- **学术内容：** 论文保持年份分组、标题、作者、期刊、真实 TOC 图及资源链接；研究笔记保持公式、图表、代码和来源完整。图表不得因样式修改而变形。
- **页面组织：** 使用简洁列表、轻量分隔线和统一标题层级。新知识优先增量归入已有栏目，避免导航膨胀；合并重复信息时保留事实、来源和已有功能。
- **移动端与可访问性：** 检查 390px 手机和 1440px 桌面，兼顾浅色与深色主题；不得出现非预期整页横向滚动、导航遮挡或不可用的折叠/搜索。宽表格和知识图谱可局部滚动。
- **样式维护：** 优先复用 `_sass/_academic-polish.scss` 和 `_sass/_research-notes.scss`；专用页面继续使用自己的样式文件，避免复制底层主题或不断堆叠冲突覆盖。保持现有页面、URL、数据和自动化规则。
- **验收：** 样式修改后核查差异、Jekyll 构建和实际桌面/手机渲染；检查首页、论文、学习笔记、职业规划、意向企业和领域专家。保留前后截图或可复核记录；未实际渲染不得宣称视觉验收通过。新增一级模块、重大导航结构或主题变更须经本人确认。

### 新增知识的默认排版流程

每次用户分享视频、文章或学习笔记，或要求新增网站内容时，先识别主题并复用已有模块；在归档过程中同时完成语义整理与视觉排版，不另行要求用户指定样式。

- 普通知识型页面沿用共享学术样式；职业规划等 `layout: page` 的 Markdown 知识页使用 `<div class="clearfix academic-knowledge" markdown="1">` 内容容器，以继承既有 `_sass/_academic-polish.scss` 排版；不要对带专用布局的页面盲目套用容器。
- 每个知识主题使用清晰的二级或三级标题；默认可见区采用 **一句核心结论 + 少量加粗的关键判断/应用要点**。仅将长篇解释、例子、来源和详细规则放入原生 details；即使不展开也能理解主要知识。
- 新增条目必须继承现有页面的标题、字重、主题色和间距；禁止新增独立装饰 CSS 来包装单篇笔记。先去重后增量更新，不覆盖旧条目或修改已确认的专业方向和筛选规则。
- **职业规划与招聘页面共用视觉基准：** 职业规划保留 `clearfix academic-knowledge career-planning` 容器并加载 `assets/css/career-opportunities.css`；手机及桌面正文 17px、行高约 1.8、章节标题约 22–24px，沿用招聘页面可读字号、深蓝链接和轻分隔线。新增内容使用语义化 Markdown 标题、列表和原生折叠，禁止另设字号或内联样式；招聘快捷入口采用可换行网格。修改后检查实际页面，不以提交成功代替视觉验收。
- 职业规划新增择业或面试知识时，沿用“岗位选择与发展判断 / 面试能力与案例准备”等已有主题；关键原则、面试方法名称与必要要点始终可见。归档后核查新增内容位置、旧内容保留、折叠边界以及页面实际渲染状态。

### 信息治理与自动更新验收

- 保持已确认的六个一级导航；新增内容归入现有二级入口，不重复创建页面。保留原 URL、锚点及历史证据。
- 招聘数据按单位、岗位、招聘批次及来源核对重复项；不得将意向单位、已结束公告、博士后观察或待核实线索标为正式在招。新增意向企业同步年度投递日历，未知日期明确待核实。
- 默认显示单位、岗位、地点、状态、关键日期和匹配依据；长篇说明、历史记录及证据细节按需展开。通知按时间倒序；不得删除原始记录或擅自改变筛选标准。
- 自动更新完成后检查新增条目的分类、重复、链接、日历同步及页面可读性；实际部署与桌面、移动端回读通过后才报告验收成功。

### 学术追踪专项长期执行规则

- 学术追踪、领域专家、知识图谱、候选研究与科研动态不得调用 DeepSeek API；仅职业规划招聘检索可以使用 DeepSeek。学术检索继续使用 OpenAlex、Crossref、ORCID、Wikidata 等既有可溯源数据，禁止跨模块复用招聘 API。
- 北京时间每日 08:23 主检索，10:30、13:30、17:30 补偿检查；当日两份学术数据已生成且公开页面回读一致时跳过重复检索；已生成但页面未更新时仅恢复部署。GitHub 调度可能延迟或丢弃，不能将计划时间等同于执行完成。
- 失败保留原始有效数据与日志；不得修改时间戳冒充新检索。公开页面须核验最新论文与候选记录及各自生成时间；科研动态（通知中心）显示实际更新状态与运行记录入口。只有真实检索、核验、提交、部署及页面回读均通过，才报告完成。

### 招聘专项长期执行规则

- ChatGPT、豆包及其他调研代理统一遵守 [职业岗位入库规则](docs/CAREER_INGEST_RULES.md)：先更新有效目标单位，再分别新增不可变的 `_data/career_weekly_ingest_queues/<source>-<week_of>-r<revision>.json`，同批修订增加 revision；不得共用覆盖式队列、直接编辑每日在招 feed、直接绕过证据核验或改写对方的调研文件。入库、重复处理、官方复核、日历和通知均由工作流完成并按实际部署验收。

- 企业发现优先于当前岗位发现：持续追踪中国石油大学（华东）历年宣讲会、双选会、博士招聘会全部可核实参会企业，先建立潜在企业池，再按既定专业、城市、正式研发岗位标准深挖；没有当前在招岗位不构成排除企业的理由。
- 官网和原有检索每日优先，Crawl4AI 仅作为 robots-aware 公共页面读取补充，DeepSeek 仅用于必要的发现和抓取；渠道按周轮换，学校历史招聘会按月分批增量，不重复全量历史搜索；新增意向企业同步投递日历。
- DeepSeek 以北京时间统计，全部职业规划 Search/Fetch（含失败、重试、手动 benchmark）共享持久化额度账本：每日绝对上限 250、每月上限 450；普通日默认 8 Search + 4 Fetch，周一 20 + 10；手动 deep 可使用更高额度但仍受两个硬上限约束。每次真实 HTTP 发送前必须原子持久化预占，账本不可用则禁止请求；401/402/403 当日熔断，429/5xx 至多重试一次。禁止代码提交自动消耗额度，只有显式 [career-live] 验收提交、调度或人工触发可执行付费发现。
- 缓存跨 Actions 运行复用；Search 24 小时、历史搜索 30 天、文章 30 天、历史校园文章 180 天；缓存不是在招核验证据。官方公告仍由原有核验器独立检查，不能降低专业匹配或报名期门槛。保留账本、用量快照和失败证据；补充检索失败不得以整体绿色状态冒充成功。
- 意向企业动态默认只显示企业名称、性质、地点、对口岗位、匹配要点、招聘状态、投递日期和来源链接。移除前台内部版本号、七项诉求、周度调研过程、重复筛选说明等无决策价值文字；后台保留完整证据与规则。
- 用户授权招聘模块范围内的常规内容整理、视觉精简、必要修复及 Git 提交自动执行，无需逐次确认；不授权改变核心筛选标准、删除原始证据或修改无关模块。提交后检查构建、部署、链接和实际页面，失败则定位根因并修复，未验证不得报告成功。

### 全站视觉与学习笔记排序约定

- 全站普通页面与专用列表优先复用 `_sass/_academic-polish.scss` 中的 `--academic-body-size`、`--academic-heading-size`、`--academic-subheading-size`、`--academic-heading-weight`；不得为不同模块重新定义互相冲突的字号。专用的图谱、论文图片、公式与交互结构保留。
- 学习笔记 `/blog/` 默认按 Git 最近一次修改该笔记文件的提交时间降序排列（北京时间），提供按发布时间及项目名称自然排序的切换；无 Git 记录时使用并明确标注发布日期。Git 提交时间不等于尚未提交的本地编辑时间，不得使用部署时间或文件系统 mtime 伪造更新时间。
- 排序必须覆盖完整笔记集合，而不是仅当前分页；保留原笔记地址、分类标签、搜索、置顶入口、发布日期及旧分页入口。新增笔记或编辑已发布笔记时，构建自动获取时间，无需手工维护列表。
- 新增或调整模块后同时检查普通 Markdown 页面与专用模块的标题、正文、主题色及移动端布局；不可仅检查 CSS 文件存在就宣称所有页面视觉一致。

## Route your change

Find your change on the left; edit only what is on the right.

| Your change                                                                                                              | Goes in                                                                                                       |
| ------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------- |
| Dependency pin, plugin activation, feature flag                                                                          | this repo: `Gemfile` **and** `_config.yml` (both — see below)                                                 |
| Example/demo content, bibliography, data files                                                                           | this repo: `_pages`, `_posts`, `_projects`, `_news`, `_teachings`, `_books`, `_data`                          |
| Documentation                                                                                                            | this repo: `docs/` (long-form) or this file (agent rules)                                                     |
| Cross-plugin integration test, visual parity test                                                                        | this repo: `test/integration_*.sh`, `test/visual/`                                                            |
| Plugin catalog metadata                                                                                                  | this repo: `_data/featured_plugins.yml`                                                                       |
| A layout, include, or Sass partial                                                                                       | the owning gem — start with `al_folio_core`                                                                   |
| A Liquid tag or filter, or what a tag renders                                                                            | the gem that registers it — see the [delegation table](docs/ARCHITECTURE.md#wrapper-to-tag-to-gem-delegation) |
| Feature behavior (search, math, charts, comments, cookies, icons, CV, distill, analytics, images, newsletter, citations) | that feature's gem — see [`docs/BOUNDARIES.md`](docs/BOUNDARIES.md)                                           |
| Component/unit test for gem-owned behavior                                                                               | the owning gem, not here                                                                                      |
| A feature with no existing owner                                                                                         | open a plugin proposal issue first, then a standalone plugin repo                                             |

[`docs/BOUNDARIES.md`](docs/BOUNDARIES.md) is the authoritative area-to-gem table. [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) explains how the pieces connect.

## Stop sign

**If your change would create any of these paths in this repo, it belongs in a gem instead:**

```
_layouts/   _includes/   _sass/   _scripts/   assets/tailwind/   tailwind.config.js   assets/webfonts/
```

`npm run lint:style-contract` fails CI when any of them exists here, and it also rejects `build:css` / `build:tailwind` npm scripts. Do not add a starter-local Tailwind or CSS build pipeline.

This restriction applies to **this repo only**. A user's own site created from this template _may_ legally shadow gem-owned files — see [local overrides: your site vs. this repo](docs/ARCHITECTURE.md#local-overrides-your-site-vs-this-repo).

## Three failures that produce no error message

Read [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md#failure-modes-that-produce-no-error-message) for the full explanation. The short version:

1. **Features fail silently.** A feature renders only when its gem is loaded _and_ its flag is on _and_ the page opts in. Otherwise the Liquid tag emits an empty string — no warning, no error.
2. **`Gemfile` and `_config.yml` are two lists that must agree.** A plugin in only one of them is inert. Adding or removing a plugin means editing both. Repo dirs use hyphens (`al-folio-core`); gem/plugin ids use underscores (`al_folio_core`).
3. **This repo's effective baseurl is `/al-folio`.** `_config.yml` already sets it, so a plain `bundle exec jekyll build` is correct — that is what `deploy.yml`, `broken-links-site.yml` and `axe.yml` run. Passing `--baseurl /al-folio` is redundant but harmless; blanking the baseurl out is what renders the site unstyled with broken links. Dev server is at `http://localhost:4000/al-folio/`.

## Validated local command set

Run from the repo root, in this order:

```bash
bundle install
npm ci
npm run lint:prettier
npm run lint:style-contract
bundle exec jekyll build --baseurl /al-folio
bash test/integration_comments.sh
bash test/integration_plugin_toggles.sh
bash test/integration_distill.sh
bash test/integration_bootstrap_compat.sh
bash test/integration_upgrade_cli.sh
bash test/integration_css_minify.sh
bash test/integration_new_plugins.sh
npx playwright install chromium webkit
npm run test:visual
bundle exec al-folio upgrade audit
bundle exec al-folio upgrade overrides audit
bundle exec al-folio upgrade report
docker compose up -d
curl -fsS http://127.0.0.1:8080/al-folio/ >/dev/null
docker compose logs --tail=80
docker compose down
```

All seven `test/integration_*.sh` scripts are gated by `unit-tests.yml`; run the ones your change touches. Docker note: v1 uses `/srv/jekyll/bin/entry_point.sh` and serves from container-local `/tmp/_site` to avoid host bind-mount write deadlocks.

## Before you open a PR

- Keep starter work here; route runtime behavior to the owning plugin repo.
- Run `npm run lint:prettier` (Prettier with `@shopify/prettier-plugin-liquid`, `printWidth: 150`). `npx prettier . --write` fixes formatting.
- Keep docs aligned with v1 ownership, and keep each fact in one place — link rather than restate.
- If you create or keep local overrides of plugin-owned files, run `bundle exec al-folio upgrade overrides audit` and commit `.al-folio-overrides.yml` after review.

## Further reading

- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — how the starter and gems fit together, silent failure modes, the v1 config contract, local overrides.
- [`docs/BOUNDARIES.md`](docs/BOUNDARIES.md) — authoritative area-to-gem ownership table and PR triage playbook.
- [`docs/CONTRIBUTING.md`](docs/CONTRIBUTING.md) — contributor workflow and agent tooling.
- [`docs/README.md`](docs/README.md) — index of all user and maintainer guides.
- `.agents/skills/al-folio-bootstrap/SKILL.md` — new-site setup workflow.
- `.agents/skills/al-folio-v1-migration/SKILL.md` — customized-fork migration and override drift auditing.
- `.codex/skills` and `.claude/skills` are symlinks to `.agents/skills` for agent-specific discovery.

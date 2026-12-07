# 领域专家与知识图谱｜部署、检索和验收

## 模块职责

- 独立网页 `/domain-experts/`：AI × 科研知识学习、烯烃环氧化两条主线。
- 可点击的原生 SVG 知识图谱及研究时间轴：专家—研究兴趣边来自人工整理；论文关系来自 ORCID 与 OpenAlex 作者ID身份匹配。
- 领域专家资料、机构、研究主题和官方链接；名单从 `_data/domain_experts.json` 动态读取，不扩展或修改其他网站功能。
- 每周一约08:23北京时间由 GitHub Actions 定时检索并在数据验证通过后自动更新 `_data/domain_expert_updates.json`；默认展示过去180天相关文献。另有 ChatGPT 每周研究简报任务，其与网站同步相互独立。

## 安全与科研质量

1. 原始研究模型、DFT/NEB/TOF数据及网站已有论文列表均不修改。
2. 作者匹配：ORCID -> OpenAlex author ID -> OpenAlex work authorship；无法核验身份则该次运行失败并保留已发布数据。
3. 文献要求 DOI、合理日期、作者身份匹配、题名/摘要领域关键词；按 DOI 去重。标题和摘要筛选只是规则相关性，不能代表论文结论已核验。
4. 未设 ORCID 的作者仅显示专家资料，不按名字自动关联论文。首次同步前显示“尚未建立可验证的在线检索结果”，不捏造论文。
5. 每次同步保存运行 JSON 报告为 Actions artifact，API 身份错误则非零退出，禁止覆盖旧有数据。
6. GitHub Actions 共享出口 IP 的免密 OpenAlex 每日预算已耗尽（HTTP 429，2026-11-13 实测）；为保证定时更新，必须在仓库 Actions Secrets 配置个人免费 `OPENALEX_API_KEY`。未配置时仅运行离线测试；定时发布会明确报错并保留旧数据。不要把密钥放入网页或提交仓库。

## 最小执行和验证

```bash
python3 -m unittest discover -s tests -p test_sync_domain_experts.py -v
node --check assets/js/domain-experts.js
python3 scripts/sync_domain_experts.py --dry-run
bundle exec jekyll build
```

- 前两条为离线测试；第三条需要连接 OpenAlex；第四条需要已有网站 Gem 依赖。
- 只读检查：Actions -> Sync domain-expert research -> Run workflow -> `dry-run`。需要提前在 GitHub Actions Secrets 配置 `OPENALEX_API_KEY`。
- 应用：Actions -> Run workflow -> `apply`，只提交验证过的 `_data/domain_expert_updates.json`；定时运行会自动应用。
- 查看 GitHub Actions 运行日志，确认 author ID 解析、报告、DOI 数、成功提交和 Pages 构建；失败时不得声称已经自动更新。
- 手机端实际打开 `/domain-experts/` 测试横向滑动、节点点击、研究分类切换、官方链接和深色模式。

## 数据来源

专家官方研究组网站、ORCID、OpenAlex和 DOI 原始论文记录。代表性研究节点为人工精选而非文献计量自动推断。

## 专家个人时间轴与期刊筛选

每位专家均有独立时间轴。有效检索后，按发表日期显示论文、期刊、DOI、相关主题及优先期刊标识。优先期刊名单定义在 `scripts/sync_domain_experts.py` 的 `PRIORITY_JOURNALS`，不等于 Clarivate SCI/JCR 官方核验。网页上的“研究线索”来自标题/摘要关键词匹配，不是论文的已证实关键发现。关键发现必须阅读正文后由研究者核验，再维护独立的人工证据数据，禁止根据关键词自动编造。若 API key 未配置或调用失败，保留旧数据并显示状态。

## 关键科研里程碑与最新论文分离（2026-11）

- 每位专家的时间轴仅从 `_data/domain_expert_milestones.json` 中按 `expert_ids` 精确归属，不从自动抓取的最近论文自动填充。
- 原有历史资料补充 `expert_ids` 和 `review_status`，暂统一标记 PROVISIONAL，表示尚未完成原文核验，不等于正式确认的科学发现。
- 与10位专家无明确关联的领域背景节点另列，不误归属。缺少里程碑的专家显示待核验状态，绝不自动伪造。
- `_data/domain_expert_updates.json` 仍由原有每周 OpenAlex 工作流自动更新，仅用于下方最新论文列表；原有 API、调度、机理和研究数据均未修改。
- 新增正式 CONFIRMED 节点前须检查论文作者身份、DOI、原文贡献、首次性与学术意义，保留证据来源并进行人工科学审核。

## 历史里程碑候选自动发现

参考维护活跃的 PyAlex/OpenAlex 检索与学术计量思路，继续复用项目已有 OpenAlex REST 接口，不引入额外依赖。新增 `scripts/discover_domain_expert_milestones.py`：从每位专家全部历史论文中检索高被引作品，进行 ORCID/作者ID/DOI/主题匹配及逐年限额去重；输出 `_data/domain_expert_milestone_candidates.json`。这只是 PROVISIONAL 候选，不写入 `domain_expert_milestones.json`，不自动宣称关键发现或突破。原有定时工作流同步生成候选，失败时整体不提交，保护现有已发布数据。当前无 ORCID 的 Ulissi 保持跳过，待身份核验后再接入。

## 出版商证据核验（阶段性）

- Nature 2020 TS-1 双核Ti位点论文：核验出版商摘要、作者与 DOI；标记 CONFIRMED_ABSTRACT。机理是作者基于固体核磁与DFT提出的解释，不可推广为所有样品/反应条件的定论。
- Nature Catalysis 2026 AI路线图：核验出版商摘要和完整作者表，补充 Heather J. Kulik 与 Zachary W. Ulissi 为共同作者；该文为 Perspective，非实验新发现。
- Chinese Journal of Chemical Engineering 2025 知识图谱综述：核验作者、期刊、DOI，标记 CONFIRMED_BIBLIOGRAPHY。
- 三种证据等级严格区分：CONFIRMED_ABSTRACT=原始摘要核验，CONFIRMED_BIBLIOGRAPHY=书目核验，PROVISIONAL=待核验；均不等于已完成全文科学审稿。
- 历史自动候选仍需在GitHub Actions手动选择 apply 或等待每周调度运行后才有真实数据；push只运行离线测试。

## 2026-11-13 三位专家空白里程碑修复

- Hutchings：2009 Science，10.1126/science.1168980；核对Cardiff机构库、NIST及PubMed摘要，标记CONFIRMED_ABSTRACT。
- Weckhuysen：2006 Ind. Eng. Chem. Res.综述，10.1021/ie0513090；核对ACS出版页作者、摘要，标记CONFIRMED_ABSTRACT；明确不是原始机理发现。
- Davis：2010 PNAS，10.1073/pnas.1002358107；核对PNAS公开全文与关键实验，标记CONFIRMED_FULLTEXT；明确是分子筛Lewis酸催化糖异构化，非环氧化。
- 原有72篇候选与自动更新流程保持不变。其他专家未核验条目继续保留待核验状态，避免将高被引直接认定为科学突破。

## 知识图谱自动同步增强

图谱在浏览器端自动合并已发布的最新论文与历史候选书目，按已匹配作者和规则主题标签生成专家—主题线索，使用虚线区别于人工整理的官方研究兴趣（实线）。原有专家—论文关系继续自动更新。数据随原有每周OpenAlex同步和Pages部署自动刷新，无须维护新的图谱JSON。主题线索不代表真实机理因果或合作关系，不能据此确认论文科学发现。专家姓名、机构及官方主页仍来自受控的专家档案，未经可信来源核验不自动覆写。

## SISSO 专项追踪（2026-11-18）

- AI 主线增加李微雪（Wei-Xue Li）和欧阳润海（Runhai Ouyang），站点卡片与 SVG 知识图谱均由专家档案自动生成。
- SISSO/符号回归作为 AI 主线的显式主题关键词，匹配 SISSO、symbolic regression、compressed sensing 等书目/摘要用语；仍须满足材料或化学相关性门槛，且不能将主题命中视作真实机理证据。
- 时间轴手工收录已核对的 2018 SISSO、2019 MT-SISSO、2022 VS-SISSO 和 2024 Science 金属—载体相互作用论文；2024 年工作属于李微雪、欧阳润海等人合作的催化应用，不是 SISSO 新版本。
- 既有自动更新工作流继续处理两位专家的 ORCID→OpenAlex 作者匹配、相关论文、候选成果及建站。2018—2024 的方法发展与最近 180 天的新论文是两种不同时间尺度，不得混称为“最新算法更新”。

## 专家姓名 IPA 自动化规则（2026-12-03）

新增或补充专家姓名读音时，统一按以下优先级执行：

1. **本人确认/本人录音、所在机构官方音频或官方明确读音说明**：最高优先级。若档案设置 `pronunciation_audio_url`，自动同步脚本停止对该专家执行 Wikidata 回填，留待人工听辨、转写和复核。
2. **Wikidata 发音记录**：仅当专家 ORCID 与 Wikidata 实体的 ORCID 声明精确一致，且该实体只有一个非弃用、格式有效的 IPA（P898）时，才允许自动补入；记录 Wikidata 实体链接和来源说明。仅凭姓名搜索结果不构成身份确认。
3. **语言规则推导**：没有直接读音证据时，允许人工依据已由官方资料确认的中文姓名及标准普通话拼音，或明确可判定的外语拼读规则，给出宽式近似 IPA。必须标记 `PROVISIONAL`，并记录 `pronunciation_basis`、`pronunciation_source`；中文姓名同时记录 `pronunciation_pinyin`。不得把规则推导标为本人确认。
4. **证据不足**：不猜测、不自动生成；字段保持为空，等待补充可靠来源。

保护规则：`scripts/sync_domain_expert_pronunciations.py` 只对 IPA 为空且无本人/官方音频优先来源的记录执行自动回填。任何已有 IPA 均视为受控资料，自动任务不得覆盖；尤其 `CONFIRMED_PERSON`、`CONFIRMED_OFFICIAL_AUDIO` 等人工核验记录必须保持原值。自动任务仅可写入唯一 ORCID 匹配的 Wikidata IPA，并标记 `SOURCE_VERIFIED`，该状态不等于本人确认。

回归测试覆盖：ORCID 不匹配、多个 IPA 歧义、Wikidata 限流、已有本人确认 IPA 不被覆盖、存在官方音频时优先人工复核。

## 机理指导的机器学习催化剂设计专家（2026-12-07）

- 现有专家档案中已收录欧阳润海（同济大学）与李微雪（中国科学技术大学），本次不重复创建。
- 新增肖建平（中国科学院大连化学物理研究所）、赵志坚（天津大学）、刘振（华东理工大学），均归入现有 `ai` 主线；专家—主题节点由 `_data/domain_experts.json` 自动生成，不改动 SVG 图谱实现、页面布局、导航或原有论文数据。
- 肖建平：研究方向依据大连化物所官方资料，包含反应相图、自洽微观动力学模型、机器学习催化剂设计；ORCID 以其出版商论文作者信息交叉核验。
- 赵志坚：研究方向依据天津大学课题组及学校教师主页；ORCID 与 OpenAlex 作者记录匹配。学校个人主页与课题组主页的职称字段口径存在差异，档案已保留提示，不以单一页面覆盖差异。
- 刘振：明确为华东理工大学化工学院刘振（ORCID 0000-0003-3103-4011），依据学校教师主页、ORCID 及2026年学校科研报道核验；不与中国石油大学（华东）同名教师混淆。OpenAlex存在多个同ORCID候选档案，新增两篇已核实DOI作为身份交叉证据，由同步脚本按论文作者ID与ORCID交集消歧；若交集不唯一则继续fail-closed。
- 三位新增专家的研究摘要用于说明方法学关联，不代表其研究体系与本站 TS-1/Ti–O–M 体系相同；论文主题自动匹配仍须经作者身份匹配，关键词命中不等于机理结论已核验。


## 五位 AI-催化专家研究画像与相关性门槛（2026-12-07）

- 对肖建平、赵志坚、刘振（华东理工大学）、李微雪、欧阳润海建立独立研究主题画像，规则位于 `_data/domain_expert_research_profiles.json`。
- 最新论文与历史候选先通过原有 ORCID/作者身份和 DOI 条件，再应用专家个性化主题规则；标题排除词只检查论文题名，避免摘要提及无关案例时误删。
- 历史候选同时合并 OpenAlex 高被引记录和按发表日期排序的近期记录，降低新近对口成果被高被引旧论文挤出的风险。
- 关键词匹配只是相关性筛选，不等于科学发现或机理结论核验；区分直接主题、上下文+方法匹配和方法学延伸。
- 新增五位专家档案完整性检查，核验简介、当前职务、研究方向、近期研究说明、学术经历及字段级来源链接；同时报告候选数和近180天 DOI 论文数。
- 回归测试覆盖五位专家画像、刘振误匹配排除、SISSO/微观动力学/多尺度模拟匹配及方法学延伸，不覆盖或改写人工确认的科研里程碑。

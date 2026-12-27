import json
import pathlib

P = pathlib.Path('_data/career_target_units.json')
d = json.loads(P.read_text(encoding='utf-8'))
units = d['units']
changed = []

NEW_UNITS = [
    {
        'id': 'yuxin-huizhou-catalyst-rd',
        'name': '广东宇新能源科技股份有限公司（宇新股份／宇新化工）',
        'ownership': '民营上市化工企业（深交所主板；年报披露主体为广东宇新能源科技股份有限公司）',
        'location': '生产基地在惠州大亚湾石化区；招聘页面联系地址为长沙总部（雨花区迎新路868号），具体办公地点待核实',
        'focus': [
            '丁烷氧化制顺酐催化剂',
            '顺酐加氢制1,4-丁二醇催化剂',
            '固定床催化剂评价与压片成型中试',
            '碳四深加工与选择性氧化／加氢',
        ],
        'watch_roles': [
            '催化剂研发工程师（博士，1–3 年，20–50K，广东惠州，全职招 1 人，2026-12-27 更新）',
        ],
        'fit': '按方向对口入库：岗位核心是“开发丁烷氧化制顺酐和顺酐加氢制1,4-丁二醇的新催化剂”，正丁烷选择性氧化与顺酐加氢恰在本人 TS-1／选择性氧化＋Ti、Au、Pd 掺杂的直接邻域；团队已有 3 台多通道固定床评价装置、比表面积与粒度分析、全自动压片机与中试制备条件，与“催化剂—评价—放大”链条一致。短板：JD 标 1–3 年经验，应届能否投待核实；岗位偏实验开发与中试，不含 DFT／微观动力学，计算积累用不上；民企、单岗只招 1 人。',
        'status': 'TARGET_WATCH',
        'sources': [
            {
                'label': '催化剂研发工程师 JD 原文（筑招网，2026-12-27 更新）',
                'url': 'https://www.zhupinhr.com/zhaopin/info-1557629050401570816.html',
            },
            {
                'label': '宇新轻烃综合利用项目二期（含铜催化剂、贵金属催化剂装置）— 惠州市人民政府',
                'url': 'https://www.huizhou.gov.cn/bmpd/hdywxq/gzdt/content/post_5190908.html',
            },
            {
                'label': '宇新股份：聚焦 LPG 碳四深加工，掌握顺酐核心催化剂技术（中化新网）',
                'url': 'https://www.ccin.com.cn/detail/abb362ae28f4b7f26ccee7ac30e2d75b',
            },
        ],
        'evidence_note': '筑招网（转载湖南宇新能源科技股份有限公司招聘）2026-12-27 更新：催化剂研发工程师，学历博士、经验 1–3 年、城市“广东-惠州市”、月薪 20k–50k、全职招聘 1 人、无职称证书要求。职责原文：①开发丁烷氧化制顺酐和顺酐加氢制1,4-丁二醇的新催化剂；②与工艺部合作开发其他新型化工催化剂；③制备具有独特成分和形貌的催化剂；④从实验室配方到催化剂生产中试规模；⑤压片成型制备特定尺寸形状催化剂；⑥整理多通道固定床反应器评价资料；⑦进度报告；⑧写专利。团队：6 人（海归博士 1、985 硕士 1、本科 4），3 台多通道评价装置、安捷伦／岛津色谱 3 台、比表面积与粒度分析仪、全自动压片机；与南方科技大学、中大惠院、上海微谱长期合作。公司侧：2026 年半年报披露生产基地主要在惠州大亚湾石化区，宇新化工为国家高新技术企业、国家级专精特新“小巨人”，掌握顺酐等核心催化剂技术。页面工作地址显示长沙总部，与“惠州市”城市标签不一致，实际办公地点待核实。',
        'research_priority': 2,
        'group': 'enterprise',
        'institute_type': '民营上市化工企业（碳四深加工／催化剂自研）',
        'watch_rank': 31,
    },
    {
        'id': 'gbu-dongguan-computational-chemistry',
        'name': '大湾区大学（东莞松山湖）',
        'ownership': '公办普通高等学校（广东省人民政府举办、东莞市财政投入保障）',
        'location': '东莞松山湖科学城',
        'focus': [
            '计算与量子化学',
            '物理化学',
            '材料与化学交叉',
        ],
        'watch_roles': [
            '助理教授／助理副教授-化学（计算与量子化学方向，博士，应届与往届均可，2026-12-04 公告）',
            '教授／副教授-化学（计算与量子化学，需已有学术地位与团队组织能力）',
        ],
        'fit': '按方法对口入库：化学学科招聘方向原文列“计算与量子化学，物理化学，有机与无机化学，分析化学，高分子化学”；助理教授岗接受博士研究生，公告页明确“应届生与往届生均可”，属公办高校正式教职（非博后、非特任研究员）。短板必须说清：助理教授是独立 PI 岗，实际按“已崭露头角、能独立开展科研与教学”衡量，fresh PhD 竞争力偏弱，需要强一作论文与独立研究计划；薪酬只写“年薪制、国际一流”，未给具体区间，无法核到数字。此前排除过该校，是因为 12-04 公告里的讲席教授（领军层级）与特任研究员（氧化物薄膜／二维材料方向）都不对口；本次按“助理教授-化学＋计算与量子化学”重新入库。',
        'status': 'TARGET_WATCH',
        'sources': [
            {
                'label': '大湾区大学教研人员 2026 年招聘公告（2026-12-04，24 个岗位）',
                'url': 'https://www.gaoxiaojob.com/announcement/detail/424484.html',
            },
            {
                'label': '助理教授-化学 职位页（计算与量子化学；应届与往届均可）',
                'url': 'https://m.gaoxiaojob.com/job/detail/2321678.html',
            },
            {
                'label': '大湾区大学官方招聘页',
                'url': 'https://www.gbu.edu.cn/recruitment.html',
            },
        ],
        'evidence_note': '2026-12-04 发布《湾有引力 大有可为｜大湾区大学教研人员2026年招聘公告》，共 24 个岗位，工作地点东莞；理学领域化学方向写明“计算与量子化学，物理化学，有机与无机化学，分析化学，高分子化学等”，投递邮箱 chem@gbu.edu.cn。职位层级为讲席教授／教授与副教授／助理教授；助理教授要求“具有良好发展潜力的优秀青年人才……能够独立开展科研和教学工作”，职位页标注博士研究生、应届生与往届生均可、独立 PI 制、可招博后与专职科研人员。办公地点现位于松山湖科学城。薪酬原文为“年薪制，提供具有全球竞争力的薪酬支持”，未披露数字。',
        'research_priority': 3,
        'group': 'research',
        'institute_type': '公办高校（新型研究型大学）',
        'watch_rank': 32,
    },
]

for n in NEW_UNITS:
    if not any(u['id'] == n['id'] for u in units):
        units.append(n)
        changed.append('新增 ' + n['name'])

KF_TAIL = (
    '2026-12-18 海珠人才网发布“研发工程师-催化方向”：广州黄埔（广州开发区），应届博士，25–40K；'
    '职责为项目方案设计与实验、有机金属催化剂与 Ziegler-Natta 催化剂的设计与制备、合成催化剂技术成果放大及生产转化；'
    '要求金属有机化学／应用化学／高分子化学与物理等专业博士，且“具备合成聚烯烃催化剂的相关研发经验”；'
    '平台为烯烃溶液聚合小试与中试评价装置、180 万吨丙烷脱氢装置、80 万吨聚丙烯装置。'
    '该页标注“该职位信息待核验”，是否已招满待核实。'
)
KF_ROLE = '研发工程师-催化方向（广州黄埔，应届博士，25–40K，Ziegler-Natta／有机金属聚烯烃催化剂设计与制备，2026-12-18 发布）'
KF_FIT = (
    '2026-12-18 新增“研发工程师-催化方向”后，方向对口成立：该岗直写 Ziegler-Natta 与有机金属催化剂设计制备、'
    '配烯烃溶液聚合小试与中试平台，与“聚烯烃催化剂与聚合机理”口径一致，此前“催化体系是否相关须核实”的疑点消除；'
    '仍属实验开发岗，不含计算。'
)

for u in units:
    if u['id'] == 'kingfa-catalyst':
        if KF_TAIL not in u['evidence_note']:
            u['evidence_note'] = u['evidence_note'].rstrip() + KF_TAIL
            changed.append('更新 金发科技 evidence_note')
        if KF_ROLE not in u['watch_roles']:
            u['watch_roles'].insert(0, KF_ROLE)
            changed.append('更新 金发科技 watch_roles')
        if '2026-12-18 新增' not in u['fit']:
            u['fit'] = u['fit'].rstrip() + KF_FIT
            changed.append('更新 金发科技 fit')
        url = 'https://www.gzhzrc.com/job2341548007.shtml'
        if not any(s['url'] == url for s in u['sources']):
            u['sources'].append({'label': '研发工程师-催化方向（2026-12-18 发布，广州黄埔）', 'url': url})
            changed.append('更新 金发科技 sources')

d['generated_at'] = '2026-12-27'


def dump(o, ind=0):
    pad = ' ' * ind
    if isinstance(o, dict):
        if not o:
            return '{}'
        body = ',\n'.join(
            pad + '  ' + json.dumps(k, ensure_ascii=False) + ': ' + dump(v, ind + 2)
            for k, v in o.items())
        return '{\n' + body + '\n' + pad + '}'
    if isinstance(o, list):
        if not o:
            return '[]'
        if all(isinstance(x, str) for x in o):
            return '[' + ', '.join(json.dumps(x, ensure_ascii=False) for x in o) + ']'
        body = ',\n'.join(pad + '  ' + dump(x, ind + 2) for x in o)
        return '[\n' + body + '\n' + pad + ']'
    return json.dumps(o, ensure_ascii=False)


P.write_text(dump(d) + '\n', encoding='utf-8')
print('units:', len(units), '| changes:', changed)

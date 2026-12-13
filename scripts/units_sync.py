import json
import pathlib

P = pathlib.Path('_data/career_target_units.json')
d = json.loads(P.read_text(encoding='utf-8'))
units = d['units']

UID = 'xinyanzhicai-shenzhen-computational-chemistry'

new = {
    'id': UID,
    'name': '新研智材（深圳）',
    'ownership': '民营 AI for Science 材料计算企业（天使轮，1–49 人）',
    'location': '深圳南山区康泰创新广场',
    'focus': [
        '第一性原理（DFT）与分子动力学（MD）模拟',
        '多尺度与粗粒化模拟',
        '机器学习势函数与力场开发',
        'GPU 加速与材料模拟平台',
    ],
    'watch_roles': [
        '计算化学研发工程师（硕士及以上，博士可投，15–40K，招 1 人）',
    ],
    'fit': '按方法对口入库：岗位职责直接写“参与分子建模、分子动力学（MD）和第一性原理（DFT）等核心模拟能力的研发”，要求熟悉 VASP／CP2K／Quantum ESPRESSO，加分项明确列出机器学习势函数、粗粒化、GPU/CUDA、模拟＋AI、LLM Agent 在计算化学中的应用，与 VASP／微观动力学／机器学习那条技术栈高度重合。短板：天使轮小公司（1–49 人），学历门槛写硕士及以上（博士不占优），业务服务高分子、复合材料与半导体封装，不做催化反应机理；15–40K 带宽大，实际定薪需面谈。',
    'status': 'TARGET_WATCH',
    'sources': [
        {
            'label': '计算化学研发工程师（猎聘，2026-12-11 更新）',
            'url': 'https://www.liepin.com/job/1984130625.shtml',
        },
        {
            'label': '广东计算化学招聘专区（猎聘，2026-12-10 更新）',
            'url': 'https://www.liepin.com/city-guangdong/zpjshxi6m5c/',
        },
    ],
    'evidence_note': '猎聘职位页：15–40K、深圳南山、硕士及以上、招 1 人、90 天前发布并于 2026-12-11 更新；职责为分子建模／MD／DFT 模拟能力研发、算法与 GPU 优化、材料模拟平台建设；专业能力要求“满足以下至少两个方向”：MD（LAMMPS／GROMACS）、DFT（VASP／CP2K／QE）、算法开发（Python／C++／Linux＋Git）。公司注册时间 2025-06，天使轮，规模 1–49 人；未标截止日期。',
    'research_priority': 2,
    'group': 'enterprise',
    'institute_type': '民营 AI for Science 材料计算企业',
    'watch_rank': 29,
}

changed = []

if not any(u['id'] == UID for u in units):
    units.append(new)
    changed.append('新增 ' + new['name'])

for u in units:
    if u['id'] == 'cmrg-shenzhen-institute':
        role = '高级研发人员（稀土催化及粉体材料方向，博士，社招，需 3–5 年经验）'
        if role not in u['watch_roles']:
            u['watch_roles'].append(role)
            changed.append('更新 中稀（深圳）研究院 watch_roles')
        tail = ('2026-12 补充：中稀科创（中国稀土集团创新科技有限公司，深圳南山，国企 100–299 人）在招'
                '“高级研发人员（稀土催化及粉体材料方向）”3–4 万/月、博士、3–5 年经验，业务口径含工业尾气催化治理与稀土脱硫脱硝催化剂；'
                '同平台另有“稀土材料智能设计方向研发专家”50–80K、5–10 年博士。招聘主体显示名与本院名称不一致，疑为同一深圳创新平台，法人关系待电话核实。')
        if tail not in u['evidence_note']:
            u['evidence_note'] = u['evidence_note'].rstrip() + tail
            changed.append('更新 中稀（深圳）研究院 evidence_note')

d['generated_at'] = '2026-12-13'
P.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding='utf-8')
print('units:', len(units), '| changes:', changed)

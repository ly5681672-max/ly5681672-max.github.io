import json
import pathlib

P = pathlib.Path('_data/career_target_units.json')
d = json.loads(P.read_text(encoding='utf-8'))
units = d['units']
changed = []

UID = 'yanqu-kexuezhinanzhen-computational-service'

new = {
    'id': UID,
    'name': '杭州研趣信息技术有限公司（科学指南针）',
    'ownership': '民营科研服务企业（B 轮，500–999 人）',
    'location': '深圳福田区／南山区／西丽；广州越秀区（环市中路）',
    'focus': [
        '第一性原理（VASP）计算外包交付',
        '量子化学（Gaussian）与分子动力学（LAMMPS／GROMACS）',
        '材料计算方案设计与计算课程交付',
    ],
    'watch_roles': [
        '模拟计算工程师（第一性原理／量子化学方向，博士，25–50K，深圳福田区／南山区／西丽，经验不限）',
        '模拟计算工程师（广州越秀，20–40K，3–5 年博士）',
    ],
    'fit': '按方法对口入库：JD 原文要求“熟练掌握 VASP 及其他第一性原理计算相关软件”“发表过不少于 2 篇含有模拟计算内容的文章者优先”，与 VASP＋DFT 技术栈直接对应，且深圳福田／南山／西丽三处岗位均标“经验不限、博士”，应届可投。性质必须说清：这是科研计算服务外包岗，日常是接高校院所的机时订单、出方案、算完交付、做客户维护与授课，不做催化剂机理攻关，职业上限偏计算交付与团队管理，不是研发科学家；与已在库的深圳华算科技同类。',
    'status': 'TARGET_WATCH',
    'sources': [
        {
            'label': '杭州研趣（科学指南针）深圳在招职位（猎聘）',
            'url': 'https://m.liepin.com/company-jobs/9245384/city-050090/',
        },
        {
            'label': '模拟计算工程师岗位列表（猎聘，2026-12-15 更新）',
            'url': 'https://m.liepin.com/zpmnjsgcs2y4r/',
        },
        {
            'label': '模拟计算工程师（第一性原理博士）JD 原文（国家大学生就业服务平台）',
            'url': 'https://www.ncss.cn/student/m/jobs/YQRzbgk1Svs8FZUqSRu5DQ/detail.html?type=null',
        },
    ],
    'evidence_note': '猎聘企业页：检测／认证，B 轮，500–999 人；深圳福田区“模拟计算工程师”25–50K、经验不限、博士（2026-11-16 发布），深圳南山区与西丽同岗 25–50K，广州环市中路 20–40K／3–5 年博士（2026-12-15 更新）。JD（国家大学生就业服务平台版本）：负责与高校院所客户沟通、按需求完成计算任务、编写计算课件并授课、客户维护；任职资格为博士学历、熟悉 VASP 等第一性原理软件，发表不少于 2 篇含模拟计算内容文章者优先，年薪 30–50 万+（底薪＋计算业绩提成）。公司旗下平台“科学指南针”，2014 年成立，经纬等机构投资，全国近 30 个办事处、20 个自营实验室。',
    'research_priority': 2,
    'group': 'enterprise',
    'institute_type': '民营科研计算服务企业',
    'watch_rank': 30,
}

if not any(u['id'] == UID for u in units):
    units.append(new)
    changed.append('新增 ' + new['name'])

for u in units:
    if u['id'] == 'szeep-shenzhen-catalyst-rd':
        tail = ('2026-12 母校渠道线索：深圳能源集团股份有限公司（深能环保母公司）12 月上旬在中国石油大学（华东）'
                '举办校园宣讲会并安排两场专场面试（08:00–14:00、13:30–19:00），具体日期页面未明示，待核实；'
                '说明其 2027 届校招正在推进且直接来校面试，是比网申更早的接触窗口。')
        if tail not in u['evidence_note']:
            u['evidence_note'] = u['evidence_note'].rstrip() + tail
            changed.append('更新 深能环保 evidence_note')

d['generated_at'] = '2026-12-20'
P.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding='utf-8')
print('units:', len(units), '| changes:', changed)

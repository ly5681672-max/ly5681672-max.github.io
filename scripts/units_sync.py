import json
import pathlib

P = pathlib.Path('_data/career_target_units.json')
d = json.loads(P.read_text(encoding='utf-8'))
units = d['units']
uid = 'szeep-shenzhen-catalyst-rd'

if any(u['id'] == uid for u in units):
    print('already present, skip')
    raise SystemExit(0)

new = {
    'id': uid,
    'name': '深圳能源环保股份有限公司（深能环保）',
    'ownership': '深圳市属国有企业深圳能源集团旗下固废处置专业化公司；国务院国资委“科改示范企业”标杆',
    'location': '广东深圳',
    'focus': [
        '有机高分子脱硝剂配方',
        'SCR脱硝催化',
        '高分子防腐材料',
        '中试放大与工艺开发',
    ],
    'watch_roles': [
        '有机高分子材料研发助理研究员（博士，2027届校招，深圳区域）',
    ],
    'fit': '按方向对口入库：2027届校招简章把该博士岗的专业要求直接写成“化学工程、工业催化、应用化学相关，主要是催化领域”，是集团内唯一明确以催化为专业口径的博士岗。但岗位职责原文是脱硝剂与防腐材料的配方研究、实验室测试、生产工艺开发与中试试验，偏配方与工艺放大，不做反应机理或DFT计算，与TS-1／环氧化主线距离较远，属“催化领域内的边缘对口”。',
    'status': 'TARGET_WATCH',
    'sources': [
        {
            'label': '2027届校园招聘简章（黑龙江省大学生就业创业服务平台转载，2026-10-27）',
            'url': 'https://www.hljbys.org.cn/campus/view/id/70662/mark/jmsu',
        },
        {
            'label': '岗位职责原文（应届生求职网转前程无忧，2026-10-30）',
            'url': 'https://m.yingjiesheng.com/job-008-138-984.html',
        },
        {
            'label': '官方投递入口',
            'url': 'https://seee.hotjob.cn/',
        },
    ],
    'evidence_note': '简章岗位表：深圳区域“有机高分子材料研发助理研究员”，学历博士，专业“化学工程，工业催化，应用化学相关，主要是催化领域”。岗位职责：①有机高分子脱硝剂配方研究、实验室测试、脱硝药剂生产工艺开发与中试；②高分子防腐材料理论研究、配方开发、工艺开发与中试。简章未标薪资与截止日，投递入口 seee.hotjob.cn；未核实是否已截止。同批另有“碳核算与数字化助理研究员”博士岗，专业为环境科学／计算机／统计，不对口。',
    'research_priority': 3,
    'group': 'soe',
    'institute_type': '市属国企环保技术研发',
    'watch_rank': 28,
}

note = ('中国中化2027届校招网申开放至2026-12-31（sinochem.hotjob.cn）；'
        '广州合成材料研究院在招“材料检测工程师”博士岗（广州），另有复材制样、分析检测等硕士／本科岗。'
        '检测评价为主，与计算催化直接匹配度低，仅作相邻方向观察。')

units.append(new)
for u in units:
    if u['id'] == 'sinochem-guangzhou-materials':
        u['evidence_note'] = note
    if u['id'] == 'wanhua-chemical':
        u['watch_rank'] = 27

d['generated_at'] = '2026-12-06'
P.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf-8')
print('appended, total units:', len(units))

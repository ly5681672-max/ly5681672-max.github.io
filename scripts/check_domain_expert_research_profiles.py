#!/usr/bin/env python3
"""Validate source-backed dossier completeness and per-expert paper relevance."""
import json
from pathlib import Path
from sync_domain_experts import profile_audit_fields, match_expert_profile, EXPERT_RESEARCH_PROFILES
ROOT=Path(__file__).resolve().parents[1]
TARGETS=('xiao_jianping','zhao_zhijian','liu_zhen_ecust','li_weixue','ouyang_runhai')
def validate(experts,candidates,updates):
    by_id={p.get('id'):p for p in experts}
    rows=candidates.get('candidates',candidates if isinstance(candidates,list) else [])
    recent=updates.get('papers',[])
    errors=[]; report=[]
    for pid in TARGETS:
        person=by_id.get(pid)
        if not person: errors.append(pid+': expert profile missing'); continue
        missing=profile_audit_fields(person)
        if missing: errors.append(pid+': incomplete dossier fields: '+', '.join(missing))
        history=[x for x in rows if x.get('expert_id')==pid]
        valid=[]
        for item in history:
            matched=match_expert_profile(person,item.get('title',''),item.get('abstract_excerpt',''))
            if matched is None: errors.append(pid+': irrelevant historical candidate: '+item.get('doi',''))
            else: valid.append(item)
        latest=[x for x in recent if person.get('name') in x.get('author_names',[])]
        label=EXPERT_RESEARCH_PROFILES[pid]['label']
        for item in latest:
            tags=item.get('match_tags',[])
            if label not in tags and label+'（方法学延伸）' not in tags:
                errors.append(pid+': latest paper lacks expert-profile relevance tag: '+item.get('doi',''))
        if not valid: errors.append(pid+': no expert-profile-matched historical candidate')
        report.append({'expert_id':pid,'name':person.get('name'),'history_candidates':len(history),
          'profile_matched_candidates':len(valid),'latest_doi_papers':len(latest),
          'profile_fields':'PASS' if not missing else 'FAIL',
          'candidate_relevance':'PASS' if len(valid)==len(history) and history else 'FAIL',
          'latest_relevance':'PASS' if all(label in x.get('match_tags',[]) or label+'（方法学延伸）' in x.get('match_tags',[]) for x in latest) else 'FAIL'})
    liu=by_id.get('liu_zhen_ecust')
    if liu and match_expert_profile(liu,'Mechanism and reactivity in the Morita–Baylis–Hillman reaction: the challenge of accurate computations','The reaction is studied with accurate computational methods.'):
        errors.append('liu_zhen_ecust: unrelated Morita–Baylis–Hillman paper passed relevance guard')
    return errors,report
if __name__=='__main__':
    experts=json.loads((ROOT/'_data/domain_experts.json').read_text(encoding='utf-8'))
    candidates=json.loads((ROOT/'_data/domain_expert_milestone_candidates.json').read_text(encoding='utf-8'))
    updates=json.loads((ROOT/'_data/domain_expert_updates.json').read_text(encoding='utf-8'))
    errors,report=validate(experts,candidates,updates)
    payload={'five_expert_dossier_audit':report,'errors':errors}
    (ROOT/'domain-expert-research-profile-report.json').write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\\n',encoding='utf-8')
    print(json.dumps(payload,ensure_ascii=False,indent=2))
    if errors: raise SystemExit('FAIL: '+'; '.join(errors))
    print('PASS: five expert dossiers and all associated DOI papers meet profile relevance checks')

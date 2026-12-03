#!/usr/bin/env python3
"""Apply the expert-pronunciation evidence policy.

Priority: person/official audio (manual transcription/review) > exact-ORCID
Wikidata IPA > carefully documented language-rule approximation (manual curation).
This automated script only imports a unique Wikidata IPA after exact ORCID
verification. It never overwrites an existing IPA, especially manually reviewed
or confirmed records, and never invents a pronunciation when evidence is absent.
"""
import argparse
import json
import re
from pathlib import Path
from urllib.parse import urlencode
from urllib.error import HTTPError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "_data/domain_experts.json"
API = "https://www.wikidata.org/w/api.php"
IPA = re.compile(r"^[/\[].+[/\]]$")
ORCID = re.compile(r"^\d{4}-\d{4}-\d{4}-[\dX]{4}$")

def get_json(params):
    url = API + "?" + urlencode(params)
    with urlopen(Request(url, headers={"User-Agent": "academic-expert-ipa-sync/1.0 (GitHub Pages research site)"}), timeout=20) as r:
        return json.load(r)

def matched_ipa(orcid):
    if not ORCID.fullmatch(orcid):
        return None
    found = get_json({"action":"query","list":"search","srsearch":'haswbstatement:P496='+orcid,"srnamespace":0,"srlimit":10,"format":"json"})
    # Wikidata full-text search is not an identity guarantee. Verify entity claims.
    candidates = [row["title"] for row in found.get("query",{}).get("search",[]) if re.fullmatch(r"Q\d+",row.get("title",""))]
    if not candidates:
        return None
    data = get_json({"action":"wbgetentities","ids":"|".join(candidates),"props":"claims","format":"json"})
    matched = []
    for qid,entity in data.get("entities",{}).items():
        claims = entity.get("claims",{})
        ids = [s.get("mainsnak",{}).get("datavalue",{}).get("value") for s in claims.get("P496",[])]
        if orcid not in ids:
            continue
        values = []
        for s in claims.get("P898",[]):
            if s.get("rank") == "deprecated":
                continue
            v = s.get("mainsnak",{}).get("datavalue",{}).get("value")
            if isinstance(v,str) and IPA.fullmatch(v) and len(v)<180:
                values.append(v)
        if len(set(values))==1:
            matched.append((qid,values[0]))
    return matched[0] if len(matched)==1 else None

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--apply",action="store_true")
    args=ap.parse_args()
    experts=json.loads(DATA.read_text(encoding="utf-8"))
    changed=0
    for p in experts:
        # Existing values are curated data. Never replace them automatically,
        # regardless of status; this protects manual and person-confirmed IPA.
        if p.get("pronunciation_ipa"):
            print(p["id"]+": existing IPA preserved (no automatic overwrite)")
            continue
        # A primary-source audio link takes precedence over secondary databases.
        # Audio must be listened to and transcribed/reviewed by a person; do not
        # replace it with a lower-priority database transcription.
        if p.get("pronunciation_audio_url"):
            print(p["id"]+": official/person audio available; manual transcription required")
            continue
        if not p.get("orcid"):
            print(p["id"]+": no ORCID; no identity-safe database lookup")
            continue
        try:
            result=matched_ipa(p["orcid"])
        except HTTPError as exc:
            if exc.code != 429:
                raise
            print("WARNING: Wikidata HTTP 429 rate limit; optional IPA enrichment deferred. "
                  "No unverified pronunciation will be written.")
            break
        if not result:
            print(p["id"]+": no identity-verified unique IPA; leave blank")
            continue
        qid,ipa=result
        p["pronunciation_ipa"]=ipa
        p["pronunciation_status"]="SOURCE_VERIFIED"
        p["pronunciation_source"]="https://www.wikidata.org/wiki/"+qid
        p["pronunciation_basis"]="Wikidata IPA statement imported only after exact ORCID claim verification; not equivalent to person-confirmed pronunciation or verified personal audio."
        changed+=1
    if args.apply and changed:
        DATA.write_text(json.dumps(experts,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("verified IPA candidates: "+str(changed)+("; applied" if args.apply else "; dry-run"))

if __name__=="__main__":
    main()

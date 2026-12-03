"""Validate interview data and optional built Jekyll page."""
import json
import re
import sys
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

root = Path(__file__).resolve().parents[1]
data = json.loads((root / "_data/career_interview.json").read_text(encoding="utf-8"))
assert data["schema_version"] == 1
date.fromisoformat(data["updated_on"])
ids, questions = set(), set()
allowed = {"真实面经": {"真实公开面经"}, "企业专项准备": {"岗位职责推演", "相似岗位参考"}, "专业知识": {"专业资料推演"}}
for item in data["items"]:
    for key in ("id", "category", "topic", "employer", "role", "location", "kind", "updated_on", "question", "intent", "personal", "boundary"):
        assert isinstance(item[key], str) and item[key].strip(), key
    assert re.fullmatch(r"[a-z0-9-]+", item["id"])
    assert item["id"] not in ids and item["question"] not in questions
    ids.add(item["id"])
    questions.add(item["question"])
    assert item["kind"] in allowed[item["category"]]
    assert date.fromisoformat(item["updated_on"]) <= date.fromisoformat(data["updated_on"])
    for key in ("answer", "followups"):
        assert isinstance(item[key], list) and item[key] and all(isinstance(x, str) and x.strip() for x in item[key])
    assert item["sources"]
    for s in item["sources"]:
        assert s["title"] and urlparse(s["url"]).scheme == "https" and urlparse(s["url"]).netloc
        date.fromisoformat(s["checked_on"])
        if s.get("published_on"):
            date.fromisoformat(s["published_on"])
if "--site" in sys.argv:
    html = (root / "_site/career-planning/index.html").read_text(encoding="utf-8")
    assert 'id="career-interview"' in html
    notifications = json.loads((root / "_site/assets/data/career-notifications.json").read_text(encoding="utf-8"))
    assert isinstance(notifications["ids"], list)
    assert all(f'id="interview-{i}"' in html for i in ids)
print(f"Validated {len(ids)} interview entries")

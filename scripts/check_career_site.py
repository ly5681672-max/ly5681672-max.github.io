#!/usr/bin/env python3
"""Validate the rendered career page, not just the Liquid/Markdown source."""
import json
from datetime import date
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class CareerPage(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.headings = []
        self.ids = set()
        self.heading = None
        self.parts = []
        self.text = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        if tag in ("h2", "h3", "h4"):
            self.heading = tag
            self.parts = []

    def handle_data(self, data):
        self.text.append(data)
        if self.heading:
            self.parts.append(data)

    def handle_endtag(self, tag):
        if tag == self.heading:
            self.headings.append((tag, " ".join("".join(self.parts).split())))
            self.heading = None



class CareerArchiveLayout(HTMLParser):
    """Check archive placement and default-collapsed state after Jekyll rendering."""

    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.parents = {}
        self.groups = []
        self.quick = set()
        self.weekly_dates = []
        self.weekly_links = []
        self.enterprise_archive_folds = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        ancestors = [node_id for _, node_id in self.stack if node_id]
        node_id = attrs.get("id")
        if node_id:
            self.parents.setdefault(node_id, ancestors)
        if tag == "details" and "career-workbench-enterprises" in ancestors:
            self.enterprise_archive_folds.append(node_id)
        if tag == "details" and self.stack and self.stack[-1][1] == "career-workbench-archive":
            self.groups.append((node_id, "open" in attrs))
        if tag == "button" and "data-el-quick" in attrs:
            self.quick.add(attrs["data-el-quick"])
        if "career-enterprise-weekly-summary" in ancestors:
            if tag == "time":
                self.weekly_dates.append(attrs.get("datetime"))
            if tag == "a":
                self.weekly_links.append(attrs.get("href"))
        if tag not in self.VOID:
            self.stack.append((tag, node_id))

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index][0] == tag:
                del self.stack[index:]
                break


def main():
    page = CareerPage()
    html = (ROOT / "_site/career-opportunities/index.html").read_text(encoding="utf-8")
    page.feed(html)
    archive_layout = CareerArchiveLayout()
    archive_layout.feed(html)
    plans = json.loads((ROOT / "_data/career_recruitment_plans.json").read_text(encoding="utf-8"))
    config = json.loads((ROOT / "_data/career_job_sources.json").read_text(encoding="utf-8"))
    employer_ids = [group["id"] for group in config["employer_groups"]]
    assert len(employer_ids) == len(set(employer_ids)), "duplicate employer group"
    assert {"soe", "foreign", "listed", "research"} <= set(employer_ids), "missing employer group configuration"
    for group in (*employer_ids, "postdoc"):
        assert "career-" + group in page.ids, "missing group " + group
    for title in ("招聘计划与校招时间跟踪", "优先关注 · 在招校园招聘", "其他在招岗位 · 研发及实习"):
        assert page.headings.count(("h3", title)) == len(employer_ids), "missing or duplicate employer-group heading: " + title
    for plan in plans["records"]:
        title = plan["name"] + " · " + plan["kind"]
        assert ("h4", title) in page.headings, "missing rendered plan: " + title
    assert ("h2", "博士后招聘证据与监测") in page.headings
    assert ("h3", "已核验在招博士后") in page.headings
    assert "博士后站及团队观察渠道（未证实具体课题，不推荐）" in " ".join(page.text)
    for source in config.get("postdoc_sources", []):
        assert ("h4", source["name"]) in page.headings, "missing postdoc source: " + source["id"]
    text = " ".join(page.text)
    assert text.count("历史岗位与待核实线索（不代表推荐）") == len(employer_ids) + 1
    assert "career-match" in page.ids, "missing fit shortlist"
    # Unit identity is independent of job type and must reference the existing library.
    unit_ids = {row["id"] for row in json.loads((ROOT / "_data/career_target_units.json").read_text(encoding="utf-8"))["units"]}
    for role in plans["position_evidence"]:
        if role.get("unit_id"):
            assert role["unit_id"] in unit_ids, "invalid role employer ID: " + role["id"]
    assert "career-classification.js" in html, "shared organization taxonomy missing"
    assert "data-wb-active-mirror" in html, "archive cannot mirror current live status"
    assert "最新单条证据核查" in text, "archive review timestamp unclear"
    assert "早于2029届批次" in text, "cohort and recruitment status conflated"
    navigation = ["career-workbench-today", "career-workbench-jobs", "career-my-research", "career-application-calendar", "career-workbench-enterprises", "career-workbench-archive"]
    nav_html = html.split('class="career-wb-sidebar"', 1)[1].split("</aside>", 1)[0]
    assert [nav_html.index('href="#' + target + '"') for target in navigation] == sorted(nav_html.index('href="#' + target + '"') for target in navigation), "sidebar order differs from page order"

    assert "career-application-calendar" in page.ids, "missing annual recruitment calendar"
    calendar = plans["annual_application_calendar"]
    calendar_ids = set()
    for company in calendar["companies"]:
        assert company["name"] and company["monitor_url"]
        assert "calendar-" + company["id"] in page.ids, "missing calendar company"
        for batch in company["history"]:
            assert batch["id"] not in calendar_ids, "duplicate historical recruitment batch"
            calendar_ids.add(batch["id"])
            assert "calendar-" + batch["id"] in page.ids, "missing historical batch"
            assert batch["source_url"] and batch["note"]
            for field in ("application_start", "application_deadline", "publication_date", "event_date"):
                value = batch.get(field)
                if value:
                    assert date.fromisoformat(value).isoformat() == value, "date precision must be YYYY-MM-DD"
                    assert value in text, "missing rendered date"
            if batch.get("application_start") and batch.get("application_deadline"):
                assert batch["application_start"] <= batch["application_deadline"], "invalid application window"
    assert len(calendar_ids) > 0
    # Every tracked employer must have a calendar archive, even if dates are unknown.
    calendar_units = [uid for company in calendar["companies"] for uid in company.get("unit_ids", [])]
    calendar_plans = [pid for company in calendar["companies"] for pid in company.get("plan_ids", [])]
    calendar_employers = [name for company in calendar["companies"] for name in company.get("employer_names", [])]
    target_units = json.loads((ROOT / "_data/career_target_units.json").read_text(encoding="utf-8"))
    featured = json.loads((ROOT / "_data/career_featured_watch.json").read_text(encoding="utf-8"))["entries"]
    featured_ids = [item["unit_id"] for item in featured]
    required_featured = {"cnooc-shell-huizhou-epoxidation", "cas-dimst-dongguan", "sslab-catalysis-informatics", "nscc-shenzhen", "huasuan-shenzhen-dft", "huajucaizhi-shenzhen-ai-materials", "tcl-csot-computational-chemistry"}
    assert required_featured <= set(featured_ids), "missing confirmed priority unit"
    assert len(featured_ids) == len(set(featured_ids)), "duplicate priority unit"
    assert set(featured_ids) <= {unit["id"] for unit in target_units["units"]}, "priority unit missing from target data"
    for uid in featured_ids:
        assert "featured-" + uid in page.ids, "missing rendered priority unit: " + uid
    assert len(calendar_units) == len(set(calendar_units)), "duplicate calendar unit"
    assert len(calendar_plans) == len(set(calendar_plans)), "duplicate calendar plan"
    assert len(calendar_employers) == len(set(calendar_employers)), "duplicate calendar employer"
    assert {unit["id"] for unit in target_units["units"]} <= set(calendar_units), "new target unit missing calendar archive"
    assert {plan["id"] for plan in plans["records"]} <= set(calendar_plans), "new recruitment plan missing calendar archive"
    assert {employer["name"] for group in config["employer_groups"] for employer in group.get("companies", [])} <= set(calendar_employers), "new tracked employer missing calendar archive"
    company_ids = [company["id"] for company in calendar["companies"]]
    assert len(company_ids) == len(set(company_ids)), "duplicate calendar company"
    for company in calendar["companies"]:
        if company.get("parent_calendar_id"):
            assert company["parent_calendar_id"] in company_ids and company["parent_calendar_id"] != company["id"], "invalid calendar group reference"


    assert "career-consideration" in page.ids, "missing overlapping role consideration list"
    role_ids = [role["id"] for role in plans.get("position_evidence", [])]
    assert len(role_ids) == len(set(role_ids)), "duplicate position evidence ID"
    for role in plans.get("position_evidence", []):
        included = role.get("consideration_eligible") is True
        assert ("consider-" + role["id"] in page.ids) == included, "consideration mismatch: " + role["id"]
        if included:
            assert role.get("source_url") and role.get("overlap_basis") and role.get("overlap_level") in ("A", "B", "C"), "missing overlap evidence"

    assert "career-policy" in page.ids and "career-weekly-review" in page.ids
    history = plans.get("weekly_review_history", [])
    if history:
        assert "career-weekly-history" in page.ids, "missing weekly history entry"
        for index in range(1, len(history) + 1):
            assert f"career-weekly-history-{index}" in page.ids, "missing archived weekly review"
        for row in history:
            assert " ".join(row["summary"].split()) in " ".join(text.split()), "missing historical weekly review content"
    standard = config["selection_standard"]
    assert len(standard["sections"]) == 7
    assert standard["primary_cities"] == ["广州", "深圳"]
    assert standard["additional_cities"] == ["佛山", "东莞", "惠州", "中山", "珠海"]
    assert standard["salary_minimum"] is None or isinstance(standard["salary_minimum"], (int, float))
    assert all(term in config["excluded_terms"] for term in ("电催化", "电化学催化", "electrocatal"))
    planning_html = (ROOT / "_site/career-planning/index.html").read_text(encoding="utf-8")
    assert 'id="career-selection-standard"' in planning_html
    for item in standard["sections"]:
        assert item["title"] in planning_html
    assert standard["version"] in text
    assert "career-institutes" in page.ids, "missing priority SOE institute section"
    assert ("h2", "首选 · 央国企研究院与设计院") in page.headings
    for role in plans.get("position_evidence", []):
        if role.get("professional_fit_verified") is True:
            assert role.get("review_track") == "investigate" and role.get("fit_evidence_quote") and role.get("personal_advantage") and role.get("source_url"), "missing professional fit evidence"
        elif role["group"] in ("soe", "postdoc"):
            assert "priority-" + role["id"] not in page.ids, "unverified role recommended"
    assert "priority-lpec-process-a-2027" not in page.ids
    assert "priority-gde-chemical-process" not in page.ids
    assert "benchmark-sshy-ai-catalysis-2026" in page.ids
    for role in plans.get("position_evidence", []):
        assert role.get("review_track") in config["selection_standard"]["review_tracks"], "missing review classification: " + role["id"]
        if role.get("technical_basis"):
            for field in ("review_class", "technical_basis", "deliverable", "compensation_check", "application_route"):
                assert role.get(field) and " ".join(role[field].split()) in " ".join(text.split()), "missing deep role evidence: " + field

    targets = json.loads((ROOT / "_data/career_target_units.json").read_text(encoding="utf-8"))
    for unit in targets["units"]:
        if unit["group"] == "soe":
            assert "institute-" + unit["id"] in page.ids, "missing institute " + unit["id"]
            assert unit["name"] in text, "missing institute name"

    assert "催化剂计算设计与智能建模研究员" in text, "missing career positioning"
    assert "明确排除电催化" in text, "missing thermal scope gate"
    for role in plans.get("excluded_position_evidence", []):
        assert "position-" + role["id"] not in page.ids, "excluded role still rendered"
    for source in config.get("excluded_postdoc_sources", []):
        assert ("h4", source["name"]) not in page.headings, "excluded source still rendered"
    for role in plans.get("position_evidence", []):
        for field in ("personal_advantage", "scope_verdict", "next_question"):
            if role.get(field):
                assert " ".join(role[field].split()) in " ".join(text.split()), "missing personalized field: " + field
    for relative, phrases in {
        "index.html": ("机理驱动的智能催化剂设计", "MKMCXX", "SISSO"),
        "projects/index.html": ("机理驱动的智能催化剂设计", "MKMCXX", "SISSO"),
        "career-planning/index.html": ("首选岗位画像", "个人技术优势与岗位需求", "专业硬边界"),
    }.items():
        profile_page = CareerPage()
        profile_page.feed((ROOT / "_site" / relative).read_text(encoding="utf-8"))
        profile_text = " ".join(profile_page.text)
        for phrase in phrases:
            assert phrase in profile_text, "missing profile content: " + relative + ": " + phrase

    assert "career-ai-catalysis" in page.ids, "missing AI catalysis shortlist"
    assert ("h2", "AI for Catalysis · 智能催化剂设计专项") in page.headings
    for role in plans.get("position_evidence", []):
        if role.get("ai_catalysis_focus"):
            assert role.get("ai_fit"), "missing specific AI fit evidence"
            if role.get("professional_fit_verified") is True:
                assert " ".join(role["ai_fit"].split()) in " ".join(text.split()), "missing rendered AI fit evidence"
    assert "career-parttime" in page.ids, "missing independent computational part-time section"
    assert ("h2", "计算模拟与科研技术服务兼职") in page.headings
    assert ("h3", "计算技能匹配 · 岗位线索") in page.headings
    assert ("h2", "专业匹配优先看") in page.headings
    assert ("h3", "企业研发 · 已核验专业匹配") in page.headings
    assert ("h3", "博士后 · 已核验专业匹配") in page.headings
    for role in plans.get("position_evidence", []):
        assert "position-" + role["id"] in page.ids, "missing role evidence: " + role["id"]
        for field in ("unit", "position", "location", "degree", "demand", "match", "gap", "status", "grade", "source_kind", "reaction_fit", "method_fit", "fit_summary", "eligibility", "education_requirement", "salary", "growth"):
            assert role[field], "missing required role field: " + field
            assert " ".join(role[field].split()) in " ".join(text.split()), "missing rendered role field: " + role["id"] + ": " + field

    notification_data = json.loads((ROOT / "_data/career_notifications.json").read_text(encoding="utf-8"))
    notice_page = CareerPage()
    notice_html = (ROOT / "_site/career-notifications/index.html").read_text(encoding="utf-8")
    notice_page.feed(notice_html)
    for control in ("career-notification-center", "career-notifications-all", "career-notifications-unread", "career-notifications-read-all", "career-notifications-count"):
        assert control in notice_page.ids, "missing notification control: " + control
    assert "招聘通知" in notice_html
    assert "/assets/js/career-notifications.js" in notice_html
    home_html = (ROOT / "_site/index.html").read_text(encoding="utf-8")
    assert "/career-notifications/" in home_html, "missing navbar entry"
    assert "/assets/js/career-notifications.js" in home_html, "missing navbar notification script"
    assert "/assets/css/career-notification-indicator.css" in home_html, "missing indicator CSS"
    assert (ROOT / "_site/assets/js/career-notifications.js").is_file()
    public = json.loads((ROOT / "_site/assets/data/career-notifications.json").read_text(encoding="utf-8"))
    recommended_events = [event for event in notification_data["events"] if event.get("recommendation") is True]
    expected = [event["id"] for event in recommended_events]
    assert public["ids"] == expected and len(set(expected)) == len(expected)
    for event in recommended_events:
        assert "notification-" + event["id"] in notice_page.ids
        current = notification_data["snapshot"].get(event["key"])
        target = current["anchor"] if current else event["fallback"]
        # A curated change may be deployed before the next monitor snapshot; fallback is always present.
        assert target in page.ids or event["fallback"] in page.ids, "missing notification target"
    for channel in plans["public_source_channels"]:
        assert channel["account"] in text, "missing channel: " + channel["id"]
    assert "<h3>优先关注" not in text, "HTML heading incorrectly rendered as text"
    # The generated enterprise view is a projection of the original databases, not a second data source.
    enterprise = json.loads((ROOT / "_site/assets/data/career-enterprise-library.json").read_text(encoding="utf-8"))
    featured = json.loads((ROOT / "_data/career_featured_watch.json").read_text(encoding="utf-8"))
    feed = json.loads((ROOT / "_data/career_job_updates.json").read_text(encoding="utf-8"))
    assert enterprise["units"] == targets["units"]
    assert enterprise["featured"] == featured["entries"]
    assert enterprise["evidence"] == plans["position_evidence"]
    assert enterprise["jobs"] == feed["jobs"]
    assert enterprise["calendar"] == plans["annual_application_calendar"]["companies"]
    assert len({unit["id"] for unit in enterprise["units"]}) == len(enterprise["units"]), "duplicate enterprise unit id"
    for control in ("career-enterprise-library", "career-enterprise-gallery", "career-enterprise-detail", "career-enterprise-unlinked"):
        assert control in page.ids, "missing enterprise library control: " + control
    for entry in enterprise["featured"]:
        assert "featured-" + entry["unit_id"] in page.ids, "missing enterprise featured evidence link"
    for path in ("assets/js/career-enterprise-library.js", "assets/css/career-enterprise-library.css"):
        assert (ROOT / "_site" / path).is_file(), "missing enterprise library asset: " + path

    # The enterprise workspace is independent of the three compact archives.
    assert not archive_layout.enterprise_archive_folds, "archival panels leaked into enterprise workbench"
    assert archive_layout.groups == [
        ("career-archive-evidence", False),
        ("career-archive-weekly", False),
        ("career-archive-method", False),
    ], "archive sections must be three distinct default-collapsed groups"
    for anchor in ("career-institutes", "career-featured-watch", "career-ai-catalysis", "career-consideration", "career-postdoc", "career-parttime"):
        assert "career-archive-evidence" in archive_layout.parents[anchor], "misplaced evidence anchor: " + anchor
    for anchor in ("career-alumni-destinations", "career-policy"):
        assert "career-archive-method" in archive_layout.parents[anchor], "misplaced method anchor: " + anchor
    assert "career-archive-weekly" in archive_layout.parents["career-weekly-review"]
    assert "career-workbench-enterprises" in archive_layout.parents["career-enterprise-weekly-summary"]
    assert "#career-weekly-review" in archive_layout.weekly_links, "missing weekly full-record link"
    weekly = plans.get("weekly_review") or {}
    assert archive_layout.weekly_dates == ([weekly["reviewed_on"]] if weekly.get("reviewed_on") else []), "weekly summary date is not sourced from the actual review"
    assert {"all", "priority", "soe", "research", "ai-catalysis", "formal", "postdoc", "parttime", "monitor"} <= archive_layout.quick
    for unit in enterprise["units"]:
        assert "career-archive-evidence" in archive_layout.parents["career-unit-" + unit["id"]], "missing linked enterprise dossier"
    for role in enterprise["evidence"]:
        if "position-" + role["id"] in archive_layout.parents:
            assert "career-archive-evidence" in archive_layout.parents["position-" + role["id"]], "misplaced position evidence"
    assert "/assets/css/career-archive.css" in html and (ROOT / "_site/assets/css/career-archive.css").is_file()
    print("Career page validated:", len(plans["records"]), "plans,", len(plans["public_source_channels"]), "channels,", len(employer_ids), "employer groups.")


if __name__ == "__main__":
    main()

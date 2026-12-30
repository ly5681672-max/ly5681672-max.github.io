#!/usr/bin/env python3
"""Validate public-only pending manuscript metadata and retire DOI-verified matches."""
import argparse
import datetime as dt
import json
import pathlib
import re
import unicodedata

DATA = pathlib.Path("_data/pending_publications.yml")
BIB = pathlib.Path("_bibliography/papers.bib")
SELF = "Yaqian Li"
STATUSES = {
    "submitted",
    "with_editor",
    "under_review",
    "required_reviews_completed",
    "decision_in_process",
    "major_revision",
    "minor_revision",
    "revision_submitted",
    "accepted",
    "revision",
}
REQUIRED = {"title", "journal", "authors", "status", "updated_on"}
OPTIONAL = {"abbr", "separate_corresponding_author"}


def normalized(value):
    value = unicodedata.normalize("NFKC", value)
    return " ".join(value.replace("{", "").replace("}", "").split()).casefold()


def safe_string(value, maximum):
    return (
        isinstance(value, str) and value == value.strip() and 0 < len(value) <= maximum
        and not re.search(r"[\x00-\x1f\x7f@<>]|https?://", value, re.I)
    )


def validate(records):
    if not isinstance(records, list):
        raise ValueError("Pending data must be an array")
    seen = set()
    for index, record in enumerate(records):
        def fail():
            raise ValueError(f"Invalid or duplicate public metadata at record {index + 1}")
        if not isinstance(record, dict) or not REQUIRED <= set(record) <= REQUIRED | OPTIONAL:
            fail()
        if not safe_string(record["title"], 600) or not safe_string(record["journal"], 180):
            fail()
        if "abbr" in record and not safe_string(record["abbr"], 36):
            fail()
        authors = record["authors"]
        if (
            not isinstance(authors, list) or not 1 <= len(authors) <= 200
            or any(not safe_string(a, 120) or normalized(a) in {"et al", "et al.", "others", "and others", "unknown"} for a in authors)
            or authors.count(SELF) != 1
            or len({normalized(a) for a in authors}) != len(authors)
        ):
            fail()
        if "separate_corresponding_author" in record:
            name = record["separate_corresponding_author"]
            if (not safe_string(name, 120)
                    or normalized(name) in {"unknown", "others", "et al", "et al.", "and others"}
                    or normalized(name) in {normalized(a) for a in authors}):
                fail()
        if not isinstance(record["status"], str) or record["status"] not in STATUSES:
            fail()
        date = record["updated_on"]
        try:
            if not isinstance(date, str) or dt.date.fromisoformat(date).isoformat() != date:
                fail()
        except (TypeError, ValueError):
            fail()
        key = normalized(record["title"])
        if not key or key in seen:
            fail()
        seen.add(key)
    return records


def published_keys(bib):
    # The site's verified bibliography writes one field per line. Do not infer
    # matches from partial titles or names; entries lacking a DOI are excluded.
    verified = set()
    for entry in re.split(r"(?mi)^@article\s*\{", bib)[1:]:
        fields = dict(re.findall(r"(?mi)^\s*(title|journal|doi|author)\s*=\s*\{(.*)\}\s*,?\s*$", entry))
        if not all(k in fields for k in ("title", "journal", "doi", "author")):
            continue
        if not re.fullmatch(r"10\.\d{4,9}/[^\s{}<>]+", fields["doi"], re.I):
            continue
        names = {normalized(a) for a in re.split(r"\s+and\s+", fields["author"], flags=re.I)}
        if not names.intersection({"li, yaqian", "yaqian li", "li yaqian", "李亚倩"}):
            continue
        verified.add((normalized(fields["title"]), normalized(fields["journal"])))
    return verified


def reconcile(records, bibliography):
    validate(records)
    keys = published_keys(bibliography)
    return [
        record for record in records
        if (normalized(record["title"]), normalized(record["journal"])) not in keys
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--retire-published", action="store_true")
    parser.add_argument("--data", type=pathlib.Path, default=DATA)
    parser.add_argument("--bib", type=pathlib.Path, default=BIB)
    args = parser.parse_args()
    # JSON is a strict subset of YAML; the .yml extension retains the existing
    # deployment path trigger and avoids adding a Python YAML dependency.
    records = validate(json.loads(args.data.read_text(encoding="utf-8")))
    if args.retire_published:
        active = reconcile(records, args.bib.read_text(encoding="utf-8"))
        if active != records:
            args.data.write_text(json.dumps(active, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Retired {len(records) - len(active)} exact DOI-bibliography matches")
        records = active
    print(f"Validated {len(records)} pending public records")


if __name__ == "__main__":
    main()

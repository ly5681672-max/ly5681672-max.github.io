#!/usr/bin/env python3
"""Create or synchronize Jekyll front matter for newly committed Markdown posts."""

from __future__ import annotations

import argparse
import re
import subprocess
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

# Accept one- or two-digit month/day so filenames such as 2026-12-2-... are
# recognized. The date written to YAML is always normalized to YYYY-MM-DD.
DATED_POST_NAME = re.compile(r"^(\d{4})-(\d{1,2})-(\d{1,2})-(.+)\.md$", re.IGNORECASE)
BEIJING = ZoneInfo("Asia/Shanghai")


def filename_metadata(filename: str) -> tuple[str, date | None]:
    clean_name = filename.strip()
    match = DATED_POST_NAME.fullmatch(clean_name)
    if match:
        try:
            post_date = date(int(match.group(1)), int(match.group(2)), int(match.group(3)))
        except ValueError:
            return Path(clean_name).stem, None
        return match.group(4), post_date
    return Path(clean_name).stem, None


def title_from_filename(filename: str) -> str:
    return filename_metadata(filename)[0]


def yaml_double_quote(value: str) -> str:
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'


def normalize_post_filename(path: Path) -> Path:
    """Trim accidental leading/trailing whitespace without overwriting files."""
    if path.parent.name != "_posts":
        return path
    normalized_name = path.name.strip()
    if normalized_name == path.name:
        return path
    if not normalized_name or Path(normalized_name).suffix.lower() != ".md":
        raise ValueError(f"{path}: cannot safely normalize this Markdown filename")
    target = path.with_name(normalized_name)
    if target.exists():
        raise FileExistsError(f"{path}: normalized filename already exists ({target}); original file preserved")
    path.rename(target)
    print(f"Normalized post filename: {path.name!r} -> {target.name!r}")
    return target


def _synchronize_existing_frontmatter(content: str, path: Path, current: datetime) -> tuple[str, bool]:
    newline = "\r\n" if "\r\n" in content else "\n"
    lines = content.splitlines(keepends=True)
    closing = next((i for i in range(1, len(lines)) if lines[i].rstrip("\r\n") == "---"), None)
    if closing is None:
        raise ValueError(f"{path}: front matter has no closing ---; source preserved")

    title, filename_date = filename_metadata(path.name)
    header = lines[: closing + 1]
    changed = False
    title_line = f"title: {yaml_double_quote(title)}{newline}"
    date_index = next((i for i, line in enumerate(header) if re.match(r"^date\s*:", line)), None)
    title_index = next((i for i, line in enumerate(header) if re.match(r"^title\s*:", line)), None)

    if title_index is None:
        header.insert(closing, title_line)
        changed = True
        closing += 1
    elif header[title_index].rstrip("\r\n") != title_line.rstrip("\r\n"):
        header[title_index] = title_line
        changed = True

    if date_index is None:
        if filename_date is not None:
            time_part = current.strftime("%H:%M:%S") if current.date() == filename_date else "10:00:00"
            date_value = f"{filename_date.isoformat()} {time_part} +0800"
        else:
            date_value = current.strftime("%Y-%m-%d %H:%M:%S +0800")
        header.insert(closing, f"date: {date_value}{newline}")
        changed = True
    elif filename_date is not None:
        old_line = header[date_index]
        old_value = old_line.split(":", 1)[1].strip()
        suffix_match = re.match(r"^\d{4}-\d{1,2}-\d{1,2}(.*)$", old_value)
        suffix = suffix_match.group(1) if suffix_match else " 10:00:00 +0800"
        new_line = f"date: {filename_date.isoformat()}{suffix}{newline}"
        if old_line.rstrip("\r\n") != new_line.rstrip("\r\n"):
            header[date_index] = new_line
            changed = True

    if not changed:
        return content, False
    return "".join(header) + "".join(lines[closing + 1 :]), True


def insert_frontmatter(path: Path, now: datetime | None = None) -> bool:
    """Create missing front matter or synchronize title/date; preserve article body."""
    if path.parent.name != "_posts" or not path.is_file():
        return False
    path = normalize_post_filename(path)
    if path.suffix.lower() != ".md":
        return False

    original = path.read_bytes()
    content = original.decode("utf-8")
    current = (now or datetime.now(BEIJING)).astimezone(BEIJING)

    if content.startswith("---\n") or content.startswith("---\r\n"):
        updated, changed = _synchronize_existing_frontmatter(content, path, current)
        if changed:
            path.write_bytes(updated.encode("utf-8"))
        return changed
    if content.startswith("---") or content.startswith("\ufeff"):
        raise ValueError(f"{path}: ambiguous or malformed YAML front matter; source preserved")

    title, post_date = filename_metadata(path.name)
    if post_date is None:
        post_date = current.date()
        time_part = current.strftime("%H:%M:%S")
    else:
        time_part = current.strftime("%H:%M:%S") if current.date() == post_date else "10:00:00"

    newline = "\r\n" if b"\r\n" in original else "\n"
    header = newline.join((
        "---", "layout: post", f"title: {yaml_double_quote(title)}",
        f"date: {post_date.isoformat()} {time_part} +0800", "---", "",
    ))
    if original:
        header += newline
    path.write_bytes(header.encode("utf-8") + original)
    return True


def changed_posts(before: str, after: str) -> list[Path]:
    if not re.fullmatch(r"[0-9a-fA-F]{40}", after):
        raise ValueError("Expected a full 40-character commit SHA for --after")
    if not re.fullmatch(r"[0-9a-fA-F]{40}", before):
        raise ValueError("Expected a full 40-character commit SHA for --before")
    if before == "0" * 40:
        args = ["git", "diff-tree", "--root", "--no-commit-id", "--name-only", "-r", "-z", "--diff-filter=AM", after, "--", "_posts"]
    else:
        args = ["git", "diff", "--name-only", "--diff-filter=AM", "-z", before, after, "--", "_posts"]
    result = subprocess.run(args, capture_output=True, check=True)
    root = Path("_posts").resolve()
    found = []
    for raw in result.stdout.split(b"\0"):
        if not raw:
            continue
        candidate = Path(raw.decode("utf-8"))
        if candidate.parent == Path("_posts") and candidate.suffix.lower() == ".md" and candidate.resolve().parent == root:
            found.append(candidate)
    return found


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--before", help="Push event's previous commit SHA")
    parser.add_argument("--after", help="Push event's head commit SHA")
    parser.add_argument("--path", help="An explicit Markdown file directly inside _posts")
    args = parser.parse_args()
    if args.path:
        paths = [Path(args.path)]
    elif args.before and args.after:
        paths = changed_posts(args.before, args.after)
    else:
        parser.error("Provide --path, or both --before and --after")

    count = 0
    for path in paths:
        if insert_frontmatter(path):
            print(f"Created/updated front matter: {path}")
            count += 1
    print(f"Created or updated {count} post header(s); article bodies and unrelated YAML fields preserved")


if __name__ == "__main__":
    main()

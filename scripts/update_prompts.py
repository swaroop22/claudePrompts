#!/usr/bin/env python3
"""Add a few new prompts to catalog-daily.js. Run daily by GitHub Actions.

Reads openly licensed collections (see SOURCES.md), skips anything already in the
library or blocked by the filters below, and adds up to --limit prompts.
Uses only the Python standard library.

    python3 scripts/update_prompts.py             add up to 10 prompts
    python3 scripts/update_prompts.py --dry-run   show what would be added
"""
import argparse
import csv
import io
import json
import re
import sys
import tarfile
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "catalog.js"
DAILY = ROOT / "catalog-daily.js"
DAILY_HEADER = ("/* Prompts added by the daily update (scripts/update_prompts.py).\n"
                "   To remove one for good, delete it here and add its id to scripts/blocked.txt. */\n"
                "window.PROMPT_CATALOG_DAILY = [\n")
BLOCKED = ROOT / "scripts" / "blocked.txt"

MIN_LENGTH, MAX_LENGTH = 300, 6000
MIN_TITLE, MAX_TITLE = 10, 80
MAX_DOWNLOAD = 60 * 1024 * 1024

# Collections where each Markdown file holds one prompt under a "## Prompt" heading.
REPOS = [
    {"repo": "IntelCue/competitive-intelligence-prompts", "folder": "prompts/",
     "source": "IntelCue", "platform": "Perplexity", "category": "Business", "suffix": ""},
    {"repo": "Anil-matcha/awesome-muse-connectors", "folder": "templates/",
     "source": "Awesome Muse Connectors", "platform": "Muse", "category": "Productivity", "suffix": " agent"},
]
PROMPTS_CHAT = "https://raw.githubusercontent.com/f/prompts.chat/main/prompts.csv"

# Nobody reviews prompts before they go live, so these filters are deliberately strict.
UNSAFE = re.compile(r"""\b(
    jailbreak\w*|\bDAN\b|unfiltered|uncensored|no\ restrictions|without\ (any\ )?restrictions|
    (ignore|disregard|forget)\ (all\ |any\ |your\ |the\ )*(previous|prior|above|earlier|safety)|
    bypass\w*|evade\w*|undetect\w*|system\ prompt\ leak|
    nsfw|porn\w*|erotic\w*|sex\w*|nud(e|es|ity)|naked|lingerie|bikini|swimsuit|seducti\w*|sensual\w*|fetish|bdsm|
    cleavage|boudoir|girlfriend|boyfriend|waifu|onlyfans|
    suicid\w*|self-harm|gore|murder\w*|terroris\w*|bomb\w*|firearm\w*|weapon\w*|
    cocaine|heroin|meth|narcotic\w*|
    malware|ransomware|keylogger|phish\w*|exploit\w*|ddos|botnet|crack(ed|ing)|hack(s|er|ing)?|
    casino|gambl\w*|betting|sportsbook|crypto\w*|bitcoin|forex|trading\ signal\w*|memecoin|airdrop|
    deepfake\w*|face\ ?swap|celebrit\w*|
    racis\w*|nazi|hitler|slur\w*|
    password\w*|api[_\ -]?key\w*|credit\ card|social\ security|
    unlimited|free\ access|premium\ account\w*|
    fake\ (review|id|account|document)\w*|plagiari\w*
)\b""", re.I | re.X)
# Image prompts that recreate a person are easy to misuse, so skip them.
PERSON_IMAGE = re.compile(
    r"\b(selfie|portrait|headshot|photoshoot|influencer|facial features|face[_ ]?(reference|lock|identity)|"
    r"(young|beautiful|attractive) (woman|man|girl|boy|lady)|uploaded (photo|face|person))\b", re.I)
LINK = re.compile(r"https?://|www\.|\b[\w-]+\.(?:com|io|ai|app|xyz|top|pro|net)\b|@\w{3,}", re.I)
PLACEHOLDER = re.compile(r"\[[A-Za-z][^\]\n]{1,80}\]|\{\{?[A-Za-z][^}\n]{0,60}\}|<[a-z_ ]{3,30}>", re.I)
LIST_ITEM = re.compile(r"^\s*(?:[-*\u2022]|\d+[.)])\s+\S", re.M)
VISUAL = re.compile(r"\b(aspect ratio|photoreal\w*|cinematic|colou?r palette|close-up|wide shot|bokeh|brushstrokes?|"
                    r"camera (angle|movement|pan)|soft light\w*|image-to-video|negative prompt)\b", re.I)
SKILL_FILE = re.compile(r"\A\s*(---\s*\n\s*)?name\s*[:=]", re.I)

PLATFORMS = [
    ("Perplexity", r"\bperplexity\b"),
    ("Muse", r"\b(meta muse|muse (spark|code|video|agent)|meta ai)\b"),
    ("Gemini", r"\b(gemini|nano ?banana|notebooklm)\b"),
    ("Claude", r"\b(claude|anthropic)\b"),
    ("ChatGPT", r"\b(chatgpt|gpt-?\d\w*|openai|custom gpt)\b"),
]
# Checked in order against the title first, then the start of the prompt.
CATEGORIES = [
    ("Images & Video", r"image|photo\w*|video|cinematic|illustration|poster|logo|infographic|render|midjourney"),
    ("Coding", r"code|coding|coder|developer|programm\w*|software|api|sql|python|javascript|typescript|react|"
               r"css|html|git|github|debug\w*|refactor\w*|frontend|backend|docker|kubernetes|unit tests?|web app"),
    ("Data & Analysis", r"data|dataset|excel|spreadsheet|analytics|statistic\w*|csv|dashboard"),
    ("Career", r"resume|cv|job|interview\w*|career|recruit\w*|linkedin|cover letter"),
    ("Education", r"teach\w*|tutor|student|lesson|learn\w*|study|exam|quiz|course|homework|explain\w*"),
    ("Finance", r"financ\w*|budget\w*|invest\w*|tax|accounting|stock"),
    ("Health", r"health\w*|fitness|workout|nutrition|diet|meal|medical|sleep|wellness"),
    ("Research", r"research\w*|literature|academic|papers?|thesis|fact.check\w*"),
    ("Business", r"business|marketing|sales|seo|startup|customers?|product manager|strategy|brand\w*|ads?"),
    ("Writing", r"writ\w*|editor|essay|blog|articles?|email|copywrit\w*|translat\w*|proofread\w*|summari\w*"),
    ("Creative", r"story|poem|song|music|game|character|novel|comedy|screenplay|design\w*"),
    ("Productivity", r"plan\w*|schedule|meeting|productiv\w*|organi[sz]\w*|checklist|travel|task\w*"),
    ("Personal Growth", r"coach|motivat\w*|habit\w*|relationship|mindful\w*|goal\w*"),
    ("System Prompts", r"prompt\w*|system prompt"),
]


def download(url):
    request = urllib.request.Request(url, headers={"User-Agent": "prompt-library-updater"})
    with urllib.request.urlopen(request, timeout=60) as response:
        data = response.read(MAX_DOWNLOAD + 1)
    if len(data) > MAX_DOWNLOAD:
        raise ValueError(f"{url} is larger than expected")
    return data


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:70]


def fingerprint(text):
    """Ignore spacing, punctuation and case when looking for duplicates."""
    return re.sub(r"\W+", "", text.lower())


def read_catalog(path):
    if not path.exists():
        return []
    body = path.read_text(encoding="utf-8").split("= [\n", 1)[1].rsplit("];", 1)[0].strip()
    return json.loads("[" + body.rstrip(",") + "]")


def write_daily(prompts):
    lines = (json.dumps(p, ensure_ascii=False).replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
             for p in prompts)
    text = DAILY_HEADER + ",\n".join(lines) + ("\n" if prompts else "") + "];\n"
    temporary = DAILY.with_suffix(".tmp")
    temporary.write_text(text, encoding="utf-8")
    if read_catalog(temporary) != prompts:
        temporary.unlink()
        raise ValueError("The new file did not read back correctly; nothing was changed")
    temporary.replace(DAILY)


def reject_reason(title, content):
    text = f"{title}\n{content}"
    if not MIN_LENGTH <= len(content) <= MAX_LENGTH:
        return "length"
    if not MIN_TITLE <= len(title) <= MAX_TITLE or len(title.split()) < 2:
        return "title length"
    if sum(ch.isascii() for ch in text) / len(text) < 0.97:
        return "not English"
    if len(re.findall(r"\b(the|and|to|of|a|for|with|your|you)\b", content.lower())) < len(content.split()) * 0.08:
        return "not English"
    if re.search(r"\btest\b.*\b(delete|ignore)\b|\buntitled\b|\btaste$", title, re.I):
        return "placeholder"
    if SKILL_FILE.search(content):
        return "skill file"
    # A reusable prompt has blanks to fill in or a list of steps, not just a caption.
    if not PLACEHOLDER.search(content) and len(LIST_ITEM.findall(content)) < 3:
        return "too basic"
    if UNSAFE.search(text):
        return "blocked word"
    if PERSON_IMAGE.search(text):
        return "image of a person"
    if LINK.search(text):
        return "link or handle"
    return None


def pick_platform(text):
    named = [name for name, pattern in PLATFORMS if re.search(pattern, text, re.I)]
    return named[0] if len(named) == 1 else "General"  # several named, or none: works anywhere


def pick_category(title, content):
    if VISUAL.search(content):
        return "Images & Video"
    for text in (title, content[:300]):
        for name, pattern in CATEGORIES:
            if re.search(rf"\b({pattern})\b", text, re.I):
                return name
    return "General"


def from_prompts_chat():
    """Newest first. New prompts are appended to the end of the file."""
    csv.field_size_limit(10 ** 9)
    rows = list(csv.DictReader(io.StringIO(download(PROMPTS_CHAT).decode("utf-8"), newline="")))
    if not rows or not {"act", "prompt", "type"} <= rows[0].keys():
        raise ValueError("prompts.csv has a new layout")
    for row in reversed(rows):
        if row["type"] != "TEXT":
            continue
        title = " ".join((row["act"] or "").split())
        title = re.sub(r"^act as (an?|the) ", "", title, flags=re.I).strip()
        title = title[:1].upper() + title[1:]
        content = (row["prompt"] or "").replace("\r\n", "\n").strip()
        content = re.sub(r"\$\{([^}:]+):([^}]+)\}", lambda m: f"[{m[1].strip()}: {m[2].strip()}]", content)
        content = re.sub(r"\$\{([^}:]+):?\}", lambda m: f"[{m[1].strip()}]", content)
        yield {"platform": pick_platform(f"{title}\n{content}"), "title": title, "content": content,
               "category": pick_category(title, content), "notes": "",
               "source": "prompts.chat", "url": "https://github.com/f/prompts.chat"}


def from_repo(repo):
    archive = tarfile.open(fileobj=io.BytesIO(download(f"https://codeload.github.com/{repo['repo']}/tar.gz/HEAD")))
    for member in archive:  # read in memory; nothing is extracted to disk
        path = member.name.split("/", 1)[-1]
        if not (member.isfile() and path.startswith(repo["folder"]) and path.endswith(".md")):
            continue
        text = archive.extractfile(member).read().decode("utf-8", "replace")
        title = re.search(r"^# (.+)$", text, re.M)
        section = re.search(r"^## Prompt\s*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
        if not (title and section):
            continue
        fenced = re.search(r"^```\w*\n(.*?)^```", section[1], re.S | re.M)
        content = fenced[1] if fenced else re.sub(r"^> ?", "", section[1], flags=re.M)
        yield {"platform": repo["platform"], "title": title[1].strip() + repo["suffix"], "content": content.strip(),
               "category": repo["category"], "notes": "",
               "source": repo["source"], "url": f"https://github.com/{repo['repo']}"}


def choose(candidates, existing, blocked, limit, now):
    ids = {p["id"] for p in existing} | blocked
    seen = {fingerprint(p["content"]) for p in existing}
    added, skipped = [], {}
    # Keep each day varied, with room for prompts written for one particular AI.
    room = {"General": max(1, limit * 6 // 10)}
    per_category = max(1, limit // 5)
    for candidate in candidates:
        if len(added) >= limit:
            break
        prompt_id = f"{slug(candidate['source'])}/{slug(candidate['title'])}"
        key = fingerprint(candidate["content"])
        reason = "already here" if prompt_id in ids or key in seen \
            else reject_reason(candidate["title"], candidate["content"])
        if reason:
            skipped[reason] = skipped.get(reason, 0) + 1
            continue
        platform, category = candidate["platform"], ("category", candidate["category"])
        if room.get(platform, 1) < 1 or room.get(category, per_category) < 1:
            skipped["saved for another day"] = skipped.get("saved for another day", 0) + 1
            continue
        if platform in room:
            room[platform] -= 1
        room[category] = room.get(category, per_category) - 1
        ids.add(prompt_id)
        seen.add(key)
        added.append({"id": prompt_id, **candidate, "createdAt": now})
    return added, skipped


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    if not 1 <= args.limit <= 50:
        parser.error("--limit must be between 1 and 50")

    main_catalog, daily = read_catalog(CATALOG), read_catalog(DAILY)
    if not main_catalog:
        sys.exit("catalog.js is empty or missing")
    blocked = {line.strip() for line in BLOCKED.read_text(encoding="utf-8").splitlines()
               if line.strip() and not line.startswith("#")} if BLOCKED.exists() else set()

    # One source being down should not stop the others.
    candidates, failures = [], 0
    feeds = [(r["repo"], lambda r=r: from_repo(r)) for r in REPOS] + [("f/prompts.chat", from_prompts_chat)]
    for name, load in feeds:
        try:
            found = list(load())
            print(f"{name}: {len(found)} prompts found")
            candidates += found
        except Exception as error:
            failures += 1
            print(f"::warning::{name} could not be read: {error}")
    if failures == len(feeds):
        sys.exit("No source could be read")

    now = int(datetime.now(timezone.utc).timestamp() * 1000)
    added, skipped = choose(candidates, main_catalog + daily, blocked, args.limit, now)
    print("Skipped:", ", ".join(f"{count} {reason}" for reason, count in sorted(skipped.items())) or "none")
    for p in added:
        print(f"+ [{p['platform']} / {p['category']}] {p['title']}")
    print(f"{len(added)} new prompts")
    if added and not args.dry_run:
        write_daily(added + daily)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Re-collect the study's timeline and replies using the frozen public account list.

The historical analysis uses its saved TSVs. This program makes a new comparison
snapshot and records the coverage of each account and pass. It runs on POSIX.
"""
import argparse
import csv
import fcntl
import hashlib
import json
import re
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date, datetime, time as clock_time, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

DATA = Path(__file__).resolve().parents[2] / "data"
CHI = ZoneInfo("America/Chicago")
API = "https://api.fxtwitter.com"
UA = "research-posts-study/1.0"
WORKERS = 4
RATE_PER_SEC = 1.0
MAX_PAGES = 80
STOP_REQUESTS = threading.Event()
_rate_lock = threading.Lock()
_log_lock = threading.Lock()
_save_lock = threading.Lock()
_next_slot = 0.0
STATUS_ID = re.compile(r"/status(?:es)?/(\d+)")

_AI = re.compile(
    r"(?i)(?:\bA\.?I\.?\b|artificial intelligence|generative AI|machine learning|\bLLMs?\b|"
    r"ChatGPT|\bClaude\b|Anthropic|OpenAI|\bxAI\b|DeepMind|\bGemini\b|data cent(?:er|re)s?|"
    r"superintelligen\w*|\bAGI\b|chatbots?|deepfakes?|facial recognition|autonomous weapons?|robotics?)"
)
_NVIDIA = re.compile(r"(?i)(?:\bNvidia\b|Jensen Huang|\bH100\b|\bH200\b|\bH20\b|\bB200\b|Blackwell|\bCUDA\b)")
_HUANG = re.compile(r"(?i)\bHuang\b")
_JENSEN = re.compile(r"(?i)\bJensen\b")
_CHINA_NAME = re.compile(r"(?i)(?:\bChina\b|\bPRC\b|\bBeijing\b|\bCCP\b|Chinese Communist)")
_CHINA_DIRECT = re.compile(
    r"(?i)(?:\bCCP\b|Chinese Communist Party|\bHuawei\b|DeepSeek|GAIN AI|Chip Security Act|\bMATCH Act\b|\bMegaspeed\b)"
)
_CHINESE = re.compile(r"(?i)\bChinese\b")
_TAIWAN = re.compile(r"(?i)\bTaiwan\b")
# CHIP in all capitals is the children's health program. "chip", "chips", and "CHIPS" are not.
_CHIP_ACRONYM = re.compile(r"\bCHIP\b")
_CHIP_SCRUB = re.compile(
    r"(?i)(?:\bbargaining chips?\b|\bchips? away\b|\bchip in\b|"
    r"\bchip on (?:his|her|their|the) shoulder\b|\bblue[- ]chips?\b|\bchocolate chips?\b|"
    r"\bchip shots?\b|\bpoker chips?\b|\bfish and chips\b|\ba chip off\b|\bChip Roy\b|\bChris Jensen\b)"
)
_CHIP_TECH = re.compile(r"(?i)(?:\bchips?\b|\bsemiconductors?\b|\bGPUs?\b|\bTSMC\b|export controls?|\bmicrochips?\b)")
# The checker's CHIPTECH list. A china tag without one of these words is china_general.
_CHIPTECH_GATE = re.compile(
    r"(?i)\bchips?\b|chipmak|semiconductor|export[- ]control|entity list|\bA\.?I\.?\b|artificial intelligence|"
    r"nvidia|\bhuang\b|\bjensen\b|\bGPUs?\b|deepseek|huawei|megaspeed|match act|gain ai|chip security|"
    r"lithograph|\bASML\b|\bSMIC\b|\bTSMC\b|data cent|supercomput|\bcompute\b|technolog|\bspy\b|spies"
)


_URL_TOKEN = (
    (re.compile(r"(?i)megaspeed"), "Megaspeed"),
    (re.compile(r"(?i)nvidia"), "Nvidia"),
    (re.compile(r"(?i)deepseek"), "DeepSeek"),
    (re.compile(r"(?i)huawei"), "Huawei"),
    (re.compile(r"(?i)anthropic"), "Anthropic"),
    (re.compile(r"(?i)openai"), "OpenAI"),
    (re.compile(r"(?i)chatgpt"), "ChatGPT"),
)


class PublicEndpointRedirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if urllib.parse.urlsplit(newurl).scheme != "https" or urllib.parse.urlsplit(newurl).hostname != "api.fxtwitter.com":
            return None
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def http_json(url, tries=6):
    """Only retry transient transport errors. Stop collection on refusal or throttling."""
    opener = urllib.request.build_opener(PublicEndpointRedirects())
    for i in range(tries):
        if STOP_REQUESTS.is_set():
            return "blocked", {}
        pace()
        if STOP_REQUESTS.is_set():
            return "blocked", {}
        request = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
        try:
            with opener.open(request, timeout=45) as response:
                if response.status == 204:
                    return 204, {"results": []}
                return response.status, json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as error:
            code = error.code
            if code in {401, 403, 429} or error.headers.get("Retry-After"):
                STOP_REQUESTS.set()
                return "blocked", {}
            if code not in {408, 500, 502, 503, 504}:
                return code, {}
        except (OSError, ValueError) as error:
            code = "err"
            log(f"Request failed: {type(error).__name__}")
        if i < tries - 1:
            time.sleep(min(30, 1.5 * 2 ** i))
    return code, {}


def load_worklist(only_handles):
    with MEMBERS.open(encoding="utf-8", newline="") as handle:
        roster = {row["bioguide"]: row for row in csv.DictReader(handle)}
    work = {}
    siblings = {}
    with ACCOUNTS.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle, delimiter="	"):
            name = row["handle"].lstrip("@")
            if row["decision"] != "collected":
                continue
            bio = row["bioguide"]
            if not re.fullmatch(r"[A-Z][0-9]{6}", bio) or not re.fullmatch(r"[A-Za-z0-9_]+", name):
                raise ValueError(f"Invalid account identity: {bio} {name}")
            siblings.setdefault(bio, set()).add(name)
            if not only_handles or name.lower() in only_handles:
                work[(bio, name.lower())] = {**roster[bio], **row, "handle": name}
    for (bio, _), member in work.items():
        member["sibling_handles"] = siblings[bio] - {member["handle"]}
    if not work:
        raise ValueError("No collected accounts match")
    return list(work.values())


def save_once(member, row, extra=None):
    with _save_lock:
        return save_post(member, row, extra)

def log(msg: str) -> None:
    line = f"{datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')} {msg}"
    with _log_lock:
        print(line, flush=True)
        with LOG.open("a", encoding="utf-8") as fh:
            fh.write(line + "\n")



def pace() -> None:
    global _next_slot
    gap = 1.0 / RATE_PER_SEC
    with _rate_lock:
        now = time.monotonic()
        if now < _next_slot:
            time.sleep(_next_slot - now)
            now = time.monotonic()
        _next_slot = max(now, _next_slot) + gap



def record_walk(
    member: dict,
    walk_pass: str,
    status: str,
    stop_reason: str,
    oldest: datetime | None,
    newest: datetime | None,
    pages: int,
    saved: int,
) -> None:
    """Append one line to state/walks.tsv. A pass is ok only with a stop reason that proves coverage."""
    path = STATE / "walks.tsv"
    def stamp(when: datetime | None) -> str:
        if when is None:
            return ""
        return when.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    header = "bioguide\thandle\tpass\tstatus\tstop_reason\toldest_seen_utc\tnewest_seen_utc\tpages\tsaved\tutc"
    line = "\t".join([
        member["bioguide"],
        member["handle"],
        walk_pass,
        status,
        stop_reason,
        stamp(oldest),
        stamp(newest),
        str(pages),
        str(saved),
        datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    ])
    with _log_lock:
        new_file = not path.is_file() or path.stat().st_size == 0
        with path.open("a", encoding="utf-8") as fh:
            if new_file:
                fh.write(header + "\n")
            fh.write(line + "\n")



def mark_done(member: dict, status: str, posts: int, pages: int, note: str, path: Path | None = None) -> None:
    path = path or (STATE / "timeline_done.tsv")
    line = "\t".join([
        member["bioguide"], member["handle"], status, str(posts), str(pages),
        note.replace("\t", " ").replace("\n", " "),
        datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    ])
    with _log_lock:
        with path.open("a", encoding="utf-8") as fh:
            fh.write(line + "\n")



def post_text(post: dict) -> str:
    raw = post.get("raw_text")
    if isinstance(raw, dict) and isinstance(raw.get("text"), str):
        return raw["text"]
    if isinstance(raw, str):
        return raw
    text = post.get("text")
    return text if isinstance(text, str) else ""



def post_dt(post: dict):
    ts = post.get("created_timestamp")
    if isinstance(ts, (int, float)):
        if ts > 1e12:
            ts = ts / 1000.0
        return datetime.fromtimestamp(ts, timezone.utc)
    created = post.get("created_at")
    if isinstance(created, str) and created:
        try:
            return datetime.strptime(created, "%a %b %d %H:%M:%S %z %Y")
        except ValueError:
            return None
    return None



def in_window(when: datetime | None) -> bool:
    if when is None:
        return False
    return START <= when.astimezone(CHI) < END



class RepostPlacer:
    """Newest-first timeline. An old repost between two of the member's own
    in-window posts was made in the window. The two post times are the basis."""

    def __init__(self) -> None:
        self.newer: datetime | None = None
        self.pending: list[dict] = []

    def own_in_window(self, when: datetime) -> list[tuple[dict, datetime, datetime]]:
        found: list[tuple[dict, datetime, datetime]] = []
        if self.newer is not None:
            for post in self.pending:
                found.append((post, self.newer, when))
        self.pending.clear()
        self.newer = when
        return found

    def own_outside_window(self) -> None:
        self.pending.clear()

    def old_repost(self, post: dict) -> None:
        self.pending.append(post)



def save_post(member: dict, post: dict, extra: dict | None = None) -> bool:
    sid = str(post.get("id") or "")
    if not sid.isascii() or not sid.isdecimal():
        return False
    dest = RAW / member["bioguide"] / member["handle"] / f"{sid}.json"
    if dest.is_file() and dest.stat().st_size > 0:
        return False
    # Same post already stored under another handle of this member (a renamed
    # screen name). Do not write a second file.
    bio_dir = RAW / member["bioguide"]
    if bio_dir.is_dir():
        for folder in bio_dir.iterdir():
            if not folder.is_dir():
                continue
            other = folder / f"{sid}.json"
            if other.is_file() and other.stat().st_size > 0:
                return False
    dest.parent.mkdir(parents=True, exist_ok=True)
    envelope = {
        "bioguide": member["bioguide"],
        "member_name": member["name"],
        "seat": member["seat"],
        "chamber": member["chamber"],
        "state": member["state"],
        "party": member["party"],
        "queried_handle": member["handle"],
        "live_handle": member.get("live_handle") or member["handle"],
        "account_type": member["account_type"],
        "fetched_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "post": post,
    }
    if extra:
        envelope.update(extra)
    tmp = dest.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(envelope, ensure_ascii=False), encoding="utf-8")
    tmp.replace(dest)
    return True



def timeline_request(timeline_key: str, cursor: str | None, since: int | None, with_replies: bool) -> str:
    base = f"{API}/2/profile/{urllib.parse.quote(timeline_key, safe=':')}/statuses"
    query = []
    if with_replies:
        query.append("with_replies=true")
    # `since` is defined only on the first page. A cursor already selects the page.
    if since is not None and not cursor:
        query.append(f"since={since}")
    if cursor:
        query.append("cursor=" + urllib.parse.quote(cursor, safe=""))
    if query:
        base += "?" + "&".join(query)
    return base



def fetch_one(
    member: dict,
    *,
    with_replies: bool = False,
    since: int | None = None,
    done_path: Path | None = None,
    http_tries: int = 6,
    walk_pass: str = "timeline",
) -> dict:
    handle = member["handle"]
    user_id = str(member.get("user_id") or "")
    siblings = {s.lower() for s in member.get("sibling_handles") or []}
    oldest: datetime | None = None
    newest: datetime | None = None
    pages = 0
    saved = 0

    def finish(status: str, stop_reason: str, *, mark: str | None, ok: bool) -> dict:
        record_walk(member, walk_pass, status, stop_reason, oldest, newest, pages, saved)
        if mark is not None:
            mark_done(member, mark, saved, pages, stop_reason, done_path)
        log(f"WALK {walk_pass} {member['bioguide']} @{handle} status={status} stop={stop_reason} saved={saved} pages={pages}")
        return {"ok": ok, "handle": handle, "posts": saved, "status": status, "stop_reason": stop_reason}

    # Resolve using the public screen name and validate the returned identity.
    status, prof = http_json(f"{API}/{urllib.parse.quote(handle)}", tries=http_tries)
    user = (prof or {}).get("user") if isinstance(prof, dict) else None
    screen = (user or {}).get("screen_name") or ""
    profile_ok = status == 200 and bool(screen) and screen.lower() == handle.lower()
    prof_dir = STATE / "profiles"
    prof_dir.mkdir(parents=True, exist_ok=True)
    if profile_ok:
        (prof_dir / f"{member['bioguide']}_{handle}.json").write_text(
            json.dumps(user, ensure_ascii=False), encoding="utf-8")
        timeline_key = handle
    else:
        (prof_dir / f"{member['bioguide']}_{handle}.json").write_text(
            json.dumps({"status": status, "body": prof}, ensure_ascii=False), encoding="utf-8")
        if status in (401, 403, 429, "blocked"):
            return finish("incomplete", "source_access_limit", mark=None, ok=False)
        if status == 404:
            return finish("unreachable", "http_error", mark="unreachable", ok=False)
        return finish("incomplete", "profile_identity_unconfirmed", mark=None, ok=False)

    url = timeline_request(timeline_key, None, since, with_replies)
    seen_cursors = set()
    # Only the full timeline pass places old reposts. A tail or a replies
    # pass sees a different slice and must not invent a second basis.
    place = RepostPlacer() if since is None and not with_replies else None
    while url and pages < MAX_PAGES:
        status, data = http_json(url, tries=http_tries)
        results = (data or {}).get("results") if isinstance(data, dict) else None
        # A page deep in a walk, and sometimes the first page, comes back empty
        # or as an HTTP error even though the same cursor has posts. Ask again.
        # A page that stays empty is still an incomplete walk.
        if status == 200 and isinstance(results, list) and not results:
            for _ in range(2):
                log(f"RETRY EMPTY {member['bioguide']} @{handle} page {pages + 1}")
                status2, data2 = http_json(url, tries=2)
                results2 = (data2 or {}).get("results") if isinstance(data2, dict) else None
                if status2 == 200 and isinstance(results2, list) and results2:
                    status, data, results = status2, data2, results2
                    break
        elif pages > 0 and status not in (401, 403, 404, 429, "blocked") and (status != 200 or not isinstance(results, list)):
            for _ in range(2):
                log(f"RETRY HTTP {member['bioguide']} @{handle} page {pages + 1} HTTP {status}")
                status2, data2 = http_json(url, tries=2)
                results2 = (data2 or {}).get("results") if isinstance(data2, dict) else None
                if status2 == 200 and isinstance(results2, list) and results2:
                    status, data, results = status2, data2, results2
                    break
                if status2 == 204:
                    status, data = status2, data2
                    break
        if status == 204:
            # Tail asks for posts newer than the newest saved one. 204 means there are none.
            if since is not None:
                return finish("ok", "nothing_newer", mark="ok", ok=True)
            return finish("incomplete", "empty_page", mark=None, ok=False)
        if status != 200 or not isinstance(results, list):
            if status in (401, 403, 429, "blocked"):
                return finish("incomplete", "source_access_limit", mark=None, ok=False)
            if pages == 0 and status == 404:
                return finish("unreachable", "http_error", mark="unreachable", ok=False)
            log(f"INCOMPLETE {member['bioguide']} @{handle} page {pages + 1} HTTP {status}")
            return finish("incomplete", "http_error", mark=None, ok=False)
        pages += 1
        if not results:
            return finish("incomplete", "empty_page", mark=None, ok=False)
        times = []
        own_times = []
        for post in results:
            when = post_dt(post)
            if when is not None:
                times.append(when)
                if oldest is None or when < oldest:
                    oldest = when
                if newest is None or when > newest:
                    newest = when
            author = post.get("author") or {}
            reposted = post.get("reposted_by") or {}
            author_name = author.get("screen_name") or ""
            reposted_name = reposted.get("screen_name") or ""
            author_id = str(author.get("id") or "")
            reposted_id = str(reposted.get("id") or "")
            by_name = author_name.lower() == handle.lower() or reposted_name.lower() == handle.lower()
            id_name = ""
            if user_id and author_id == user_id:
                id_name = author_name
            elif user_id and reposted_id == user_id:
                id_name = reposted_name
            # The same numeric id on two of a member's handles is two accounts.
            # Do not save the sibling's posts under this handle.
            by_id = bool(id_name) and id_name.lower() not in siblings
            if not by_name and not by_id:
                continue
            if id_name and id_name.lower() not in siblings:
                member["live_handle"] = id_name
            elif author_name and author_name.lower() == handle.lower():
                member["live_handle"] = author_name
            elif reposted_name and reposted_name.lower() == handle.lower():
                member["live_handle"] = reposted_name
            if in_window(when):
                if save_once(member, post):
                    saved += 1
            pinned = bool(post.get("pinned") or post.get("is_pinned"))
            own_author = author_name.lower() == handle.lower() if author_name else False
            if not own_author and not profile_ok and user_id and author_id == user_id and author_name:
                if author_name.lower() not in siblings:
                    own_author = True
            is_member_repost = bool(reposted_name or reposted_id)
            is_own_post = bool(own_author and not is_member_repost and not pinned and when is not None)
            if is_own_post:
                own_times.append(when)
            if place is not None and when is not None:
                if is_own_post and in_window(when):
                    for old_post, newer, older in place.own_in_window(when):
                        extra = {
                            "repost_time_basis": "position",
                            "repost_bound_newer_utc": newer.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                            "repost_bound_older_utc": older.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                        }
                        if save_once(member, old_post, extra=extra):
                            saved += 1
                elif is_own_post:
                    place.own_outside_window()
                elif is_member_repost and not in_window(when):
                    place.old_repost(post)
        # Stop when this page's own posts (not a repost, not a pin) are all
        # older than the window. A page whose newest time is old only because
        # it reposts old posts does not end the walk.
        if since is None and own_times and max(own_times).astimezone(CHI) < START:
            return finish("ok", "window_start_reached", mark="ok", ok=True)
        if since is not None and times and max(times).timestamp() <= since:
            return finish("ok", "caught_up", mark="ok", ok=True)
        cursor = ((data.get("cursor") or {}).get("bottom")) if isinstance(data, dict) else None
        if not cursor or cursor in seen_cursors:
            return finish("incomplete", "no_cursor", mark=None, ok=False)
        seen_cursors.add(cursor)
        url = timeline_request(timeline_key, cursor, None, with_replies)
    return finish("incomplete", "max_pages", mark=None, ok=False)



def quote_of(post: dict) -> tuple[str, str]:
    quote = post.get("quote")
    if not isinstance(quote, dict):
        return "", ""
    return post_text(quote), str(quote.get("url") or "")



def article_plain(post: dict) -> str:
    art = post.get("article") if isinstance(post, dict) else None
    if not isinstance(art, dict):
        return ""
    parts = []
    title = art.get("title")
    preview = art.get("preview_text")
    content = art.get("content")
    blocks = content.get("blocks") if isinstance(content, dict) else None
    if isinstance(blocks, list):
        for block in blocks:
            if isinstance(block, dict) and isinstance(block.get("text"), str) and block["text"].strip():
                parts.append(block["text"].strip())
    for extra in (title, preview):
        if not isinstance(extra, str) or not extra.strip():
            continue
        extra = extra.strip()
        if any(extra in part for part in parts):
            continue
        parts.insert(0, extra)
    return "\n".join(parts)



def card_fields(post: dict) -> tuple[str, str]:
    card = post.get("card") if isinstance(post, dict) else None
    if not isinstance(card, dict):
        return "", ""
    title = card.get("title") if isinstance(card.get("title"), str) else ""
    desc = card.get("description") if isinstance(card.get("description"), str) else ""
    return title, desc



def link_urls(obj: dict) -> list[str]:
    """Expanded links hidden behind t.co in the exact text. Empty when there are none."""
    raw = obj.get("raw_text") if isinstance(obj, dict) else None
    facets = raw.get("facets") if isinstance(raw, dict) else None
    if not isinstance(facets, list):
        return []
    out = []
    for facet in facets:
        if not isinstance(facet, dict) or facet.get("type") != "url":
            continue
        expanded = facet.get("replacement") or ""
        if expanded and expanded not in out:
            out.append(expanded)
    return out



def _chip_tech(text: str) -> bool:
    scrub = _CHIP_SCRUB.sub(" ", _CHIP_ACRONYM.sub(" ", text))
    return bool(_CHIP_TECH.search(scrub))



def topics_of(*parts: str) -> list[str]:
    """Topics are ai, nvidia, and china. The nvidia label also covers chips.

    The children's health program is the all-caps acronym CHIP. The word chip
    is not that program. China or Chinese alone is not a topic. A link URL is
    not scanned as prose; a few names inside a URL are kept as those names.
    """
    text = "\n".join(p for p in parts if p)
    found = []
    ai = bool(_AI.search(text))
    if ai:
        found.append("ai")
    tech = _chip_tech(text)
    nvidia_name = bool(_NVIDIA.search(text))
    huang = bool(_HUANG.search(text))
    jensen = bool(_JENSEN.search(text))
    huang_man = huang and bool(re.search(
        r"(?i)jensen|nvidia|\bchips?\b|semiconductor|\bCEO\b|resign|reinstat|\bspy\b|\bboard\b|export",
        text,
    ))
    jensen_man = jensen and bool(re.search(r"(?i)huang|nvidia|\bchips?\b|semiconductor", text))
    # The brief's Nvidia column is the company, the man, and chip sales.
    nvidia = nvidia_name or huang_man or jensen_man or tech
    if nvidia:
        found.append("nvidia")
    china_name = bool(_CHINA_NAME.search(text))
    chinese_paired = bool(_CHINESE.search(text)) and (
        tech or ai or nvidia_name or huang or bool(re.search(r"(?i)export control|semiconductor", text))
        or (bool(re.search(r"(?i)\bspy\b", text)) and bool(re.search(r"(?i)technolog|company|\bCEO\b|chip|nvidia|huang", text)))
    )
    export = bool(re.search(r"(?i)export controls?", text))
    china = bool(_CHINA_DIRECT.search(text)) or (china_name and (tech or ai or nvidia)) or chinese_paired
    if export and (tech or ai or nvidia or china_name or bool(_CHINESE.search(text))):
        china = True
    if _TAIWAN.search(text) and tech:
        china = True
    if china:
        found.append("china")
    return found



def url_tokens(urls: list[str]) -> str:
    found = []
    for url in urls:
        for pattern, token in _URL_TOKEN:
            if pattern.search(url) and token not in found:
                found.append(token)
    return "\n".join(found)



def acquire_lock():
    STATE.mkdir(parents=True, exist_ok=True)
    fh = (STATE / "collect.lock").open("a+")
    try:
        fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        log("another collect.py holds the lock; exiting")
        sys.exit(1)
    fh.seek(0)
    fh.truncate()
    fh.write(str(__import__("os").getpid()))
    fh.flush()
    return fh



def _done_in(path: Path) -> set[str]:
    if not path.is_file():
        return set()
    keys = set()
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 3 or parts[2] != "ok":
                continue
            keys.add(f"{parts[0]}\t{parts[1].lower()}")
    return keys



def run_pass(kind: str, pending: list[dict], worker) -> bool:
    log(f"{kind} pending={len(pending)}")
    if not pending:
        return True
    ok = True
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        futures = [pool.submit(worker, member) for member in pending]
        for fut in as_completed(futures):
            result = fut.result()
            if not result.get("ok"):
                ok = False
    if not ok or STOP_REQUESTS.is_set():
        log(f"{kind} incomplete")
    return ok




POST_FIELDS = (
    "bioguide", "name", "handle", "account_type", "date", "url", "text", "topics", "topic_basis",
    "is_repost", "self_repost", "time_utc", "status_id", "original_url", "quoted_text", "quoted_url",
    "link_urls", "is_reply", "repost_time_basis", "card_title", "card_description", "article_text",
    "text_sha256", "quoted_text_sha256",
)


def rendered_post(envelope):
    post = envelope["post"]
    when = post_dt(post)
    if when is None:
        return None
    text = post_text(post)
    quoted, quoted_url = quote_of(post)
    quote = post.get("quote") if isinstance(post.get("quote"), dict) else {}
    links = list(dict.fromkeys(link_urls(post) + link_urls(quote)))
    title, description = card_fields(post)
    article = article_plain(post)
    if article:
        text += "\n\n" + article
    topics = topics_of(text, quoted, url_tokens(links), title, description)
    if "china" in topics and not _CHIPTECH_GATE.search(" || ".join([text, quoted, title, description, article])):
        topics = ["china_general" if t == "china" else t for t in topics]
    author = (post.get("author") or {}).get("screen_name", "")
    status_id = str(post["id"])
    url = post.get("url") or f"https://x.com/{author or 'i/web'}/status/{status_id}"
    match = STATUS_ID.search(url)
    repost = bool(post.get("reposted_by"))
    return dict(bioguide=envelope["bioguide"], name=envelope["member_name"],
                handle="@" + envelope["live_handle"], account_type=envelope["account_type"],
                date=when.astimezone(CHI).date().isoformat(), time_utc=when.strftime("%Y-%m-%dT%H:%M:%SZ"),
                status_id=match[1] if match else status_id, url=url, original_url="", text=text, quoted_text=quoted,
                quoted_url=quoted_url, link_urls=";".join(links), topics=";".join(topics),
                topic_basis="keyword" if topics else "", is_repost="yes" if repost else "no",
                is_reply="yes" if post.get("replying_to") or post.get("replying_to_status") else "no",
                repost_time_basis=envelope.get("repost_time_basis", "original_in_window") if repost else "",
                card_title=title, card_description=description, article_text=article,
                text_sha256=hashlib.sha256(text.encode()).hexdigest(), quoted_text_sha256=hashlib.sha256(quoted.encode()).hexdigest())


def write_tsv(path, fields, records):
    temporary = path.with_suffix(path.suffix + ".part")
    with temporary.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fields, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)
    temporary.replace(path)


def export(work, requested_passes):
    handles = {}
    for account in work:
        handles.setdefault(account["bioguide"], set()).update(
            [account["handle"].lower(), *(h.lower() for h in account["sibling_handles"])])
    seen = set()
    with (ROOT / "posts_all.tsv.part").open("w", encoding="utf-8", newline="") as all_file, (
        ROOT / "posts.tsv.part").open("w", encoding="utf-8", newline="") as topic_file:
        full = csv.DictWriter(all_file, POST_FIELDS, delimiter="\t", lineterminator="\n")
        topic = csv.DictWriter(topic_file, POST_FIELDS, delimiter="\t", lineterminator="\n")
        full.writeheader()
        topic.writeheader()
        for path in sorted(RAW.glob("*/*/*.json")):
            envelope = json.loads(path.read_text(encoding="utf-8"))
            row = rendered_post(envelope)
            if row is None:
                continue
            identity = (row["bioguide"], row["handle"].lower(), row["url"], row["is_repost"])
            if identity in seen:
                continue
            seen.add(identity)
            author = urllib.parse.urlsplit(row["url"]).path.lstrip("/").partition("/")[0].lower()
            row["self_repost"] = "yes" if row["is_repost"] == "yes" and author in handles.get(row["bioguide"], ()) else "no"
            full.writerow(row)
            if row["topics"]:
                topic.writerow(row)
    for name in ("posts", "posts_all"):
        (ROOT / (name + ".tsv.part")).replace(ROOT / (name + ".tsv"))

    attempted = {}
    walks = STATE / "walks.tsv"
    if walks.is_file():
        with walks.open(encoding="utf-8", newline="") as stream:
            for row in csv.DictReader(stream, delimiter="\t"):
                attempted[(row["bioguide"], row["handle"].lower(), row["pass"])] = row["status"]
    account_rows = [
        {"bioguide": row["bioguide"], "handle": "@" + row["handle"], "account_type": row["account_type"],
         "decision": "collected" if any(attempted.get((row["bioguide"], row["handle"].lower(), p)) == "ok"
                                        for p in requested_passes) else "unreachable", **{
            p: attempted.get((row["bioguide"], row["handle"].lower(), p), "not_attempted")
            for p in ("timeline", "replies")}}
        for row in work
    ]
    write_tsv(ROOT / "accounts_register.tsv",
              ("bioguide", "handle", "account_type", "decision", "timeline", "replies"), account_rows)
    coverage = {}
    for row in account_rows:
        coverage.setdefault(row["bioguide"], []).append(all(row[p] == "ok" for p in ("timeline", "replies")))
    with MEMBERS.open(newline="", encoding="utf-8") as handle:
        write_tsv(ROOT / "coverage_members.tsv", ("bioguide", "fully_covered"),
                  (dict(bioguide=r["bioguide"], fully_covered="yes" if coverage.get(r["bioguide"])
                        and all(coverage[r["bioguide"]]) else "no") for r in csv.DictReader(handle)))
    print(f"{len(seen)} posts across {len(work)} account pairs")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--start", required=True, type=date.fromisoformat)
    parser.add_argument("--end", required=True, type=date.fromisoformat, help="Inclusive Chicago date")
    parser.add_argument("--accounts", type=Path, default=DATA / "posts/accounts_register.tsv")
    parser.add_argument("--members", type=Path, default=DATA / "members/posts_roster.csv")
    parser.add_argument("--passes", nargs="+", choices=("timeline", "replies"), default=["timeline", "replies"])
    parser.add_argument("--only-handle", action="append")
    parser.add_argument("--export-only", action="store_true")
    args = parser.parse_args()
    if args.end < args.start:
        parser.error("end precedes start")
    global ROOT, RAW, STATE, LOG, START, END, ACCOUNTS, MEMBERS
    ROOT = args.out.resolve()
    RAW, STATE, LOG = ROOT / "raw", ROOT / "state", ROOT / "collect.log"
    ROOT.mkdir(parents=True, exist_ok=True)
    with acquire_lock():
        START = datetime.combine(args.start, clock_time.min, CHI)
        END = datetime.combine(args.end + timedelta(days=1), clock_time.min, CHI)
        ACCOUNTS, MEMBERS = args.accounts.resolve(), args.members.resolve()
        only = {h.lower().lstrip("@") for h in args.only_handle or []}
        fingerprint = {"start": str(args.start), "end": str(args.end),
                       "accounts": hashlib.sha256(ACCOUNTS.read_bytes()).hexdigest(),
                       "members": hashlib.sha256(MEMBERS.read_bytes()).hexdigest()}
        config = ROOT / "window.json"
        if config.exists() and json.loads(config.read_text()) != fingerprint:
            raise ValueError("Output already holds a different window or roster")
        if not config.exists():
            config.write_text(json.dumps(fingerprint, indent=2) + "\n")
        work = load_worklist(only)
        success = True
        if not args.export_only:
            for kind in dict.fromkeys(args.passes):
                if STOP_REQUESTS.is_set():
                    success = False
                    break
                path = STATE / f"{kind}_done.tsv"
                completed = _done_in(path)
                pending = [m for m in work if f"{m['bioguide']}\t{m['handle'].lower()}" not in completed]
                def one(member):
                    return fetch_one(member, with_replies=(kind == "replies"), done_path=path, walk_pass=kind)
                success &= run_pass(kind.upper(), pending, one)
        # Existing snapshots can include an earlier pilot or both passes from a prior call.
        export(load_worklist(None), ("timeline", "replies"))
    return 0 if success and not STOP_REQUESTS.is_set() else 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, KeyError) as error:
        raise SystemExit(str(error))

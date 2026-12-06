from __future__ import annotations

import csv
import fcntl
import json
import re
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path.cwd()
ACCOUNTS = ROSTER = PRIOR_POSTS = HISTORICAL_RAW = SELECTOR = None
ONLY_HANDLE = None
RAW = ROOT / "raw"
STATE = ROOT / "state"
LOG = ROOT / "collect.log"
DEADLINE = None
SERVICE_STOP = threading.Event()

CHI = ZoneInfo("America/Chicago")
START = datetime(2026, 11, 27, 0, 0, tzinfo=CHI)
OVERLAP_START = datetime(2026, 11, 24, 0, 0, tzinfo=CHI)
END = None  # Loaded from the supplied window before the first request.

API = "https://api.fxtwitter.com"
UA = "research-posts-study/1.0"
WORKERS = 4
RATE_PER_SEC = 1 / 3  # One request every three seconds across all four workers.
MAX_PAGES = 80

_rate_lock = threading.Lock()
_next_slot = 0.0
_log_lock = threading.Lock()


def log(msg: str) -> None:
    line = f"{datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')} {msg}"
    with _log_lock:
        print(line, flush=True)
        with LOG.open("a", encoding="utf-8") as fh:
            fh.write(line + "\n")


def stop_collection():
    SERVICE_STOP.set()
    (STATE / "source_stop").touch()


def time_left() -> float:
    return float("inf") if DEADLINE is None else max(0, DEADLINE - time.time())


def pace() -> bool:
    global _next_slot
    with _rate_lock:
        wait = max(0, _next_slot - time.monotonic())
        if SERVICE_STOP.is_set() or time_left() <= wait:
            return False
        if SERVICE_STOP.wait(wait):
            return False
        _next_slot = time.monotonic() + 1.0 / RATE_PER_SEC + 0.015
        return True


def slow_down(status, retry_after=None) -> None:
    global RATE_PER_SEC, _next_slot
    with _rate_lock:
        RATE_PER_SEC = min(RATE_PER_SEC, 0.5 if status == 429 else 0.8)
        wait = 2.0
        if status == 429:
            wait = 60.0
            if retry_after:
                try:
                    from email.utils import parsedate_to_datetime
                    wait = (float(retry_after) if retry_after.isdigit()
                            else parsedate_to_datetime(retry_after).timestamp() - time.time())
                except (TypeError, ValueError, OverflowError):
                    pass
                wait = max(60.0, wait)
        _next_slot = max(_next_slot, time.monotonic() + wait)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


_opener = urllib.request.build_opener(NoRedirect)
_request_lock = threading.Lock()


def request_result(url, status, message=""):
    parsed = urllib.parse.urlsplit(url)
    with _request_lock, (STATE / "requests.jsonl").open("a", encoding="utf-8") as fh:
        fh.write(json.dumps({
            "utc": datetime.now(timezone.utc).isoformat(),
            "path": parsed.path,
            "with_replies": "with_replies=true" in parsed.query,
            "cursor_page": "cursor=" in parsed.query,
            "status": status,
            "message": message[:240],
        }) + "\n")


def http_json(url: str, tries: int = 1, *, receipt=None):
    """Use only the study API. Back off on transient responses and honor access checks."""
    if not url.startswith(API + "/"):
        raise ValueError("Request outside FxTwitter")
    for attempt in range(tries):
        if not pace():
            return ("access_check" if SERVICE_STOP.is_set() else "deadline"), {}
        started = datetime.now(timezone.utc).isoformat()
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
        def record_response(status, raw, headers):
            if receipt is not None:
                receipt(status, raw, headers, started)
        try:
            with _opener.open(req, timeout=max(1, min(18, time_left()))) as resp:
                raw = resp.read()
                response_code = resp.status
                if (resp.headers.get("cf-mitigated") == "challenge"
                        or ("html" in resp.headers.get("Content-Type", "")
                            and re.search(rb"just a moment|cf-chl-|captcha", raw[:20000], re.I))):
                    stop_collection()
                    record_response("access_check", raw, resp.headers)
                    request_result(url, "access_check")
                    return "access_check", {}
                record_response(response_code, raw, resp.headers)
                try:
                    body = json.loads(raw) if raw else {}
                except (ValueError, UnicodeError):
                    body = {}
            request_result(url, response_code)
            return response_code, body
        except urllib.error.HTTPError as e:
            with e:
                raw = e.read()
            try:
                body = json.loads(raw)
            except (ValueError, UnicodeError):
                body = {"message": raw[:250].decode("utf-8", "replace")}
            code = e.code
            message = str(body.get("message") or body.get("error") or "") if isinstance(body, dict) else ""
            check = re.search(rb"just a moment|cf-chl-|captcha", raw[:20000], re.I)
            if e.headers.get("cf-mitigated") == "challenge" or check:
                stop_collection()
                record_response("access_check", raw, e.headers)
                request_result(url, "access_check", message)
                return "access_check", body
            record_response(code, raw, e.headers)
            request_result(url, code, message)
            if code in (401, 403, 429):
                stop_collection()
                return code, body
            if (code in (408, 500, 502, 503, 504, 404)
                    and "user not found" not in message.lower() and not account_restriction(body)):
                if code != 404 or "/2/profile/" in url:
                    slow_down(code)
                if attempt + 1 < tries:
                    continue
            return code, body
        except (OSError, ValueError) as e:
            message = f"{type(e).__name__}: {e}"
            record_response("transport_error", message.encode(), {})
            request_result(url, "transport_error", message)
            slow_down("transport_error")
            if attempt + 1 >= tries:
                return "transport_error", {"message": message}
    raise RuntimeError("tries must be positive")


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


def in_window(when: datetime | None, start: datetime | None = None) -> bool:
    return when is not None and (START if start is None else start) <= when < END


class RepostPlacer:
    """Newest-first timeline. An old repost between two of the member's own
    in-window posts was made in the window. The two post times are the basis."""

    def __init__(self) -> None:
        self.newer: datetime | None = None
        self.pending: list[dict] = []

    def own_in_window(self, when: datetime) -> list[tuple[dict, datetime, datetime]]:
        found: list[tuple[dict, datetime, datetime]] = []
        if self.newer is not None and when <= self.newer:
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
    if not sid.isascii() or not sid.isdigit():
        return False
    dest = RAW / member["bioguide"] / member["handle"] / f"{sid}.json"
    if dest.is_file() and dest.stat().st_size > 0:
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


def timeline_request(timeline_key: str, cursor: str | None, with_replies: bool) -> str:
    base = f"{API}/2/profile/{urllib.parse.quote(timeline_key, safe=':')}/statuses"
    query = {}
    if with_replies:
        query["with_replies"] = "true"
    if cursor:
        query["cursor"] = cursor
    return base + ("?" + urllib.parse.urlencode(query) if query else "")


def canonical_profile(member: dict) -> tuple[int | str, dict]:
    handle = member["handle"]
    path = STATE / "profiles" / f"{member['bioguide']}_{handle}.response.json"
    if path.is_file():
        saved = json.loads(path.read_text(encoding="utf-8"))
        if saved["status"] == 200:
            return saved["status"], saved["body"]
        if saved["status"] in (401, 403, 429, "access_check"):
            return saved["status"], saved["body"]
    status, body = http_json(f"{API}/{urllib.parse.quote(handle)}")
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps({"status": status, "body": body}, ensure_ascii=False), encoding="utf-8")
    tmp.replace(path)
    return status, body


def account_restriction(body):
    if not isinstance(body, dict):
        return ""
    message = " ".join(str(body.get(key) or "") for key in ("message", "error", "reason"))
    if re.search(r"\bsuspend", message, re.I):
        return "account_suspended"
    if re.search(r"\b(?:private|protect)", message, re.I):
        return "account_private"
    return ""


def fetch_one(member: dict, *, with_replies: bool = False, overlap: bool = False,
              first_page=None, preserve_extension=False, page_request=None,
              prior_empty_first=False, profile_lookup=None) -> dict:
    handle = member["handle"]
    user_id = member["user_id"]
    siblings = {s.lower() for s in member["sibling_handles"]}
    walk_pass = "replies" if with_replies else "timeline"
    floor = OVERLAP_START if overlap else START
    oldest = newest = None
    pages = saved = 0
    extension_crossed = False
    actor_pages = 0
    old_reposts_seen = set()
    dated_reposts = set()
    missing_times = set()

    def finish(status: str, reason: str) -> dict:
        observed_reason = reason
        if overlap:
            record_walk(member, walk_pass + "_overlap", status, reason, oldest, newest, pages, saved)
        if extension_crossed:
            status, reason = "ok", "window_start_reached"
        if status == "ok" or not preserve_extension:
            record_walk(member, walk_pass, status, reason, oldest, newest, pages, saved)
        log(f"WALK {walk_pass} {member['bioguide']} @{handle} status={status} stop={reason} saved={saved} pages={pages}")
        with _log_lock, (STATE / "walk_metrics.jsonl").open("a", encoding="utf-8") as fh:
            fh.write(json.dumps({
                "handle": handle, "pass": walk_pass,
                "old_reposts_unplaced": len(old_reposts_seen - dated_reposts),
                "missing_times": len(missing_times),
            }) + "\n")
        return {"status": status, "reason": reason, "observed_reason": observed_reason,
                "pages": pages, "matched_pages": actor_pages, "saved": saved}

    # Membership and label were settled in the study's register. Use its
    # handle directly, checking attribution in every response as before.
    # Re-query the profile only to distinguish a truly empty account.
    timeline_key = member.setdefault("timeline_key", handle)
    cursor = None
    seen_cursors = set()
    # Separate bounds for the two reporting windows prevent placement across Nov. 27.
    placers = {START: RepostPlacer()}
    if overlap:
        placers[OVERLAP_START] = RepostPlacer()
    while pages < MAX_PAGES:
        url = timeline_request(timeline_key, cursor, with_replies)
        if first_page is not None:
            status, data = first_page
            first_page = None
        elif page_request is not None:
            status, data = page_request(url)
        else:
            status, data = http_json(url, tries=2 if cursor else 1)
        results = data.get("results") if isinstance(data, dict) else None
        restriction = account_restriction(data) if status not in (200, 204) else ""
        if restriction:
            return finish("failed", restriction)
        if (not cursor and status == 404 and user_id and timeline_key == handle
                and member.get("allow_id_route", True)):
            # A missing screen name uses the registered account ID as in the
            # study. Authorization, rate limits and challenges never enter here.
            timeline_key = f"id:{user_id}"
            continue
        if status in (200, 204) and (status == 204 or results == []):
            if page_request is None:
                status2, data2 = http_json(url)
            elif pages == 0 and prior_empty_first:
                status2, data2 = status, data
            else:
                return finish("failed", "empty_page")
            results2 = data2.get("results") if isinstance(data2, dict) else None
            if status2 == 200 and isinstance(results2, list) and results2:
                status, data, results = status2, data2, results2
            elif status2 not in (200, 204):
                return finish("failed", account_restriction(data2) or f"timeline_{status2}")
            else:
                if pages == 0:
                    prof_status, profile = (profile_lookup or canonical_profile)(member)
                    restriction = account_restriction(profile) if prof_status != 200 else ""
                    if restriction or prof_status in (401, 403, 429, "access_check"):
                        return finish("failed", restriction or f"profile_{prof_status}")
                    user = profile.get("user") if isinstance(profile, dict) else None
                    if (prof_status == 200 and isinstance(user, dict)
                            and str(user.get("screen_name") or "").lower() == handle.lower()
                            and user.get("tweets") == 0):
                        return finish("ok", "timeline_end_profile_zero")
                return finish("failed", "empty_page")
        if status != 200 or not isinstance(results, list):
            return finish("failed", f"timeline_{status}" if status != 200 else "invalid_timeline_body")
        pages += 1
        own_times = []
        matched_page = False
        for post in results:
            if not isinstance(post, dict):
                continue
            author = post.get("author") or {}
            reposted = post.get("reposted_by") or {}
            author_name = author.get("screen_name") or ""
            reposted_name = reposted.get("screen_name") or ""
            actor = reposted or author
            actor_name = (actor.get("screen_name") or "").lower()
            is_rename = (actor_name and actor_name not in siblings and user_id
                         and actor_name not in member.get("other_registered_handles", ())
                         and str(actor.get("id") or "") == user_id)
            if actor_name != handle.lower() and not is_rename:
                continue
            matched_page = True
            member["timeline_key"] = timeline_key
            if is_rename and actor_name != handle.lower() and not member.get("reported_rename"):
                member["reported_rename"] = actor_name
                log(f"ACCOUNT @{handle} matched registered account ID at @{actor_name} in {walk_pass}")
            member["live_handle"] = reposted_name or author_name
            when = post_dt(post)
            sid = str(post.get("id") or "")
            if when is None:
                missing_times.add(sid)
                continue
            oldest = when if oldest is None else min(when, oldest)
            newest = when if newest is None else max(when, newest)
            if in_window(when, floor):
                saved += save_post(member, post)
            pinned = bool(post.get("pinned") or post.get("is_pinned"))
            own = not reposted and not pinned
            if own:
                own_times.append(when)
            if reposted and when < START:
                old_reposts_seen.add(sid)
            if with_replies or pinned:
                continue
            for lo, placer in placers.items():
                hi = END if lo == START else START
                if own and lo <= when < hi:
                    for original, newer, older in placer.own_in_window(when):
                        # The API returns the original timestamp. Preserve it in raw;
                        # use only the bounds to assign an in-window calendar date.
                        extra = {
                            "repost_time_basis": "position",
                            "repost_bound_newer_utc": newer.isoformat(),
                            "repost_bound_older_utc": older.isoformat(),
                        }
                        saved += save_post(member, original, extra)
                        if lo == START:
                            dated_reposts.add(str(original.get("id") or ""))
                elif own:
                    placer.own_outside_window()
                elif reposted and when < lo:
                    placer.old_repost(post)
        actor_pages += int(matched_page)
        if pages >= 2 and actor_pages == 0:
            return finish("failed", "unverified_timeline_identity")
        # Preserve the study stop rule. Old originals attached to reposts and
        # pinned posts are excluded from the page's qualifying own timestamps.
        if own_times:
            extension_crossed |= max(own_times) < START
            if max(own_times) < floor:
                return finish("ok", "window_start_reached")
        cursor_data = data.get("cursor")
        cursor = cursor_data.get("bottom") if isinstance(cursor_data, dict) else None
        if not cursor:
            return finish("failed", "no_cursor")
        if cursor in seen_cursors:
            return finish("failed", "repeated_cursor")
        seen_cursors.add(cursor)
    return finish("failed", "max_pages")


def media_items(post: dict) -> list[dict]:
    media = post.get("media") if isinstance(post, dict) else None
    if not isinstance(media, dict):
        return []
    items = media.get("all")
    return [m for m in items if isinstance(m, dict)] if isinstance(items, list) else []


def best_url(item: dict) -> str:
    url = item.get("url") or ""
    if isinstance(url, str) and ".m3u8" not in url.lower():
        return url
    variants = item.get("variants") or []
    mp4s = []
    for variant in variants:
        if not isinstance(variant, dict):
            continue
        vurl = variant.get("url") or ""
        ctype = str(variant.get("content_type") or "")
        if "mp4" in ctype or str(vurl).endswith(".mp4") or ".mp4?" in str(vurl):
            mp4s.append(variant)
    if not mp4s:
        return url if isinstance(url, str) else ""
    mp4s.sort(key=lambda v: v.get("bitrate") or 0, reverse=True)
    return mp4s[0].get("url") or ""


def is_saved_post(path: Path) -> bool:
    """A saved post. Sidecars (.media.json, .parent.json) are not posts."""
    name = path.name
    return name.endswith(".json") and not name.endswith(".media.json") and not name.endswith(".parent.json")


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


def export_row(path: Path, envelope: dict, when: datetime, uncertain_day: bool = False) -> dict:
    """Shape one saved post using the study's topic and export rules."""
    post = envelope["post"]
    local = when.astimezone(CHI)
    text = post_text(post)
    quoted, quoted_url = quote_of(post)
    quote = post.get("quote") if isinstance(post.get("quote"), dict) else {}
    post_links = link_urls(post)
    links = post_links + [u for u in link_urls(quote) if u not in post_links]
    card_title, card_desc = card_fields(post)
    article = article_plain(post)
    # The brief text column stays the exact post. An X Article's body is the
    # rest of what was posted, so it follows the post text, unchanged.
    if article:
        text = text + "\n\n" + article
    topics = topics_of(text, quoted, url_tokens(links), card_title, card_desc)
    # text already includes the article body. The checker also reads article_text
    # on its own, so the same words are in both halves of this blob.
    gate_blob = " || ".join([text, quoted, card_title, card_desc, article])
    if "china" in topics and not _CHIPTECH_GATE.search(gate_blob):
        topics = ["china_general" if item == "china" else item for item in topics]
    repost = bool(post.get("reposted_by"))
    reply = bool(post.get("replying_to") or post.get("replying_to_status"))
    media_urls = [best_url(m) for m in media_items(post)]
    media_urls = [u for u in media_urls if u]
    listed = envelope["queried_handle"]
    live = envelope.get("live_handle") or listed
    handle = "@" + live
    parent_path = path.with_name(path.stem + ".parent.json")
    parent = {}
    if parent_path.is_file():
        try:
            parent = json.loads(parent_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            parent = {}
    parent_text = parent.get("parent_text") or ""
    parent_fetch = parent.get("parent_fetch") or ""
    # A reply with no topic of its own takes the subject of the post it
    # answers. A reply in the member's own thread takes the first post.
    if reply and not repost and not topics:
        hops = int(parent.get("thread_hops") or 0)
        root_text = parent.get("thread_root_text") or ""
        inherited = ""
        basis = ""
        if hops > 1 and root_text:
            inherited = root_text
            basis = "thread"
        elif parent_text:
            inherited = parent_text
            basis = "parent"
        if inherited:
            inherited_topics = topics_of(inherited)
            gate_blob = " || ".join([text, quoted, card_title, card_desc, article, inherited])
            if "china" in inherited_topics and not _CHIPTECH_GATE.search(gate_blob):
                inherited_topics = ["china_general" if item == "china" else item for item in inherited_topics]
            if inherited_topics:
                topics = inherited_topics
                topic_basis_value = basis
            else:
                topic_basis_value = "keyword" if topics else ""
        else:
            topic_basis_value = ""
    else:
        topic_basis_value = "keyword" if topics else ""
    original_url = post.get("url") or ""
    # A pure repost's timeline object carries the original post's URL.
    # member_status_url is the member's own status, confirmed by opening that id.
    actor = (post.get("author") or {}).get("screen_name") or "i"
    url = envelope.get("member_status_url") or original_url or f"https://x.com/{actor}/status/{path.stem}"
    row = {
        "bioguide": envelope["bioguide"],
        "name": envelope["member_name"],
        "handle": handle,
        "account_type": envelope["account_type"],
        "date": local.strftime("%Y-%m-%d") if local else "",
        "time_utc": "" if envelope.get("repost_time_basis") == "position" else when.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "url": url,
        "original_url": original_url if original_url and original_url != url else "",
        "text": text,
        "quoted_text": quoted,
        "quoted_url": quoted_url,
        "link_urls": ";".join(links),
        "topics": ";".join(topics),
        "stance": "",
        "stance_basis": "",
        "card_title": card_title,
        "card_description": card_desc,
        "article_text": article,
        "is_repost": "yes" if repost else "no",
        "repost_time_basis": (
            (envelope.get("repost_time_basis") or "").strip()
            if repost and (envelope.get("repost_time_basis") or "").strip() in ("position", "original_in_window")
            else ("original_in_window" if repost else "")
        ),
        "is_reply": "yes" if reply else "no",
        "topic_basis": topic_basis_value,
        "parent_url": parent.get("parent_url") or "",
        "parent_author": parent.get("parent_author") or "",
        "parent_text": parent_text,
        "parent_fetch": parent_fetch,
        "_queried": listed,
        "likes": post.get("likes") if post.get("likes") is not None else "",
        "reposts": post.get("reposts") if post.get("reposts") is not None else "",
        "replies": post.get("replies") if post.get("replies") is not None else "",
        "quotes": post.get("quotes") if post.get("quotes") is not None else "",
        "bookmarks": post.get("bookmarks") if post.get("bookmarks") is not None else "",
        "views": post.get("views") if post.get("views") is not None else "",
        "lang": post.get("lang") or "",
        "media_urls": ";".join(media_urls),
        "media_files": "",
        "media_types": ";".join(str(m.get("type") or "") for m in media_items(post)),
    }
    return row


def acquire_lock():
    STATE.mkdir(parents=True, exist_ok=True)
    fh = (STATE / "collect.lock").open("a+")
    try:
        fcntl.lockf(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        log("another collect.py holds the lock; exiting")
        sys.exit(1)
    fh.seek(0)
    fh.truncate()
    fh.write(str(__import__("os").getpid()))
    fh.flush()
    return fh


def _parent_fetch_label(status: int, body: dict) -> str:
    message = ""
    if isinstance(body, dict):
        message = str(body.get("message") or body.get("error") or "").lower()
    if "suspend" in message:
        return "suspended"
    if "protect" in message or status in (401, 403):
        return "protected"
    if "delet" in message:
        return "deleted"
    if status == 404 or "not found" in message or "does not exist" in message or "doesn't exist" in message:
        return "not_found"
    return "error"


def _parent_from_post(post: dict) -> dict:
    """Fields for a parent sidecar, taken from a saved or fetched post object."""
    reply_to = post.get("replying_to") if isinstance(post.get("replying_to"), dict) else {}
    author = post.get("author") if isinstance(post.get("author"), dict) else {}
    return {
        "parent_url": str(post.get("url") or ""),
        "parent_author": str(author.get("screen_name") or ""),
        "parent_text": post_text(post),
        "parent_fetch": "ok",
        "next_id": str(reply_to.get("status") or ""),
        "next_author": str(reply_to.get("screen_name") or ""),
        "next_url": str(reply_to.get("url") or ""),
    }


def _write_parent_sidecar(path: Path, payload: dict) -> None:
    dest = path.with_name(path.stem + ".parent.json")
    if dest.is_file() and dest.stat().st_size > 0:
        return
    tmp = dest.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    tmp.replace(dest)

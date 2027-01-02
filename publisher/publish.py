"""Publishing brain.

    python -m publisher.publish check            # test the Buffer connection (posts nothing)
    python -m publisher.publish approve ep001    # schedule Part 1 on YouTube + TikTok
    python -m publisher.publish vote             # after the wait, count A/B and post the winning ending

State for each episode lives in state/<id>.json so every step knows what already happened.
"""
import datetime as dt, json, os, re, sys, urllib.request
from zoneinfo import ZoneInfo

from . import buffer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG = json.load(open(os.path.join(ROOT, "config.json")))
REPO = os.environ.get("GITHUB_REPOSITORY", "ignacioaguirre017/Nicostudio")


def log(msg):
    print(msg, flush=True)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as f:
            f.write(msg + "\n\n")


def state_path(ep):
    return os.path.join(ROOT, "state", f"{ep}.json")


def load_state(ep):
    p = state_path(ep)
    return json.load(open(p)) if os.path.exists(p) else {"id": ep}


def save_state(ep, st):
    os.makedirs(os.path.join(ROOT, "state"), exist_ok=True)
    json.dump(st, open(state_path(ep), "w"), indent=2)


def video_url(ep, name):
    return f"https://github.com/{REPO}/releases/download/{ep}/{name}.mp4"


def _booked():
    """Times already taken by approved stories: {date: {"two_part": bool, "times": set of HH:MM}}."""
    tz = ZoneInfo(CONFIG["timezone"])
    days = {}
    d = os.path.join(ROOT, "state")
    for f in os.listdir(d) if os.path.isdir(d) else []:
        if not f.endswith(".json") or f == "youtube.json":
            continue
        st = json.load(open(os.path.join(d, f)))
        due = (st.get("part1") or {}).get("due")
        if not due or (st.get("part1") or {}).get("extra"):
            continue
        t = dt.datetime.strptime(due, "%Y-%m-%dT%H:%M:%S.000Z").replace(tzinfo=dt.timezone.utc).astimezone(tz)
        day = days.setdefault(t.date(), {"two_part": False, "times": set()})
        day["times"].add(t.strftime("%H:%M"))
        if not (st.get("ending") or {}).get("single"):
            day["two_part"] = True
    return days


def next_slot(two_part=False, now=None):
    """First free posting time (local slots from config, at least 30 min away). Returns UTC ISO.
    config "week" says which days are for two-part stories, complete stories, or nothing.
    A two-part story takes a whole day (Part 1 at the first slot, ending later that day);
    other days can hold one complete story per slot ("single_slots", e.g. 10 AM and 5 PM)."""
    tz = ZoneInfo(CONFIG["timezone"])
    now = now or dt.datetime.now(tz)
    booked = _booked()
    slots = CONFIG["slots"]
    for add in range(60):
        day = (now + dt.timedelta(days=add)).date()
        kind = CONFIG.get("week", {}).get(day.strftime("%A").lower(), "any")
        if kind == "off" or (kind == "two_part" and not two_part) or (kind == "single" and two_part):
            continue
        info = booked.get(day, {"two_part": False, "times": set()})
        if info["two_part"]:
            continue
        options = slots[:1] if two_part else CONFIG.get("single_slots", slots)
        if two_part and info["times"]:
            continue
        for hm in options:
            if hm in info["times"]:
                continue
            hh, mm = map(int, hm.split(":"))
            slot = dt.datetime(day.year, day.month, day.day, hh, mm, tzinfo=tz)
            if slot >= now + dt.timedelta(minutes=30):
                return slot.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    raise RuntimeError("No free slot in the next 60 days")


def ending_time(st, due):
    """When the ending goes out: fixed in the state when Part 1 was approved, else Part 1 + delay."""
    if st.get("ending_at"):
        return dt.datetime.strptime(st["ending_at"], "%Y-%m-%dT%H:%M:%S.000Z").replace(tzinfo=dt.timezone.utc)
    return due + dt.timedelta(hours=CONFIG["ending_delay_hours"])


def video_meta(ep, story, name):
    """Title/description: meta/<ep>.json if present (editable without re-rendering), else the story.
    complete_A / complete_B (YouTube's one-piece version of a two-part story) fall back to Part 1's hook."""
    p = os.path.join(ROOT, "meta", f"{ep}.json")
    meta = json.load(open(p)) if os.path.exists(p) else {}
    if meta.get(name):
        return meta[name]
    if name.startswith("complete_"):
        p1 = meta.get("part1") or story["videos"]["part1"]
        title = re.sub(r"\s*\(Part 1\)\s*$", "", p1["title"]).strip() + " (Full story)"
        hook = re.split(r"\s+A:", p1["description"])[0].strip()
        return {"title": title[:95], "description": f"{hook} Follow for more. #horrorstory #scary #animation"}
    return story["videos"][name]


def youtube_time(day_local):
    """Wanted YouTube time on a given local date (then pushed later if Buffer's 24 h limit needs it)."""
    hh, mm = map(int, CONFIG["youtube"]["time"].split(":"))
    tz = ZoneInfo(CONFIG["timezone"])
    return dt.datetime(day_local.year, day_local.month, day_local.day, hh, mm, tzinfo=tz).astimezone(dt.timezone.utc)


FMT = "%Y-%m-%dT%H:%M:%S.000Z"
YT_LIMIT = 1  # Buffer free plan (Dec 2026): at most 1 YouTube Short per channel in any 24 hours
YT_WINDOW = dt.timedelta(hours=24, minutes=15)  # 24 h + margin (Buffer sends a few minutes late)


def _p(t):
    return dt.datetime.strptime(t, FMT).replace(tzinfo=dt.timezone.utc)


def _yt_times(skip=None):
    """Every YouTube post time we know of (sent or scheduled), from state/."""
    out = []
    sdir = os.path.join(ROOT, "state")
    for fn in sorted(os.listdir(sdir)) if os.path.isdir(sdir) else []:
        if not fn.endswith(".json") or fn == "youtube.json":
            continue
        st = json.load(open(os.path.join(sdir, fn)))
        for part in ("part1", "ending"):
            blk = st.get(part) or {}
            if (fn[:-5], part) == skip or "youtube" not in (blk.get("posts") or {}):
                continue
            t = blk.get("youtube_due") or blk.get("due") or blk.get("at")
            if t:
                try:
                    out.append(_p(t) if t.endswith("Z") else dt.datetime.fromisoformat(t))
                except ValueError:
                    pass
    return out


YT_LOG = os.path.join(ROOT, "state", "youtube.json")


def yt_log():
    return json.load(open(YT_LOG)) if os.path.exists(YT_LOG) else {}


def yt_slot(want, skip=None):
    """Earliest time >= want that keeps every 24 h window at <= 2 YouTube posts (Buffer free-plan limit)."""
    times = _yt_times(skip) + [_p(e["due"]) for e in yt_log().values() if e.get("due")]
    c = want
    for _ in range(2000):
        allt = sorted(times + [c])
        # only windows that contain the new post matter (old history is what it is)
        if all(sum(1 for u in allt if e <= u < e + YT_WINDOW) <= YT_LIMIT
               for e in allt + [c - YT_WINDOW + dt.timedelta(seconds=1)] if e <= c < e + YT_WINDOW):
            return c
        c += dt.timedelta(minutes=5)
    return c


def post_everywhere(ep, video_name, meta, due_at=None, part=None, only=None, yt_want=None):
    """Upload once, post to every channel. YouTube may be pushed a little later than due_at so it never
    breaks Buffer's 1-per-24h YouTube limit (TikTok keeps the exact time). Returns the post ids; the
    YouTube time actually used is returned under 'youtube_due'."""
    org = buffer.organization_id()
    chans = buffer.channel_ids(org)
    asset = buffer.upload_video(video_url(ep, video_name), f"{ep}_{video_name}.mp4", org)
    posts = {}
    now = dt.datetime.now(dt.timezone.utc)
    for service in ("youtube", "tiktok"):
        if only and service != only:
            continue
        if service not in chans:
            log(f"⚠️ {service} is not connected in Buffer, skipped")
            continue
        when = due_at
        if service == "youtube":
            want = yt_want or (_p(due_at) if due_at else now)
            due_at = due_at or (want.strftime(FMT) if want > now + dt.timedelta(minutes=2) else None)
            slot = yt_slot(want, skip=(ep, part) if part else None)
            if slot > want + dt.timedelta(minutes=1) or due_at:
                when = slot.strftime(FMT) if slot > now + dt.timedelta(minutes=2) else None
            posts["youtube_due"] = (slot if when else now).strftime(FMT)
            if slot > want + dt.timedelta(minutes=1):
                log(f"⏳ YouTube moved to {slot.astimezone(ZoneInfo(CONFIG['timezone'])).strftime('%I:%M %p')} "
                    f"(Buffer free plan allows 1 YouTube post per 24 h)")
        try:
            p = buffer.create_video_post(chans[service], service, asset, meta["description"], meta["title"],
                                         due_at=when, ai_label=CONFIG["ai_label"].get(service, False))
        except Exception as e:  # one network refusing must never stop the others
            log(f"⚠️ {service} refused this post: {e}")
            posts.pop("youtube_due", None) if service == "youtube" else None
            continue
        posts[service] = p["id"]
        log(f"✅ {video_name} → {service} ({'scheduled ' + when if when else 'posting now'})")
    return posts


def cmd_retry(ep, part, service):
    """Re-post one failed post (e.g. YouTube refused by the daily limit) at the earliest allowed time."""
    st = load_state(ep)
    blk = st[part]
    story = json.load(open(os.path.join(ROOT, "stories", f"{ep}.json")))
    if part == "part1":
        name = "part1" if "part1" in story["videos"] else "full"
    else:
        name = "end" + blk["winner"]
    new = post_everywhere(ep, name, video_meta(ep, story, name), part=part, only=service)
    blk["posts"][service] = new[service]
    if "youtube_due" in new:
        blk["youtube_due"] = new["youtube_due"]
    save_state(ep, st)


def cmd_check():
    org = buffer.organization_id()
    log(f"Buffer organization: {org}")
    for ch in buffer.channels(org):
        log(f"- {ch['service']}: {ch.get('displayName') or ch['name']} (paused: {ch['isQueuePaused']})")


def cmd_approve(ep):
    st = load_state(ep)
    if st.get("part1"):
        log(f"{ep} was already approved; nothing to do.")
        return
    story = json.load(open(os.path.join(ROOT, "stories", f"{ep}.json")))
    due = next_slot(two_part="part1" in story["videos"])
    local = dt.datetime.strptime(due, "%Y-%m-%dT%H:%M:%S.000Z").replace(tzinfo=dt.timezone.utc) \
        .astimezone(ZoneInfo(CONFIG["timezone"])).strftime("%A %I:%M %p")
    tz = ZoneInfo(CONFIG["timezone"])
    day = _p(due).astimezone(tz)
    if "part1" in story["videos"]:  # two-part story with an A/B vote: Part 1 on TikTok now; YouTube later
        posts = post_everywhere(ep, "part1", video_meta(ep, story, "part1"), due_at=due, part="part1", only="tiktok")
        posts.pop("youtube_due", None)
        end_at = (dt.datetime.strptime(due, "%Y-%m-%dT%H:%M:%S.000Z") + dt.timedelta(hours=CONFIG["ending_delay_hours"])) \
            .strftime("%Y-%m-%dT%H:%M:%S.000Z")
        st.update(title=story["title"], choice=story.get("choice", {}), part1={"due": due, "posts": posts},
                  ending_at=end_at)
        save_state(ep, st)
        log(f"📅 {ep} Part 1 scheduled for {local} on TikTok. Reply /ending A or /ending B before the ending goes "
            f"out at {_p(end_at).astimezone(tz).strftime('%I:%M %p')}. YouTube gets it on its own schedule.")
    else:  # complete story in one video; YouTube only takes the 5 PM story of the day (1 per 24 h)
        posts = post_everywhere(ep, "full", video_meta(ep, story, "full"), due_at=due, part="part1", only="tiktok")
        yd = posts.pop("youtube_due", None)
        st.update(title=story["title"], part1={"due": due, "posts": posts, **({"youtube_due": yd} if yd else {})},
                  ending={"winner": None, "single": True})
        save_state(ep, st)
        log(f"📅 {ep} scheduled for {local} on TikTok. If it does well there, it can be picked for YouTube.")


def count_votes(youtube_post_id):
    """Count comments that vote A or B on the YouTube Part 1."""
    key = os.environ.get("YOUTUBE_API_KEY")
    if not key or not youtube_post_id:
        return None
    info = buffer.post_link(youtube_post_id)
    link = info.get("externalLink") or ""
    m = re.search(r"(?:shorts/|v=|youtu\.be/)([\w-]{11})", link)
    if not m:
        return None
    url = (f"https://www.googleapis.com/youtube/v3/commentThreads?part=snippet&maxResults=100"
           f"&videoId={m.group(1)}&key={key}&textFormat=plainText")
    votes = {"A": 0, "B": 0}
    with urllib.request.urlopen(url, timeout=60) as r:
        data = json.loads(r.read())
    for item in data.get("items", []):
        text = item["snippet"]["topLevelComment"]["snippet"]["textDisplay"].upper()
        a, b = bool(re.search(r"\bA\b", text)), bool(re.search(r"\bB\b", text))
        if a != b:
            votes["A" if a else "B"] += 1
    return votes


def cmd_vote():
    now = dt.datetime.now(dt.timezone.utc)
    sdir = os.path.join(ROOT, "state")
    for fn in sorted(os.listdir(sdir)) if os.path.isdir(sdir) else []:
        ep = fn[:-5]
        st = load_state(ep)
        if not st.get("part1") or st.get("ending"):
            continue
        due = dt.datetime.strptime(st["part1"]["due"], "%Y-%m-%dT%H:%M:%S.000Z").replace(tzinfo=dt.timezone.utc)
        if now < ending_time(st, due):
            continue
        forced = st.get("forced_ending")
        votes = None
        try:
            votes = count_votes(st["part1"]["posts"].get("youtube"))
        except Exception as e:  # never block the ending because of the vote count
            log(f"⚠️ Could not count votes: {e}")
        default = st.get("choice", {}).get("default", "B")
        if forced in ("A", "B"):
            winner = forced
        elif votes and votes["A"] != votes["B"]:
            winner = "A" if votes["A"] > votes["B"] else "B"
        else:
            winner = default
        log(f"🗳️ {ep}: votes {votes} → ending {winner}")
        story = json.load(open(os.path.join(ROOT, "stories", f"{ep}.json")))
        posts = _post_ending(ep, story, winner, None, now)
        yd = posts.pop("youtube_due", None)
        st["ending"] = {"winner": winner, "votes": votes, "posts": posts, "at": now.strftime(FMT), "youtube_due": yd}
        save_state(ep, st)


def cmd_status():
    """Print what Buffer says about the posts of the most recent stories (read-only; diagnoses failed posts)."""
    from publisher import buffer
    def fields(tname):
        r = buffer.gql('query($n: String!) { __type(name: $n) { fields { name type { name kind ofType { name kind } } } } }',
                       {"n": tname})["__type"]
        return {f["name"]: (f["type"]["name"] or (f["type"]["ofType"] or {}).get("name")) for f in (r or {}).get("fields", [])}
    pf = fields("Post")
    print("Post fields:", ", ".join(sorted(pf)))
    extra = []
    for name, tn in pf.items():
        if any(k in name.lower() for k in ("error", "fail", "reason", "notice")):
            sub = fields(tn) if tn else {}
            extra.append(name + (" { " + " ".join(n for n in sub if sub[n] in ("String", "Int", "Boolean", "DateTime")
                                                  or not sub[n]) + " }" if sub else ""))
    q = "query($i: PostId!) { post(input: {id: $i}) { id status dueAt sentAt externalLink " + " ".join(extra) + " } }"
    d = os.path.join(ROOT, "state")
    for f in sorted(x for x in os.listdir(d) if x.endswith(".json") and x != "youtube.json")[-int(sys.argv[2] if len(sys.argv) > 2 else 3):]:
        st = json.load(open(os.path.join(d, f)))
        for part in ("part1", "ending"):
            for svc, pid in ((st.get(part) or {}).get("posts") or {}).items():
                if svc.endswith("_due"):
                    continue
                try:
                    r = buffer.gql(q, {"i": pid})["post"]
                except Exception as e:  # noqa
                    r = f"query failed: {e}"
                print(f"{f[:-5]} {part} {svc}: {r}")


def _states():
    d = os.path.join(ROOT, "state")
    for f in sorted(os.listdir(d)):
        if f.endswith(".json") and f != "youtube.json":
            yield f[:-5], json.load(open(os.path.join(d, f)))


def _tiktok_score(pids):
    """How well posts did on TikTok: reach (log of views) + quality (likes, comments x2, shares x3 per view)."""
    import math
    tot = {"views": 0.0, "likes": 0.0, "comments": 0.0, "shares": 0.0}
    for pid in pids:
        r = buffer.gql("query($i: PostId!) { post(input: {id: $i}) { status metrics { name type value } } }",
                       {"i": pid})["post"]
        for m in r.get("metrics") or []:
            key = (m.get("type") or m.get("name") or "").lower()
            if "reaction" in key:  # Buffer's name for likes on some networks
                key = "like"
            for k in tot:
                if k.rstrip("s") in key:
                    tot[k] += m["value"] or 0
    v = tot["views"]
    score = math.log10(1 + v) + 10 * (tot["likes"] + 2 * tot["comments"] + 3 * tot["shares"]) / max(v, 50)
    return score, tot


def cmd_metrics():
    """Once a day: save the real numbers of every post in metrics.json, so the writer can learn what works."""
    path = os.path.join(ROOT, "metrics.json")
    old = json.load(open(path)) if os.path.exists(path) else {}
    today = dt.datetime.now(ZoneInfo(CONFIG["timezone"])).date().isoformat()
    if old.get("updated") == today:
        return
    eps = old.get("episodes", {})
    for ep, st in _states():
        rec = {"title": st.get("title")}
        for part in ("part1", "ending"):
            for svc, pid in ((st.get(part) or {}).get("posts") or {}).items():
                if svc not in ("tiktok", "youtube"):
                    continue
                try:
                    r = buffer.gql("query($i: PostId!) { post(input: {id: $i}) { status metrics { name type value } } }",
                                   {"i": pid})["post"]
                    rec[f"{part}_{svc}"] = {(m.get("type") or m.get("name")): m["value"] for m in r.get("metrics") or []}
                except Exception as e:  # noqa
                    print(f"metrics {ep} {part} {svc}: {e}")
        eps[ep] = {**eps.get(ep, {}), **rec}
    json.dump({"updated": today, "episodes": eps}, open(path, "w"), indent=1)
    print(json.dumps(eps))


def _yt_meta(ep, story, name):
    m = dict(video_meta(ep, story, "part1" if name == "part1_yt" else name))
    d = m["description"]
    if name in ("part1", "part1_yt"):
        d = re.sub(r"Comment A or B", "What would you do?", d)
    d = re.sub(r"^You chose ([AB])\.", r"Ending \1.", d)
    m["description"] = d
    return m


def _exists(ep, name):
    try:
        req = urllib.request.Request(video_url(ep, name), method="HEAD")
        urllib.request.urlopen(req, timeout=30)
        return True
    except Exception:  # noqa
        return False


def cmd_youtube():
    """Once a day: choose what YouTube gets (config youtube.plan) and schedule it around 10 AM."""
    tz = ZoneInfo(CONFIG["timezone"])
    now_l = dt.datetime.now(tz)
    today = now_l.date()
    ylog = yt_log()
    if today.isoformat() in ylog:
        return
    plan = CONFIG["youtube"]["plan"].get(today.strftime("%A").lower(), {"type": "off"})
    if plan["type"] == "off" or now_l.strftime("%H:%M") < CONFIG["youtube"]["decide_from"]:
        return
    def day_of(st):
        due = (st.get("part1") or {}).get("due")
        return _p(due).astimezone(tz).date() if due else None
    pick = None
    if plan["type"] in ("part1", "ending"):
        src = today + dt.timedelta(days=plan["src"])
        for ep, st in _states():
            if day_of(st) == src and not (st.get("ending") or {}).get("single") and "tiktok" in st["part1"]["posts"]:
                if plan["type"] == "part1":
                    pick = (ep, "part1_yt" if _exists(ep, "part1_yt") else "part1", "Part 1")
                elif (st.get("ending") or {}).get("winner"):
                    w = st["ending"]["winner"]
                    pick = (ep, "end" + w, f"ending {w}")
                else:
                    log(f"YouTube: waiting for the ending of {ep} to be decided.")
                    return
    else:  # best of TikTok
        days = {today + dt.timedelta(days=k) for k in plan["from"]}
        cands = []
        for ep, st in _states():
            if day_of(st) not in days or (st.get("part1") or {}).get("extra"):
                continue
            ids = [v for k, v in (st["part1"].get("posts") or {}).items() if k == "tiktok"]
            single = (st.get("ending") or {}).get("single")
            if not single:
                w = (st.get("ending") or {}).get("winner")
                if not w or not _exists(ep, "complete_" + w):
                    continue
                ids += [v for k, v in (st["ending"].get("posts") or {}).items() if k == "tiktok"]
            if not ids:
                continue
            sc, tot = _tiktok_score(ids)
            log(f"YouTube candidate {ep}: score {sc:.2f} ({int(tot['views'])} views, {int(tot['likes'])} likes, "
                f"{int(tot['comments'])} comments, {int(tot['shares'])} shares)")
            cands.append((sc, ep, "full" if single else "complete_" + st["ending"]["winner"]))
        if cands:
            sc, ep, name = max(cands)
            pick = (ep, name, "best on TikTok")
    if not pick:
        log("YouTube: nothing to post today.")
        ylog[today.isoformat()] = {"skipped": True}
        json.dump(ylog, open(YT_LOG, "w"), indent=2)
        return
    ep, name, why = pick
    story = json.load(open(os.path.join(ROOT, "stories", f"{ep}.json")))
    hh, mm = map(int, CONFIG["youtube"]["time"].split(":"))
    want = max(dt.datetime(today.year, today.month, today.day, hh, mm, tzinfo=tz).astimezone(dt.timezone.utc),
               dt.datetime.now(dt.timezone.utc) + dt.timedelta(minutes=3))
    posts = post_everywhere(ep, name, _yt_meta(ep, story, name), only="youtube", yt_want=want)
    if "youtube" not in posts:
        return  # refused; try again next hour
    ylog[today.isoformat()] = {"ep": ep, "video": name, "why": why, "post": posts["youtube"],
                               "due": posts.get("youtube_due")}
    json.dump(ylog, open(YT_LOG, "w"), indent=2)
    log(f"▶️ YouTube today: {ep} {name} ({why}) at "
        f"{_p(posts['youtube_due']).astimezone(tz).strftime('%I:%M %p')}.")


def cmd_post_now(ep):
    """Owner-approved catch-up: a complete story goes out on TikTok right now and on YouTube at the first
    time Buffer's 24 h limit allows, without taking any of the regular slots."""
    st = load_state(ep)
    if st.get("part1"):
        log(f"{ep} is already scheduled; nothing to do.")
        return
    story = json.load(open(os.path.join(ROOT, "stories", f"{ep}.json")))
    now = dt.datetime.now(dt.timezone.utc)
    posts = post_everywhere(ep, "full", video_meta(ep, story, "full"), part="part1", only="tiktok",
                            due_at=(now + dt.timedelta(minutes=3)).strftime(FMT))
    yd = posts.pop("youtube_due", None)
    st.update(title=story["title"], part1={"due": now.strftime(FMT), "posts": posts, "youtube_due": yd, "extra": True},
              ending={"winner": None, "single": True})
    save_state(ep, st)
    when = _p(yd).astimezone(ZoneInfo(CONFIG["timezone"])).strftime("%A %I:%M %p") if yd else "-"
    log(f"🚀 {ep} posting now on TikTok; YouTube at {when}.")


def cmd_cancel(ep, part, service):
    """Delete one still-scheduled post from Buffer (never touches a post that already went out)."""
    st = load_state(ep)
    blk = st[part]
    pid = blk["posts"].get(service)
    info = buffer.gql("query($i: PostId!) { post(input: {id: $i}) { id status } }", {"i": pid})["post"]
    if info["status"] != "scheduled":
        log(f"⚠️ {ep} {part} {service} is '{info['status']}', not scheduled; left alone.")
        return
    buffer.gql("mutation($i: PostId!) { deletePost(input: {id: $i}) { __typename } }", {"i": pid})
    blk["posts"].pop(service)
    blk.pop(f"{service}_due", None)
    save_state(ep, st)
    log(f"🗑️ Cancelled the scheduled {service} post of {ep} {part}.")


def cmd_typeinfo(name, sample=None):
    t = buffer.gql('query($n: String!) { __type(name: $n) { kind fields { name type { name kind ofType { name kind ofType { name } } } } } }',
                   {"n": name})["__type"]
    print(name, json.dumps(t)[:3000])
    if sample:
        r = buffer.gql("query($i: PostId!) { post(input: {id: $i}) { id metricsUpdatedAt metrics { __typename } } }", {"i": sample})
        print("sample", r)


def cmd_mutations():
    r = buffer.gql('{ __schema { mutationType { fields { name args { name type { name kind ofType { name } } } } } } }')
    for f in r["__schema"]["mutationType"]["fields"]:
        if any(k in f["name"].lower() for k in ("delete", "remove", "post")):
            print(f["name"], [(a["name"], a["type"]["name"] or (a["type"]["ofType"] or {}).get("name")) for a in f["args"]])
    for tn in ("DeletePostInput",):
        t = buffer.gql('query($n: String!) { __type(name: $n) { inputFields { name type { name kind ofType { name } } } } }',
                       {"n": tn})["__type"]
        print(tn, t)


def cmd_sync():
    """Make Buffer match the Part 1 times saved in state/ (used when a time is changed)."""
    now = dt.datetime.now(dt.timezone.utc)
    sdir = os.path.join(ROOT, "state")
    for fn in sorted(os.listdir(sdir)) if os.path.isdir(sdir) else []:
        if not fn.endswith(".json") or fn == "youtube.json":
            continue
        st = load_state(fn[:-5])
        p1 = st.get("part1")
        ending = st.get("ending") or {}
        if not p1 or (ending and not ending.get("single")):
            continue
        due = dt.datetime.strptime(p1["due"], "%Y-%m-%dT%H:%M:%S.000Z").replace(tzinfo=dt.timezone.utc)
        if due <= now:
            continue
        for service, pid in p1["posts"].items():
            post = buffer.reschedule(pid, p1.get("youtube_due", p1["due"]) if service == "youtube" else p1["due"])
            log(f"🕔 {st['id']} Part 1 on {service} now due {post.get('dueAt')}")


def _post_ending(ep, story, letter, due_at, at):
    """Ending video on TikTok at the ending time (YouTube picks it up the next day, see cmd_youtube)."""
    posts = post_everywhere(ep, "end" + letter, video_meta(ep, story, "end" + letter), due_at=due_at, part="ending",
                            only="tiktok")
    posts.pop("youtube_due", None)
    return posts


def cmd_ending(ep, letter):
    letter = letter.upper()
    if letter not in ("A", "B"):
        raise ValueError("Use /ending A or /ending B")
    st = load_state(ep)
    if st.get("ending"):
        log(f"The ending for {ep} was already posted ({st['ending']['winner']}).")
        return
    st["forced_ending"] = letter
    save_state(ep, st)
    if not st.get("part1"):
        log(f"👍 Got it: {ep} will end with **{letter}**.")
        return
    # Schedule the chosen ending in Buffer right away, at the exact ending time.
    now = dt.datetime.now(dt.timezone.utc)
    due = dt.datetime.strptime(st["part1"]["due"], "%Y-%m-%dT%H:%M:%S.000Z").replace(tzinfo=dt.timezone.utc)
    at = ending_time(st, due)
    due_at = at.strftime("%Y-%m-%dT%H:%M:%S.000Z") if at > now + dt.timedelta(minutes=5) else None
    story = json.load(open(os.path.join(ROOT, "stories", f"{ep}.json")))
    name = "end" + letter
    posts = _post_ending(ep, story, letter, due_at, at)
    yd = posts.pop("youtube_due", None)
    st["ending"] = {"winner": letter, "votes": None, "posts": posts, "at": due_at or now.strftime(FMT), "youtube_due": yd}
    save_state(ep, st)
    local = at.astimezone(ZoneInfo(CONFIG["timezone"])).strftime("%I:%M %p")
    log(f"👍 Ending **{letter}** for {ep} " + (f"scheduled for {local}." if due_at else "is posting now."))


def main():
    cmd = sys.argv[1]
    if cmd == "check":
        cmd_check()
    elif cmd == "approve":
        cmd_approve(sys.argv[2])
    elif cmd == "vote":
        cmd_vote()
    elif cmd == "retry":
        cmd_retry(sys.argv[2], sys.argv[3], sys.argv[4])
    elif cmd == "youtube":
        cmd_youtube()
    elif cmd == "post_now":
        cmd_post_now(sys.argv[2])
    elif cmd == "cancel":
        cmd_cancel(sys.argv[2], sys.argv[3], sys.argv[4])
    elif cmd == "typeinfo":
        cmd_typeinfo(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
    elif cmd == "mutations":
        cmd_mutations()
    elif cmd == "status":
        cmd_status()
    elif cmd == "metrics":
        cmd_metrics()
    elif cmd == "sync":
        cmd_sync()
    elif cmd == "ending":
        cmd_ending(sys.argv[2], sys.argv[3])


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        msg = f"{type(e).__name__}: {e}"
        print(f"::error title=Publisher failed::{msg[:900]}")
        log(f"❌ {msg}")
        sys.exit(1)

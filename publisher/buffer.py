"""Tiny client for Buffer's API (https://developers.buffer.com) — v2.

Uses the personal key stored in the BUFFER_API_KEY secret.
"""
import json, os, time, urllib.request, urllib.error

GRAPHQL = "https://api.buffer.com"
UPLOAD_URL = "https://uploads.buffer.com/uploads/url"


class BufferError(RuntimeError):
    pass


def _req(url, body, extra_headers=None):
    key = (os.environ.get("BUFFER_API_KEY") or "").strip()
    if not key:
        raise BufferError("BUFFER_API_KEY is not set")
    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    headers.update(extra_headers or {})
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.status, json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        raise BufferError(f"HTTP {e.code} from {url}: {e.read().decode()[:500]}")


def gql(query, variables=None):
    status, data = _req(GRAPHQL, {"query": query, "variables": variables or {}})
    if data.get("errors"):
        raise BufferError(json.dumps(data["errors"])[:800])
    return data["data"]


def organization_id():
    d = gql("query { account { organizations { id name } } }")
    orgs = d["account"]["organizations"]
    if not orgs:
        raise BufferError("No Buffer organization found")
    return orgs[0]["id"]


def channels(org_id):
    d = gql("query($o: OrganizationId!) { channels(input: {organizationId: $o}) { id name displayName service isQueuePaused } }",
            {"o": org_id})
    return d["channels"]


def channel_ids(org_id):
    """{'youtube': id, 'tiktok': id} for the connected channels."""
    out = {}
    for ch in channels(org_id):
        out.setdefault(ch["service"].lower(), ch["id"])
    return out


def upload_video(url, name, org_id):
    """Ask Buffer to fetch a public video URL; returns a ready asset id."""
    status, body = _req(UPLOAD_URL, {"url": url, "metadata": {"name": name, "organizationId": org_id}},
                        {"Prefer": "wait=30"})
    asset = body.get("id")
    if not asset:
        raise BufferError(f"Upload failed: {body}")
    wait = 5
    for _ in range(20):
        if body.get("status") == "ready":
            return asset
        if body.get("status") == "failed":
            raise BufferError(f"Buffer could not process {name}")
        time.sleep(wait)
        wait = min(60, wait * 2)
        d = gql("query($o: OrganizationId!, $i: [AssetId!]!) { assets(input: {organizationId: $o, ids: $i}) "
                "{ edges { node { id status } } } }", {"o": org_id, "i": [asset]})
        edges = d["assets"]["edges"]
        body = edges[0]["node"] if edges else body
    raise BufferError(f"Asset {asset} never became ready")


CREATE = """
mutation($input: CreatePostInput!) {
  createPost(input: $input) {
    ... on PostActionSuccess { post { id status dueAt } }
    ... on MutationError { message }
  }
}"""


def create_video_post(channel_id, service, asset_id, text, title, due_at=None, ai_label=False):
    meta = {}
    if service == "youtube":
        meta["youtube"] = {"title": title[:100], "privacy": "public", "madeForKids": False,
                           "notifySubscribers": True, "categoryId": "24", "isAiGenerated": ai_label}
    elif service == "tiktok":
        meta["tiktok"] = {"title": title[:90], "isAiGenerated": ai_label}
    inp = {"channelId": channel_id, "text": text, "schedulingType": "automatic",
           "assets": [{"video": {"id": asset_id}}], "metadata": meta}
    if due_at:
        inp.update(mode="customScheduled", dueAt=due_at)
    else:
        inp.update(mode="shareNow")
    d = gql(CREATE, {"input": inp})["createPost"]
    if "post" not in d:
        raise BufferError(f"{service}: {d.get('message')}")
    return d["post"]


def post_link(post_id):
    d = gql("query($i: PostId!) { post(input: {id: $i}) { id status externalLink sentAt } }", {"i": post_id})
    return d["post"]


EDIT = """
mutation($input: EditPostInput!) {
  editPost(input: $input) {
    __typename
    ... on PostActionSuccess { post { id status dueAt } }
    ... on MutationError { message }
  }
}"""


def reschedule(post_id, due_at):
    d = gql(EDIT, {"input": {"id": post_id, "mode": "customScheduled", "dueAt": due_at}})["editPost"]
    if "post" not in d:
        raise BufferError(d.get("message") or str(d))
    return d["post"]

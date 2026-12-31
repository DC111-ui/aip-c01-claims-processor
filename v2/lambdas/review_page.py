"""Review page: a Lambda function URL where the reviewer decides the claims the workflow sent for review.

The HumanReview state waits on a Step Functions task token. review_start stores the token and the
masked review input in the ledger table. This page lists the waiting reviews, shows one claim, and
sends the reviewer's decision with SendTaskSuccess.

Sign-in uses Amazon Cognito managed login (authorization code flow). The page keeps the Cognito
access token in an HttpOnly cookie and checks it on every request with GetUser, then checks that
the user is in the reviewer group. Decisions are POSTs that must come from the page's own origin.

Routes: GET /  ·  GET /review?id=  ·  POST /review  ·  GET /login  ·  GET /callback  ·  GET /logout
"""

from __future__ import annotations

import base64
import html
import json
import os
import secrets
import time
import urllib.parse
import urllib.request
from typing import Any

import boto3
from botocore.exceptions import ClientError

from claims_v2.store import RunStore, now_iso

ENV = os.environ
DECISIONS = {"approve": "Approve the claim", "decline": "Decline the claim",
             "request_info": "Request more information"}
SESSION_COOKIE, STATE_COOKIE = "rv_session", "rv_state"
_cache: dict[str, Any] = {}
_users: dict[str, tuple[float, dict[str, Any]]] = {}


def aws(name: str) -> Any:
    if name not in _cache:
        _cache[name] = boto3.client(name)
    return _cache[name]


def store() -> RunStore:
    if "store" not in _cache:
        table = boto3.resource("dynamodb").Table(ENV["LEDGER_TABLE"])
        _cache["store"] = RunStore(aws("s3"), table, ENV["CLAIMS_BUCKET"])
    return _cache["store"]


def app_client() -> dict[str, str]:
    """The Cognito app client. Looked up by name, because the client's callback URL is this
    function's URL and the template cannot also pass the client to the function."""
    if "app_client" not in _cache:
        idp, pool = aws("cognito-idp"), ENV["USER_POOL_ID"]
        clients = idp.list_user_pool_clients(UserPoolId=pool, MaxResults=60)["UserPoolClients"]
        cid = next(c["ClientId"] for c in clients if c["ClientName"] == ENV["APP_CLIENT_NAME"])
        detail = idp.describe_user_pool_client(UserPoolId=pool, ClientId=cid)["UserPoolClient"]
        _cache["app_client"] = {"id": cid, "secret": detail["ClientSecret"]}
    return _cache["app_client"]


# HTTP helpers -----------------------------------------------------------------------------------

def base_url(event: dict[str, Any]) -> str:
    return f"https://{event['requestContext']['domainName']}"


def cookies(event: dict[str, Any]) -> dict[str, str]:
    out: dict[str, str] = {}
    for c in event.get("cookies") or []:
        name, _, value = c.partition("=")
        out[name.strip()] = value.strip()
    return out


def cookie(name: str, value: str, max_age: int) -> str:
    return f"{name}={value}; Path=/; Max-Age={max_age}; HttpOnly; Secure; SameSite=Lax"


def respond(status: int, body: str = "", headers: dict[str, str] | None = None,
            set_cookies: list[str] | None = None) -> dict[str, Any]:
    h = {"Content-Type": "text/html; charset=utf-8", "Cache-Control": "no-store",
         "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'",
         "X-Content-Type-Options": "nosniff", "Referrer-Policy": "same-origin"}
    h.update(headers or {})
    return {"statusCode": status, "headers": h, "cookies": set_cookies or [], "body": body}


def redirect(location: str, set_cookies: list[str] | None = None) -> dict[str, Any]:
    return respond(302, "", {"Location": location}, set_cookies)


def form_body(event: dict[str, Any]) -> dict[str, str]:
    raw = event.get("body") or ""
    if event.get("isBase64Encoded"):
        raw = base64.b64decode(raw).decode("utf-8")
    return {k: v[0] for k, v in urllib.parse.parse_qs(raw, keep_blank_values=True).items()}


# Sign-in ----------------------------------------------------------------------------------------

def login(event: dict[str, Any]) -> dict[str, Any]:
    state = secrets.token_urlsafe(24)
    query = urllib.parse.urlencode({"response_type": "code", "client_id": app_client()["id"],
                                    "redirect_uri": f"{base_url(event)}/callback",
                                    "scope": "openid email aws.cognito.signin.user.admin", "state": state})
    return redirect(f"{ENV['COGNITO_DOMAIN']}/oauth2/authorize?{query}", [cookie(STATE_COOKIE, state, 600)])


def callback(event: dict[str, Any]) -> dict[str, Any]:
    q = event.get("queryStringParameters") or {}
    expected = cookies(event).get(STATE_COOKIE)
    if not q.get("code") or not expected or not secrets.compare_digest(q.get("state", ""), expected):
        return page(400, "Sign-in failed", "<p>The sign-in response did not match this browser. "
                                           "<a href='/login'>Sign in again</a>.</p>")
    c = app_client()
    data = urllib.parse.urlencode({"grant_type": "authorization_code", "code": q["code"], "client_id": c["id"],
                                   "redirect_uri": f"{base_url(event)}/callback"}).encode()
    basic = base64.b64encode(f"{c['id']}:{c['secret']}".encode()).decode()
    req = urllib.request.Request(f"{ENV['COGNITO_DOMAIN']}/oauth2/token", data=data, method="POST",
                                 headers={"Content-Type": "application/x-www-form-urlencoded",
                                          "Authorization": f"Basic {basic}"})
    with urllib.request.urlopen(req, timeout=10) as r:  # noqa: S310 (fixed https Cognito URL)
        tokens = json.loads(r.read())
    return redirect("/", [cookie(SESSION_COOKIE, tokens["access_token"], int(tokens.get("expires_in", 3600))),
                          cookie(STATE_COOKIE, "", 0)])


def logout(event: dict[str, Any]) -> dict[str, Any]:
    query = urllib.parse.urlencode({"client_id": app_client()["id"], "logout_uri": f"{base_url(event)}/"})
    return redirect(f"{ENV['COGNITO_DOMAIN']}/logout?{query}", [cookie(SESSION_COOKIE, "", 0)])


def reviewer(event: dict[str, Any]) -> dict[str, Any] | None:
    """The signed-in reviewer, or None. GetUser validates the access token with Cognito."""
    token = cookies(event).get(SESSION_COOKIE)
    if not token:
        return None
    hit = _users.get(token)
    if hit and hit[0] > time.time():
        return hit[1]
    idp = aws("cognito-idp")
    try:
        user = idp.get_user(AccessToken=token)  # needs the aws.cognito.signin.user.admin scope
    except ClientError as exc:
        print(f"session rejected: {exc.response['Error']['Code']}")
        return {"rejected": exc.response["Error"]["Code"]}
    attrs = {a["Name"]: a["Value"] for a in user["UserAttributes"]}
    groups = idp.admin_list_groups_for_user(UserPoolId=ENV["USER_POOL_ID"], Username=user["Username"])["Groups"]
    if ENV["REVIEW_GROUP"] not in {g["GroupName"] for g in groups}:
        print(f"user {user['Username']} is not in {ENV['REVIEW_GROUP']}")
        return {"rejected": "not a reviewer"}
    who = {"sub": attrs.get("sub"), "username": user["Username"], "user_pool": ENV["USER_POOL_ID"],
           "group": ENV["REVIEW_GROUP"]}
    _users[token] = (time.time() + 300, who)
    return who


# Pages --------------------------------------------------------------------------------------------
STYLE = """
body{font-family:system-ui,sans-serif;color:#1b1f23;max-width:1200px;margin:0 auto;padding:24px}
header{display:flex;justify-content:space-between;align-items:baseline;border-bottom:1px solid #d0d7de;margin-bottom:20px}
h1{font-size:20px} h2{font-size:15px;margin:0 0 8px}
.wrap{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:24px}
section{margin-bottom:20px}
pre{white-space:pre-wrap;background:#f6f8fa;padding:12px;border-radius:4px;font-size:13px}
table{border-collapse:collapse;width:100%;font-size:13px}
td,th{border:1px solid #d0d7de;padding:6px 8px;text-align:left;vertical-align:top}
.verdict{font-size:18px;font-weight:600} .ok{color:#1a7f37} .bad{color:#cf222e}
label{display:block;font-weight:600;margin:12px 0 4px} select,textarea{width:100%;font-size:14px;padding:6px}
button{margin-top:12px;padding:8px 16px;font-size:14px} .note{background:#ddf4ff;padding:8px 12px;border-radius:4px}
@media (max-width:800px){.wrap{grid-template-columns:1fr}}
"""


def e(value: Any) -> str:
    return html.escape("" if value is None else str(value))


def page(status: int, title: str, body: str, who: dict[str, Any] | None = None) -> dict[str, Any]:
    user = f"<span>{e(who['username'])} · <a href='/logout'>Sign out</a></span>" if who else ""
    doc = (f"<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'><meta name='viewport' "
           f"content='width=device-width,initial-scale=1'><title>{e(title)}</title><style>{STYLE}</style></head>"
           f"<body><header><h1>{e(title)}</h1>{user}</header>{body}</body></html>")
    return respond(status, doc)


def queue_page(who: dict[str, Any], note: str = "") -> dict[str, Any]:
    items = store().pending_reviews()
    rows = "".join(f"<tr><td><a href='/review?id={e(urllib.parse.quote(i['review_id']))}'>{e(i['claim_id'])}</a></td>"
                   f"<td>{e(i['run_id'])}</td><td>{e(i.get('at'))}</td></tr>" for i in items)
    body = (f"<p class='note'>{e(note)}</p>" if note else "") + (
        f"<table><tr><th>Claim</th><th>Run</th><th>Waiting since (UTC)</th></tr>{rows}</table>"
        if items else "<p>No claims are waiting for review.</p>")
    return page(200, "Claims waiting for review", body, who)


def review_page(who: dict[str, Any], review_id: str, error: str = "") -> dict[str, Any]:
    item = store().get_token(review_id)
    if not item:
        return page(404, "Review not found", "<p>This review was already decided or does not exist. "
                                             "<a href='/'>Back to the queue</a>.</p>", who)
    r = store().get_json(item["review_input"])
    f, w = r.get("facts") or {}, r.get("wording") or {}
    wording = f" · wording {e(w.get('wording_id'))} ({e(w.get('effective_from'))} to {e(w.get('effective_to'))})" if w else ""
    reasons = "".join(f"<li><b>{e(x.get('code'))}</b>: {e(x.get('detail'))}</li>" for x in r.get("reasons", []))
    wording = r.get("wording") or {}

    def found(c: dict) -> str:
        if not c.get("verified"):
            return "<span class='bad'>no</span>"
        on = c.get("found_on") or []
        moved = f" (on page {on[0]})" if on and c.get("page") not in on else ""
        return f"<span class='ok'>yes</span>{e(moved)}"

    cites = "".join(f"<tr><td>{e(wording.get('wording_id'))} p{e(c.get('page'))}</td><td>{e(c.get('quote'))}</td>"
                    f"<td>{found(c)}</td></tr>" for c in r.get("citations", []))
    slots = "".join(f"<tr><td>{e(s.get('name'))}</td><td>{e(s.get('value'))}<br><small>\"{e(s.get('quote'))}\"</small></td>"
                    f"<td>{e(s.get('source'))}</td><td>{e(s.get('confidence'))}</td></tr>" for s in r.get("slots", []))
    lists = ""
    if r.get("items_excluded"):
        lists += "<p>Items the agent excludes:</p><ul>" + "".join(f"<li>{e(i)}</li>" for i in r["items_excluded"]) + "</ul>"
    if r.get("missing_facts"):
        lists += "<p>Facts the agent says are missing:</p><ul>" + "".join(f"<li>{e(i)}</li>" for i in r["missing_facts"]) + "</ul>"
    payable = (f"<p>Estimated payable: {e(r['payable_amount'])} {e(f.get('currency'))}</p>"
               if r.get("payable_amount") is not None else "")
    attachments = "".join(f"<section><h2>Attachment: {e(a.get('name'))}</h2><pre>{e(a.get('text'))}</pre></section>"
                          for a in r.get("attachments", []))
    options = "<option value=''>Choose one</option>" + "".join(
        f"<option value='{k}'>{e(v)}</option>" for k, v in DECISIONS.items())
    body = f"""
<p>Policy {e(f.get('policy_number'))} · loss date {e(f.get('incident_date'))} · claimed {e(f.get('claim_amount'))} {e(f.get('currency'))}{wording}</p>
{f"<p class='bad'>{e(error)}</p>" if error else ""}
<section><h2>Why this claim is with you</h2><ul>{reasons}</ul></section>
<div class="wrap"><div>
<section><h2>Agent's proposed verdict ({e(r.get('specialist'))} specialist)</h2>
<p class="verdict">{e(r.get('verdict'))}</p><p>{e(r.get('incident'))}</p><p>{e(r.get('assessment'))}</p>{payable}{lists}</section>
<section><h2>Cited clauses</h2><table><tr><th>Wording and PDF page</th><th>Quote</th><th>Found in the insurer's PDF</th></tr>{cites}</table></section>
<section><h2>Decisive facts found by extraction</h2><table><tr><th>Fact</th><th>Value</th><th>Source</th><th>Confidence</th></tr>{slots}</table></section>
</div><div>
<section><h2>The claimant's own words (personal information masked)</h2><pre>{e(r.get('claim_text'))}</pre></section>
{attachments}
</div></div>
<form method="post" action="/review"><input type="hidden" name="id" value="{e(review_id)}">
<section><h2>Your decision</h2>
<label for="decision">Decision</label><select id="decision" name="decision" required>{options}</select>
<label for="reason">Reason (recorded in the decision ledger)</label>
<textarea id="reason" name="reason" rows="4" minlength="10" maxlength="2000" required></textarea>
<button type="submit">Submit decision</button></section></form>"""
    return page(200, f"Claim {r.get('claim_id')}", body, who)


def submit(event: dict[str, Any], who: dict[str, Any]) -> dict[str, Any]:
    headers = {k.lower(): v for k, v in (event.get("headers") or {}).items()}
    if headers.get("origin") != base_url(event):
        return page(403, "Not allowed", "<p>Decisions can only be sent from this page.</p>", who)
    form = form_body(event)
    review_id, decision, reason = form.get("id", ""), form.get("decision", ""), form.get("reason", "").strip()
    if decision not in DECISIONS or not 10 <= len(reason) <= 2000:
        return review_page(who, review_id, "Choose a decision and give a reason of at least 10 characters.")
    st = store()
    item = st.take_token(review_id)
    if not item:
        return queue_page(who, "That claim was already decided.")
    ref = {"run_id": item["run_id"], "claim_id": item["claim_id"]}
    result = {"decision": decision, "reason": reason, "reviewer": who, "submitted_at": now_iso(),
              "review_id": review_id}
    obj = st.artifact(ref, "review_output", result)
    result["output_key"] = obj["key"]
    try:
        aws("stepfunctions").send_task_success(taskToken=item["task_token"], output=json.dumps(result))
    except ClientError as exc:
        if exc.response["Error"]["Code"] not in ("TaskTimedOut", "TaskDoesNotExist", "InvalidToken"):
            st.put_token(review_id, item["task_token"], ref, item.get("review_input", ""))  # let the reviewer retry
            raise
        return queue_page(who, f"Claim {ref['claim_id']}: the workflow is no longer waiting ({exc.response['Error']['Code']}).")
    return queue_page(who, f"Claim {ref['claim_id']}: decision sent ({DECISIONS[decision].lower()}).")


def handler(event: dict[str, Any], _ctx: Any = None) -> dict[str, Any]:
    method = event["requestContext"]["http"]["method"]
    path = event.get("rawPath") or "/"
    if path == "/login":
        return login(event)
    if path == "/callback":
        return callback(event)
    if path == "/logout":
        return logout(event)
    who = reviewer(event)
    if not who:
        return redirect("/login")
    if "rejected" in who:  # a session was sent but not accepted: show it, do not loop through sign-in
        return respond(403, f"<!DOCTYPE html><title>Sign-in not accepted</title><p>Your sign-in was not accepted "
                            f"({e(who['rejected'])}). <a href='/logout'>Sign out</a> and sign in again.</p>",
                       set_cookies=[cookie(SESSION_COOKIE, "", 0)])
    if path == "/" and method == "GET":
        return queue_page(who)
    if path == "/review" and method == "GET":
        return review_page(who, (event.get("queryStringParameters") or {}).get("id", ""))
    if path == "/review" and method == "POST":
        return submit(event, who)
    return page(404, "Not found", "<p><a href='/'>Back to the queue</a></p>", who)

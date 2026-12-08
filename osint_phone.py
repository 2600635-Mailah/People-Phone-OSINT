#!/usr/bin/env python3
"""
Phone Number OSINT Tool (course assignment)
Collects data from multiple free OSINT sources/APIs and generates an HTML report + raw JSON evidence.

Usage:
    python osint_phone.py "+923001234567"
    python osint_phone.py "03001234567" --region PK --analyst "Malik"
"""
import os
import re
import sys
import json
import time
import html
import shutil
import argparse
import datetime
import subprocess
from urllib.parse import quote

import requests
import phonenumbers
from phonenumbers import carrier, geocoder, timezone, PhoneNumberType
from dotenv import load_dotenv

load_dotenv()
TIMEOUT = 25
UA = {"User-Agent": "Mozilla/5.0 (OSINT-Course-Project)"}
ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")


def env(key):
    v = os.getenv(key, "").strip()
    return v or None


def ok(data, note=""):
    return {"status": "ok", "data": data, "note": note}


def skipped(note):
    return {"status": "skipped", "data": None, "note": note}


def error(note, data=None):
    return {"status": "error", "data": data, "note": note}


# --------------------------------------------------------------------------
# Number context
# --------------------------------------------------------------------------
def build_ctx(raw, region):
    p = phonenumbers.parse(raw, region)
    e164 = phonenumbers.format_number(p, phonenumbers.PhoneNumberFormat.E164)
    intl = phonenumbers.format_number(p, phonenumbers.PhoneNumberFormat.INTERNATIONAL)
    national = phonenumbers.format_number(p, phonenumbers.PhoneNumberFormat.NATIONAL)
    nsn = str(p.national_number)
    return {
        "parsed": p,
        "raw": raw,
        "e164": e164,                       # +923001234567
        "digits": e164.lstrip("+"),         # 923001234567
        "intl": intl,                       # +92 300 1234567
        "national": national,               # 0300 1234567
        "national_nospace": re.sub(r"\D", "", national),  # 03001234567
        "cc": p.country_code,               # 92
        "nsn": nsn,                         # 3001234567
        "region": phonenumbers.region_code_for_number(p),
    }


def search_variants(ctx):
    v = [ctx["e164"], ctx["intl"], ctx["national"], ctx["national_nospace"], ctx["digits"]]
    out = []
    for x in v:
        if x not in out:
            out.append(x)
    return out


# --------------------------------------------------------------------------
# 1. phonenumbers (offline)
# --------------------------------------------------------------------------
TYPE_NAMES = {v: k for k, v in vars(PhoneNumberType).items() if not k.startswith("_") and isinstance(v, int)}


def t_phonenumbers(ctx, _):
    p = ctx["parsed"]
    return ok({
        "valid": phonenumbers.is_valid_number(p),
        "possible": phonenumbers.is_possible_number(p),
        "e164": ctx["e164"],
        "international": ctx["intl"],
        "national": ctx["national"],
        "country_code": ctx["cc"],
        "region": ctx["region"],
        "location": geocoder.description_for_number(p, "en"),
        "carrier": carrier.name_for_number(p, "en"),
        "line_type": TYPE_NAMES.get(phonenumbers.number_type(p), "UNKNOWN"),
        "timezones": list(timezone.time_zones_for_number(p)),
    })


# --------------------------------------------------------------------------
# 2-8. Validation / carrier APIs
# --------------------------------------------------------------------------
def t_numverify(ctx, _):
    key = env("NUMVERIFY_KEY")
    if not key:
        return skipped("NUMVERIFY_KEY missing")
    # Free tier supports HTTP only
    r = requests.get("http://apilayer.net/api/validate",
                     params={"access_key": key, "number": ctx["digits"]}, timeout=TIMEOUT)
    j = r.json()
    if j.get("success") is False:
        return error(str(j.get("error")), j)
    return ok(j)


def t_apilayer(ctx, _):
    key = env("APILAYER_KEY")
    if not key:
        return skipped("APILAYER_KEY missing")
    r = requests.get("https://api.apilayer.com/number_verification/validate",
                     params={"number": ctx["digits"]}, headers={"apikey": key}, timeout=TIMEOUT)
    j = r.json()
    if r.status_code != 200:
        return error(f"HTTP {r.status_code}", j)
    return ok(j)


def t_veriphone(ctx, _):
    key = env("VERIPHONE_KEY")
    if not key:
        return skipped("VERIPHONE_KEY missing")
    r = requests.get("https://api.veriphone.io/v2/verify",
                     params={"phone": ctx["e164"], "key": key}, timeout=TIMEOUT)
    j = r.json()
    if r.status_code != 200 or j.get("status") == "error":
        return error(f"HTTP {r.status_code}", j)
    return ok(j)


def t_numlookup(ctx, _):
    key = env("NUMLOOKUP_KEY")
    if not key:
        return skipped("NUMLOOKUP_KEY missing")
    r = requests.get(f"https://api.numlookupapi.com/v1/validate/{quote(ctx['e164'])}",
                     params={"apikey": key}, timeout=TIMEOUT)
    j = r.json()
    if r.status_code != 200:
        return error(f"HTTP {r.status_code}", j)
    return ok(j)


def t_ipqs(ctx, _):
    key = env("IPQS_KEY")
    if not key:
        return skipped("IPQS_KEY missing")
    r = requests.get(f"https://www.ipqualityscore.com/api/json/phone/{key}/{ctx['digits']}",
                     params={"strictness": 1}, timeout=TIMEOUT)
    j = r.json()
    if not j.get("success", False):
        return error(j.get("message", "IPQS error"), j)
    return ok(j)


def t_neutrino(ctx, _):
    uid, key = env("NEUTRINO_USER_ID"), env("NEUTRINO_API_KEY")
    if not (uid and key):
        return skipped("NEUTRINO_USER_ID / NEUTRINO_API_KEY missing")
    r = requests.post("https://neutrinoapi.net/phone-validate",
                      headers={"User-ID": uid, "API-Key": key},
                      data={"number": ctx["e164"]}, timeout=TIMEOUT)
    j = r.json()
    if r.status_code != 200:
        return error(f"HTTP {r.status_code}", j)
    return ok(j)


def t_twilio(ctx, _):
    sid, tok = env("TWILIO_SID"), env("TWILIO_TOKEN")
    if not (sid and tok):
        return skipped("TWILIO_SID / TWILIO_TOKEN missing")
    r = requests.get(f"https://lookups.twilio.com/v2/PhoneNumbers/{quote(ctx['e164'])}",
                     auth=(sid, tok), timeout=TIMEOUT)
    j = r.json()
    if r.status_code != 200:
        return error(f"HTTP {r.status_code}", j)
    return ok(j)


# --------------------------------------------------------------------------
# 9-12. Web footprint
# --------------------------------------------------------------------------
def t_serpapi(ctx, _):
    key = env("SERPAPI_KEY")
    if not key:
        return skipped("SERPAPI_KEY missing")
    q = " OR ".join(f'"{v}"' for v in [ctx["e164"], ctx["national_nospace"], ctx["intl"]])
    r = requests.get("https://serpapi.com/search.json",
                     params={"engine": "google", "q": q, "num": 20, "api_key": key}, timeout=60)
    j = r.json()
    if "error" in j:
        return error(j["error"], j)
    hits = [{"title": x.get("title"), "url": x.get("link"), "snippet": x.get("snippet")}
            for x in j.get("organic_results", [])]
    return ok({"query": q, "results": hits}, f"{len(hits)} results")


def t_ddgs(ctx, _):
    try:
        from ddgs import DDGS
    except ImportError:
        try:
            from duckduckgo_search import DDGS
        except ImportError:
            return skipped("pip install ddgs")
    hits, seen = [], set()
    with DDGS() as d:
        for v in search_variants(ctx):
            try:
                for x in d.text(f'"{v}"', max_results=10) or []:
                    url = x.get("href") or x.get("url")
                    if url and url not in seen:
                        seen.add(url)
                        hits.append({"query": v, "title": x.get("title"), "url": url, "snippet": x.get("body")})
            except Exception as e:  # rate limits etc.
                hits.append({"query": v, "error": str(e)})
            time.sleep(2)
    found = [h for h in hits if "url" in h]
    return ok({"results": hits}, f"{len(found)} unique results")


def t_github(ctx, _):
    token = env("GITHUB_TOKEN")
    headers = {"Accept": "application/vnd.github+json", **UA}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    out = {"issues_prs": [], "code": []}
    for v in [ctx["e164"], ctx["national_nospace"]]:
        r = requests.get("https://api.github.com/search/issues",
                         params={"q": f'"{v}"', "per_page": 20}, headers=headers, timeout=TIMEOUT)
        if r.status_code == 200:
            out["issues_prs"] += [{"query": v, "title": i["title"], "url": i["html_url"]}
                                  for i in r.json().get("items", [])]
        if token:  # code search requires authentication
            r = requests.get("https://api.github.com/search/code",
                             params={"q": f'"{v}"', "per_page": 20}, headers=headers, timeout=TIMEOUT)
            if r.status_code == 200:
                out["code"] += [{"query": v, "repo": i["repository"]["full_name"], "url": i["html_url"]}
                                for i in r.json().get("items", [])]
        time.sleep(2)
    note = f"{len(out['issues_prs'])} issues/PRs, {len(out['code'])} code hits"
    if not token:
        note += " (code search skipped: no GITHUB_TOKEN)"
    return ok(out, note)


def t_intelx(ctx, _):
    key = env("INTELX_KEY")
    if not key:
        return skipped("INTELX_KEY missing")
    base = env("INTELX_URL") or "https://free.intelx.io"
    h = {"x-key": key, **UA}
    body = {"term": ctx["e164"], "maxresults": 50, "media": 0, "sort": 2, "terminate": [], "timeout": 5}
    r = requests.post(f"{base}/intelligent/search", json=body, headers=h, timeout=TIMEOUT)
    if r.status_code != 200:
        return error(f"search HTTP {r.status_code}: {r.text[:200]}")
    sid = r.json().get("id")
    records = []
    for _ in range(5):
        time.sleep(3)
        rr = requests.get(f"{base}/intelligent/search/result",
                          params={"id": sid, "limit": 50}, headers=h, timeout=TIMEOUT)
        if rr.status_code != 200:
            break
        j = rr.json()
        for rec in j.get("records", []) or []:
            records.append({"name": rec.get("name"), "bucket": rec.get("bucket"),
                            "date": rec.get("date"), "systemid": rec.get("systemid")})
        if j.get("status") in (1, 2):  # 1 = finished, 2 = no more results
            break
    return ok({"search_id": sid, "records": records}, f"{len(records)} records")


# --------------------------------------------------------------------------
# 13. Wayback Machine (runs on URLs found by search modules)
# --------------------------------------------------------------------------
def t_wayback(ctx, results):
    urls = []
    for name in ("SerpApi (Google)", "DuckDuckGo (DDGS)"):
        res = results.get(name, {})
        for x in (res.get("data") or {}).get("results", []) or []:
            u = x.get("url")
            if u and u not in urls:
                urls.append(u)
    if not urls:
        return skipped("No URLs from web search to check")
    snaps = []
    for u in urls[:15]:
        try:
            r = requests.get("https://archive.org/wayback/available", params={"url": u}, timeout=TIMEOUT)
            c = r.json().get("archived_snapshots", {}).get("closest")
            snaps.append({"url": u, "archived": bool(c),
                          "snapshot": c.get("url") if c else None,
                          "timestamp": c.get("timestamp") if c else None})
        except Exception as e:
            snaps.append({"url": u, "error": str(e)})
    return ok({"snapshots": snaps}, f"{sum(1 for s in snaps if s.get('archived'))}/{len(snaps)} archived")


# --------------------------------------------------------------------------
# 14-15. CLI tools
# --------------------------------------------------------------------------
def run_cli(cmd, timeout=180):
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    return ANSI.sub("", (p.stdout or "") + (p.stderr or "")).strip()


def t_phoneinfoga(ctx, _):
    exe = shutil.which("phoneinfoga") or (os.path.abspath("phoneinfoga") if os.path.exists("phoneinfoga") else None)
    if not exe:
        return skipped("phoneinfoga binary not found (see README)")
    out = run_cli([exe, "scan", "-n", ctx["e164"]])
    return ok({"output": out})


def t_ignorant(ctx, _):
    exe = shutil.which("ignorant")
    if not exe:
        return skipped("pip install ignorant")
    out = run_cli([exe, str(ctx["cc"]), ctx["nsn"]])
    found = [l.strip() for l in out.splitlines() if l.strip().startswith("[+]") and "Phone number used" not in l]
    return ok({"output": out, "registered_on": found}, f"{len(found)} platforms flagged")


# --------------------------------------------------------------------------
# 16. Manual checks (links only)
# --------------------------------------------------------------------------
def t_manual(ctx, _):
    d = ctx["digits"]
    return ok({
        "WhatsApp": f"https://wa.me/{d}",
        "Telegram": f"https://t.me/+{d}",
        "Google": "https://www.google.com/search?q=" + quote(f'"{ctx["e164"]}" OR "{ctx["national_nospace"]}"'),
        "IPQS web lookup": f"https://www.ipqualityscore.com/free-phone-number-lookup/lookup/{ctx['region']}/{ctx['nsn']}",
    }, "Open manually, take screenshots for evidence")


TOOLS = [
    ("phonenumbers (offline)", t_phonenumbers),
    ("NumVerify", t_numverify),
    ("APILayer Number Verification", t_apilayer),
    ("Veriphone", t_veriphone),
    ("NumLookupAPI", t_numlookup),
    ("IPQualityScore", t_ipqs),
    ("NeutrinoAPI", t_neutrino),
    ("Twilio Lookup v2", t_twilio),
    ("SerpApi (Google)", t_serpapi),
    ("DuckDuckGo (DDGS)", t_ddgs),
    ("GitHub Search", t_github),
    ("Intelligence X", t_intelx),
    ("Wayback Machine", t_wayback),
    ("PhoneInfoga", t_phoneinfoga),
    ("Ignorant", t_ignorant),
    ("Manual checks (WhatsApp/Telegram)", t_manual),
]


# --------------------------------------------------------------------------
# Cross-verification matrix
# --------------------------------------------------------------------------
def g(res, *path):
    d = (res or {}).get("data") or {}
    for k in path:
        if not isinstance(d, dict):
            return None
        d = d.get(k)
    return d


def matrix(results):
    R = results.get
    rows = {
        "Valid": {
            "phonenumbers": g(R("phonenumbers (offline)"), "valid"),
            "NumVerify": g(R("NumVerify"), "valid"),
            "APILayer": g(R("APILayer Number Verification"), "valid"),
            "Veriphone": g(R("Veriphone"), "phone_valid"),
            "NumLookupAPI": g(R("NumLookupAPI"), "valid"),
            "IPQS": g(R("IPQualityScore"), "valid"),
            "Neutrino": g(R("NeutrinoAPI"), "valid"),
            "Twilio": g(R("Twilio Lookup v2"), "valid"),
        },
        "Country": {
            "phonenumbers": g(R("phonenumbers (offline)"), "region"),
            "NumVerify": g(R("NumVerify"), "country_name"),
            "APILayer": g(R("APILayer Number Verification"), "country_name"),
            "Veriphone": g(R("Veriphone"), "country"),
            "NumLookupAPI": g(R("NumLookupAPI"), "country_name"),
            "IPQS": g(R("IPQualityScore"), "country"),
            "Neutrino": g(R("NeutrinoAPI"), "country"),
            "Twilio": g(R("Twilio Lookup v2"), "country_code"),
        },
        "Location": {
            "phonenumbers": g(R("phonenumbers (offline)"), "location"),
            "NumVerify": g(R("NumVerify"), "location"),
            "APILayer": g(R("APILayer Number Verification"), "location"),
            "Veriphone": g(R("Veriphone"), "phone_region"),
            "NumLookupAPI": g(R("NumLookupAPI"), "location"),
            "IPQS": ", ".join(x for x in [g(R("IPQualityScore"), "city"), g(R("IPQualityScore"), "region")] if x) or None,
            "Neutrino": g(R("NeutrinoAPI"), "location"),
        },
        "Carrier": {
            "phonenumbers": g(R("phonenumbers (offline)"), "carrier"),
            "NumVerify": g(R("NumVerify"), "carrier"),
            "APILayer": g(R("APILayer Number Verification"), "carrier"),
            "Veriphone": g(R("Veriphone"), "carrier"),
            "NumLookupAPI": g(R("NumLookupAPI"), "carrier"),
            "IPQS": g(R("IPQualityScore"), "carrier"),
            "Neutrino": g(R("NeutrinoAPI"), "prefix-network"),
        },
        "Line type": {
            "phonenumbers": g(R("phonenumbers (offline)"), "line_type"),
            "NumVerify": g(R("NumVerify"), "line_type"),
            "APILayer": g(R("APILayer Number Verification"), "line_type"),
            "Veriphone": g(R("Veriphone"), "phone_type"),
            "NumLookupAPI": g(R("NumLookupAPI"), "line_type"),
            "IPQS": g(R("IPQualityScore"), "line_type"),
            "Neutrino": g(R("NeutrinoAPI"), "type"),
        },
    }
    risk = {}
    ipqs = R("IPQualityScore")
    if ipqs and ipqs.get("status") == "ok":
        for k in ("fraud_score", "active", "VOIP", "prepaid", "risky", "recent_abuse", "spammer",
                  "leaked", "do_not_call", "name", "associated_email_addresses"):
            v = g(ipqs, k)
            if v not in (None, "", "N/A", []):
                risk[k] = v
    return rows, risk


# --------------------------------------------------------------------------
# HTML report
# --------------------------------------------------------------------------
def esc(x):
    if x is None or x == "":
        return '<span class="na">—</span>'
    if isinstance(x, (dict, list)):
        x = json.dumps(x, ensure_ascii=False)
    return html.escape(str(x))


def link(u):
    return f'<a href="{html.escape(u)}" target="_blank">{html.escape(u)}</a>' if u else esc(None)


def build_html(ctx, results, timings, meta):
    rows, risk = matrix(results)
    sources = ["phonenumbers", "NumVerify", "APILayer", "Veriphone", "NumLookupAPI", "IPQS", "Neutrino", "Twilio"]
    css = """
    body{font-family:Segoe UI,Arial,sans-serif;max-width:1100px;margin:30px auto;color:#1d2433;line-height:1.5;padding:0 16px}
    h1{border-bottom:3px solid #1f4e79;padding-bottom:8px}h2{color:#1f4e79;margin-top:34px;border-bottom:1px solid #ccd}
    table{border-collapse:collapse;width:100%;margin:10px 0;font-size:13px}
    th,td{border:1px solid #ccd3df;padding:6px 8px;text-align:left;vertical-align:top;word-break:break-word}
    th{background:#eef2f8}.ok{color:#11793b;font-weight:600}.error{color:#b3261e;font-weight:600}.skipped{color:#8a6d00;font-weight:600}
    .na{color:#99a}pre{background:#f5f7fa;padding:10px;overflow:auto;font-size:12px;max-height:420px}
    details{margin:8px 0;border:1px solid #dde;padding:6px 10px;border-radius:4px}summary{cursor:pointer;font-weight:600}
    .meta td:first-child{width:220px;font-weight:600;background:#f7f9fc}
    @media print{details{display:block}pre{max-height:none}}
    """
    h = [f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>OSINT Report - {esc(ctx['e164'])}</title><style>{css}</style></head><body>"]
    h.append("<h1>Phone Number OSINT Report</h1>")

    # 1. Case info
    h.append("<h2>1. Case Information</h2><table class='meta'>")
    for k, v in [("Target number (E.164)", ctx["e164"]), ("International", ctx["intl"]),
                 ("National", ctx["national"]), ("Analyst", meta["analyst"]),
                 ("Authorization", "Number provided by course instructor for academic OSINT assignment"),
                 ("Date / time", meta["time"]), ("Tools run", f"{meta['ok']} ok / {meta['skipped']} skipped / {meta['error']} error")]:
        h.append(f"<tr><td>{esc(k)}</td><td>{esc(v)}</td></tr>")
    h.append("</table>")

    # 2. Tool status
    h.append("<h2>2. Methodology &amp; Tool Status</h2><table><tr><th>#</th><th>Tool / Source</th><th>Status</th><th>Time (s)</th><th>Note</th></tr>")
    for i, (name, _) in enumerate(TOOLS, 1):
        r = results[name]
        h.append(f"<tr><td>{i}</td><td>{esc(name)}</td><td class='{r['status']}'>{r['status'].upper()}</td>"
                 f"<td>{timings[name]:.1f}</td><td>{esc(r.get('note'))}</td></tr>")
    h.append("</table>")

    # 3. Cross-verification
    h.append("<h2>3. Cross-Verification Matrix</h2><table><tr><th>Field</th>" +
             "".join(f"<th>{s}</th>" for s in sources) + "</tr>")
    for field, vals in rows.items():
        h.append(f"<tr><td><b>{field}</b></td>" + "".join(f"<td>{esc(vals.get(s))}</td>" for s in sources) + "</tr>")
    h.append("</table>")

    # 4. Risk
    h.append("<h2>4. Risk &amp; Reputation (IPQualityScore)</h2>")
    if risk:
        h.append("<table>" + "".join(f"<tr><td><b>{esc(k)}</b></td><td>{esc(v)}</td></tr>" for k, v in risk.items()) + "</table>")
    else:
        h.append("<p class='na'>No reputation data.</p>")

    # 5. Web footprint
    h.append("<h2>5. Web Footprint</h2>")
    web = []
    for name in ("SerpApi (Google)", "DuckDuckGo (DDGS)"):
        for x in (g(results.get(name), "results") or []):
            if x.get("url"):
                web.append((name, x))
    if web:
        h.append("<table><tr><th>Source</th><th>Title</th><th>URL</th><th>Snippet</th></tr>")
        for src, x in web:
            h.append(f"<tr><td>{esc(src)}</td><td>{esc(x.get('title'))}</td><td>{link(x.get('url'))}</td><td>{esc(x.get('snippet'))}</td></tr>")
        h.append("</table>")
    else:
        h.append("<p>No public web mentions found.</p>")

    gh = results.get("GitHub Search", {}).get("data") or {}
    h.append("<h3>GitHub</h3>")
    items = (gh.get("issues_prs") or []) + (gh.get("code") or [])
    if items:
        h.append("<table><tr><th>Query</th><th>Title / Repo</th><th>URL</th></tr>")
        for x in items:
            h.append(f"<tr><td>{esc(x.get('query'))}</td><td>{esc(x.get('title') or x.get('repo'))}</td><td>{link(x.get('url'))}</td></tr>")
        h.append("</table>")
    else:
        h.append("<p>No GitHub mentions found.</p>")

    wb = g(results.get("Wayback Machine"), "snapshots") or []
    h.append("<h3>Wayback Machine archives</h3>")
    if wb:
        h.append("<table><tr><th>URL</th><th>Archived</th><th>Snapshot</th></tr>")
        for s in wb:
            h.append(f"<tr><td>{link(s.get('url'))}</td><td>{esc(s.get('archived'))}</td><td>{link(s.get('snapshot'))}</td></tr>")
        h.append("</table>")
    else:
        h.append("<p>No archive checks performed.</p>")

    # 6. Leaks
    h.append("<h2>6. Leak / Paste Exposure (Intelligence X)</h2>")
    recs = g(results.get("Intelligence X"), "records") or []
    if recs:
        h.append("<table><tr><th>Name</th><th>Bucket</th><th>Date</th></tr>")
        for x in recs:
            h.append(f"<tr><td>{esc(x.get('name'))}</td><td>{esc(x.get('bucket'))}</td><td>{esc(x.get('date'))}</td></tr>")
        h.append("</table>")
    else:
        h.append(f"<p>{esc(results.get('Intelligence X', {}).get('note') or 'No records found.')}</p>")

    # 7. Account presence
    h.append("<h2>7. Account Presence</h2>")
    ig = results.get("Ignorant", {})
    reg = g(ig, "registered_on") or []
    h.append(f"<p><b>Ignorant:</b> {esc(ig.get('note'))}</p>")
    if reg:
        h.append("<ul>" + "".join(f"<li>{esc(x)}</li>" for x in reg) + "</ul>")
    man = results.get("Manual checks (WhatsApp/Telegram)", {}).get("data") or {}
    h.append("<table><tr><th>Manual check</th><th>Link</th><th>Result (fill after checking)</th></tr>")
    for k, v in man.items():
        h.append(f"<tr><td>{esc(k)}</td><td>{link(v)}</td><td>&nbsp;</td></tr>")
    h.append("</table>")

    # 8. Raw evidence
    h.append("<h2>8. Raw Evidence (per tool)</h2>")
    for name, _ in TOOLS:
        r = results[name]
        body = r.get("data")
        if isinstance(body, dict) and "output" in body and isinstance(body["output"], str):
            txt = body["output"]
        else:
            txt = json.dumps(body, indent=2, ensure_ascii=False)
        h.append(f"<details><summary>{esc(name)} — {r['status'].upper()}</summary><pre>{html.escape(txt or '')}</pre></details>")

    # 9. Conclusion placeholder
    h.append("<h2>9. Analyst Conclusion</h2><p>[Write your findings here: confirmed carrier/region, "
             "line type, risk indicators, online exposure, and confidence level based on agreement between sources.]</p>")
    h.append("</body></html>")
    return "\n".join(h)


# --------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description="Phone number OSINT tool")
    ap.add_argument("number", help='Phone number, e.g. "+923001234567" or "03001234567"')
    ap.add_argument("--region", default="PK", help="Default region if number has no +country code (default PK)")
    ap.add_argument("--analyst", default="Analyst", help="Name for the report")
    ap.add_argument("--skip", nargs="*", default=[], help="Tool names to skip (partial match)")
    a = ap.parse_args()

    try:
        ctx = build_ctx(a.number, a.region)
    except phonenumbers.NumberParseException as e:
        sys.exit(f"Invalid number: {e}")

    print(f"\n[*] Target: {ctx['e164']}  ({ctx['intl']})\n")
    results, timings = {}, {}
    for name, fn in TOOLS:
        if any(s.lower() in name.lower() for s in a.skip):
            results[name], timings[name] = skipped("Skipped by user"), 0.0
        else:
            t0 = time.time()
            try:
                results[name] = fn(ctx, results)
            except Exception as e:
                results[name] = error(f"{type(e).__name__}: {e}")
            timings[name] = time.time() - t0
        r = results[name]
        print(f"  [{r['status'].upper():7}] {name:38} {r.get('note') or ''}")

    counts = {s: sum(1 for r in results.values() if r["status"] == s) for s in ("ok", "skipped", "error")}
    meta = {"analyst": a.analyst, "time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), **counts}

    out = f"report_{ctx['digits']}_{datetime.datetime.now():%Y%m%d_%H%M%S}"
    os.makedirs(out, exist_ok=True)
    raw = {k: v for k, v in ctx.items() if k != "parsed"}
    with open(os.path.join(out, "raw_evidence.json"), "w", encoding="utf-8") as f:
        json.dump({"target": raw, "meta": meta, "results": results}, f, indent=2, ensure_ascii=False, default=str)
    with open(os.path.join(out, "report.html"), "w", encoding="utf-8") as f:
        f.write(build_html(ctx, results, timings, meta))

    print(f"\n[+] Done: {counts['ok']} ok, {counts['skipped']} skipped, {counts['error']} error")
    print(f"[+] Report:   {out}/report.html   (browser mein open karo, Ctrl+P se PDF)")
    print(f"[+] Evidence: {out}/raw_evidence.json\n")


if __name__ == "__main__":
    main()

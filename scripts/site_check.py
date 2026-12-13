#!/usr/bin/env python3
"""Deterministic website checks for the website-check skill.

Fetches one public page plus a few well-known files and scores what can be
measured without judgment: Search & AI search, Agent usability, technical
accessibility basics, Growth stack and Speed. Conversion is scored separately
by the model with references/conversion-rubric.md, and the full accessibility
score comes from axe-core in a real browser (see SKILL.md).

Standard library only. No API keys, no paid calls.

    python3 -I site_check.py https://example.com            # JSON to stdout
    python3 -I site_check.py https://example.com --md       # readable summary
    python3 -I site_check.py https://example.com --out r.json
"""
from __future__ import annotations

import argparse
import ipaddress
import json
import os
import re
import socket
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser

UA = "Mozilla/5.0 (compatible; website-check/1.0; +https://upgradewithai.co)"
AI_BOTS = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot",
           "PerplexityBot", "Google-Extended", "Applebot-Extended", "CCBot"]
GROWTH_TOOLS = {
    "Google Analytics": r"gtag\(|google-analytics\.com|googletagmanager\.com/gtag",
    "Google Tag Manager": r"googletagmanager\.com/gtm\.js|GTM-[A-Z0-9]{4,}",
    "Meta Pixel": r"connect\.facebook\.net/.+/fbevents\.js|fbq\(",
    "LinkedIn Insight": r"snap\.licdn\.com|_linkedin_partner_id",
    "PostHog": r"posthog",
    "Plausible": r"plausible\.io",
    "Fathom": r"usefathom\.com",
    "Microsoft Clarity": r"clarity\.ms",
    "Hotjar": r"hotjar",
    "Segment": r"cdn\.segment\.com",
    "HubSpot": r"js\.hs-scripts\.com|hs-analytics",
    "Netlify/Vercel Analytics": r"/_vercel/insights|netlify-rum|va\.vercel-scripts",
    "A/B testing tool": r"optimizely|vwo\.com|abtasty|convert\.com|coframe",
    "Chat widget": r"intercom|crisp\.chat|drift\.com|tawk\.to|livechat",
    "Booking embed": r"calendly\.com|cal\.com|savvycal|acuityscheduling|tidycal",
}


def _ssl_context() -> ssl.SSLContext:
    """Default trust store, plus certifi or the macOS system bundle when Python ships without one."""
    ctx = ssl.create_default_context()
    try:
        import certifi  # type: ignore
        ctx.load_verify_locations(certifi.where())
    except Exception:
        for path in ("/etc/ssl/cert.pem", "/etc/ssl/certs/ca-certificates.crt"):
            if os.path.exists(path):
                ctx.load_verify_locations(path)
                break
    return ctx


SSL_CTX = _ssl_context()


# Hosts the operator named on the command line. A local build
# (http://localhost:PORT/) is a supported target, so a private address is
# allowed only when the operator asked for that host. A site being audited can
# never send the script to one by redirecting.
LOCAL_OK: set[str] = set()


def _resolve(host: str | None) -> list:
    """Every address the host resolves to. Empty when the lookup fails."""
    if not host:
        return []
    try:
        infos = socket.getaddrinfo(host, None)
    except OSError:
        return []
    out = []
    for info in infos:
        ip = ipaddress.ip_address(info[4][0].split("%")[0])
        # An IPv6 address can carry an IPv4 one inside it; judge the inner address.
        inner = getattr(ip, "ipv4_mapped", None) or getattr(ip, "sixtofour", None)
        out.append(inner or ip)
    return out


def _public_host(host: str | None) -> bool:
    """True when the host resolves and every address is globally routable."""
    ips = _resolve(host)
    return bool(ips) and all(ip.is_global for ip in ips)


def _allowed(url: str) -> bool:
    parts = urllib.parse.urlparse(url)
    if parts.scheme not in ("http", "https"):
        return False
    host = (parts.hostname or "").lower()
    return host in LOCAL_OK or _public_host(host)


class _GuardedRedirects(urllib.request.HTTPRedirectHandler):
    """Check every redirect hop, not just the first URL."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not _allowed(newurl):
            raise urllib.error.URLError("Refused: redirect to a non-public address.")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


_OPENER = urllib.request.build_opener(_GuardedRedirects, urllib.request.HTTPSHandler(context=SSL_CTX))


def fetch(url: str, accept: str | None = None, timeout: int = 20):
    """Return (status, final_url, headers, text, seconds). Never raises on HTTP errors."""
    if urllib.parse.urlparse(url).scheme not in ("http", "https"):
        return 0, url, {}, "Refused: only http and https URLs are fetched.", 0.0
    if not _allowed(url):
        return 0, url, {}, "Refused: the address is not a public one.", 0.0
    req = urllib.request.Request(url, headers={"User-Agent": UA, **({"Accept": accept} if accept else {})})
    t0 = time.time()
    try:
        with _OPENER.open(req, timeout=timeout) as r:
            body = r.read(3_000_000)
            charset = r.headers.get_content_charset() or "utf-8"
            return r.status, r.geturl(), dict(r.headers), body.decode(charset, "replace"), time.time() - t0
    except urllib.error.HTTPError as e:
        return e.code, url, dict(e.headers or {}), "", time.time() - t0
    except Exception as e:  # DNS, TLS, timeout
        return 0, url, {}, f"{type(e).__name__}: {e}", time.time() - t0


class Page(HTMLParser):
    """Collects the handful of facts the checks need."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lang = None
        self.title = ""
        self.metas: dict[str, str] = {}
        self.links: list[dict] = []
        self.h: list[tuple[int, str]] = []
        self.imgs: list[dict] = []
        self.anchors: list[dict] = []
        self.buttons: list[str] = []
        self.inputs: list[dict] = []
        self.labels_for: set[str] = set()
        self.jsonld: list[str] = []
        self.scripts_src: list[str] = []
        self.inline_js = 0
        self.stylesheets = 0
        self.text: list[str] = []
        self._stack: list[str] = []
        self._cur_h: int | None = None
        self._h_buf: list[str] = []
        self._in_title = False
        self._script_type: str | None = None
        self._buf: list[str] = []
        self._a: dict | None = None
        self._btn: list[str] | None = None
        self._label_depth = 0

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        if tag == "html":
            self.lang = a.get("lang")
        elif tag == "title":
            self._in_title = True
        elif tag == "meta":
            key = (a.get("name") or a.get("property") or "").lower()
            if key:
                self.metas[key] = a.get("content", "")
        elif tag == "link":
            self.links.append(a)
            if "stylesheet" in a.get("rel", ""):
                self.stylesheets += 1
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._cur_h = int(tag[1])
            self._h_buf = []
        elif tag == "img":
            self.imgs.append(a)
        elif tag == "a":
            self._a = {"href": a.get("href", ""), "aria": a.get("aria-label", ""), "text": []}
        elif tag == "button":
            self._btn = [a.get("aria-label", "")]
        elif tag in ("input", "select", "textarea"):
            if a.get("type", "") not in ("hidden", "submit", "button"):
                a["_in_label"] = self._label_depth > 0
                self.inputs.append(a)
        elif tag == "label":
            self._label_depth += 1
            if a.get("for"):
                self.labels_for.add(a["for"])
        elif tag == "script":
            self._script_type = a.get("type", "")
            if a.get("src"):
                self.scripts_src.append(a["src"])
            self._buf = []
        elif tag == "style":
            self._script_type = "style"
        self._stack.append(tag)

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6") and self._cur_h:
            self.h.append((self._cur_h, " ".join("".join(self._h_buf).split())))
            self._cur_h = None
        elif tag == "a" and self._a is not None:
            self._a["text"] = " ".join("".join(self._a["text"]).split())
            self.anchors.append(self._a)
            self._a = None
        elif tag == "button" and self._btn is not None:
            self.buttons.append(" ".join("".join(self._btn).split()))
            self._btn = None
        elif tag == "label":
            self._label_depth = max(0, self._label_depth - 1)
        elif tag == "script":
            body = "".join(self._buf)
            if "ld+json" in (self._script_type or ""):
                self.jsonld.append(body)
            elif body.strip():
                self.inline_js += len(body)
            self._script_type = None
        elif tag == "style":
            self._script_type = None
        if self._stack and self._stack[-1] == tag:
            self._stack.pop()

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if self._script_type is not None:
            self._buf.append(data)
            return
        if self._cur_h:
            self._h_buf.append(data)
        if self._a is not None:
            self._a["text"].append(data)
        if self._btn is not None:
            self._btn.append(data)
        if data.strip():
            self.text.append(data.strip())


def jsonld_types(blocks: list[str]) -> list[str]:
    types: list[str] = []

    def walk(o):
        if isinstance(o, dict):
            t = o.get("@type")
            if isinstance(t, str):
                types.append(t)
            elif isinstance(t, list):
                types.extend(str(x) for x in t)
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)

    for b in blocks:
        try:
            walk(json.loads(b))
        except Exception:
            types.append("INVALID_JSON")
    return types


def robots_blocks(robots: str, bot: str) -> bool:
    """True if robots.txt disallows / for this bot (explicit group, or * when no group)."""
    groups, cur = {}, None
    for raw in robots.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        k, v = (s.strip() for s in line.split(":", 1))
        if k.lower() == "user-agent":
            cur = v.lower()
            groups.setdefault(cur, [])
        elif cur is not None and k.lower() in ("allow", "disallow"):
            groups[cur].append((k.lower(), v))
    rules = groups.get(bot.lower(), groups.get("*", []))
    return any(k == "disallow" and v == "/" for k, v in rules) and not any(k == "allow" and v == "/" for k, v in rules)


def check(cond: bool, weight: int, key: str, fail_msg: str, why: str, source: str, severity="medium"):
    return {"key": key, "pass": bool(cond), "weight": weight, "finding": None if cond else fail_msg,
            "why": why, "source": source, "severity": severity}


def score(checks: list[dict]) -> int:
    total = sum(c["weight"] for c in checks) or 1
    return round(100 * sum(c["weight"] for c in checks if c["pass"]) / total)


def label(n: int) -> str:
    return "Excellent" if n >= 95 else "Good" if n >= 85 else "Needs improvement" if n >= 50 else "Poor"


def run(url: str) -> dict:
    if not re.match(r"^https?://", url):
        url = "https://" + url
    target = (urllib.parse.urlparse(url).hostname or "").lower()
    ips = _resolve(target)
    if ips and not all(ip.is_global for ip in ips):
        LOCAL_OK.add(target)  # the operator asked for a local or private build
    # A host that does not resolve is not treated as local; fetch() refuses it.
    status, final, headers, html, secs = fetch(url)
    if status != 200 or not html:
        return {"url": url, "error": f"Could not load the page (status {status}). {html[:200]}"}
    origin = "{0.scheme}://{0.netloc}".format(urllib.parse.urlparse(final))
    p = Page()
    p.feed(html)
    title = " ".join(p.title.split())
    desc = p.metas.get("description", "")
    h1s = [t for lvl, t in p.h if lvl == 1]
    types = jsonld_types(p.jsonld)
    visible_text = " ".join(p.text)
    words = len(visible_text.split())
    figures = re.findall(r"(?:\$\s?\d[\d,.]*\s?(?:k|m|b|million|billion)?|\d[\d,.]*\s?%|(?<![\d,])\d[\d,]+\+?\s(?:people|clients|customers|businesses|years|hours))",
                         visible_text, re.I)

    rob_status, _, _, robots, _ = fetch(origin + "/robots.txt")
    if rob_status != 200:
        robots = ""
    sm_status = fetch(origin + "/sitemap.xml")[0]
    llms_status, _, llms_h, llms_body, _ = fetch(origin + "/llms.txt")
    llms_ok = llms_status == 200 and not llms_body.lstrip().lower().startswith("<!doctype")
    md_alt = next((l.get("href") for l in p.links if "alternate" in l.get("rel", "") and "markdown" in l.get("type", "")), None)
    md_ok = False
    md_url = urllib.parse.urljoin(final, md_alt) if md_alt else None
    # Only follow the page's Markdown link on the same site: a page must not steer the
    # checker to other hosts, local files or internal addresses.
    if md_url and "{0.scheme}://{0.netloc}".format(urllib.parse.urlparse(md_url)) == origin:
        s, _, h, body, _ = fetch(md_url)
        md_ok = s == 200 and not body.lstrip().lower().startswith("<!doctype")
    neg_status, _, neg_h, neg_body, _ = fetch(final, accept="text/markdown")
    negotiates = "markdown" in (neg_h.get("Content-Type", "") + neg_h.get("content-type", "")).lower()
    blocked = [b for b in AI_BOTS if robots and robots_blocks(robots, b)]

    imgs_no_alt = [i.get("src", "")[:80] for i in p.imgs if "alt" not in i]
    vague = {"click here", "here", "read more", "learn more", "more", "link"}
    bad_links = [a["href"][:80] for a in p.anchors if not (a["text"] or a["aria"]) or a["text"].lower() in vague]
    unlabeled = [i.get("name") or i.get("id") or i.get("type", "input") for i in p.inputs
                 if not (i.get("_in_label") or (i.get("id") in p.labels_for) or i.get("aria-label") or i.get("aria-labelledby"))]
    nameless_btns = [b for b in p.buttons if not b]
    h_levels = [lvl for lvl, _ in p.h]
    skips = [f"h{a}→h{b}" for a, b in zip(h_levels, h_levels[1:]) if b > a + 1]

    search = [
        check(30 <= len(title) <= 60, 3, "title_length", f'The title is {len(title)} characters ("{title}"); results usually show about 60.',
              "A title that fits is shown whole in search and AI answer cards.", "Google Search Central"),
        check(70 <= len(desc) <= 160, 2, "meta_description", f"Meta description is {len(desc)} characters (aim for 70–160).",
              "It is the snippet people read before they click.", "Google Search Central"),
        check(len(h1s) == 1, 2, "single_h1", f"The page has {len(h1s)} H1 headings; use exactly one that says what you offer.",
              "One clear H1 tells people and machines what the page is about.", "Google Search Central"),
        check(any("canonical" in l.get("rel", "") for l in p.links), 1, "canonical", "No canonical link.",
              "Stops duplicate URLs splitting your ranking.", "Google Search Central"),
        check(bool(p.lang), 1, "lang", "The <html> tag has no lang attribute.", "Screen readers and search engines use it to pick the language.", "W3C (WCAG 3.1.1)"),
        check(bool(p.metas.get("og:title") and p.metas.get("og:image")), 1, "open_graph", "Missing og:title or og:image.",
              "Controls how the link looks when shared and in some AI answer cards.", "Open Graph protocol"),
        check(any(t in types for t in ("Organization", "LocalBusiness", "ProfessionalService", "Person", "Corporation")), 3, "org_schema",
              "No Organization/LocalBusiness structured data.", "Structured data gives AI assistants unambiguous facts: name, services, area, links.", "Google Search Central"),
        check("INVALID_JSON" not in types, 1, "jsonld_valid", "A JSON-LD block does not parse.", "Broken structured data is ignored.", "Schema.org"),
        check(rob_status == 200, 1, "robots_txt", "No robots.txt.", "Tells crawlers, including AI crawlers, what they may read.", "Google Search Central"),
        check(not blocked, 3, "ai_bots_allowed", "robots.txt blocks: " + ", ".join(blocked),
              "Blocked AI crawlers cannot read or cite the site.", "OpenAI, Anthropic and Perplexity crawler docs", "high"),
        check(sm_status == 200, 1, "sitemap", "No sitemap.xml at the site root.", "Helps every crawler find every page.", "Google Search Central"),
        check(len(figures) == 0, 1, "sourced_figures",
              f"The page states {len(figures)} figure(s) ({', '.join(figures[:4])}). Check each has a source or is clearly the owner's own credential.",
              "Answer engines repeat specific, sourced claims more readily than unsourced ones.", "Google Search Central", "low"),
    ]
    agent = [
        check(llms_ok, 3, "llms_txt", "No /llms.txt at the site root.", "A short guide that points agents to the key pages and what the business does.", "llmstxt.org"),
        check(bool(md_alt), 2, "markdown_alternate", 'No <link rel="alternate" type="text/markdown"> in the page head.',
              "Lets an agent find a clean text version in one hop.", "llmstxt.org / agent conventions"),
        check(md_ok, 3, "markdown_version", "No reachable text (Markdown) version of the page.",
              "Agents read a clean text version in one request instead of parsing layout code.", "llmstxt.org"),
        check(negotiates, 1, "accept_markdown", "The server ignores Accept: text/markdown.",
              "Some agents ask for Markdown directly. Nice to have; needs a server or edge rule.", "Agent conventions", "low"),
        check(words >= 250, 3, "server_rendered_text", f"Only {words} words are in the raw HTML; the content may need JavaScript to appear.",
              "Many agents and AI crawlers do not run JavaScript.", "Vercel / OpenAI crawler notes", "high"),
        check(bool(types), 2, "structured_data", "No JSON-LD structured data.", "Agents use it to get facts right.", "Schema.org"),
        check(not unlabeled, 2, "form_labels", "Form fields without labels: " + ", ".join(map(str, unlabeled[:6])),
              "Agents fill forms by label, like screen readers do.", "W3C (WCAG 1.3.1)"),
        check(not nameless_btns, 1, "button_names", f"{len(nameless_btns)} button(s) have no accessible name.",
              "Agents and screen readers cannot tell what an unnamed button does.", "W3C (WCAG 4.1.2)"),
    ]
    a11y_basics = [
        check(bool(p.lang), 2, "lang", "No lang attribute.", "Needed for correct pronunciation by screen readers.", "W3C (WCAG 3.1.1)"),
        check(not imgs_no_alt, 3, "img_alt", f"{len(imgs_no_alt)} image(s) have no alt attribute.", "Screen readers skip or misread them.", "W3C (WCAG 1.1.1)", "high"),
        check(not bad_links, 2, "link_text", f"{len(bad_links)} link(s) have no text or vague text like 'click here'.",
              "Link text should say where it goes.", "W3C (WCAG 2.4.4)"),
        check(not unlabeled, 3, "form_labels", "Unlabeled form fields.", "Every field needs a label.", "W3C (WCAG 1.3.1)", "high"),
        check(not skips, 1, "heading_order", "Heading levels skip: " + ", ".join(skips[:5]), "Skipped levels break the page outline.", "W3C (WCAG 1.3.1)", "low"),
        check("skip" in html.lower() and "#main" in html.lower(), 1, "skip_link", "No skip-to-content link.", "Keyboard users skip the nav.", "W3C (WCAG 2.4.1)", "low"),
    ]
    growth_found = sorted(k for k, pat in GROWTH_TOOLS.items() if re.search(pat, html, re.I))
    growth = [
        check(any(k in growth_found for k in ("Google Analytics", "Google Tag Manager", "PostHog", "Plausible", "Fathom", "Netlify/Vercel Analytics", "Segment")), 3,
              "analytics", "No analytics detected.", "Without it you cannot tell which change helped.", "—"),
        check("A/B testing tool" in growth_found, 1, "ab_testing", "No A/B testing tool.", "Needed to test the experiments in this report.", "—", "low"),
        check(any(k in growth_found for k in ("Meta Pixel", "LinkedIn Insight", "Google Tag Manager")), 1, "ad_pixels",
              "No ad pixels (fine if you do not run ads).", "Only matters if you run paid ads.", "—", "low"),
    ]
    kb = len(html.encode()) / 1024
    speed = [
        check(secs < 0.8, 2, "ttfb", f"The HTML took {secs:.2f}s to arrive.", "Slow first bytes delay everything.", "web.dev"),
        check(kb < 150, 1, "html_size", f"The HTML is {kb:.0f} KB.", "Large HTML slows the first view on phones.", "web.dev"),
        check(len(p.scripts_src) <= 10, 1, "script_count", f"{len(p.scripts_src)} external scripts.", "Each script costs load time.", "web.dev"),
        check(len(p.imgs) == 0 or any(i.get("loading") == "lazy" for i in p.imgs) or len(p.imgs) <= 3, 1, "lazy_images",
              "Images below the fold are not lazy-loaded.", "Saves data and speeds up the first view.", "web.dev", "low"),
    ]
    cats = {
        "search_ai": {"name": "Search & AI search", "checks": search},
        "agent": {"name": "Agent usability", "checks": agent},
        "a11y_basics": {"name": "Accessibility basics (static; axe-core gives the real score)", "checks": a11y_basics},
        "growth": {"name": "Growth stack", "in_score": False, "checks": growth, "detected": growth_found},
        "speed": {"name": "Speed (rough; use PageSpeed Insights for the real score)", "in_score": False, "checks": speed},
    }
    for c in cats.values():
        c["score"] = score(c["checks"])
        c["label"] = label(c["score"])
    return {
        "url": final, "checked_at": time.strftime("%Y-%m-%d %H:%M"), "title": title, "description": desc,
        "h1": h1s, "headings": p.h[:40], "jsonld_types": sorted(set(types)), "words": words,
        "figures": figures[:10], "ctas": [a["text"] for a in p.anchors if a["text"]][:60],
        "llms_txt": llms_ok, "markdown_alternate": md_alt, "ai_bots_blocked": blocked,
        "categories": cats,
    }


def to_md(r: dict) -> str:
    if "error" in r:
        return f"# Website check\n\n{r['error']}\n"
    out = [f"# Website check: {r['url']}", f"Checked {r['checked_at']}. Title: \"{r['title']}\". H1: {r['h1']}", ""]
    for c in r["categories"].values():
        tag = "" if c.get("in_score", True) else " · not in score"
        out.append(f"## {c['name']}: {c['score']} of 100 ({c['label']}{tag})")
        if c.get("detected") is not None:
            out.append(f"Detected: {', '.join(c['detected']) or 'nothing'}")
        for ch in c["checks"]:
            if not ch["pass"]:
                out.append(f"- [{ch['severity']}] {ch['finding']} Why: {ch['why']} (Source: {ch['source']})")
        out.append("")
    return "\n".join(out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url")
    ap.add_argument("--md", action="store_true", help="print a readable summary instead of JSON")
    ap.add_argument("--out", help="also write the JSON here")
    a = ap.parse_args()
    result = run(a.url)
    if a.out:
        with open(a.out, "w") as f:
            json.dump(result, f, indent=2)
    print(to_md(result) if a.md else json.dumps(result, indent=2))
    sys.exit(1 if "error" in result else 0)

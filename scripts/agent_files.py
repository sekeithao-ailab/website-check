#!/usr/bin/env python3
"""Make the agent-readable files a site needs: a Markdown twin of each page and /llms.txt.

Reads local HTML files (the site's source folder), takes the <main> element
(or <body> if there is no <main>), and writes clean Markdown next to each page:
index.html -> index.md, studio.html -> studio.md. Then writes llms.txt listing
every page with its Markdown twin. Scripts, styles, forms, nav, footer, hidden elements and anything marked
data-md="skip" (use it for interactive widgets whose default numbers would read as facts) are dropped.

Standard library only.

    python3 -I agent_files.py SITE_DIR --base https://example.com \
        --name "Example Co" --summary "One sentence on what the business does." \
        index.html studio.html faq.html

Review every generated file before publishing: it is the business's own copy,
reformatted, and the summary line is yours to write. Then add, in each page head:
    <link rel="alternate" type="text/markdown" href="https://example.com/PAGE.md">
"""
from __future__ import annotations

import argparse
import os
import re
from html.parser import HTMLParser

SKIP = {"script", "style", "noscript", "svg", "form", "nav", "footer", "template", "select", "textarea"}
BLOCK = {"p", "div", "section", "article", "header", "figure", "figcaption", "details", "summary", "dl", "dt", "dd", "fieldset", "legend"}


class ToMarkdown(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out: list[str] = []
        self.skip = 0
        self.in_main = False
        self.saw_main = False
        self.depth_main = 0
        self.href: str | None = None
        self.link_text: list[str] = []
        self.list_stack: list[str] = []
        self.title = ""
        self._in_title = False
        self.desc = ""
        self.hidden_depth = 0
        self.in_heading = False
        self.row_cells = 0
        self.rows_in_table = 0

    def emit(self, s: str):
        if self.skip or self.hidden_depth:
            return
        if self.href is not None:
            self.link_text.append(s)
        else:
            self.out.append(s)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "title":
            self._in_title = True
        if tag == "meta" and (a.get("name") or "").lower() == "description":
            self.desc = a.get("content") or ""
        if tag == "main":
            self.in_main, self.saw_main = True, True
        if tag in SKIP:
            self.skip += 1
            return
        if a.get("aria-hidden") == "true" or "hidden" in a or a.get("data-md") == "skip":
            if tag not in ("input", "img", "br", "hr"):
                self.hidden_depth += 1
            return
        if self.hidden_depth:
            if tag not in ("input", "img", "br", "hr"):
                self.hidden_depth += 1
            return
        if re.fullmatch(r"h[1-6]", tag):
            self.in_heading = True
            self.emit("\n\n" + "#" * int(tag[1]) + " ")
        elif tag == "table":
            self.rows_in_table = 0
            self.emit("\n\n")
        elif tag == "tr":
            self.row_cells = 0
            self.emit("\n")
        elif tag == "caption":
            self.skip += 1
        elif tag in ("ul", "ol"):
            self.list_stack.append(tag)
            self.emit("\n")
        elif tag == "li":
            self.emit("\n" + "  " * (len(self.list_stack) - 1) + ("1. " if self.list_stack[-1:] == ["ol"] else "- "))
        elif tag in ("strong", "b"):
            self.emit("**")
        elif tag in ("em", "i"):
            self.emit("*")
        elif tag == "br":
            self.emit(" " if self.in_heading else "\n")
        elif tag == "a" and self.href is None and not self.skip:
            self.href = a.get("href") or ""
            self.link_text = []
        elif tag == "img" and a.get("alt"):
            self.emit(f"![{a['alt']}]({a.get('src', '')})")
        elif tag in ("th", "td"):
            self.row_cells += 1
            self.emit("| ")
        elif tag == "summary":
            self.emit("\n\n### ")
        elif tag in BLOCK:
            self.emit("\n\n")

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        if tag == "main":
            self.in_main = False
        if tag in SKIP or tag == "caption":
            self.skip = max(0, self.skip - 1)
            return
        if self.hidden_depth:
            self.hidden_depth -= 1
            return
        if tag in ("strong", "b"):
            self.emit("**")
        elif tag in ("em", "i"):
            self.emit("*")
        elif tag in ("ul", "ol"):
            if self.list_stack:
                self.list_stack.pop()
            self.emit("\n")
        elif tag == "a" and self.href is not None:
            text = " ".join("".join(self.link_text).split())
            href, self.href = self.href, None
            if text:
                self.emit(f"[{text}]({href})" if href and not href.startswith("#") else text)
        elif tag in ("th", "td"):
            self.emit(" ")
        elif tag == "tr":
            self.emit("|")
            self.rows_in_table += 1
            if self.rows_in_table == 1:
                self.emit("\n|" + " --- |" * self.row_cells)
        elif tag == "span":
            self.emit(" ")
        elif tag in ("strong", "b") and False:
            pass
        elif re.fullmatch(r"h[1-6]", tag):
            self.in_heading = False
            self.emit("\n\n")
        elif tag in BLOCK and tag not in ("tr",):
            self.emit("\n\n")

    def handle_data(self, data):
        if self._in_title:
            self.title += data
            return
        if self.skip or self.hidden_depth:
            return
        text = re.sub(r"\s+", " ", data)
        if text.strip() or (text == " " and self.out and not self.out[-1].endswith((" ", "\n"))):
            self.emit(text)


def convert(html: str) -> tuple[str, str, str]:
    """Return (title, description, markdown) for one page, preferring <main>."""
    m = re.search(r"<main\b[^>]*>(.*?)</main>", html, re.S | re.I)
    head = re.search(r"<head\b.*?</head>", html, re.S | re.I)
    body = m.group(0) if m else (re.search(r"<body\b.*?</body>", html, re.S | re.I) or [html])[0]
    p = ToMarkdown()
    p.feed((head.group(0) if head else "") + body)
    md = "".join(p.out)
    md = re.sub(r"[ \t]+\n", "\n", md)
    md = re.sub(r"\n[ \t]+(?=[^\s-])", "\n", md)
    md = re.sub(r"\n{3,}", "\n\n", md)
    md = re.sub(r"\*\*\s*\*\*", "", md)
    md = re.sub(r"\|[ \t]+\|", "| |", md)
    md = re.sub(r"[ \t]{2,}", " ", md)
    md = re.sub(r" +([,.;:!?)])", r"\1", md)
    md = re.sub(r"\*\*(\S[^*]*?)\*\*(?=\w)", r"**\1** ", md)
    md = re.sub(r"\n\n+(\|)", r"\n\1", md)
    md = re.sub(r"([^\n|])\n(\|)", r"\1\n\n\2", md)
    md = re.sub(r"(\|)\n\n(?=\|)", r"\1\n", md)
    return " ".join(p.title.split()), p.desc, md.strip() + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("site_dir")
    ap.add_argument("pages", nargs="+", help="HTML files relative to site_dir; the first is the homepage")
    ap.add_argument("--base", required=True, help="public origin, e.g. https://example.com")
    ap.add_argument("--name", required=True)
    ap.add_argument("--summary", required=True, help="one sentence, in the business's own words")
    ap.add_argument("--details", default="", help="optional extra paragraph for llms.txt")
    a = ap.parse_args()
    base = a.base.rstrip("/")
    rows = []
    for rel in a.pages:
        src = os.path.join(a.site_dir, rel)
        with open(src, encoding="utf-8") as f:
            title, desc, md = convert(f.read())
        md_rel = re.sub(r"\.html?$", ".md", rel)
        page_url = base + "/" + re.sub(r"(^|/)index\.html$", r"\1", re.sub(r"\.html$", "", rel)) if rel != "index.html" else base + "/"
        header = f"<!-- Text version of {page_url} for AI agents. Generated from the page; edit the page, then regenerate. -->\n\n"
        with open(os.path.join(a.site_dir, md_rel), "w", encoding="utf-8") as f:
            f.write(header + md)
        rows.append((title.split(" — ")[0].split(" | ")[0], page_url, base + "/" + md_rel, desc))
        print(f"wrote {md_rel} ({len(md.split())} words)")
    lines = [f"# {a.name}", "", f"> {a.summary}", ""]
    if a.details:
        lines += [a.details, ""]
    lines += ["## Pages", ""]
    for title, url, md_url, desc in rows:
        lines.append(f"- [{title}]({url}): {desc} Text version: {md_url}")
    with open(os.path.join(a.site_dir, "llms.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("wrote llms.txt")


if __name__ == "__main__":
    main()

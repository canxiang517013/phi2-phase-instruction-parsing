#!/usr/bin/env python3
"""Serve the knowledge base locally (offline, no dependencies).

The Markdown reader is rendered server-side: /knowledge_base/site/viewer.html?p=/knowledge_base/content/...
Only allowlisted project paths are readable; no outbound network requests are made.

Usage:
    python knowledge_base/serve.py
Then open http://127.0.0.1:8000/knowledge_base/site/
"""
import html
import http.server
import os
import posixpath
import re
import socketserver
import webbrowser
from urllib.parse import parse_qs, quote, urlparse

from markdown_it import MarkdownIt

ROOT = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(ROOT)
PORT = 8000
ALLOWED_PREFIXES = ("/knowledge_base/", "/docs/", "/experiments/", "/archive/", "/evaluation/", "/results/")
MD = MarkdownIt("commonmark").enable("table")


def safe_doc_path(raw):
    if not raw:
        raw = "/knowledge_base/content/01_project_overview.md"
    if raw.startswith(("http://", "https://", "//")):
        return None
    if raw.startswith("/"):
        path = posixpath.normpath(raw)
    else:
        path = posixpath.normpath(posixpath.join("/knowledge_base/site/", raw))
    if not path.endswith(".md"):
        return None
    if not path.startswith(ALLOWED_PREFIXES):
        return None
    return path


def rewrite_links(body, doc_path):
    def repl(match):
        href = match.group(1)
        if href.startswith(("#", "http://", "https://", "mailto:", "data:")):
            return match.group(0)
        base, _, anchor = href.partition("#")
        if not base:
            return match.group(0)
        target = posixpath.normpath(posixpath.join(posixpath.dirname(doc_path), base))
        if target.endswith(".md"):
            new = "/knowledge_base/site/viewer.html?p=" + quote(target)
        else:
            new = target
        if anchor:
            new += "#" + anchor
        return 'href="%s"' % html.escape(new)

    return re.sub(r'href="([^"]+)"', repl, body)


def render_page(doc_path):
    fs_path = os.path.join(REPO_ROOT, doc_path.lstrip("/"))
    real = os.path.realpath(fs_path)
    if not real.startswith(os.path.realpath(REPO_ROOT) + os.sep) or not os.path.isfile(real):
        raise FileNotFoundError(doc_path)
    text = open(real, encoding="utf-8").read()
    body = MD.render(text)
    body = re.sub(r"(<table>.*?</table>)", r'<div class="table-wrap">\1</div>', body, flags=re.S)
    body = rewrite_links(body, doc_path)
    title = posixpath.basename(doc_path)
    for line in text.splitlines():
        if line.startswith("# "):
            title = line[2:].strip()
            break
    parts = [p for p in doc_path.split("/") if p]
    crumb = " / ".join(html.escape(p) for p in parts[-3:])
    return """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s · 阅读器</title>
<link rel="stylesheet" href="/knowledge_base/site/assets/viewer.css"></head><body>
<div class="progress"><div id="progress-bar"></div></div>
<header class="vhead">
  <a class="back" href="/knowledge_base/site/index.html">← 返回知识库</a>
  <div class="crumb">%s</div>
  <div class="vactions">
    <button id="toggle-toc" class="ghost">目录</button>
    <a id="raw-link" class="ghost" href="%s" target="_blank">原文</a>
  </div>
</header>
<main class="vlayout">
  <aside class="toc" id="toc"><p class="toc-title">目录</p><nav id="toc-nav"></nav></aside>
  <article class="doc" id="doc">%s</article>
</main>
<footer class="vfoot"><span>项目知识库 · 离线阅读</span>
<a href="/knowledge_base/site/index.html">返回总览</a></footer>
<script src="/knowledge_base/site/assets/viewer.js"></script></body></html>""" % (
        html.escape(title), crumb, html.escape(doc_path), body)


class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map = {
        **http.server.SimpleHTTPRequestHandler.extensions_map,
        ".md": "text/plain; charset=utf-8",
        ".json": "application/json; charset=utf-8",
        ".js": "text/javascript; charset=utf-8",
        ".css": "text/css; charset=utf-8",
        ".html": "text/html; charset=utf-8",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=REPO_ROOT, **kwargs)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/knowledge_base/site/viewer.html":
            params = parse_qs(parsed.query)
            raw = params.get("p", [""])[0]
            doc_path = safe_doc_path(raw)
            if not doc_path:
                self.send_error(400, "Invalid document path")
                return
            try:
                page = render_page(doc_path)
            except FileNotFoundError:
                self.send_error(404, "Document not found")
                return
            data = page.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        super().do_GET()


def main():
    os.chdir(REPO_ROOT)
    url = "http://127.0.0.1:%d/knowledge_base/site/" % PORT
    print("Knowledge base:", url)
    print("Press Ctrl+C to stop.")
    try:
        webbrowser.open(url)
    except Exception:
        pass
    with socketserver.TCPServer(("127.0.0.1", PORT), Handler) as httpd:
        httpd.serve_forever()


if __name__ == "__main__":
    main()

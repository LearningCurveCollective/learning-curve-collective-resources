#!/usr/bin/env python3
"""Add a "Back to the library" link to every sheet: one in the header, one in the footer.

Safe to run again and again: a sheet that already has a link is left alone.
00 Publish.command runs it before each push, so a sheet that a builder rebuilds
gets its links back automatically.

    python3 _build/add_library_links.py            # add the links
    python3 _build/add_library_links.py --check    # only report what would change
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {"retired-sheets", "Claude outputs", "_build", ".claude", ".git", "assets"}

HEAD_LINK = ('<a href="{href}" class="lib-back" style="display:inline-block;margin-top:6px;'
             'font-size:13px;font-weight:600;color:var(--gold, #DDA25E);text-decoration:none;">'
             '&larr; Back to the library</a>')
TOP_BAR = ('<div class="lib-back-bar" style="background:#21442B;padding:7px 18px;font-size:13px;'
           'font-family:\'Switzer\',\'Space Grotesk\',system-ui,sans-serif;'
           'font-weight:600;line-height:1.4;"><a href="{href}" class="lib-back" style="color:#DDA25E;'
           'text-decoration:none;">&larr; Back to the library</a></div>')
FOOT_LINK = ('<p class="lib-back-foot" style="margin:0 0 10px;font-size:14px;font-weight:600;">'
             '<a href="{href}" style="color:var(--gold-light, #E8C08A);text-decoration:none;">'
             '&larr; Back to the library</a></p>')


def sheets():
    for dirpath, dirnames, filenames in os.walk(ROOT):
        rel_dir = os.path.relpath(dirpath, ROOT)
        if rel_dir == ".":
            dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
            continue  # top-level pages are the library's own hub pages
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in sorted(filenames):
            if name.endswith(".html"):
                yield os.path.join(rel_dir, name)


def add_links(rel_path, html):
    depth = rel_path.count(os.sep)
    href = "../" * depth + "index.html"
    changed = []

    if 'class="lib-back"' not in html:
        m = re.search(r'<div class="subtitle">.*?</div>', html, re.S)
        body = re.search(r'<body[^>]*>', html)
        if m and body and m.start() > body.end():
            html = html[:m.end()] + HEAD_LINK.format(href=href) + html[m.end():]
            changed.append("header")
        elif body:
            html = html[:body.end()] + TOP_BAR.format(href=href) + html[body.end():]
            changed.append("top bar")

    if 'class="lib-back-foot"' not in html:
        m = re.search(r'<div class="footer"[^>]*>|<footer[^>]*>', html)
        if m:
            html = html[:m.end()] + FOOT_LINK.format(href=href) + html[m.end():]
            changed.append("footer")
    return html, changed


def main():
    check = "--check" in sys.argv
    total = 0
    for rel in sheets():
        path = os.path.join(ROOT, rel)
        with open(path, encoding="utf-8") as f:
            html = f.read()
        new, changed = add_links(rel, html)
        if changed:
            total += 1
            print(("would add " if check else "added ") + " + ".join(changed) + ": " + rel)
            if not check:
                with open(path, "w", encoding="utf-8") as f:
                    f.write(new)
    print(f"{total} sheet(s) {'need' if check else 'got'} library links.")


if __name__ == "__main__":
    main()

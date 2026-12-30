"""Checks that the résumé PDF has one page and reads in the order of the web page, in four extractions by two extractors.

Usage: pdf-order.py PDF HTML. Needs pdftotext (poppler) and macOS, whose PDFKit is what Preview uses.
Every heading, bullet, term and description has to follow the one before it, with its spaces.
"""
import re
import subprocess
import sys
from html.parser import HTMLParser


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts, self.open = [], None

    def handle_starttag(self, tag, attrs):
        if tag in ("h2", "h3", "li", "dt", "dd"):
            self.open = tag
            self.parts.append("")

    def handle_endtag(self, tag):
        if tag == self.open:
            self.open = None

    def handle_data(self, data):
        if self.open:
            self.parts[-1] += data


def squeeze(text):
    return re.sub(r"\s+", " ", text).strip()


def run(*command):
    return squeeze(subprocess.run(command, check=True, capture_output=True, text=True).stdout)


pdf, html = sys.argv[1:]
page = Page()
page.feed(open(html, encoding="utf-8").read())
parts = [squeeze(part) for part in page.parts]
assert len(parts) > 20, "found too little text in the page"

pdfkit = """ObjC.import("PDFKit"); function run(a) {
  return $.PDFDocument.alloc.initWithURL($.NSURL.fileURLWithPath(a[0])).string.js }"""
texts = {
    "pdftotext": run("pdftotext", pdf, "-"),
    "pdftotext -raw": run("pdftotext", "-raw", pdf, "-"),
    "pdftotext -layout": run("pdftotext", "-layout", pdf, "-"),
    "PDFKit": run("osascript", "-l", "JavaScript", "-e", pdfkit, pdf),
}
pages = run("osascript", "-l", "JavaScript", "-e", pdfkit.replace("string.js", "pageCount"), pdf)
failed = pages != "1"
if failed:
    print(f"the PDF has {pages} pages instead of 1", file=sys.stderr)
for name, text in texts.items():
    at = 0
    for part in parts:
        found = text.find(part, at)
        if found < 0:
            why = "is out of order" if part in text else "is missing or has lost its spaces"
            print(f"{name}: {why}: {part[:70]}", file=sys.stderr)
            failed = True
            break
        at = found + len(part)
    else:
        print(f"{name}: {len(parts)} parts in order")
sys.exit(failed)

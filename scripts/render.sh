#!/bin/bash
# Renders the résumé PDF, the social preview and the PNG icons from the pages themselves.
# Needs macOS, Google Chrome, Python 3 and pdftotext (poppler). Uses a throwaway Chrome profile.
set -euo pipefail
cd "$(dirname "$0")/.."
chrome="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
port=4179
profile="$(mktemp -d)"
# Serve a copy, in which the variable font is replaced by static cuts for the PDF.
copy="$(mktemp -d)"
cp -R 404.html index.html resume assets scripts "$copy"
python3 - "$copy" <<'E'
import re, sys
css = open(sys.argv[1] + "/assets/css/site.css").read()
static = open(sys.argv[1] + "/scripts/pdf-fonts/fonts.css").read()
css, n = re.subn(r"@font-face \{\s*font-family: \"Archivo\";.*?\}\n", lambda _: static, css, count=1, flags=re.S)
assert n == 1, "the variable font is not where it was in site.css"
open(sys.argv[1] + "/assets/css/pdf-site.css", "w").write(css)
page = open(sys.argv[1] + "/resume/index.html").read()
assert "/assets/css/site.css" in page
open(sys.argv[1] + "/resume/index.html", "w").write(page.replace("/assets/css/site.css", "/assets/css/pdf-site.css"))
E
python3 -m http.server "$port" --bind 127.0.0.1 --directory "$copy" >/dev/null 2>&1 &
server=$!
trap 'kill $server; rm -rf "$profile" "$copy"' EXIT
sleep 1
shot() { "$chrome" --headless=new --user-data-dir="$profile" --hide-scrollbars --virtual-time-budget=4000 "$@" 2>/dev/null; }
# Chrome writes its user agent into the PDF as the creator and has no field for the author.
shot --user-agent="Chrome" --no-pdf-header-footer --print-to-pdf="$copy/resume.pdf" "http://127.0.0.1:$port/resume/"
python3 scripts/pdf-author.py "$copy/resume.pdf" "Tarik Perviz"
# A PDF that reads out of order, or loses its spaces, stops here and the old one stays.
python3 scripts/pdf-order.py "$copy/resume.pdf" resume/index.html
cp "$copy/resume.pdf" assets/tarik-perviz-resume.pdf
shot --window-size=1200,630 --screenshot=assets/img/og.png "http://127.0.0.1:$port/scripts/og.html"
shot --window-size=512,512 --screenshot="$profile/icon.png" "http://127.0.0.1:$port/assets/img/favicon.svg"
sips -z 180 180 "$profile/icon.png" --out assets/img/apple-touch-icon.png >/dev/null
sips -z 32 32 "$profile/icon.png" --out assets/img/favicon-32.png >/dev/null

"""Adds an author to a PDF made by Chrome, as an incremental update. Usage: pdf-author.py FILE NAME"""
import re
import sys

path, name = sys.argv[1:]
pdf = open(path, "rb").read()
trailer = pdf[pdf.rindex(b"trailer"):]
number = int(re.search(rb"/Info (\d+) 0 R", trailer)[1])
info = re.search(rb"(?:^|\n)%d 0 obj\s*<<(.*?)>>\s*endobj" % number, pdf, re.S)[1]
previous = int(re.search(rb"startxref\s+(\d+)", trailer)[1])
fields = re.search(rb"trailer\s*<<(.*?)>>", trailer, re.S)[1]
offset = len(pdf) + 1
update = b"\n%d 0 obj\n<<%s\n/Author (%s)>>\nendobj\n" % (number, info, name.encode("ascii"))
table = len(pdf) + len(update)
update += b"xref\n%d 1\n%010d 00000 n \ntrailer\n<<%s\n/Prev %d>>\nstartxref\n%d\n%%%%EOF\n" % (
    number, offset, fields, previous, table)
open(path, "ab").write(update)

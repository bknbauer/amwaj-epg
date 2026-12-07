#!/usr/bin/env python3
"""Adds a few channels the iptv-org grabbers do not cover, taken from the free Open-EPG Saudi Arabia guide
(https://www.open-epg.com/files/saudiarabia.xml), into guide files the app already loads.
Programme titles only, from yesterday to +5 days. A failed download leaves every file untouched."""
import re, sys, time, urllib.request, datetime
from xml.sax.saxutils import escape

SRC = "https://www.open-epg.com/files/saudiarabia.xml"
# open-epg channel id -> (target guide file, display name written into the guide)
WANT = {
    "MBCVARIETYEn.sa": ("elcinema-other-en.xml", "MBC Variety"),
    "TCMEn.sa": ("elcinema-other-en.xml", "TCM"),
    "DubaiOneEn.sa": ("elcinema-other-en.xml", "Dubai One EN Open-EPG"),
    "RotanaAflamPlusAr.sa": ("elcinema-egypt-ar.xml", "روتانا أفلام بلس"),
    "OSNtvShowcaseClassicsEn.sa": ("osn.com.xml", "OSNtv Showcase Classics"),
}

def main():
    try:
        req = urllib.request.Request(SRC, headers={"User-Agent": "Mozilla/5.0"})
        raw = urllib.request.urlopen(req, timeout=180).read().decode("utf-8", "replace")
    except Exception as e:
        print("open-epg download failed, skipping:", e); return
    now = datetime.datetime.now(datetime.timezone.utc)
    lo = (now - datetime.timedelta(days=1)).strftime("%Y%m%d%H%M%S")
    hi = (now + datetime.timedelta(days=5)).strftime("%Y%m%d%H%M%S")
    progs = {k: [] for k in WANT}
    for m in re.finditer(r'<programme start="(\d{14})( [+-]\d{4})?" stop="(\d{14})( [+-]\d{4})?" channel="([^"]+)"><title[^>]*>(.*?)</title>', raw):
        cid = m.group(5)
        if cid in progs and m.group(3) >= lo and m.group(1) <= hi:   # all open-epg times are +0000
            progs[cid].append('<programme start="%s%s" stop="%s%s" channel="%s"><title>%s</title></programme>' % (
                m.group(1), m.group(2) or "", m.group(3), m.group(4) or "", cid, m.group(6)))
    per_file = {}
    for cid, (fn, name) in WANT.items():
        if not progs[cid]:
            print("no programmes for", cid, "- not added"); continue
        per_file.setdefault(fn, []).append('<channel id="%s"><display-name>%s</display-name></channel>\n' % (cid, escape(name)) + "\n".join(progs[cid]) + "\n")
        print(cid, len(progs[cid]), "programmes ->", fn)
    for fn, blocks in per_file.items():
        try:
            s = open(fn, encoding="utf-8").read()
        except FileNotFoundError:
            print(fn, "missing, skipped"); continue
        i = s.rfind("</tv>")
        if i < 0: print(fn, "has no </tv>, skipped"); continue
        open(fn, "w", encoding="utf-8").write(s[:i] + "".join(blocks) + s[i:])

main()

# --- Arabic copies of a few MBC channels from our own shahid.mbc.net-ar.xml, put into elcinema-egypt-ar.xml
# (the app loads the English shahid guide only; the user wants MBC Masr and MBC Drama with Arabic titles). Ids get an "-ar" suffix.
def copy_arabic_mbc():
    src, dst = "shahid.mbc.net-ar.xml", "elcinema-egypt-ar.xml"
    ids = ["MBCMasr.eg@SD", "MBCMasr2.eg@SD", "MBCDrama.ae@SD"]
    try:
        s = open(src, encoding="utf-8").read(); d = open(dst, encoding="utf-8").read()
    except FileNotFoundError:
        print("shahid-ar or elcinema-egypt-ar missing, skipped"); return
    out = ""
    for i in ids:
        m = re.search(r'<channel id="%s">.*?</channel>' % re.escape(i), s, re.S)
        progs = re.findall(r'<programme [^>]*channel="%s".*?</programme>' % re.escape(i), s, re.S)
        if not m or len(progs) < 20:
            print(i, "not enough programmes in", src, "- not copied"); continue
        new = i + "-ar"
        out += m.group(0).replace('id="%s"' % i, 'id="%s"' % new, 1) + "\n"
        out += "\n".join(p.replace('channel="%s"' % i, 'channel="%s"' % new, 1) for p in progs) + "\n"
        print(new, len(progs), "programmes ->", dst)
    j = d.rfind("</tv>")
    if out and j >= 0:
        open(dst, "w", encoding="utf-8").write(d[:j] + out + d[j:])

copy_arabic_mbc()

# --- CBC (Egypt): English-titled schedule from arabic-tv.xml, copied into elcinema-other-en.xml (the app does not load arabic-tv.xml).
def copy_cbc():
    src, dst, i = "arabic-tv.xml", "elcinema-other-en.xml", "CBC.ae@SD"
    try:
        s = open(src, encoding="utf-8").read(); d = open(dst, encoding="utf-8").read()
    except FileNotFoundError:
        print("arabic-tv or elcinema-other-en missing, CBC skipped"); return
    m = re.search(r'<channel id="%s">.*?</channel>' % re.escape(i), s, re.S)
    progs = re.findall(r'<programme [^>]*channel="%s".*?</programme>' % re.escape(i), s, re.S)
    if not m or len(progs) < 20:
        print("CBC: not enough programmes, skipped"); return
    new = "CBC.eg@SD-en"
    out = m.group(0).replace('id="%s"' % i, 'id="%s"' % new, 1) + "\n" + "\n".join(p.replace('channel="%s"' % i, 'channel="%s"' % new, 1) for p in progs) + "\n"
    j = d.rfind("</tv>")
    if j >= 0:
        open(dst, "w", encoding="utf-8").write(d[:j] + out + d[j:]); print(new, len(progs), "programmes ->", dst)

copy_cbc()

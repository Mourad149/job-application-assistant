#!/usr/bin/env python3
"""Turn a plain-text cover letter into a one-page A4 PDF, using the profile for the header.

The body file holds the complete text, greeting and sign-off included, with blank lines
between paragraphs. Needs Chrome, Chromium or Edge (or set CHROME_PATH).
"""
import argparse, html, json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

CSS = """@page{size:A4;margin:20mm}body{font:11pt/1.5 Georgia,serif;color:#1d2733;margin:0}
h1,.s,.o{font-family:Helvetica,Arial,sans-serif}h1{font-size:20pt;margin:0}.s{font-size:10pt;color:#445}
.o{font-weight:bold;background:#f4f6f9;border-left:3px solid #1f3a8a;padding:8px 12px;margin:18px 0}
hr{border:0;border-top:2px solid #111;margin:10px 0}p{margin:0 0 10px}"""
SUBJECT = {"en": "Application: ", "fr": "Objet : Candidature au poste de "}
PREFIX = {"en": "Cover_Letter", "fr": "Lettre_Motivation"}


def find_browser():
    names = ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "msedge", "microsoft-edge"]
    paths = [
        os.environ.get("CHROME_PATH"), *(shutil.which(n) for n in names),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    ]
    return next((p for p in paths if p and Path(p).exists()), None)


def slug(s):
    return re.sub(r"[^\w]+", "_", s).strip("_")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--body", required=True)
    p.add_argument("--role", required=True)
    p.add_argument("--company", required=True)
    p.add_argument("--lang", choices=["en", "fr"], default="en")
    p.add_argument("--dir", default=os.environ.get("JOB_SEARCH_DIR", "job-search"))
    p.add_argument("--out", help="default: <dir>/letters/<name>.pdf")
    a = p.parse_args()

    prof = json.loads((Path(a.dir) / "profile.json").read_text(encoding="utf-8"))
    name = f"{prof['first_name']} {prof['last_name']}".strip()
    if not name:
        sys.exit("profile.json has no name yet.")
    browser = find_browser()
    if not browser:
        sys.exit("No Chrome, Chromium or Edge found. Set CHROME_PATH, or paste the letter as text.")

    e = html.escape
    paras = [x.strip() for x in re.split(r"\n\s*\n", Path(a.body).read_text(encoding="utf-8")) if x.strip()]
    contact = " · ".join(e(prof[k]) for k in ("address", "phone", "email") if prof.get(k))
    head = "<br>".join(x for x in (e(prof.get("headline", "")), contact) if x)
    doc = (f"<!doctype html><html lang={a.lang}><meta charset=utf-8><title>{e(name)}</title><style>{CSS}</style>"
           f"<h1>{e(name)}</h1><div class=s>{head}</div><hr><div class=o>{SUBJECT[a.lang]}{e(a.role)}</div>"
           + "".join("<p>" + e(x).replace("\n", "<br>") + "</p>" for x in paras))
    out = Path(a.out or Path(a.dir) / "letters" / f"{PREFIX[a.lang]}_{slug(a.company)}_{slug(name)}.pdf").resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    out.unlink(missing_ok=True)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        src = Path(t) / "letter.html"
        src.write_text(doc, encoding="utf-8")
        subprocess.run([browser, "--headless", "--disable-gpu", "--no-pdf-header-footer", f"--user-data-dir={t}/profile",
                        f"--print-to-pdf={out}", src.as_uri()], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90)
    if not out.exists():
        sys.exit("The browser did not produce a PDF.")
    pages = len(re.findall(rb"/Type\s*/Page\b", out.read_bytes()))
    print(out)
    if pages > 1:
        print(f"Warning: {pages} pages. Shorten the letter to one page.")


if __name__ == "__main__":
    main()

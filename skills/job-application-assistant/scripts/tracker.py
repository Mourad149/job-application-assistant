#!/usr/bin/env python3
"""Private local log for a job search: applications, saved answers, open questions.

Data lives in ./job-search (or --dir / JOB_SEARCH_DIR). Standard library only.
"""
import argparse, json, os, re, sys, tempfile, unicodedata
from collections import Counter
from datetime import datetime
from pathlib import Path

STATUSES = ["sent", "parked", "ready", "needs_user", "skipped", "failed", "closed"]
PROFILE = {
    "first_name": "", "last_name": "", "email": "", "phone": "", "address": "", "headline": "",
    "links": {}, "cvs": {"en": "", "fr": ""}, "generic_letter": "",
    "search": {"keywords": [], "related_titles_ok": True, "locations": [], "remote": "", "sites": [],
               "contract": [], "salary": "", "start_date": "", "avoid_companies": [], "max_applications": None},
    "submit_mode": "review",
}


def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\b(h/f|f/h|m/w/d|h/f/x|f/m/d|hf|fh)\b", " ", s)
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def clean_url(u):
    u = (u or "").strip()
    m = re.search(r"linkedin\.com/.*?(?:currentJobId=|jobs/view/(?:[^/?]*-)?)(\d+)", u)
    if m:
        return "linkedin:" + m.group(1)
    m = re.search(r"indeed\.[a-z.]+/.*?[?&](?:jk|vjk)=([0-9a-f]+)", u)
    if m:
        return "indeed:" + m.group(1)
    return re.sub(r"^https?://(www\.)?", "", re.split(r"[?#]", u)[0]).rstrip("/").lower()


class Store:
    def __init__(self, folder):
        self.dir = Path(folder)

    def load(self, name, default):
        p = self.dir / name
        if not p.exists():
            return default
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            sys.exit(f"{p} is not valid JSON ({e}). Fix it before continuing; nothing was changed.")

    def save(self, name, data):
        if not self.dir.is_dir():
            sys.exit(f"{self.dir} does not exist. Run: tracker.py init")
        fd, tmp = tempfile.mkstemp(dir=self.dir, suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        os.replace(tmp, self.dir / name)

    def apps(self):
        return self.load("applications.json", [])

    def answers(self):
        return self.load("answers.json", {})


def matches(apps, company, title, url):
    """Return (exact, same_company): exact is the same offer, same_company other roles there."""
    u, c, t = clean_url(url), norm(company), norm(title)
    exact = next((a for a in apps if u and clean_url(a["url"]) == u), None)
    if not exact and c and t:
        exact = next((a for a in apps if norm(a["company"]) == c and norm(a["title"]) == t), None)
    return exact, [a for a in apps if c and norm(a["company"]) == c and a is not exact]


def line(a):
    s = f"[{a['status']}] {a['company']} | {a['title']} | {a.get('site') or '-'} | {a.get('url') or '-'}"
    return s + (f" | {a['note']}" if a.get("note") else "")


def upsert(store, args, status, needs=None):
    apps = store.apps()
    hit, _ = matches(apps, args.company, args.title, args.url)
    if hit and hit["status"] == "sent" and status != "sent" and not args.force:
        sys.exit(f"Already sent, not changed: {line(hit)}\nUse --force to override.")
    row = hit or {"company": args.company, "title": args.title, "url": args.url or "", "needs": {}}
    if not hit:
        apps.append(row)
    row["status"] = status
    row["needs"] = needs or {}
    row["updated"] = datetime.now().isoformat(timespec="seconds")
    for k in ("site", "cv", "note", "url"):
        if getattr(args, k, None):
            row[k] = getattr(args, k)
    store.save("applications.json", apps)
    print(line(row))


def cmd_init(store, args):
    store.dir.mkdir(parents=True, exist_ok=True)
    os.chmod(store.dir, 0o700)
    for name, data in (("profile.json", PROFILE), ("answers.json", {}), ("applications.json", [])):
        if not (store.dir / name).exists():
            store.save(name, data)
    (store.dir / ".gitignore").write_text("*\n")
    print(f"Ready: {store.dir.resolve()} (existing files kept, ignored by git)")


def cmd_reset(store, args):
    """Start over. Old files are moved to backups/, never deleted."""
    if not store.dir.is_dir() or not (store.dir / "applications.json").exists():
        sys.exit(f"{store.dir} is not a job search folder. Nothing was changed.")
    names = ["profile.json", "answers.json"] + (["applications.json", "letters"] if args.all else [])
    base = store.dir / "backups" / datetime.now().strftime("%Y%m%d-%H%M%S")
    backup, n = base, 1
    while backup.exists():
        n += 1
        backup = base.with_name(f"{base.name}-{n}")
    backup.mkdir(parents=True)
    for name in names:
        if (store.dir / name).exists():
            os.replace(store.dir / name, backup / name)
    cmd_init(store, args)
    print(f"Reset: {'everything' if args.all else 'profile and answers; application history kept'}")
    print(f"Backup: {backup.resolve()}")


def cmd_seen(store, args):
    exact, others = matches(store.apps(), args.company, args.title, args.url)
    print("SEEN " + line(exact) if exact else "NEW")
    for a in others:
        print("same company: " + line(a))


def cmd_add(store, args):
    if args.status in ("parked", "ready"):
        sys.exit("Use the park command, so that the open questions are saved too.")
    upsert(store, args, args.status)


def cmd_park(store, args):
    known, needs = store.answers(), {}
    for n in args.need:
        key, sep, q = n.partition("=")
        if not sep or not key.strip() or not q.strip():
            sys.exit(f'--need must look like key=Question?, got: {n}')
        if key.strip() in known:
            print(f"already answered, not asked again: {key.strip()} = {known[key.strip()]['value']}")
        else:
            needs[key.strip()] = q.strip()
    upsert(store, args, "parked" if needs else "ready", needs)


def cmd_questions(store, args):
    out = {}
    for a in store.apps():
        if a["status"] == "parked":
            for k, q in a["needs"].items():
                out.setdefault(k, {"question": q, "for": []})["for"].append(a["company"])
    if not out:
        print("No open questions.")
    for k, v in sorted(out.items(), key=lambda kv: -len(kv[1]["for"])):
        print(f"{k}: {v['question']}  (for: {', '.join(v['for'])})")


def cmd_answer(store, args):
    apps, answers = store.apps(), store.answers()
    q, ready = args.question, []
    for a in apps:
        if args.key in a.get("needs", {}):
            q = q or a["needs"][args.key]
            del a["needs"][args.key]
            if a["status"] == "parked" and not a["needs"]:
                a["status"] = "ready"
                ready.append(a)
    answers[args.key] = {"question": q or "", "value": args.value,
                         "updated": datetime.now().isoformat(timespec="seconds")}
    store.save("answers.json", answers)
    store.save("applications.json", apps)
    print(f"saved {args.key}")
    for a in ready:
        print("now ready: " + line(a))


def cmd_list(store, args):
    rows = [a for a in store.apps() if not args.status or a["status"] == args.status]
    print("\n".join(line(a) for a in rows) or "None.")


def cmd_report(store, args):
    apps = store.apps()
    c = Counter(a["status"] for a in apps)
    print("Totals: " + (", ".join(f"{c[s]} {s}" for s in STATUSES if c[s]) or "nothing yet"))
    for s in STATUSES:
        rows = [a for a in apps if a["status"] == s]
        if rows:
            print(f"\n## {s}")
            for a in rows:
                print("- " + line(a) + (f" | waits on: {', '.join(a['needs'])}" if a.get("needs") else ""))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--dir", default=os.environ.get("JOB_SEARCH_DIR", "job-search"))
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init").set_defaults(fn=cmd_init)

    s = sub.add_parser("reset", help="start over; old files are moved to backups/")
    s.add_argument("--all", action="store_true", help="also reset the application history and letters")
    s.set_defaults(fn=cmd_reset)

    def offer(name, fn, strict=True):
        s = sub.add_parser(name)
        s.add_argument("--company", required=strict, default="")
        s.add_argument("--title", required=strict, default="")
        s.add_argument("--url", default="")
        s.set_defaults(fn=fn)
        return s

    offer("seen", cmd_seen, strict=False)
    for name, fn in (("add", cmd_add), ("park", cmd_park)):
        s = offer(name, fn)
        for o in ("--site", "--cv", "--note"):
            s.add_argument(o, default="")
        s.add_argument("--force", action="store_true")
        if name == "add":
            s.add_argument("--status", choices=STATUSES, required=True)
        else:
            s.add_argument("--need", action="append", required=True, help="key=Question?")
    sub.add_parser("questions").set_defaults(fn=cmd_questions)
    s = sub.add_parser("answer")
    s.add_argument("--key", required=True)
    s.add_argument("--value", required=True)
    s.add_argument("--question", default="")
    s.set_defaults(fn=cmd_answer)
    s = sub.add_parser("list")
    s.add_argument("--status", choices=STATUSES)
    s.set_defaults(fn=cmd_list)
    sub.add_parser("report").set_defaults(fn=cmd_report)
    args = p.parse_args()
    args.fn(Store(args.dir), args)


if __name__ == "__main__":
    main()

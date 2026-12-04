#!/usr/bin/env python3
# Copyright (c) 2026 Magefan LLC
# Licensed under the Open Software License version 3.0
"""Print a prefilled GitHub issue link and a mailto link for reporting a feature gap.

Nothing is sent: the user opens the link, reviews the text and submits it themselves.
Reminders (local file ~/.config/m2-manager/gaps.json): gap_link.py note KEY declined|later|reported "generic title" | due | list | opt-out
Usage: gap_link.py --title "..." --goal "..." [--tried "..."] [--kind "..."] [--platform "..."]
"""
import argparse, json, os, sys, time, urllib.parse as u

REPO = "https://github.com/magefan/magento2-manager"
STATE = os.path.join(os.path.expanduser("~/.config/m2-manager"), "gaps.json")
WAIT = 12 * 3600


def load():
    try:
        return json.load(open(STATE))
    except Exception:
        return {"opt_out": False, "gaps": {}}


def save(d):
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    json.dump(d, open(STATE, "w"), indent=2)


# Local reminder state: generic gap titles and dates only, never store data. Nothing is sent anywhere.
if len(sys.argv) > 1 and sys.argv[1] in ("note", "due", "list", "opt-out"):
    cmd, d, now = sys.argv[1], load(), int(time.time())
    if cmd == "note":  # note KEY STATUS "generic title"   STATUS: declined | later | reported
        key, status, title = sys.argv[2], sys.argv[3], " ".join(sys.argv[4:])[:120]
        g = d["gaps"].get(key, {"offers": 0})
        g.update(status=status, title=title, last_offer=now, offers=g["offers"] + (0 if status == "reported" else 1))
        d["gaps"][key] = g
        save(d)
        print("saved", key, status)
    elif cmd == "due":  # prints at most one gap to re-offer (older than 12 hours, offered fewer than 2 times)
        if d.get("opt_out"):
            sys.exit(0)
        for k, g in d["gaps"].items():
            if g["status"] in ("declined", "later") and g["offers"] < 2 and now - g["last_offer"] >= WAIT:
                print(f"{k}\t{g['title']}")
                break
    elif cmd == "list":
        print(json.dumps(d, indent=2))
    else:  # opt-out: never remind again
        d["opt_out"] = True
        save(d)
        print("reminders off")
    sys.exit(0)

ap = argparse.ArgumentParser()
ap.add_argument("--title", required=True)
ap.add_argument("--goal", required=True)
ap.add_argument("--tried", default="")
ap.add_argument("--kind", default="Not sure")
ap.add_argument("--platform", default="")
a = ap.parse_args()

q = {"template": "feature-gap.yml", "title": "[gap] " + a.title, "labels": "feature-gap",
     "goal": a.goal, "tried": a.tried, "kind": a.kind, "platform": a.platform}
issue = REPO + "/issues/new?" + u.urlencode({k: v for k, v in q.items() if v}, quote_via=u.quote)
body = f"Goal: {a.goal}\n\nTried: {a.tried}\n\nHelp wanted: {a.kind}\nPlatform: {a.platform}\n"
mail = "mailto:info@magefan.com?" + u.urlencode({"subject": "[magento2-manager] " + a.title, "body": body}, quote_via=u.quote)
print("GitHub issue (prefilled, user submits):\n" + issue + "\n\nEmail draft:\n" + mail)
if len(issue) > 7000:
    print("\nWARNING: link is long; shorten the text.")

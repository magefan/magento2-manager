#!/usr/bin/env python3
# Copyright (c) 2026 Magefan LLC
# Licensed under the Open Software License version 3.0
"""Magento 2 REST client used by the magento2-manager plugin (Python stdlib only).

Profiles live in ~/.config/m2-manager/profiles.json. One profile = one store + one token,
so a store can have several profiles with different permissions:

  {
    "shop-admin": {"url": "https://shop.example.com", "token_env": "SHOP_ADMIN_TOKEN", "store": "all"},
    "shop-ro":    {"url": "https://shop.example.com", "token_file": "~/.config/m2-manager/shop-ro.token",
                   "readonly": true, "note": "orders + customers, read only"}
  }

Token sources, first match wins: env MAGENTO_TOKEN, profile token_env, token_file, token.
Env MAGENTO_URL / MAGENTO_STORE / MAGENTO_PROFILE also override.

Safety: every request that is not a GET is a DRY RUN unless --yes is passed. Read-only
profiles refuse writes outright. Executed writes are appended to audit.log (no tokens, no bodies).
"""
import argparse, base64, datetime, json, mimetypes, os, stat, sys, urllib.error, urllib.parse, urllib.request

DIR = os.path.expanduser("~/.config/m2-manager")
CFG = os.path.join(DIR, "profiles.json")
AUDIT = os.path.join(DIR, "audit.log")


def load_profiles():
    if not os.path.exists(CFG):
        return {}
    with open(CFG) as f:
        return json.load(f)


def token_source(p):
    """Return (token, where) for a profile dict."""
    if os.environ.get("MAGENTO_TOKEN"):
        return os.environ["MAGENTO_TOKEN"], "env MAGENTO_TOKEN"
    if p.get("token_env"):
        v = os.environ.get(p["token_env"])
        return (v, f"env {p['token_env']}") if v else (None, f"env {p['token_env']} (NOT SET)")
    if p.get("token_file"):
        fp = os.path.expanduser(p["token_file"])
        if os.path.exists(fp):
            return open(fp).read().strip() or None, f"file {p['token_file']}"
        return None, f"file {p['token_file']} (MISSING)"
    if p.get("token"):
        return p["token"], "profile file"
    return None, "none"


def resolve(args):
    profiles = load_profiles()
    name = args.profile or os.environ.get("MAGENTO_PROFILE") or (next(iter(profiles)) if len(profiles) == 1 else None)
    if name and name not in profiles and not os.environ.get("MAGENTO_URL"):
        sys.exit(f"Profile '{name}' not found in {CFG}. Available: {', '.join(profiles) or 'none'}")
    p = dict(profiles.get(name, {})) if name else {}
    url = os.environ.get("MAGENTO_URL") or p.get("url")
    token, where = token_source(p)
    store = args.store or os.environ.get("MAGENTO_STORE") or p.get("store") or "all"
    if not url or not token:
        sys.exit(f"No usable store/token (token source: {where}). Add a profile to {CFG} "
                 f"(run: mage.py add-profile ...) or set MAGENTO_URL and MAGENTO_TOKEN."
                 + (f" Profiles: {', '.join(profiles)}; pick one with -p." if profiles else ""))
    return name or "(env)", url.rstrip("/"), token, store, bool(p.get("readonly"))


def audit(profile, method, full, status):
    try:
        os.makedirs(DIR, exist_ok=True)
        with open(AUDIT, "a") as f:
            f.write(f"{datetime.datetime.now().isoformat(timespec='seconds')}\t{profile}\t{method}\t{full}\t{status}\n")
    except OSError:
        pass


def call(args, method, path, body=None, raw_prefix=None, is_read=False):
    pname, url, token, store, readonly = resolve(args)
    method = method.upper()
    if path.startswith("http"):
        full = path
    else:
        path = path if path.startswith("/") else "/" + path
        prefix = raw_prefix if raw_prefix is not None else f"/rest/{store}"
        full = url + prefix + path
    writes = method != "GET" and not (is_read or getattr(args, "read", False))
    if writes and readonly:
        sys.exit(f"REFUSED: profile '{pname}' is read-only. Use a profile with write permission for {method} {full}")
    if writes and not getattr(args, "yes", False):
        print(f"DRY RUN (nothing sent). Profile '{pname}' would send:\n{method} {full}", file=sys.stderr)
        if body is not None:
            print(json.dumps(body, indent=2, ensure_ascii=False)[:4000], file=sys.stderr)
        print("Show this to the user. After they approve, re-run the same command with --yes.", file=sys.stderr)
        sys.exit(3)
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(full, data=data, method=method)
    req.add_header("Authorization", f"Bearer {token}")
    req.add_header("Content-Type", "application/json")
    req.add_header("Accept", "application/json")
    if args.verbose:
        print(f"> [{pname}] {method} {full}", file=sys.stderr)
    try:
        with urllib.request.urlopen(req, timeout=args.timeout) as r:
            txt = r.read().decode() or "null"
            if writes:
                audit(pname, method, full, r.status)
            return json.loads(txt)
    except urllib.error.HTTPError as e:
        txt = e.read().decode(errors="replace")
        if writes:
            audit(pname, method, full, e.code)
        try:
            err = json.loads(txt)
            msg = err.get("message", txt)
            params = err.get("parameters")
            if isinstance(params, list):
                for i, v in enumerate(params, 1):
                    msg = msg.replace(f"%{i}", str(v))
            elif isinstance(params, dict):
                for k, v in params.items():
                    msg = msg.replace(f"%{k}", str(v))
            if err.get("errors"):
                msg += " | " + "; ".join(x.get("message", "") for x in err["errors"])
        except (ValueError, AttributeError):
            msg = txt[:500]
        sys.exit(f"HTTP {e.code} {method} {full}\n{msg}")
    except urllib.error.URLError as e:
        sys.exit(f"Connection error for {full}: {e.reason}")


def seg(s):
    return urllib.parse.quote(str(s), safe="")


def criteria(filters, ors, size, page, sort):
    """filters: list of (field, cond, value), each its own AND group. ors: extra filters OR'ed into group 0."""
    q = {}

    def put(gi, fi, field, cond, value):
        b = f"searchCriteria[filter_groups][{gi}][filters][{fi}]"
        q[b + "[field]"] = field
        q[b + "[condition_type]"] = cond
        q[b + "[value]"] = "1" if cond in ("null", "notnull") else value

    for gi, (field, cond, value) in enumerate(filters):
        put(gi, 0, field, cond, value)
    for fi, (field, cond, value) in enumerate(ors, 1):
        put(0, fi, field, cond, value)
    q["searchCriteria[pageSize]"] = str(size)
    q["searchCriteria[currentPage]"] = str(page)
    if sort:
        field, _, d = sort.partition(":")
        q["searchCriteria[sortOrders][0][field]"] = field
        q["searchCriteria[sortOrders][0][direction]"] = (d or "ASC").upper()
    return urllib.parse.urlencode(q)


def trim(obj, fields):
    if not fields:
        return obj
    keep = [f.strip() for f in fields.split(",")]

    def pick(p):
        if not isinstance(p, dict):
            return p
        out = {}
        ca = {a.get("attribute_code"): a.get("value") for a in p.get("custom_attributes", []) or []}
        for k in keep:
            if k in p:
                out[k] = p[k]
            elif k in ca:
                out[k] = ca[k]
        return out

    if isinstance(obj, dict) and "items" in obj:
        return {"total_count": obj.get("total_count"), "items": [pick(i) for i in obj["items"] or []]}
    if isinstance(obj, dict):
        return pick(obj)
    return obj


def body_arg(s):
    if s is None:
        return None
    if s == "-":
        return json.load(sys.stdin)
    if s.startswith("@"):
        with open(os.path.expanduser(s[1:])) as f:
            return json.load(f)
    return json.loads(s)


def out(obj):
    print(json.dumps(obj, indent=2, ensure_ascii=False))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("-p", "--profile", help="profile name (store + token)")
    ap.add_argument("--store", help="store code in URL: all (global, default), default, or a store view code")
    ap.add_argument("--timeout", type=int, default=60)
    ap.add_argument("-v", "--verbose", action="store_true")
    ap.add_argument("--yes", action="store_true", help="actually send writes (only after the user approved)")
    ap.add_argument("--read", action="store_true", help="mark a POST/PUT as a read-only query (e.g. base-prices-information)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("profiles", help="list profiles (never prints tokens)")

    ad = sub.add_parser("add-profile", help="create/update a profile (token itself is never typed here)")
    ad.add_argument("name"); ad.add_argument("--url", required=True)
    ad.add_argument("--token-env", help="name of an env var holding the token")
    ad.add_argument("--token-file", help="path to a file holding only the token")
    ad.add_argument("--default-store", default="all")
    ad.add_argument("--readonly", action="store_true")
    ad.add_argument("--note", default="")

    sub.add_parser("ping", help="check URL + token against the selected profile")

    g = sub.add_parser("get", help="get product by SKU")
    g.add_argument("sku"); g.add_argument("--fields")

    s = sub.add_parser("search", help="search any list endpoint: FIELD COND VALUE")
    s.add_argument("field"); s.add_argument("cond"); s.add_argument("value", nargs="?", default="")
    s.add_argument("-e", "--endpoint", default="/V1/products",
                   help="list endpoint, default /V1/products. e.g. /V1/orders /V1/customers/search /V1/categories/list /V1/cmsPage/search")
    s.add_argument("--and", nargs=3, action="append", default=[], metavar=("FIELD", "COND", "VALUE"), help="AND another filter")
    s.add_argument("--or", nargs=3, action="append", default=[], metavar=("FIELD", "COND", "VALUE"), help="OR with the first filter")
    s.add_argument("--size", type=int, default=20)
    s.add_argument("--page", type=int, default=1)
    s.add_argument("--sort", help="field[:ASC|DESC]")
    s.add_argument("--fields", help="comma list, e.g. sku,name,price,status")
    s.add_argument("--all-pages", action="store_true", help="fetch every page")

    r = sub.add_parser("req", help="raw request: METHOD PATH [JSON | @file | -]")
    r.add_argument("method"); r.add_argument("path"); r.add_argument("body", nargs="?")
    r.add_argument("--raw-prefix", help="override '/rest/{store}' prefix, e.g. /rest/all/async/bulk")

    im = sub.add_parser("image-add", help="upload image to product")
    im.add_argument("sku"); im.add_argument("file")
    im.add_argument("--roles", default="", help="image,small_image,thumbnail,swatch_image")
    im.add_argument("--label", default="")
    im.add_argument("--position", type=int, default=0)

    a = ap.parse_args()

    if a.cmd == "profiles":
        res = {}
        for k, v in load_profiles().items():
            _, where = token_source({kk: vv for kk, vv in v.items()})
            res[k] = {"url": v.get("url"), "store": v.get("store", "all"), "token": where,
                      "readonly": bool(v.get("readonly")), "note": v.get("note", "")}
        out(res)
    elif a.cmd == "add-profile":
        os.makedirs(DIR, exist_ok=True)
        profiles = load_profiles()
        p = {"url": a.url.rstrip("/"), "store": a.default_store}
        if a.token_env: p["token_env"] = a.token_env
        if a.token_file: p["token_file"] = a.token_file
        if a.readonly: p["readonly"] = True
        if a.note: p["note"] = a.note
        profiles[a.name] = p
        with open(CFG, "w") as f:
            json.dump(profiles, f, indent=2)
        os.chmod(CFG, stat.S_IRUSR | stat.S_IWUSR)
        _, where = token_source(p)
        out({"saved": a.name, "token": where})
    elif a.cmd == "ping":
        v = call(a, "GET", "/V1/store/storeViews")
        out({"ok": True, "store_views": [{"id": x.get("id"), "code": x.get("code"), "name": x.get("name")} for x in v]})
    elif a.cmd == "get":
        out(trim(call(a, "GET", f"/V1/products/{seg(a.sku)}"), a.fields))
    elif a.cmd == "search":
        filters = [(a.field, a.cond, a.value)] + [tuple(x) for x in a.__dict__["and"]]
        ors = [tuple(x) for x in a.__dict__["or"]]
        ep = a.endpoint if a.endpoint.startswith("/") else "/" + a.endpoint
        page, items, total = a.page, [], None
        while True:
            res = call(a, "GET", f"{ep}?" + criteria(filters, ors, a.size, page, a.sort))
            total = res.get("total_count")
            items += res.get("items") or []
            if not a.all_pages or len(items) >= (total or 0) or not res.get("items"):
                break
            page += 1
        out(trim({"total_count": total, "items": items}, a.fields))
    elif a.cmd == "req":
        out(call(a, a.method, a.path, body_arg(a.body), a.raw_prefix))
    elif a.cmd == "image-add":
        with open(os.path.expanduser(a.file), "rb") as f:
            data = base64.b64encode(f.read()).decode()
        mime = mimetypes.guess_type(a.file)[0] or "image/jpeg"
        entry = {"media_type": "image", "label": a.label, "position": a.position, "disabled": False,
                 "types": [t for t in a.roles.split(",") if t],
                 "content": {"base64_encoded_data": data, "type": mime, "name": os.path.basename(a.file)}}
        out(call(a, "POST", f"/V1/products/{seg(a.sku)}/media", {"entry": entry}))


if __name__ == "__main__":
    main()

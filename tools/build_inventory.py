#!/usr/bin/env python3
"""Turn raw database exports from the Claude editor into inventory.json.

Usage:
  python3 tools/build_inventory.py SPOTS.jsonl ITEMS.jsonl CONFIG.json [OUT]

SPOTS.jsonl / ITEMS.jsonl: one document per line, as the artifact database
lists them: {"id": ..., "data": {...}, "updatedAt": ...}. A bare data object
per line also works. CONFIG.json: the meta/config document's data.

Prints CHANGED if OUT (default inventory.json) was rewritten, UNCHANGED if
the content is identical, so a sync only commits when something moved.
Photos are left out on purpose: they need a Claude login to load.
"""
import json, sys, pathlib

SPOT_KEYS = ["id", "room", "kind", "label", "note"]
ITEM_KEYS = ["id", "name", "qty", "owner", "cat", "status", "note", "spot", "since"]


def read_docs(path):
    docs = []
    text = pathlib.Path(path).read_text(encoding="utf-8").strip()
    if not text:
        return docs
    if text.startswith("["):
        rows = json.loads(text)
    else:
        rows = [json.loads(l) for l in text.splitlines() if l.strip().startswith("{")]
    for r in rows:
        data = r.get("data", r) if isinstance(r, dict) else {}
        if not isinstance(data, dict):
            continue
        d = dict(data)
        d.setdefault("id", r.get("id"))
        d["_updated"] = r.get("updatedAt") or ""
        if d.get("id"):
            docs.append(d)
    return docs


def pick(d, keys):
    return {k: d.get(k) for k in keys if d.get(k) not in (None, "")}


def main():
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    spots_raw, items_raw = read_docs(sys.argv[1]), read_docs(sys.argv[2])
    cfg_text = pathlib.Path(sys.argv[3]).read_text(encoding="utf-8").strip() or "{}"
    cfg = json.loads(cfg_text)
    cfg = cfg.get("data", cfg)
    out = pathlib.Path(sys.argv[4] if len(sys.argv) > 4 else "inventory.json")

    stamps = [d["_updated"] for d in spots_raw + items_raw if d["_updated"]]
    names = cfg.get("names") if isinstance(cfg.get("names"), list) and len(cfg["names"]) == 2 else ["", ""]
    new = {
        "changed": max(stamps) if stamps else None,
        "names": [str(n)[:20] for n in names],
        "spots": sorted((pick(d, SPOT_KEYS) for d in spots_raw), key=lambda s: s["id"]),
        "items": sorted((pick(d, ITEM_KEYS) for d in items_raw), key=lambda i: (i.get("spot", ""), i.get("name", "").lower(), i["id"])),
    }
    old = None
    if out.exists():
        try:
            old = json.loads(out.read_text(encoding="utf-8"))
        except ValueError:
            pass
    if old == new:
        print("UNCHANGED")
        return
    out.write_text(json.dumps(new, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"CHANGED: {len(new['spots'])} spots, {len(new['items'])} items")


if __name__ == "__main__":
    main()

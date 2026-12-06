"""Validate data/interactions.json against data/interactions.schema.json and print counts.

    .venv/bin/python blender/tools/validate_interactions.py
"""
import collections
import json
import pathlib
import sys

import jsonschema

ROOT = pathlib.Path(__file__).resolve().parents[2]
doc = json.loads((ROOT / "data" / "interactions.json").read_text())
schema = json.loads((ROOT / "data" / "interactions.schema.json").read_text())
errors = sorted(jsonschema.Draft202012Validator(schema).iter_errors(doc), key=lambda e: list(e.path))
for e in errors[:20]:
    print("SCHEMA", "/".join(map(str, e.path)), e.message[:200])
items = doc["items"]
ids = collections.Counter(i["id"] for i in items)
dups = [k for k, v in ids.items() if v > 1]
by_type = collections.Counter(i["type"] for i in items)
by_room = collections.defaultdict(collections.Counter)
for i in items:
    for r in (i.get("rooms") or [i.get("room") or "?"]):
        by_room[r][i["type"]] += 1
print(f"VALID {not errors and not dups}: {len(items)} items, schema errors {len(errors)}, duplicate ids {dups}")
print("per type:", dict(sorted(by_type.items())))
for r in sorted(by_room):
    print(f"  {r:9s}", dict(sorted(by_room[r].items())))
limited = [i for i in items if i.get("clearance_ok") is False]
print(f"cannot open fully: {len(limited)}")
sys.exit(1 if errors or dups else 0)

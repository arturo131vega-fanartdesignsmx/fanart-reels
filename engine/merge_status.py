"""Merge this run's state/status.json into the latest one on origin/main (used when a rebase conflicts).
Per item: keep every key from both sides; for the same key this run's value wins, except that a
publish record (ig / fb / done) already on main is never dropped."""
import json, sys
ours, theirs, out = sys.argv[1:4]
o, t = json.load(open(ours)), json.load(open(theirs))
try:
    b = json.load(open(sys.argv[4]))  # status at the start of this run: only items this run changed are merged
except Exception:
    b = {}
m = dict(t)
for k, v in o.items():
    if b.get(k) == v:
        continue
    base = dict(t.get(k, {}))
    base.update(v)
    for keep in ("ig", "fb", "done"):
        if t.get(k, {}).get(keep) and not v.get(keep):
            base[keep] = t[k][keep]
    m[k] = base
json.dump(m, open(out, "w"), indent=1, ensure_ascii=False)

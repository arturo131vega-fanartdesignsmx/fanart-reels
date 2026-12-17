"""Build etsy_set_listing_inventory arguments that set every offering's quantity to 100.

usage: python3 stock100.py OUT.json N PAGE1.json [PAGE2.json ...]
PAGEn.json = saved results of etsy_get_listings_by_shop(state=active, includes=Inventory).
Writes OUT.json = {"pending": <total listings still needing change>, "batch": [args, ...]} with the
first N listings (by listing_id) whose non-deleted offerings are not all at quantity 100.
Everything else in the inventory (sku, property values and their ids, prices, enabled flags,
readiness, *_on_property) is copied unchanged.
"""
import json, sys

out, n, pages = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
listings = {}
for p in pages:
    d = json.load(open(p))
    for r in d.get("results", []):
        if r.get("state") == "active":
            listings[r["listing_id"]] = r

todo = []
for lid in sorted(listings):
    inv = listings[lid].get("inventory") or {}
    prods = [p for p in inv.get("products", []) if not p.get("is_deleted")]
    offs = [o for p in prods for o in p["offerings"] if not o.get("is_deleted")]
    if not offs:
        continue
    if all(o["quantity"] == 100 for o in offs):
        continue
    P = []
    for p in prods:
        P.append({
            "sku": p.get("sku", ""),
            "property_values": [{k: pv[k] for k in ("property_id", "property_name", "scale_id", "value_ids", "values")}
                                for pv in p["property_values"]],
            "offerings": [{
                "price": round(o["price"]["amount"] / o["price"]["divisor"], 2),
                "quantity": 100,
                "is_enabled": o["is_enabled"],
                "readiness_state_id": o["readiness_state_id"],
            } for o in p["offerings"] if not o.get("is_deleted")],
        })
    todo.append({
        "listing_id": lid,
        "products": P,
        "price_on_property": inv.get("price_on_property", []),
        "quantity_on_property": inv.get("quantity_on_property", []),
        "sku_on_property": inv.get("sku_on_property", []),
        "readiness_state_on_property": inv.get("readiness_state_on_property", []),
    })

json.dump({"pending": len(todo), "active": len(listings), "batch": todo[:n]}, open(out, "w"), separators=(",", ":"))
print(f"activos {len(listings)} · pendientes {len(todo)} · lote {min(n, len(todo))}")

"""Publish the public fields of the Creator Showcase audit."""
import argparse
from datetime import date
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "studio-showcase.json"
TYPES = (
    ("Beauty", r"\b(?:son|phấn mắt|phấn nước|má hồng|kem nền|cushion|nước hoa|mascara|kem chống nắng|tẩy trang)\b"),
    ("Skirts", r"\b(?:chân váy|quần giả váy)\b"),
    ("Sets", r"\b(?:set|bộ đồ|set đồ)\b"),
    ("Outerwear", r"\b(?:áo khoác|cardigan)\b"),
    ("Dresses", r"\b(?:đầm|váy)\b"),
    ("Bottoms", r"\b(?:quần|jeans)\b"),
    ("Tops", r"\b(?:áo|croptop)\b"),
    ("Accessories", r"\b(?:giày|dép|túi xách|kẹp tóc|dây chuyền)\b"),
)


def build_snapshot(source):
    if source["creator"] != "@linhnhi.2k04":
        raise ValueError("Unexpected Showcase creator")
    observed = date.fromisoformat(source["observed_date"]).isoformat()
    if not source["products"]:
        raise ValueError("Empty source inventory")
    ranked = {row["product_id"]: index for index, row in enumerate(source.get("reactivation_candidates", []))}
    rows = {}
    seen = set()
    for product in source["products"]:
        sku = product["product_id"]
        if not re.fullmatch(r"[0-9]{12,24}", sku) or sku in seen:
            raise ValueError("Invalid or duplicate Product ID")
        seen.add(sku)
        audit = product.get("showcase_audit") or {}
        stock = audit.get("stock", "").lower()
        if audit.get("status") != "Live" or not stock.startswith(("in stock", "low stock")):
            continue
        title, shop = product["name"].strip(), product["shop"].strip()
        if not title or not shop:
            continue
        category = next((label for label, pattern in TYPES if re.search(pattern, title, re.I)), "Other")
        row = {"id": sku, "slug": f"san-pham-{sku}", "title": title, "shop": shop,
               "category": category, "verified_at": observed, "images": []}
        value = audit.get("price", "").strip()
        if re.fullmatch(r"(?:[0-9]{1,3}(?:\.[0-9]{3})*|[0-9]+)\s*₫", value):
            row["price_vnd"] = int(re.sub(r"[^0-9]", "", value))
        rows[sku] = row
    if not rows:
        raise ValueError("No sellable rows in the Showcase snapshot")
    return {"version": 1, "observed_date": observed,
            "products": sorted(rows.values(), key=lambda row: (ranked.get(row["id"], len(ranked)), row["category"] == "Beauty", row["title"].casefold()))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()
    snapshot = build_snapshot(json.loads(args.source.read_text(encoding="utf-8")))
    payload = json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n"
    if not args.output.exists() or args.output.read_text(encoding="utf-8") != payload:
        temp = args.output.with_suffix(".tmp")
        temp.write_text(payload, encoding="utf-8")
        temp.replace(args.output)
    print(f"Showcase snapshot: {len(snapshot['products'])} active products as of {snapshot['observed_date']}")


if __name__ == "__main__":
    main()
